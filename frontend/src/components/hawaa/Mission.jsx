import { useRef } from "react";
import { motion, useScroll, useTransform } from "framer-motion";
import { Reveal } from "./Reveal";
import { useLang } from "./LangContext";

const Word = ({ word, progress, range }) => {
  const opacity = useTransform(progress, range, [0.22, 1]);
  return <motion.span style={{ opacity }} className="mr-[0.25em] inline-block">{word}</motion.span>;
};

export const Mission = () => {
  const ref = useRef(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start 0.85", "end 0.45"] });
  const { t, lang } = useLang();
  const manifestoText = t("mission.manifesto");
  const highlightWords = lang === "nl" ? ["haar", "budget,", "lichaam,", "planeet"] : ["budget,", "body,", "planet"];
  const words = manifestoText.split(" ");

  return (
    <section id="mission" className="relative px-5 py-20 sm:px-8 sm:py-24" data-testid="mission-section">
      <div className="mx-auto max-w-5xl">
        <p className="eyebrow mb-8">{t("mission.eyebrow")}</p>
        <p ref={ref} className="font-display max-w-4xl text-3xl font-light leading-[1.15] sm:text-4xl lg:text-[3.2rem]" data-testid="mission-manifesto">
          {words.map((w, i) => (
            <Word key={`${lang}-${i}`} word={w} progress={scrollYProgress} range={[i / words.length, (i + 1) / words.length]} />
          ))}
        </p>
        <p className="mt-10 max-w-2xl text-base leading-relaxed text-[var(--ink-soft)] md:text-lg" data-testid="mission-text">
          {t("mission.text1a")} <span className="font-display-italic font-semibold text-[var(--pink-deep)]">{t("mission.highlight")}</span>{t("mission.text1b")}
        </p>
        <p className="mt-4 max-w-2xl text-base leading-relaxed text-[var(--ink-soft)]" data-testid="mission-text2">
          {t("mission.text2")}
        </p>
        <Reveal delay={0.15} className="mt-14 flex items-center gap-4">
          <span className="grid h-14 w-14 place-items-center rounded-full bg-[var(--pink)] font-display text-xl text-white">AR</span>
          <div>
            <p className="font-semibold">{t("mission.founder")}</p>
            <p className="text-sm text-[var(--ink-soft)]">{t("mission.founderRole")}</p>
          </div>
        </Reveal>
        <Reveal delay={0.2} className="mt-10">
          <blockquote className="font-display max-w-3xl text-2xl font-light leading-[1.3] sm:text-3xl" data-testid="founder-quote">
            {t("mission.quote")}
          </blockquote>
        </Reveal>
      </div>
    </section>
  );
};
