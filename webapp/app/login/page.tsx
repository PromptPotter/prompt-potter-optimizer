import { BRAND } from "@/lib/brand";
import { SignIn } from "@/components/account/Gates";
import { PotterMark } from "@/components/brand/PotterMark";
import { mount } from "../mount";

mount(
  <main className="sign">
    <PotterMark size={64} />
    <div>
      <h1>{BRAND.shortName}</h1>
      <p>{BRAND.marketing.tagline}</p>
      <p className="quiet">Sign in to try it on your own examples. Nothing to install.</p>
    </div>
    <SignIn />
    {BRAND.marketing.url && <a href={BRAND.marketing.url} target="_blank" rel="noopener noreferrer">What {BRAND.marketing.title} is</a>}
  </main>,
);
