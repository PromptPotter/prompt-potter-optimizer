import { commands } from "@/lib/api";
import {
  type LookaheadAbreastStep,
  type LookaheadDepth,
  type SampleLookahead,
  type ServedBackpressure,
  LOOKAHEAD_WORDS,
} from "@/lib/api/types";
import { Said, SegmentedControl, Switch, Term } from "@/components/ui";
import { TERMS } from "@/lib/terms";
import { fmtDuration } from "@/lib/format";
import type { CommandSlot } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewState } from "@/lib/state/view-state";
import { useViewed } from "@/lib/state/workspace";

function providerHold(held: ServedBackpressure): string {
  const pace = held.at_once === null ? "" : ` · ${held.at_once} at once`;
  if (held.held_for_s === null) return `answering again${pace}`;
  const next = held.resumes_in_s ? `next send in ${fmtDuration(held.resumes_in_s)}` : "probing";
  return `rate-limited ${fmtDuration(held.held_for_s)} · ${next}${pace}`;
}

// The pill's one slot: a skip in flight locks the look-ahead, and its failure prints on the pill.
export type RemoteCommand = CommandSlot<"skip" | "sample-lookahead">;

export function SamplesInFlight({ cmd }: { cmd: RemoteCommand }) {
  const leaf = useViewed()?.address ?? null;
  const files = useFiles(leaf);
  const { dash } = useViewedDashboard();
  if (!dash || !leaf) return null;
  const { lookahead: la, held_call: heldCall, backpressure: providerHeld } = dash;
  return (
    <div className="remote-panel-section">
      <div className="section-title">Samples in flight</div>
      <Term className="row" content={TERMS.remote_flight}>
        <span className="lbl">{la.scoring_now ? "Now" : "Next round"}</span>
        <span className="val">
          {la.scoring_now
            ? `${la.in_flight} out · ${la.allowed} allowed · ${la.most} at most`
            : `${la.most} at most`}
        </span>
      </Term>
      {heldCall ? (
        <div className="row">
          <span className="lbl">Walk</span>
          <Said
            className="val"
            tone={heldCall.tone}
            label={heldCall.label}
            sub={heldCall.sub}
            detail={heldCall.detail}
          />
        </div>
      ) : null}
      {la.affordable !== null ? (
        <div className="row">
          <span className="lbl">Ceiling</span>
          <Term
            className="val remote-spend-warn"
            content={`Each call out holds part of the ceiling${
              la.cell_reserve_usd_text != null ? `, ${la.cell_reserve_usd_text} here` : ""
            }, so once the ceiling cannot hold another the walk runs one at a time — whatever depth is armed. Raise the budget below to widen it.`}
          >
            {la.affordable}
          </Term>
        </div>
      ) : null}
      {providerHeld ? (
        <div className="row">
          <span className="lbl">Provider</span>
          <Term className="val remote-spend-warn" content={providerHeld.detail}>
            {providerHold(providerHeld)}
          </Term>
        </div>
      ) : null}
      {files("set-sample-lookahead") ? (
        <LookaheadControls leaf={leaf} la={la} cmd={cmd} />
      ) : (
        <p className="remote-note">{la.flight}</p>
      )}
      {la.scope !== null ? <p className="remote-note">{la.scope}</p> : null}
    </div>
  );
}

// The look-ahead's presses: drawn only for a reader who may file `set-sample-lookahead`.
function LookaheadControls({ leaf, la, cmd }: { leaf: string; la: SampleLookahead; cmd: RemoteCommand }) {
  const beforeMax = useViewState(leaf, "beforeMaxSpeed");
  // `cells: 1, abreast: 1` disarms; sent unclamped, the walk clamps it to `lookahead.ceiling`.
  const arm = (cells: LookaheadDepth["cells"], abreast: LookaheadAbreastStep["abreast"], auto = la.auto) =>
    void cmd.run("sample-lookahead", () =>
      commands["set-sample-lookahead"]({ address: leaf, cells, abreast, auto }),
    );
  // A press on one row keeps the other row and the every-round switch where they stand.
  const armCells = (raw: string) => {
    const pressed = la.depths.find((d) => String(d.cells) === raw);
    if (pressed !== undefined && pressed.cells !== la.pressed) arm(pressed.cells, la.abreast);
  };
  const armAbreast = (raw: string) => {
    const pressed = la.abreasts.find((s) => String(s.abreast) === raw);
    if (pressed !== undefined && pressed.abreast !== la.abreast) arm(la.pressed, pressed.abreast);
  };
  // Off with no press seen on this cycle (the page opened at Max speed): one at a time on both.
  const toggleMaxSpeed = () => {
    if (!la.max_speed) arm("max", "all");
    else arm(beforeMax?.cells ?? 1, beforeMax?.abreast ?? 1);
  };
  const pending = cmd.pending !== null;
  const { shallow } = la;
  const maxOffered = la.depths.some((d) => d.cells === "max" && d.pickable);
  return (
    <>
      <div className="remote-cells-group">
        <span className="lbl">Samples per candidate</span>
        <SegmentedControl
          ariaLabel={`Samples per candidate: how many calls each holds in flight, up to ${la.pick_max}`}
          className="remote-cells"
          value={String(la.pressed)}
          onChange={armCells}
          options={la.depths.map((d) => ({
            value: String(d.cells),
            label: d.label,
            fill: d.fill ?? undefined,
            disabled: pending || la.max_speed || !d.pickable,
            hint: d.hint,
          }))}
        />
        <span className="lbl">Candidates at once</span>
        <SegmentedControl
          ariaLabel="Candidates at once: how many candidates send ahead together"
          className="remote-cells"
          value={String(la.abreast)}
          onChange={armAbreast}
          options={la.abreasts.map((s) => ({
            value: String(s.abreast),
            label: s.label,
            disabled: pending || la.max_speed || !s.pickable,
            hint: s.hint,
          }))}
        />
        <p className="remote-note">{la.flight}</p>
        {shallow !== null ? <p className="remote-note remote-note-why">{shallow}</p> : null}
      </div>
      <div className="row">
        <Term className="lbl" content={LOOKAHEAD_WORDS.max_speed_hint}>
          {LOOKAHEAD_WORDS.max_speed}
        </Term>
        <span className="val">
          <Switch
            checked={la.max_speed}
            label={`${LOOKAHEAD_WORDS.max_speed}: both rows at their right end`}
            locked={pending || !maxOffered}
            lockedNote={pending || shallow === null ? "saving" : shallow}
            onChange={toggleMaxSpeed}
          />
        </span>
      </div>
      <div className="row">
        <span className="lbl">Every round</span>
        <span className="val">
          <Switch
            checked={la.auto}
            label="Keep this press every round"
            locked={pending || la.auto_refusal !== null}
            lockedNote={la.auto_refusal === null ? "saving" : LOOKAHEAD_WORDS[la.auto_refusal]}
            onChange={() => arm(la.pressed, la.abreast, !la.auto)}
          />
        </span>
      </div>
    </>
  );
}
