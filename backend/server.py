from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

import os
import re
import ipaddress
import logging
import httpx
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlparse
from datetime import datetime, timezone, timedelta
from typing import Annotated, List, Literal, Optional

import bcrypt
import jwt
import stripe
from bson import ObjectId
from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request, Response
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, BeforeValidator, ConfigDict, EmailStr, Field
from starlette.middleware.cors import CORSMiddleware

from catalog import PRODUCTS, DONATION_TIERS, CURRENCY

client = AsyncIOMotorClient(os.environ["MONGO_URL"])
db = client[os.environ["DB_NAME"]]
stripe.api_key = os.environ["STRIPE_SECRET_KEY"]
STRIPE_WEBHOOK_SECRET = os.environ.get("STRIPE_WEBHOOK_SECRET", "")
JWT_ALGORITHM = "HS256"
TAX_MODE = "calc_only"

EMAIL_BASE_URL = "https://integrations.emergentagent.com"
EMAIL_KEY = os.environ["EMERGENT_EMAIL_KEY"]
EMAIL_FROM_NAME = os.environ["EMAIL_FROM_NAME"]
EMAIL_REPLY_TO = os.environ.get("EMAIL_REPLY_TO")
OWNER_EMAIL = os.environ["OWNER_EMAIL"]

_SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "goo.gl", "rebrand.ly")
_CRED_ASK = ("reply with your password", "reply with the code", "send your password", "cvv",
             "send us your password", "enter your password below", "confirm your card number",
             "your full card number", "seed phrase", "recovery phrase", "verify your card",
             "social security number", "confirm your bank details")
_HOSTISH = re.compile(r"\b(?:https?://)?((?:[a-z0-9-]+\.)+[a-z]{2,})", re.I)


def _host_ok(host):
    if not host or "xn--" in host:
        return False
    try:
        ipaddress.ip_address(host)
        return False
    except ValueError:
        pass
    return not any(host == s or host.endswith("." + s) for s in _SHORTENERS)


def _same_site(shown, real):
    return shown == real or real.endswith("." + shown) or shown.endswith("." + real)


class _EmailScan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags, self.urls, self.anchors = set(), [], []
        self._href, self._text = None, []

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag.lower())
        self.urls += [v for k, v in attrs if k.lower() in ("href", "src") and v]
        if tag.lower() == "a":
            self._href = dict((k.lower(), v) for k, v in attrs).get("href")
            self._text = []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag.lower() == "a" and self._href is not None:
            self.anchors.append((self._href, "".join(self._text)))
            self._href, self._text = None, []


def _assert_safe_email(subject, html):
    scan = _EmailScan(); scan.feed(html)
    if scan.tags & {"form", "input", "textarea", "select"}:
        raise ValueError("No forms or input fields in email (G2)")
    body = f"{subject}\n{html}".lower()
    for p in _CRED_ASK:
        if p in body:
            raise ValueError(f"Email asks the recipient for credentials: {p!r} (G2)")
    for url in scan.urls:
        low = url.strip().lower()
        if low.startswith(("mailto:", "tel:", "cid:", "#")):
            continue
        if not low.startswith("https://"):
            raise ValueError(f"Email links/assets must be absolute https: {url!r} (G3)")
        host = urlparse(low).hostname or ""
        if not _host_ok(host) or urlparse(low).username is not None:
            raise ValueError(f"Shortened, numeric-host or credential-bearing URL: {url!r} (G3)")
    for href, text in scan.anchors:
        real = urlparse(href.strip().lower()).hostname or ""
        if not real:
            continue
        for m in _HOSTISH.finditer(text):
            if not _same_site(m.group(1).lower(), real):
                raise ValueError(f"Anchor text {m.group(1)!r} ≠ real link host {real!r} (G3)")


async def send_email(*, to, subject, html, reply_to=None):
    _assert_safe_email(subject, html)
    payload = {"to": [to], "subject": subject, "html": html, "from_name": EMAIL_FROM_NAME}
    if reply_to or EMAIL_REPLY_TO:
        payload["contact_email"] = reply_to or EMAIL_REPLY_TO
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{EMAIL_BASE_URL}/api/v1/email/send",
                headers={"X-Email-Key": EMAIL_KEY},
                json=payload,
            )
        resp.raise_for_status()
        return resp.json().get("id")
    except httpx.HTTPStatusError as e:
        try:
            code = e.response.json().get("code", "")
        except ValueError:
            code = ""
        if code in ("insufficient_credits", "integration_disabled", "daily_limit_reached"):
            logger.warning(f"Email paused: {code} ({e.response.status_code})")
            return None
        logger.error(f"Email send failed: {e.response.status_code} {e.response.text}")
        return None
    except Exception as e:
        logger.error(f"Email send error: {str(e)}")
        return None

app = FastAPI()
api = APIRouter(prefix="/api")
logger = logging.getLogger("hawaa")
logging.basicConfig(level=logging.INFO)

PyObjectId = Annotated[str, BeforeValidator(lambda v: str(v) if isinstance(v, ObjectId) else v)]


def now():
    return datetime.now(timezone.utc)


class BaseDocument(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: Optional[PyObjectId] = Field(default=None, alias="_id")

    @classmethod
    def from_mongo(cls, doc):
        return cls.model_validate(doc)

    def to_mongo(self):
        d = self.model_dump(by_alias=True, exclude={"id"})
        return d


class EnquiryIn(BaseModel):
    company: str = Field(min_length=1, max_length=200)
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: Optional[str] = Field(default="", max_length=40)
    employees: Optional[str] = Field(default="", max_length=40)
    package: Optional[str] = Field(default="", max_length=60)
    message: Optional[str] = Field(default="", max_length=3000)


class Enquiry(BaseDocument, EnquiryIn):
    status: Literal["new", "contacted", "in_progress", "closed"] = "new"
    created_at: datetime = Field(default_factory=now)


class EnquiryStatus(BaseModel):
    status: Literal["new", "contacted", "in_progress", "closed"]


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class CartItem(BaseModel):
    lookup_key: str
    quantity: int = Field(1, ge=1, le=50)


class CheckoutIn(BaseModel):
    items: List[CartItem] = Field(min_length=1, max_length=10)
    origin_url: str


class DonationIn(BaseModel):
    tier: Optional[int] = None
    custom_amount: Optional[float] = Field(default=None, ge=5, le=10000)
    origin_url: str


# ---------- auth ----------
def hash_password(p):
    return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()


def verify_password(p, h):
    return bcrypt.checkpw(p.encode(), h.encode())


def make_token(uid, email, kind, delta):
    payload = {"sub": uid, "email": email, "type": kind, "exp": now() + delta}
    return jwt.encode(payload, os.environ["JWT_SECRET"], algorithm=JWT_ALGORITHM)


def set_auth_cookies(resp: Response, uid, email):
    resp.set_cookie("access_token", make_token(uid, email, "access", timedelta(minutes=15)),
                    httponly=True, secure=True, samesite="none", max_age=900, path="/")
    resp.set_cookie("refresh_token", make_token(uid, email, "refresh", timedelta(days=7)),
                    httponly=True, secure=True, samesite="none", max_age=604800, path="/")


async def current_admin(request: Request):
    token = request.cookies.get("access_token")
    auth = request.headers.get("Authorization", "")
    if not token and auth.startswith("Bearer "):
        token = auth[7:]
    if not token:
        raise HTTPException(401, "Not authenticated")
    try:
        payload = jwt.decode(token, os.environ["JWT_SECRET"], algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid token")
    if payload.get("type") != "access":
        raise HTTPException(401, "Invalid token type")
    user = await db.users.find_one({"_id": ObjectId(payload["sub"])})
    if not user or user.get("role") != "admin":
        raise HTTPException(403, "Admins only")
    return {"id": str(user["_id"]), "email": user["email"], "name": user.get("name"), "role": user["role"]}


@api.post("/auth/login")
async def login(body: LoginIn, request: Request, response: Response):
    email = body.email.lower()
    ident = f"{request.client.host if request.client else 'x'}:{email}"
    att = await db.login_attempts.find_one({"identifier": ident})
    if att and att.get("count", 0) >= 5 and att.get("locked_until") and att["locked_until"].replace(tzinfo=timezone.utc) > now():
        raise HTTPException(429, "Too many attempts. Try again in 15 minutes.")
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(body.password, user["password_hash"]):
        count = (att or {}).get("count", 0) + 1
        upd = {"count": count}
        if count >= 5:
            upd["locked_until"] = now() + timedelta(minutes=15)
        await db.login_attempts.update_one({"identifier": ident}, {"$set": upd}, upsert=True)
        raise HTTPException(401, "Invalid email or password")
    await db.login_attempts.delete_many({"identifier": ident})
    uid = str(user["_id"])
    set_auth_cookies(response, uid, email)
    return {"id": uid, "email": email, "name": user.get("name"), "role": user.get("role")}


@api.get("/auth/me")
async def me(admin=Depends(current_admin)):
    return admin


@api.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie("access_token", path="/", secure=True, samesite="none")
    response.delete_cookie("refresh_token", path="/", secure=True, samesite="none")
    return {"ok": True}


@api.post("/auth/refresh")
async def refresh(request: Request, response: Response):
    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(401, "No refresh token")
    try:
        payload = jwt.decode(token, os.environ["JWT_SECRET"], algorithms=[JWT_ALGORITHM])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid refresh token")
    if payload.get("type") != "refresh":
        raise HTTPException(401, "Invalid token type")
    user = await db.users.find_one({"_id": ObjectId(payload["sub"])})
    if not user:
        raise HTTPException(401, "User not found")
    set_auth_cookies(response, str(user["_id"]), user["email"])
    return {"ok": True}


# ---------- enquiries ----------
@api.get("/")
async def root():
    return {"message": "Hawaa API"}


@api.post("/enquiries")
async def create_enquiry(body: EnquiryIn):
    enq = Enquiry(**body.model_dump())
    res = await db.enquiries.insert_one(enq.to_mongo())
    subject = f"New Hawaa sponsorship enquiry — {body.company}"
    html = (
        f'<table role="presentation" width="100%"><tr><td style="padding:24px;font-family:Arial,sans-serif">'
        f'<h2 style="color:#C56B97;font-family:Georgia,serif">New sponsorship enquiry</h2>'
        f'<p><strong>Company:</strong> {escape(body.company)}<br>'
        f'<strong>Name:</strong> {escape(body.name)}<br>'
        f'<strong>Email:</strong> {escape(body.email)}<br>'
        f'<strong>Phone:</strong> {escape(body.phone or "—")}<br>'
        f'<strong>Employees:</strong> {escape(body.employees or "—")}<br>'
        f'<strong>Package:</strong> {escape(body.package or "—")}</p>'
        f'<p><strong>Message:</strong><br>{escape(body.message or "—")}</p>'
        f'<p style="font-size:12px;color:#888;margin-top:24px">Sent by {escape(EMAIL_FROM_NAME)} via hawaa.world. '
        f'Reply directly to {escape(body.email)}.</p></td></tr></table>'
    )
    email_id = await send_email(to=OWNER_EMAIL, subject=subject, html=html, reply_to=body.email)
    logger.info(f"Enquiry {res.inserted_id} email_id={email_id}")
    return {"id": str(res.inserted_id), "ok": True, "email_sent": email_id is not None}


@api.get("/admin/enquiries")
async def list_enquiries(admin=Depends(current_admin)):
    docs = await db.enquiries.find().sort("created_at", -1).to_list(1000)
    return [Enquiry.from_mongo(d).model_dump() for d in docs]


@api.patch("/admin/enquiries/{eid}")
async def update_enquiry(eid: str, body: EnquiryStatus, admin=Depends(current_admin)):
    if not ObjectId.is_valid(eid):
        raise HTTPException(404, "Not found")
    res = await db.enquiries.update_one({"_id": ObjectId(eid)}, {"$set": {"status": body.status}})
    if res.matched_count == 0:
        raise HTTPException(404, "Not found")
    return {"ok": True}


@api.get("/admin/payments")
async def list_payments(admin=Depends(current_admin)):
    docs = await db.payment_transactions.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    return docs


# ---------- shop & payments ----------
@api.get("/shop/products")
async def shop_products():
    return [{k: p[k] for k in ("lookup_key", "name", "amount", "description", "pieces", "image", "tint") if k in p} for p in PRODUCTS]


def create_session(kwargs, taxed):
    if taxed and TAX_MODE == "calc_only":
        try:
            return stripe.checkout.Session.create(**kwargs, automatic_tax={"enabled": True}, billing_address_collection="required")
        except stripe.error.InvalidRequestError as e:
            logger.warning("automatic tax unavailable, falling back: %s", e.user_message)
    return stripe.checkout.Session.create(**kwargs)


async def record(session, kind, amount, meta):
    await db.payment_transactions.insert_one({
        "session_id": session.id, "kind": kind, "amount": amount, "currency": CURRENCY,
        "meta": meta, "status": "initiated", "payment_status": "pending",
        "created_at": now(), "updated_at": now(),
    })


def urls(origin):
    return dict(success_url=f"{origin}/payment/success?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=f"{origin}/payment/cancel")


@api.post("/payments/checkout")
async def checkout(body: CheckoutIn):
    valid = {p["lookup_key"]: p for p in PRODUCTS}
    line_items, total = [], 0
    for it in body.items:
        if it.lookup_key not in valid:
            raise HTTPException(400, "Unknown product")
        prices = stripe.Price.list(lookup_keys=[it.lookup_key], active=True, limit=1).data
        if not prices:
            raise HTTPException(500, f"Price not found: {it.lookup_key}")
        line_items.append({"price": prices[0].id, "quantity": it.quantity})
        total += prices[0].unit_amount * it.quantity
    meta = {"items": ",".join(f"{i.lookup_key}x{i.quantity}" for i in body.items), "type": "shop"}
    session = create_session(dict(line_items=line_items, mode="payment", metadata=meta,
                                  shipping_address_collection={"allowed_countries": ["NL", "BE", "DE"]},
                                  **urls(body.origin_url)), taxed=True)
    await record(session, "shop", total / 100.0, meta)
    return {"checkout_url": session.url, "session_id": session.id}


@api.post("/payments/donate")
async def donate(body: DonationIn):
    meta = {"type": "donation"}
    if body.tier is not None:
        if body.tier not in DONATION_TIERS:
            raise HTTPException(400, "Unknown tier")
        price = stripe.Price.list(lookup_keys=[f"donation_{body.tier // 100}"], active=True, limit=1).data
        if not price:
            raise HTTPException(500, "Donation price missing")
        items, cents = [{"price": price[0].id, "quantity": 1}], body.tier
    elif body.custom_amount is not None:
        cents = int(round(body.custom_amount * 100))
        items = [{"price_data": {"currency": CURRENCY, "unit_amount": cents,
                                 "product_data": {"name": "Donation to Hawaa"}}, "quantity": 1}]
    else:
        raise HTTPException(400, "Choose an amount")
    session = create_session(dict(line_items=items, mode="payment", metadata=meta, submit_type="donate",
                                  **urls(body.origin_url)), taxed=False)
    await record(session, "donation", cents / 100.0, meta)
    return {"checkout_url": session.url, "session_id": session.id}


@api.get("/payments/status/{session_id}")
async def payment_status(session_id: str):
    rec = await db.payment_transactions.find_one({"session_id": session_id})
    if not rec:
        raise HTTPException(404, "Transaction not found")
    if rec.get("payment_status") != "paid":
        try:
            s = stripe.checkout.Session.retrieve(session_id)
            if s.payment_status == "paid" or s.status == "complete":
                await db.payment_transactions.update_one(
                    {"session_id": session_id, "payment_status": {"$ne": "paid"}},
                    {"$set": {"status": "completed", "payment_status": "paid",
                              "stripe_payment_intent_id": s.payment_intent, "updated_at": now()}})
                rec = await db.payment_transactions.find_one({"session_id": session_id})
        except stripe.error.StripeError:
            pass
    return {"session_id": rec["session_id"], "status": rec["status"], "payment_status": rec["payment_status"], "kind": rec.get("kind")}


@api.post("/stripe/webhook")
async def stripe_webhook(request: Request):
    payload = await request.body()
    try:
        event = stripe.Webhook.construct_event(payload, request.headers.get("stripe-signature", ""), STRIPE_WEBHOOK_SECRET)
    except (stripe.error.SignatureVerificationError, ValueError):
        raise HTTPException(400, "Invalid signature")
    obj, t = event["data"]["object"], event["type"]
    if t == "checkout.session.completed":
        await db.payment_transactions.update_one(
            {"session_id": obj["id"], "payment_status": {"$ne": "paid"}},
            {"$set": {"status": "completed", "payment_status": obj.get("payment_status", "paid"),
                      "stripe_payment_intent_id": obj.get("payment_intent"), "updated_at": now()}})
    elif t == "checkout.session.expired":
        await db.payment_transactions.update_one({"session_id": obj["id"]},
            {"$set": {"status": "expired", "payment_status": "expired", "updated_at": now()}})
    elif t == "charge.refunded":
        await db.payment_transactions.update_one({"stripe_payment_intent_id": obj.get("payment_intent")},
            {"$set": {"status": "refunded", "payment_status": "refunded", "updated_at": now()}})
    return {"status": "ok"}


app.include_router(api)
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=".*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    await db.users.create_index("email", unique=True)
    await db.login_attempts.create_index("identifier")
    email = os.environ["ADMIN_EMAIL"].lower()
    if await db.users.find_one({"email": email}) is None:
        await db.users.insert_one({"email": email, "password_hash": hash_password(os.environ["ADMIN_PASSWORD"]),
                                   "name": "Hawaa Admin", "role": "admin", "created_at": now()})


@app.on_event("shutdown")
async def shutdown():
    client.close()
