import { Fragment, useState, type ReactNode } from "react";
import { CopyButton, HoverCard, ReadState } from "@/components/ui";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { read } from "@/lib/api";
import {
  LAYER_SET_BY,
  type ConfigMapResponse,
  type HierarchyRow,
  type NodeConfigParam,
  type UnstartedCampaign,
} from "@/lib/api/types";
import { LeafSplit } from "@/components/account/LeafSplit";
import { SummaryBlock } from "@/components/chat/SummaryBlock";
import { entryAlone } from "@/lib/derivations";
import { fmtAgo, fmtBytes, fmtDateTime, fmtValue, PLACEHOLDER } from "@/lib/format";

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

export function RowHoverCard({
  card,
  children,
}: {
  card: HierarchyRow | UnstartedCampaign;
  children: ReactNode;
}) {
  return (
    <HoverCard layout="block" content={<EntryBody entry={card} />}>
      {children}
    </HoverCard>
  );
}

function Facts({ facts }: { facts: [label: ReactNode, value: ReactNode][] }) {
  return (
    <dl className="rowhover-facts">
      {facts.map(([label, value], i) => (
        <Fragment key={i}>
          <dt>{label}</dt>
          <dd>{value}</dd>
        </Fragment>
      ))}
    </dl>
  );
}

function EntryBody({ entry }: { entry: HierarchyRow | UnstartedCampaign }) {
  const campaign = entry.entry_kind === "campaign" ? entry : null;
  // Storage and config are routed by a top-level campaign id; an inner run's inner tree has neither.
  const campaignId = campaign && campaign.parent === null ? campaign.address : null;
  const served = useRead(campaignId != null ? read("campaign-storage", { campaign_id: campaignId }) : null);
  const data = readyData(served);
  // Waits for the fold; latches true so closing it again keeps the answer.
  const [configAsked, setConfigAsked] = useState(false);
  const configMap = readyData(
    useRead(campaignId != null && configAsked ? read("config-map", { campaign_id: campaignId }) : null),
  );
  const knobs = configMap ? declaredKnobs(configMap) : null;
  const runsWith = campaign?.facts.runs_with ?? null;

  // A round and a candidate have no run of their own, so no span.
  const span = entry.entry_kind === "candidate" ? null : entry.span;
  const reading = entry.entry_kind === "candidate" ? entry.facts.reading : null;
  const facts: [string, string][] = span
    ? [
        ["Last activity", fmtAgo(span.last_at) || fmtDateTime(span.last_at)],
        ["Opened", fmtDateTime(span.opened_at)],
      ]
    : [];
  if (reading) facts.push(["Round", String(reading.arm.round)]);
  if (reading?.sp_hash) facts.push(["Searchpoint", reading.sp_hash]);
  facts.push(["Address", entry.address]);

  return (
    <div className="rowhover">
      <SummaryBlock
        entry={entry}
        // The served entry alone, one shape whatever the card has opened: a program reads it.
        actions={<CopyButton title="Copy this entry as JSON" data={entryAlone(entry)} />}
      />
      <Facts facts={facts} />

      {campaign && runsWith && (
        <section>
          <p className="rowhover-heading">Runs with</p>
          <Facts
            facts={runsWith.params.map((s) => [
              <>
                {s.node} · {s.key}
              </>,
              <>
                {settingValue(s.value)}
                <span className="rowhover-source">{s.source}</span>
              </>,
            ])}
          />
        </section>
      )}

      {campaignId && (
        <details className="fold rowhover-fold" onToggle={() => setConfigAsked(true)}>
          <summary>
            <span>Declared config</span>
            <span className="rowhover-fold-total">{knobs ? knobs.length : "…"}</span>
          </summary>
          {knobs && <Facts facts={knobs.map((k) => [k.key, fmtValue(k.value)])} />}
          {knobs?.length === 0 && (
            <p className="rowhover-note">Every knob is at its default — nothing was declared.</p>
          )}
        </details>
      )}

      {campaignId && (
        <details className="fold rowhover-fold">
          <summary>
            <span>On disk</span>
            <span className="rowhover-fold-total">
              {data ? fmtBytes(data.total) : PLACEHOLDER}
            </span>
          </summary>
          <ReadState read={served} subject="its size on disk">
            {(bytes) => <LeafSplit bytes={bytes} />}
          </ReadState>
        </details>
      )}
    </div>
  );
}
