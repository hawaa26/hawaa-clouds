import { Check, ArrowRight } from "lucide-react";
import { Reveal } from "./Reveal";
import { scrollToId } from "../../lib/lenis";
import { useDonate } from "./DonateDialog";
import { useLang } from "./LangContext";

export const Packages = ({ onPick }) => {
  const { openDonate } = useDonate();
  const { t } = useLang();
  const tiers = [
    { id: "sunrise", name: t("packages.sunrise"), size: t("packages.sunriseSize"), tone: "bg-white", feats: [t("packages.feat1"), t("packages.feat2"), t("packages.feat3")] },
    { id: "blush-sky", name: t("packages.blushSky"), size: t("packages.blushSkySize"), tone: "bg-[var(--pink-soft)]", featured: true, feats: [t("packages.feat4"), t("packages.feat5"), t("packages.feat6")] },
    { id: "above-the-clouds", name: t("packages.aboveClouds"), size: t("packages.aboveCloudsSize"), tone: "bg-[var(--blue-soft)]", feats: [t("packages.feat7"), t("packages.feat8")] },
  ];
  return (
  <section id="packages" className="px-5 py-20 sm:px-8 sm:py-24" data-testid="packages-section">
    <div className="mx-auto max-w-7xl">
      <div className="mb-14 grid gap-8 md:grid-cols-2 md:items-end">
        <div>
          <p className="eyebrow mb-5">{t("packages.eyebrow")}</p>
          <h2 className="font-display text-4xl font-light leading-[1.02] sm:text-6xl">
            {t("packages.title1")} <span className="font-display-italic text-[var(--pink-deep)]">{t("packages.title2")}</span>
          </h2>
          <p className="mt-6 max-w-2xl text-base leading-relaxed text-[var(--ink-soft)] md:text-lg" data-testid="community-impact">
            {t("packages.text")}
          </p>
          <p className="mt-4 text-base leading-relaxed text-[var(--ink-soft)]">
            {t("packages.individuals")} <a href="/shop" className="font-semibold text-[var(--pink-deep)] underline decoration-[var(--pink)] underline-offset-4">{t("packages.buy")}</a> {t("packages.or")} <button onClick={openDonate} className="font-semibold text-[var(--pink-deep)] underline decoration-[var(--pink)] underline-offset-4" data-testid="packages-donate-link">{t("packages.donate")}</button>.
          </p>
        </div>
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        {tiers.map((t2, i) => (
          <Reveal key={t2.id} delay={i * 0.08} className={`group relative flex flex-col rounded-[2rem] p-8 transition-transform duration-500 hover:-translate-y-2 sm:p-10 ${t2.tone} ${t2.featured ? "ring-2 ring-[var(--pink-deep)]/40" : "border border-[var(--ink)]/10"}`}>
            <div data-testid={`package-${t2.id}`} className="flex h-full flex-col">
              {t2.featured && <span className="absolute right-6 top-6 rounded-full bg-[var(--ink)] px-3 py-1 text-xs font-semibold text-white">{t("packages.mostChosen")}</span>}
              <h3 className="font-display text-4xl">{t2.name}</h3>
              <p className="mt-2 text-sm font-medium text-[var(--ink-soft)]">{t2.size}</p>
              <p className="font-display-italic mt-8 text-2xl">{t("packages.price")}</p>
              <ul className="mt-8 flex-1 space-y-3">
                {t2.feats.map((f) => (
                  <li key={f} className="flex gap-3 text-[15px]"><Check className="mt-0.5 h-4 w-4 shrink-0 text-[var(--pink-deep)]" />{f}</li>
                ))}
              </ul>
              <button onClick={() => { onPick?.(t2.name); scrollToId("contact"); }} data-testid={`package-${t2.id}-cta`}
                className="mt-10 flex items-center justify-between rounded-full bg-[var(--ink)] px-6 py-4 text-sm font-semibold text-white transition-[background-color] duration-300 hover:bg-[var(--pink-deep)]">
                {t("packages.cta")} <ArrowRight className="h-4 w-4 transition-transform duration-300 group-hover:translate-x-1" />
              </button>
            </div>
          </Reveal>
        ))}
      </div>
    </div>
  </section>
  );
};
