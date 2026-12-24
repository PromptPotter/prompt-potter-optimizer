// The farthest place: every run as a thin strip of the same picture, one long list. A press goes into one.

import { useEffect, useMemo, useRef, useState } from "react";
import { subtreeRead } from "@/lib/api/reads";
import { LIFECYCLE_STATUS_LABELS, type HierarchyCycle, type ListedCampaign, type StartedCampaign } from "@/lib/api/types";
import { wordKeys } from "@/lib/api/words";
import { cx } from "@/lib/cx";
import { figureOf, groupByRoot, tagValue } from "@/lib/derivations";
import { fmtAgo } from "@/lib/format";
import { useBox } from "@/lib/hooks/useBox";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { useMachineStatus } from "@/lib/hooks/useMachineStatus";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { UNFILTERED, setDevice, useDevice } from "@/lib/state/view-state";
import { navigate, openDoc, pin, usePins, useViewed } from "@/lib/state/workspace";
import { Button, ReadState, Segments, Select } from "@/components/ui";
import { columnsOf, layoutOf } from "@/components/picture/columns";
import { ScoreBand } from "@/components/picture/ScoreBand";
import { RATE } from "@/components/picture/Stack";
import { RunActs } from "./RunActs";

function StripOf({ campaign, line }: { campaign: string; line: string }) {
  const tree = shownData(useRead(subtreeRead(campaign, null, null)));
  const ref = useRef<HTMLDivElement>(null);
  const { width } = useBox(ref);
  const columns = useMemo(() => columnsOf(tree?.children.find((c) => c.address === line) ?? null, null), [tree, line]);
  const layout = useMemo(() => layoutOf(columns, width, null), [columns, width]);
  const rate = columns.every((c) => c.level === null || c.level.unit === "rate");
  return <div className="strip" ref={ref}>{columns.length > 0 && width > 0 && <ScoreBand columns={columns} layout={layout} domain={rate ? RATE : undefined} strip />}</div>;
}

// A strip's tree is read once it comes near the screen.
function Strip(props: { campaign: string; line: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const [near, setNear] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el || near) return;
    const seen = new IntersectionObserver((e) => e.some((x) => x.isIntersecting) && setNear(true), { rootMargin: "300px" });
    seen.observe(el);
    return () => seen.disconnect();
  }, [near]);
  return near ? <StripOf {...props} /> : <div ref={ref} className="strip" />;
}

const lineOf = (c: StartedCampaign): HierarchyCycle | null => c.children.find((x) => x.address === c.facts.live_cycle) ?? c.children[0] ?? null;

function Run({ campaign, here }: { campaign: ListedCampaign; here: boolean }) {
  const pins = usePins();
  if (campaign.entry_kind === "unstarted") {
    return (
      <li className="run">
        <button type="button" className="run-in" onClick={() => navigate({ draftId: campaign.address })}>
          <b>{campaign.label}</b>
          <span>not started</span>
          <small>Being set up{campaign.span.last_at ? ` · ${fmtAgo(campaign.span.last_at)}` : ""}</small>
        </button>
        <div className="run-foot"><span /><RunActs campaign={campaign} /></div>
      </li>
    );
  }
  const line = lineOf(campaign);
  const bench = figureOf(campaign, "bench") ?? figureOf(line, "bench");
  const lift = figureOf(campaign, "lift") ?? figureOf(line, "lift");
  const optimizer = tagValue(campaign, "optimizer") ?? figureOf(campaign, "optimizer")?.value ?? null;
  const spend = figureOf(campaign, "spend");
  const { status } = campaign.state;
  const pinned = pins.some((p) => p.address === campaign.address);
  return (
    <li className={cx("run", here && "is-on")}>
      <button type="button" className="run-in" aria-current={here || undefined} onClick={() => navigate({ cycle: campaign.facts.live_cycle })}>
        <b>{campaign.label}</b>
        <span className="num">{(line?.facts.bench?.state === "read" ? bench?.value : lift?.sub?.match(/· (?:origin )?(.*%)$/)?.[1]) ?? "–"}</span>
        <Strip campaign={campaign.address} line={campaign.facts.live_cycle} />
        <small>
          <span className={cx("said", `tone-${status.tone}`)}>{status.label}</span>
          {optimizer ? ` · ${optimizer}` : ""}
          {spend?.value ? ` · ${spend.value}` : ""}
          {campaign.span.last_at ? ` · ${fmtAgo(campaign.span.last_at)}` : ""}
          {campaign.children.length > 1 ? ` · ${campaign.children.length} branches` : ""}
        </small>
      </button>
      <div className="run-foot">
        <Button variant="plain" aria-pressed={pinned} onClick={() => pin({ address: campaign.address, lens: null, samples: null })}>{pinned ? "Picked" : "Compare"}</Button>
        <RunActs campaign={campaign} />
      </div>
    </li>
  );
}

export function Runs() {
  const { read, entries, running, unreadable, byAddress } = useRegistry();
  const filter = useDevice("listedFilter");
  const viewed = useViewed();
  const pins = usePins();
  const machine = readyData(useMachineStatus());
  const passes = (machine?.running ?? []).filter((s) => s.mine && s.holder.kind === "scoring_pass" && s.cycle === null);
  const datasets = [...new Set(entries.flatMap((e) => tagValue(e, "dataset") ?? []))].sort();
  const listed = entries.filter(
    (e) => (e.entry_kind === "unstarted" ? filter.lifecycle === "active" : e.facts.lifecycle === filter.lifecycle) && (filter.dataset === null || tagValue(e, "dataset") === filter.dataset),
  );
  const groups = groupByRoot(listed);
  return (
    <div className="runs">
      {pins.length > 0 && <div className="acts"><Button variant="primary" onClick={() => openDoc("compare")}>Compare {pins.length + (viewed ? 1 : 0)}</Button></div>}
      {entries.length > 6 && (
        <div className="field-row">
          <Segments label="Which runs" value={filter.lifecycle} options={wordKeys(LIFECYCLE_STATUS_LABELS).map((value) => ({ value, label: LIFECYCLE_STATUS_LABELS[value] }))} onChange={(lifecycle) => setDevice({ listedFilter: { ...filter, lifecycle } })} />
          {datasets.length > 1 && (
            <Select aria-label="Dataset" value={filter.dataset ?? "*"} options={[{ value: "*", label: "Every dataset" }, ...datasets.map((d) => ({ value: d, label: d }))]} onChange={(d) => setDevice({ listedFilter: { ...filter, dataset: d === "*" ? null : d } })} />
          )}
        </div>
      )}
      {running.length + passes.length > 0 && (
        <div className="acts" role="status">
          <span className="quiet">{running.length} running{passes.length > 0 ? `, and ${passes.map((p) => p.what).join(", ")}` : ""}</span>
          {running.map((r) => <Button key={r.address} variant="plain" onClick={() => navigate({ cycle: r.address })}>{(r.parent && byAddress.get(r.parent)?.label) || r.label}</Button>)}
          {running.length > 0 && <Button onClick={() => navigate(null)}>Follow the newest</Button>}
        </div>
      )}
      <ReadState read={read} subject="your runs">
        {() => (
          <>
            {groups.length === 0 && (
              <p>
                No run is here.{" "}
                {(filter.lifecycle !== "active" || filter.dataset !== null) && <Button variant="plain" onClick={() => setDevice({ listedFilter: UNFILTERED })}>Show every active run</Button>}
              </p>
            )}
            <ul>
              {groups.map((g) =>
                g.campaigns.length > 1 ? (
                  <li key={g.rootCycleId}>
                    <p className="group-name">{g.label}</p>
                    <ul>{g.campaigns.map((c) => <Run key={c.address} campaign={c} here={viewed?.rootCampaign === c.address} />)}</ul>
                  </li>
                ) : (
                  g.campaigns.map((c) => <Run key={c.address} campaign={c} here={viewed?.rootCampaign === c.address} />)
                ),
              )}
            </ul>
            {unreadable.map((u) => <p key={u.campaign_id} className="note-failure"><b>{u.campaign_id}</b> cannot be read. {u.fault}</p>)}
          </>
        )}
      </ReadState>
    </div>
  );
}
