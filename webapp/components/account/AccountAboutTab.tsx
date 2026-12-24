import type { ReactNode } from "react";
import { CopyButton } from "@/components/ui";
import { BRAND } from "@/lib/brand";
import { healthRead, meRead } from "@/lib/api";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { formatDiagnostics, useIncidents } from "@/lib/diagnostics";
import { PLACEHOLDER } from "@/lib/format";

const Row = ({ label, children }: { label: string; children: ReactNode }) => (
  <div className="account-row">
    <span className="account-label">{label}</span>
    <div className="account-row-main">{children}</div>
  </div>
);
const Out = ({ href, children }: { href: string; children: ReactNode }) => (
  <a className="account-link" href={href} target="_blank" rel="noreferrer">{children} <span aria-hidden="true">↗</span></a>
);

// Who makes the page, in which version, what it promises about data, and the failures worth a bug report. The page
// head carries the same names as a record for machines (`brand-of.ts::softwareApplicationLd`).
export function AccountAboutTab() {
  const version = readyData(useRead(healthRead()))?.version ?? null;
  // The host's alone: an account that cannot upgrade the install hears of it by the host's bulletin.
  const release = readyData(useRead(meRead()))?.release ?? null;
  const incidents = useIncidents();
  return (
    <>
      <Row label={BRAND.name}><p className="account-muted">{BRAND.description}</p></Row>
      <Row label="Powered by"><Out href={BRAND.provider.url}>{BRAND.provider.name}</Out></Row>
      <Row label="Published by">
        <Out href={BRAND.publisher.url}>{BRAND.publisher.name}</Out>
        <p className="account-muted">{BRAND.verification === "verified" ? "Verified: a signed record names both." : "Both names are self-declared; nothing signs them yet."}</p>
      </Row>
      <Row label="Version">
        <span>{version ?? PLACEHOLDER}</span>
        {release && (release.state === "newer" || release.state === "unknown") && (
          <p className="account-muted">{release.said.label}{release.said.sub ? `. ${release.said.sub}` : ""}</p>
        )}
      </Row>
      <Row label="Read more">
        <Out href={BRAND.legal.privacy}>Data handling &amp; legal</Out>
        <Out href={BRAND.license}>License</Out>
        <Out href={BRAND.supportUrl}>Support</Out>
        <Out href={BRAND.url}>Product home</Out>
      </Row>
      <Row label="Failed requests">
        <span>{incidents.length === 0 ? "None in the last 24 hours" : `${incidents.length} in the last 24 hours`}</span>
        {/* Lazy: `captured` must stamp the ask, not this pane's last draw. */}
        <CopyButton data={() => formatDiagnostics({ version })} title="Copy the last 24 hours of failed requests" disabled={incidents.length === 0}>Copy them</CopyButton>
        <p className="account-muted">For a bug report: ids, codes and paths only, never a measurement or the text of a prompt.</p>
      </Row>
    </>
  );
}
