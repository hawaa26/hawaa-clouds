# Hawaa — PRD

## Original problem statement
Hawaa. Tackling period poverty. Corporates sponsor cotton organic menstrual products for female employees and support women and girls in vulnerable neighborhoods. Color palette is off white, baby pink and baby blue. Soft marshmallow clouds representing the cotton products. Pretty blue skies with pink.

User choices: landing page + corporate sponsorship enquiry form (DB), admin view of enquiries, shop page (buy one, gift one), open donations button. Sections: Mission, how it works, corporate packages, community impact, contact. No real figures/logo yet; partnering with Sponsor area left open until partners are confirmed.

## Architecture
- FastAPI (server.py, catalog.py, setup_stripe.py) + MongoDB (enquiries, users, login_attempts, payment_transactions)
- Stripe claimable sandbox (Flow A, NL account, EUR). Tax mode: Stripe calculates only (automatic tax on shop; donations untaxed)
- JWT admin auth (httpOnly cookies, seeded admin, no public signup, brute-force lockout)
- React + framer-motion + lenis; Fraunces (SOFT axis) + Figtree; images generated & stored in /public/images

## Personas
- Corporate HR/CSR lead (sponsorship), individual buyer (BOGO shop), donor, Hawaa admin

## Implemented (2026-11-02)
- Landing: kinetic masked hero with mouse/scroll-parallax 3D clouds, editorial marquee, scroll-lit manifesto, vision/mission, stats bento (NL 25%/21%, Amsterdam 14% vs 27%), how it works (clip-path reveal), product spotlight, 3 corporate packages (price on request), 4-phase roadmap + €15–20k target, funding block (sponsor area left open), founder quote, enquiry form
- Shop /shop: 3 BOGO products, cart (localStorage per browser), Stripe checkout
- Donate dialog (global nav + footer): €10/25/50/100 tiers or custom (min €5)
- Payment success/cancel pages with status polling
- Admin /admin: enquiries table with status updates, orders & donations table
- Cloud & Heart SVG mark (original soft cumulus cloud, heart centered) + favicon + icon family (favicon.ico, apple-touch-icon 180, 192/512 PNG, 128px signature PNG, 1024px full-bleed social square, /icon-preview.html)

## Placeholders
- Product prices (€8.95/€7.95/€15.95), pack contents, package tiers & names, email hallo@hawaa.world

## Export kit (added 2026-11-16)
- /brand.html — brand kit page (logo variants, colors, fonts, icon downloads, usage rules)
- /social-pack.html — 6 social graphics with captions + download buttons + /hawaa-social-pack.zip
- /social-raw.html — editable HTML source of the graphics; /app/exports mirrors the final files
- /icon-preview.html — icon family preview

## 2026-12-01 updates v15
- Enquiry emails now actually sent: every enquiry triggers an email to hallo@hawaa.world via Emergent managed Resend (reply-to hallo@hawaa.world, from name 'Hawaa'). Test send confirmed (202 Accepted, email_id returned).
- Dutch founder quote made poetic (less literal): '...zonder dat zoiets kleins als haar menstruatie haar ooit nog tegenhoudt. Daarom is Hawaa geboren.'

## 2026-12-01 updates v14
- Founder quote replaced with user's own wording (EN + NL): '...empowered to learn, to lead and to choose her own path, with nothing as basic as a period standing in her way.'
- GoFundMe text updated with the new founder quote.

## 2026-12-01 updates v13
- Dutch product section fully translated (eyebrow, title, description, all 4 feature cards).
- 6 founder quote options created at /quote-options.html (current + 5 alternatives: dignity first, fire & softness, quiet strength, generational, universal).

## 2026-12-01 updates v12
- Footer: 'Funded by...' text removed; 'Team login' removed; KVK number now shown once; big 'hawaa' wordmark and pastel gradient kept.
- Founder quote rewritten to be more powerful: 'She is why this matters to me... never choose between her dignity and her budget.'
- Capital target changed from €15–20k to €25–30k (EN + NL).
- Community impact section removed (was repetitive; page now shorter).
- Dutch translations fixed: mission text2, roadmap 'Opzet' phase, all remaining English strings localized.

## 2026-12-01 updates v11
- Repetition reduced: 30% explanations shortened throughout (hero, mission, how-it-works, shop).
- GoFundMe text at /gofundme-text.md (also in /app/exports/gofundme-text.md).
- Box print materials created at /box-print.html: 3 box designs (Pads, Tampons, Cycle Box) + 1 side panel, with sponsor logo placeholder, product info, mission, GOTS/chlorine-free/biodegradable, contact, KVK. Exported as PNGs in /app/exports/box-print/.

## 2026-12-01 updates v10
- Full EN/NL language switcher (flag toggle in nav, persisted). All strings translated.
- Roadmap (4 phases) brought back with pilot target €15–20k and 30% give-back.
- GoFundMe/Chuffed campaign text created at /app/exports/gofundme-text.md.
- Buy-one-gift-one fully removed; 30% model clarified throughout (donated as products).
- Navigation clearer: Mission / How it works / For companies / The pilot / Contact / Shop / Donate / language toggle.
- Trust & impact: how-it-works shows 3 paths (workplaces, at home, in communities); roadmap shows phases; footer KVK.
- Webshop: pads (8) and tampons (8) and Cycle Box (20) as pre-orders; badges say 'Pre-order · 30% donated'.
- Donation promise consistent: 30% of purchases donated as products; 100% of donations to pilot.
- Enquiry form connected to hallo@hawaa.world via mailto link + saved in admin.

## 2026-11-22 updates v9
- Footer switched from dark ink to pastel gradient (blue-soft → pink-soft → pink); text and big 'hawaa' wordmark now in muted rose.
- Logo CONSCIOUS CARE tagline not shown on site (kept in brand kit as full logo).
- 40% changed to 30% everywhere (site, shop, social pack, brand kit).
- Pack counts: Cloud Pads 8, Cloud Tampons 8, Cycle Box 20 (shown on shop cards + descriptions).
- How-it-works: 'At home, and for her' (individuals who buy products and support communities).
- Niece quote highlight changed to 'choice between her budget, her body, and the planet' (with comma).

## 2026-11-22 updates v8
- 'as a girl and as a woman' highlight removed from niece quote; highlight now on 'choice between her budget, her body and the planet'.
- Statistics citations (Opinium & Neighborhood Feminists) removed from social pack.
- Shop buttons now say 'Pre-order' (pads & tampons available as pre-orders).
- How-it-works now: 'In workplaces' (corporate) and 'At home, for her' (individuals who buy via shop and support communities).
- 6 new logo directions at /logo-directions.html (Sky Ribbon / Open Arch / Twin Puffs / Rising Light / Held Puff / Air Mark).

## 2026-11-22 updates v7
- Logo replaced with user's uploaded artwork (arch + wordmark + CONSCIOUS CARE) everywhere: menu, footer, favicon, icons, social square, brand kit.
- Baby blue unified to #CFE6F7 everywhere; Blush accent changed to #E8F3FB (soft baby blue from Open Heaven card); rose #C56B97; deep sky #3F5E8A.
- 'Open Heaven' package renamed 'Above the Clouds'.
- 'soft as a cloud' highlight removed from hero; only 'For every woman.' stays accented.
- Founder quote merged into Mission section (name meaning + niece story together); separate Founder section removed.
- Packages section now states: individuals can also buy products (/shop) or donate directly (opens donate dialog).

## 2026-11-22 updates v6
- Logo replaced with the user's uploaded Hawaa artwork (arch + wordmark + CONSCIOUS CARE). Used in menu, footer, favicon and full icon family (arch art only inside icons); original file kept at /logo-hawaa.jpeg.
- Baby blue unified to #CFE6F7 everywhere (removed #D9ECF9 and duplicate swatch); Deep Sky is the single dark accent.
- Brand kit updated: shows uploaded full logo, app icon, social square; wordmark card removed (custom lettering); colors/fonts/usage rules refreshed.

## 2026-11-22 updates v5
- Ink color replaced: #46516B → #3F5E8A (Deep Sky, softer muted blue, no longer near-black); Mist #8A93A5 → #8FA0B8. Footer/CTA dark is now Deep Sky.
- 'The Hawaa solution' removed; section now says 'The given must be quality — organic, chlorine-free and gentle.'
- Stat chips (25%/21%/40%) removed from packages; only the 40% copy remains. Page even shorter.
- Packages: Sunrise / Blush Sky / Open Heaven with 'Price on request', features mention 40%.

## 2026-11-22 updates v4
- Page shortened further: stats bento (Challenge section) and community photo removed; mission collapsed to manifesto + 2-line intro; stats kept as 3 inline chips in packages (25% / 21% / 40%); Founder kept as one short line.
- Section paddings trimmed (py-28/40 → py-24/32, marquee py-6).
- Home now: Hero → Marquee → Mission → How it works → Product → Packages (with stats) → Founder → Contact.

## 2026-11-22 updates v3
- Colors: warm brown replaced with pastel palette only — Pearl #FAF8F6 bg, Moonless Sky #46516B ink, Mist #8A93A5 body, Rose #C56B97, Sky Deep #5A8FAE. All browns gone.
- Brand kit updated (Pearl, Moonless Sky, Mist names + DM Serif Display/Outfit fonts + code download note).
- Social pack + ZIP re-exported in pastel palette; all '100%' mentions removed from graphics/captions.

## 2026-11-22 updates v2
- Stats bento trimmed to 3 cards (25% / 21% / 40%); cotton photo & Amsterdam card removed.
- Community photo removed from How it works (replaced with quote card).
- Contact email now a real mailto link: hallo@hawaa.world. KVK 42226651 added to footer.
- '100%' removed from organic cotton mentions.
- Name meaning expanded: Hawaa = life/Eve AND heaven, sky, air (weightless comfort) — in mission manifesto.
- 40% copy: donated as products to women in vulnerable communities.
- Fonts changed Fraunces+Figtree → DM Serif Display + Outfit (no more wiggly letters). Kept /fonts.html for other options.
- Colors: purple-ish ink #241E3A replaced with warm brown #4A3628; soft gray #5A5470 → #8A7A6C; rose #B83A6F → #C4558F; deep blue #2F6FA6 → #3D6E8F. Pastel palette only.

## 2026-11-22 updates
- Removed floating/parallax CSS clouds everywhere; hero keeps only the pink-sky photo (logo cloud kept).
- Removed Roadmap and Impact sections from Home; 40% community give-back now stated in Packages + stats bento.
- Buy-one-gift-one replaced by 40% model (eenmanszaak): 40% of every sale and sponsorship goes to vulnerable communities & neighbourhoods. Copy updated in hero, marquee, how-it-works, packages, footer, shop link, stats, social pack.
- Packages renamed Seedling/Cumulus/Open Sky → Sunrise / Blush Sky / Open Heaven.
- Fonts exploration page at /fonts.html (6 pairings).

## Backlog
- P1: email notification to admin on new enquiry; CSV export
- P1: real figures/impact counter once pilot runs
- P2: NL language toggle, partner logo wall, sponsor portal
