import { useState } from "react";
import { Hero } from "../components/hawaa/Hero";
import { Marquee } from "../components/hawaa/Marquee";
import { Mission } from "../components/hawaa/Mission";
import { HowItWorks } from "../components/hawaa/HowItWorks";
import { Product } from "../components/hawaa/Product";
import { Packages } from "../components/hawaa/Packages";
import { Roadmap } from "../components/hawaa/Roadmap";
import { Contact } from "../components/hawaa/Contact";
import { Impact } from "../components/hawaa/Impact";

export default function Home() {
  const [pkg, setPkg] = useState("");
  return (
    <main data-testid="home-page">
      <Hero />
      <Marquee />
      <Mission />
      <HowItWorks />
      <Product />
      <Packages onPick={setPkg} />
      <Roadmap />
      <Impact />
      <Contact pkg={pkg} />
    </main>
  );
}
