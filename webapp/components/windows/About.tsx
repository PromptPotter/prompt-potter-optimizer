import { CopyButton, Details, ReadState, Said } from "@/components/ui";
import { LeafSplit } from "@/components/account/LeafSplit";
import { campaignStorageRead, configMapRead } from "@/lib/api";
import { LAYER_SET_BY, type ConfigMapResponse, type NodeConfigParam } from "@/lib/api/types";
import { entryAlone } from "@/lib/derivations";
import { fmtAgo, fmtDateTime, fmtValue } from "@/lib/format";
import { useRead } from "@/lib/hooks/useRead";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useViewed } from "@/lib/state/workspace";

// A knob moving several estimands is listed under each, so the path dedupes it.
function declaredKnobs(map: ConfigMapResponse): NodeConfigParam[] {
  const byPath = new Map<string, NodeConfigParam>();
  for (const group of map.groups) {
    for (const knob of group.knobs) {
      const scalar = knob.value == null || typeof knob.value !== "object";
      if (LAYER_SET_BY[knob.source] !== null && scalar) byPath.set(knob.key, knob);
    }
  }
  return [...byPath.values()];
}

function settingValue(v: unknown): string {
  return Array.isArray(v) ? v.map((x) => fmtValue(x)).join(",") : fmtValue(v);
}

const Facts = ({ facts }: { facts: readonly (readonly [string, string])[] }) => (
  <dl className="facts">{facts.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
);

// Which run this is: every served figure of it, what it was set to, what it takes on disk, its address.
export function About() {
  const viewed = useViewed();
  const cycle = useEntry(viewed?.address ?? null);
  const campaign = useEntry(viewed?.campaign ?? null);
  const own = campaign?.entry_kind === "campaign" ? campaign : null;
  const entry = cycle ?? own;
  if (entry === null) return null;
  const { span, figures, lines, tags } = entry;
  return (
    <section className="about" aria-label="About this run">
      <h3>About this run <CopyButton title="Copy what is served about this run as JSON" data={entryAlone(entry)}>Copy as JSON</CopyButton></h3>
      {lines.map((row) => <Said key={row.key} tone={row.tone} label={row.label} sub={row.sub} detail={row.detail} />)}
      <Facts
        facts={[
          ...figures.map((f) => [f.label, [f.value, f.sub].filter(Boolean).join(" · ")] as const),
          ...(own?.tags ?? tags).map((t) => [t.kind.replace(/_/g, " "), t.label] as const),
          ["last activity", fmtAgo(span.last_at) || fmtDateTime(span.last_at)],
          ["opened", fmtDateTime(span.opened_at)],
          ["address", entry.address],
        ]}
      />
      {own?.facts.runs_with && (
        <Details
          summary="What each step runs with"
          lazy={() => <Facts facts={own.facts.runs_with!.params.map((s) => [`${s.node} · ${s.key}`, `${settingValue(s.value)} (${s.source})`])} />}
        />
      )}
      {own && own.parent === null && (
        <>
          <Details summary="What was set by hand" lazy={() => <SetByHand campaign={own.address} />} />
          <Details summary="Space it takes" lazy={() => <OnDisk campaign={own.address} />} />
        </>
      )}
    </section>
  );
}

function SetByHand({ campaign }: { campaign: string }) {
  return (
    <ReadState read={useRead(configMapRead(campaign))} subject="its settings">
      {(map) => {
        const knobs = declaredKnobs(map);
        return knobs.length === 0 ? <p>Nothing: every setting is at its default.</p> : <Facts facts={knobs.map((k) => [k.key, fmtValue(k.value)])} />;
      }}
    </ReadState>
  );
}

function OnDisk({ campaign }: { campaign: string }) {
  return <ReadState read={useRead(campaignStorageRead(campaign))} subject="its size on disk">{(bytes) => <LeafSplit bytes={bytes} />}</ReadState>;
}
