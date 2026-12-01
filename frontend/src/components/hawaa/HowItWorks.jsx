import { Building2, HeartHandshake, Users } from "lucide-react";
import { Reveal } from "./Reveal";
import { Cloud } from "./Clouds";
import { useLang } from "./LangContext";

const Path = ({ n, icon: Icon, title, text, tone, delay }) => (
  <Reveal delay={delay} className={`relative rounded-[2rem] p-8 sm:p-10 ${tone}`}>
    <div className="flex items-start justify-between">
      <span className="font-display text-6xl font-light text-[var(--ink)]/25">0{n}</span>
      <span className="grid h-12 w-12 place-items-center rounded-full bg-white"><Icon className="h-5 w-5" /></span>
    </div>
    <h3 className="font-display mt-10 text-3xl sm:text-4xl">{title}</h3>
    <p className="mt-4 text-base leading-relaxed text-[var(--ink-soft)]">{text}</p>
  </Reveal>
);

export const HowItWorks = () => {
  const { t } = useLang();
  return (
  <section id="how" className="relative overflow-hidden bg-gradient-to-b from-[var(--cream)] via-[var(--blue-soft)] to-[var(--cream)] px-5 py-20 sm:px-8 sm:py-24" data-testid="how-section">
    <Cloud tone="blue" className="drift pointer-events-none absolute -right-20 top-20 h-40 w-80 opacity-80" />
    <div className="relative mx-auto max-w-7xl">
      <p className="eyebrow mb-5">{t("how.eyebrow")}</p>
      <h2 className="font-display max-w-4xl text-4xl font-light leading-[1.02] sm:text-6xl">
        {t("how.title1")} <span className="font-display-italic text-[var(--blue-deep)]">{t("how.title2")}</span> {t("how.title3")}
      </h2>

      <div className="mt-16 grid gap-5 lg:grid-cols-12">
        <div className="grid gap-5 lg:col-span-7">
          <Path n={1} icon={Building2} delay={0} tone="bg-white/80 backdrop-blur" title={t("how.path1Title")}
            text={t("how.path1Text")} />
          <Path n={2} icon={HeartHandshake} delay={0.1} tone="bg-[var(--pink-soft)]" title={t("how.path2Title")}
            text={t("how.path2Text")} />
          <Path n={3} icon={Users} delay={0.2} tone="bg-white/80 backdrop-blur" title={t("how.path3Title")}
            text={t("how.path3Text")} />
        </div>
        <Reveal delay={0.15} className="flex flex-col justify-center rounded-[2rem] bg-white/80 p-8 backdrop-blur lg:col-span-5 sm:p-12">
          <p className="eyebrow !text-[var(--blue-deep)]">{t("how.standard")}</p>
          <p className="font-display mt-6 text-3xl leading-snug sm:text-4xl" data-testid="how-tagline">{t("how.tagline")}</p>
          <p className="mt-5 text-base leading-relaxed text-[var(--ink-soft)]">{t("how.standardText")}</p>
        </Reveal>
      </div>
    </div>
  </section>
  );
};
