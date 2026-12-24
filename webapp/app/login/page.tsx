import { SignIn } from "@/components/SignIn";
import { BRAND } from "@/lib/brand";
import { mount } from "../mount";

const { url, title, tagline } = BRAND.marketing;

mount(
  <div className={url ? "login split" : "login"}>
    <main>
      <h1>{BRAND.shortName}</h1>
      <p>Sign in to try it on your own examples. Nothing to install.</p>
      <SignIn />
    </main>
    {url ? (
      <aside className="showcase" aria-label={`About ${title}`}>
        <h2>Fix a broken LLM pipeline in one hour of waiting. Then it just works.</h2>
        <p>{tagline}</p>
        <p>
          <a href={url} target="_blank" rel="noopener noreferrer">
            Visit {new URL(url).host.replace(/^www\./, "")}
          </a>
        </p>
      </aside>
    ) : null}
  </div>,
);
