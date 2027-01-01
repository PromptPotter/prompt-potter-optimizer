import { PotterMark } from "@/components/brand/PotterMark";
import { CopyButton } from "@/components/ui";
import { BRAND } from "@/lib/brand";
import { healthRead, read } from "@/lib/api";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { formatDiagnostics, useIncidents } from "@/lib/diagnostics";
import { PLACEHOLDER } from "@/lib/format";

export function AccountAboutTab() {
  const health = readyData(useRead(healthRead()));
  const version = health?.version ?? null;
  // The host's alone: an account that cannot upgrade the install hears of it by the host's bulletin.
  const release = readyData(useRead(read("me")))?.release ?? null;
  const incidents = useIncidents();

  return (
    <>
      <div className="about-unit-head">
        <span className="about-unit-mark" aria-hidden="true">
          <Mark />
        </span>
        <div className="about-unit-id">
          <span className="about-unit-name">{BRAND.name}</span>
          <span className="about-unit-tagline">{BRAND.description}</span>
        </div>
      </div>

      <div className="account-row">
        <span className="account-label">Powered by</span>
        <div className="account-row-main">
          <OrgLine org={BRAND.provider} />
          <p className="account-muted">
            The technology provider that operates this unit. Fixed — it travels with
            the unit wherever it&rsquo;s embedded.
          </p>
        </div>
      </div>

      <div className="account-row">
        <span className="account-label">Published by</span>
        <div className="account-row-main">
          <OrgLine org={BRAND.publisher} />
          <p className="account-muted">
            The brand distributing this unit to you. Set by the host.
          </p>
        </div>
      </div>

      <div className="account-row">
        <span className="account-label">Version</span>
        <div className="account-row-main">
          <span className="about-unit-mono">{version ?? PLACEHOLDER}</span>
          <p className="account-muted">Reported live by the server.</p>
          {release && (release.state === "newer" || release.state === "unknown") ? (
            <p className="account-muted">
              {release.said.label}
              {release.said.sub ? `. ${release.said.sub}` : ""}
            </p>
          ) : null}
        </div>
      </div>

      <div className="account-row">
        <span className="account-label">Resources</span>
        <div className="account-row-main">
          <ul className="stack-6">
            <li>
              <ResourceLink href={BRAND.legal.privacy} label="Data handling & legal" />
            </li>
            <li>
              <ResourceLink href={BRAND.license} label="License" />
            </li>
            <li>
              <ResourceLink href={BRAND.supportUrl} label="Support" />
            </li>
            <li>
              <ResourceLink href={BRAND.url} label="Product home" />
            </li>
          </ul>
        </div>
      </div>

      <div className="account-row">
        <span className="account-label">Diagnostics</span>
        <div className="account-row-main">
          <div className="about-unit-controls">
            <span className="about-unit-mono">
              {incidents.length === 0
                ? "No recent failures"
                : `${incidents.length} recent failure${incidents.length === 1 ? "" : "s"}`}
            </span>
            <CopyButton
              // Lazy: `captured` must stamp the ask, not this pane's last draw.
              data={() => formatDiagnostics({ version })}
              title="Copy the last 24 hours of failed requests"
              disabled={incidents.length === 0}
            >
              Copy diagnostics
            </CopyButton>
          </div>
          <p className="account-muted">
            The last 24 hours of failed requests — ids, codes and paths only, never
            measurements or prompt text. Paste it into a bug report: each row carries the{" "}
            <span className="about-unit-mono">error_id</span> that names the matching line
            in the server log.
          </p>
        </div>
      </div>
    </>
  );
}

function OrgLine({ org }: { org: { name: string; url: string } }) {
  return (
    <span className="about-unit-org">
      <span className="about-unit-org-name">{org.name}</span>
      <a className="about-unit-resource" href={org.url} target="_blank" rel="noreferrer">
        {prettyHost(org.url)} ↗
      </a>
    </span>
  );
}

function ResourceLink({ href, label }: { href: string; label: string }) {
  return (
    <a className="about-unit-resource" href={href} target="_blank" rel="noreferrer">
      {label}
      <span aria-hidden="true"> ↗</span>
    </a>
  );
}

function Mark() {
  return <PotterMark size={22} />;
}

function prettyHost(url: string): string {
  try {
    return new URL(url).host;
  } catch {
    return url;
  }
}
