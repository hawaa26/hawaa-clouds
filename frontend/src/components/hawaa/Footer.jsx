import { Link } from "react-router-dom";
import { LogoMark } from "./Logo";
import { useDonate } from "./DonateDialog";
import { useLang } from "./LangContext";

export const Footer = () => {
  const { openDonate } = useDonate();
  const { t } = useLang();
  return (
    <footer className="relative overflow-hidden bg-gradient-to-b from-[var(--blue-soft)] via-[var(--pink-soft)] to-[var(--pink)] px-5 pb-10 pt-24 text-[var(--ink)] sm:px-8" data-testid="site-footer">
      <div className="mx-auto max-w-7xl">
        <div className="grid gap-10 md:grid-cols-3">
          <div>
            <LogoMark className="h-12 w-12 rounded-2xl" />
            <p className="mt-6 max-w-xs text-[15px] text-[var(--ink-soft)]">{t("footer.text")}</p>
          </div>
          <div className="space-y-3 text-[15px]">
            <Link to="/shop" className="block hover:text-[var(--pink-deep)]" data-testid="footer-shop-link">{t("footer.shopLink")}</Link>
            <button onClick={openDonate} className="block hover:text-[var(--pink-deep)]" data-testid="footer-donate-btn">{t("footer.donate")}</button>
            <Link to="/admin" className="block text-[var(--ink-soft)] hover:text-[var(--ink)]" data-testid="footer-admin-link">{t("footer.admin")}</Link>
          </div>
          <p className="text-sm text-[var(--ink-soft)]">{t("footer.funding")} KVK 42226651.</p>
        </div>
        <p className="font-display mt-20 select-none text-[24vw] font-light leading-[0.8] text-[var(--pink-deep)]/70" aria-hidden="true">hawaa</p>
        <div className="mt-8 flex flex-col justify-between gap-2 border-t border-[var(--pink-deep)]/15 pt-6 text-xs text-[var(--ink-soft)] sm:flex-row">
          <span>{t("footer.copy")}</span>
          <span>{t("footer.tagline")}</span>
        </div>
      </div>
    </footer>
  );
};
