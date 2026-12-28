import { useState } from "react";
import { commands } from "@/lib/api";
import {
  type Budget,
  type CapReading,
  type ServedOvershoot,
  CAP_AXIS_INFO,
  type CapAxis,
} from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { numberInput, parseCapIn, type Cap } from "@/lib/run-limits";
import { useViewedCycle } from "@/lib/state/lineage";
import { useViewed } from "@/lib/state/workspace";
import { Button, Dialog, FailureLine, Switch } from "@/components/ui";

type Drafts = Record<CapAxis, string>;

function draftsOf(caps: CapReading[]): Drafts {
  const out = {} as Drafts;
  for (const cap of caps) {
    out[cap.axis] = cap.armed != null ? String(cap.armed / CAP_AXIS_INFO[cap.axis].scale) : "";
  }
  return out;
}

// A lift names its one axis by key: a computed literal would widen to any string's.
function lifted(axis: CapAxis): Budget {
  const budget: Budget = {};
  budget[axis] = "unbounded";
  return budget;
}

function capsKey(caps: CapReading[]): string {
  return caps.map((cap) => cap.armed).join("|");
}

interface Props {
  caps: CapReading[];
  overshoot: boolean;
  overshot: ServedOvershoot | null;
}

export function RunLimitsControl({ caps, overshoot, overshot }: Props) {
  const address = useViewed()?.address ?? null;
  const cycle = useViewedCycle();
  // A reader who may not file `set-limits` reads the caps as text; an inner run draws them held, and says why.
  const filer = useFiles(address);
  const files = filer("set-limits");
  const inside = filer.inside("set-limits");
  const drawn = files || inside !== null;
  const [drafts, setDrafts] = useState<Drafts>(() => draftsOf(caps));
  // Never remounted on a unit switch: unseeded, `apply()` writes the prior cycle's caps on the new.
  const key = `${address}|${capsKey(caps)}`;
  const [confirmingHalt, setConfirmingHalt] = useState(false);
  const [prevKey, setPrevKey] = useState(key);
  if (key !== prevKey) {
    setPrevKey(key);
    setDrafts(draftsOf(caps));
    setConfirmingHalt(false);
  }
  const cmd = useCommand<"set-limits">("run-limits", address);
  // An answer is the cycle's it was sent on: it outlives a re-read of the caps, not a moved view.
  const [note, setNote] = useState<{ at: string | null; text: string } | null>(null);
  const said = note?.at === address ? note.text : null;
  const pending = cmd.pending !== null;
  const disabled = !address || !files;

  // Only a CHANGED axis is named: an unnamed one stays as it stands; a lift is named `unbounded`.
  const typed = {} as Record<CapAxis, Cap>;
  const next: Budget = {};
  for (const cap of caps) {
    const parsed = (typed[cap.axis] = parseCapIn(drafts[cap.axis], CAP_AXIS_INFO[cap.axis]));
    const value = "value" in parsed ? parsed.value : null;
    if (value != null && value !== cap.armed) next[cap.axis] = value;
  }
  // A refused axis holds Set: sending the rest would read as the whole edit taking.
  const refused = caps.some((cap) => "refused" in typed[cap.axis]);
  const hasChange = !refused && Object.keys(next).length > 0;
  // A refused 0 never reaches `next`, so a 0 there is a legal cap admitting nothing more.
  const halting = caps.filter((cap) => next[cap.axis] === 0).map((cap) => cap.axis);
  const isHalt = halting.length > 0;
  // The caps come in the order they are asked, so the first halts it.
  const haltsAt = halting.map((axis) => `before ${CAP_AXIS_INFO[axis].takes}`)[0];

  const send = async (change: { budget?: Budget; overshoot?: boolean }, applied: string) => {
    if (!address) return;
    setConfirmingHalt(false);
    setNote(null);
    const r = await cmd.run("set-limits", () =>
      commands["set-limits"]({ address, ...change }),
    );
    if (r.ok) setNote({ at: address, text: applied });
  };

  // Quotes NO number: the rows re-read what armed, a clamp by the allowance on its own row.
  const apply = () =>
    void send(
      { budget: next },
      isHalt
        ? `Applied — halting ${haltsAt}.`
        : `Applied — it takes at ${[...new Set(caps.filter((cap) => cap.axis in next).map((cap) => CAP_AXIS_INFO[cap.axis].takes))].join(" and ")}.`,
    );

  const onSet = () => {
    if (!hasChange) return;
    if (isHalt) {
      setConfirmingHalt(true);
      return;
    }
    apply();
  };

  return (
    <div className="run-limits-control">
      {caps.map((cap) => {
        const info = CAP_AXIS_INFO[cap.axis];
        const row = (key: string) => cap.lines.find((l) => l.key === key)?.label;
        const clamp = row("clamp");
        const label = info.short;
        const standing = draftsOf(caps)[cap.axis] || "no cap";
        return (
          <div key={cap.axis} className="run-limits-row">
            <span className="lbl">{label}</span>
            <span className="run-limits-input">
              {drawn ? (
                <input
                  {...numberInput(info)}
                  value={drafts[cap.axis]}
                  aria-invalid={"refused" in typed[cap.axis] || undefined}
                  disabled={disabled || pending}
                  // A cleared field sends nothing, so it shows the cap that still stands; Uncap lifts it.
                  placeholder={standing}
                  onChange={(e) => {
                    const value = e.target.value;
                    setDrafts((d) => ({ ...d, [cap.axis]: value }));
                    setNote(null);
                    cmd.clear();
                  }}
                  aria-label={`${info.title} in ${info.unit}`}
                />
              ) : (
                <span className="val">{standing}</span>
              )}
              <span className="text-dim-xs">{info.unit}</span>
            </span>
            <span className="run-limits-used">
              {row("used")}
              {cap.fill != null ? (
                <>
                  <meter min={0} max={1} value={Math.min(cap.fill, 1)} aria-label={`${label} used`} />
                  {`${Math.round(cap.fill * 100)}%`}
                </>
              ) : null}
            </span>
            <small className="run-limits-book">{row("book")}</small>
            {cap.armed != null && files ? (
              <Button
                className="run-limits-lift"
                disabled={disabled || pending}
                onClick={() =>
                  void send(
                    { budget: lifted(cap.axis) },
                    `Applied — no ${info.title.toLowerCase()} from ${info.takes}; the other caps govern.`,
                  )
                }
                aria-label={`Lift the ${info.title.toLowerCase()}`}
              >
                Uncap
              </Button>
            ) : null}
            {clamp != null ? <small className="run-limits-clamp">{clamp}</small> : null}
          </div>
        );
      })}
      <div className="row">
        <span className="lbl">Hold calls at mean bill</span>
        <span className="val">
          {drawn ? (
            <Switch
              checked={overshoot}
              label="Hold each call at its node's mean bill"
              locked={disabled || pending}
              lockedNote={inside ?? "saving"}
              onChange={() =>
                void send(
                  { overshoot: !overshoot },
                  overshoot
                    ? "Applied — every call holds its worst case again."
                    : "Applied — a call holds its node's mean bill once one has billed.",
                )
              }
            />
          ) : (
            overshoot ? "on" : "off"
          )}
          {overshot?.said ? <span className="run-limits-used">{` · ${overshot.said.label}`}</span> : null}
        </span>
      </div>
      {files ? (
        <div className="run-limits-actions">
          {isHalt ? <small className="run-limits-book">{`Halts the run ${haltsAt}.`}</small> : null}
          <button
            type="button"
            className="run-limits-set"
            disabled={disabled || pending || !hasChange}
            onClick={onSet}
          >
            {pending ? "Setting…" : "Set caps"}
          </button>
        </div>
      ) : null}
      {said ? <small className="run-limits-note">{said}</small> : null}
      <FailureLine failure={cmd.failure} />
      <Dialog
        open={confirmingHalt}
        title="Halt this run?"
        onClose={() => setConfirmingHalt(false)}
        footer={
          <>
            <Button onClick={() => setConfirmingHalt(false)}>Cancel</Button>
            <Button variant="danger" onClick={apply}>
              Set 0 &amp; halt
            </Button>
          </>
        }
      >
        <p>{`Setting a cap to 0 stops ${cycle?.label ?? "this unit"} ${haltsAt}. Measurements so far are preserved; you can resume later by raising the cap and re-running.`}</p>
      </Dialog>
    </div>
  );
}
