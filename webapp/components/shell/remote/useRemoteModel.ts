import { useEffect } from "react";
import { commands } from "@/lib/api";
import type { LookaheadAbreastStep, LookaheadDepth } from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { useViewedDashboard } from "@/lib/state/poll";
import { encodeCyclePath } from "@/lib/ids";
import { useEntry } from "@/lib/hooks/useRegistry";
import { setViewState, useViewState } from "@/lib/state/view-state";
import { navigate, useViewed } from "@/lib/state/workspace";

export type RemoteModel = NonNullable<ReturnType<typeof useRemoteModel>>;

type Cells = LookaheadDepth["cells"];
type Abreast = LookaheadAbreastStep["abreast"];

export function useRemoteModel() {
  const viewed = useViewed();
  const viewedPath = viewed?.path ?? null;
  const leaf = viewedPath ? encodeCyclePath(viewedPath) : null;
  const leafEntry = useEntry(leaf);
  const { dash, isLive } = useViewedDashboard();
  const cmd = useCommand<"skip" | "sample-lookahead">("remote-control", viewed?.address ?? null);
  const beforeMax = useViewState(leaf, "beforeMaxSpeed");
  const isOuterView = (viewedPath?.length ?? 1) === 1;
  // The kinds the viewed cycle's reader may file: a control outside them is not drawn.
  const files = useFiles(viewedPath);
  // Max speed off returns to the last served look-ahead short of it, whichever door set Max.
  const served = dash?.lookahead;
  const servedMax = served?.max_speed ?? true;
  const servedCells = served?.pressed;
  const servedAbreast = served?.abreast;
  useEffect(() => {
    if (servedMax || servedCells === undefined || servedAbreast === undefined) return;
    setViewState(leaf, { beforeMaxSpeed: { cells: servedCells, abreast: servedAbreast } });
  }, [leaf, servedMax, servedCells, servedAbreast]);

  if (!viewedPath) return null;

  // No `settled` gate: a verb is still offered there, and this gates `RunControlButton`'s only mount.
  if (!dash) return null;
  const { lookahead } = dash;
  const innerHop = isLive ? dash.current_round.inner : null;
  const arm = (cells: Cells, abreast: Abreast, auto: boolean) => {
    void cmd.run("sample-lookahead", () =>
      // `cells: 1, abreast: 1` disarms; sent unclamped, the walk clamps it to `lookahead.ceiling`.
      commands["set-sample-lookahead"]({ address: encodeCyclePath(viewedPath), cells, abreast, auto }),
    );
  };
  // A press on one row keeps the other row and the every-round switch where they stand.
  const armCells = (raw: string) => {
    const pressed = lookahead.depths.find((d) => String(d.cells) === raw);
    if (pressed === undefined || pressed.cells === lookahead.pressed) return;
    arm(pressed.cells, lookahead.abreast, lookahead.auto);
  };
  const armAbreast = (raw: string) => {
    const pressed = lookahead.abreasts.find((s) => String(s.abreast) === raw);
    if (pressed === undefined || pressed.abreast === lookahead.abreast) return;
    arm(lookahead.pressed, pressed.abreast, lookahead.auto);
  };
  // Off with no press seen on this cycle (the page opened at Max speed): one at a time on both.
  const toggleMaxSpeed = () => {
    if (!lookahead.max_speed) arm("max", "all", lookahead.auto);
    else if (beforeMax === null) arm(1, 1, lookahead.auto);
    else arm(beforeMax.cells, beforeMax.abreast, lookahead.auto);
  };

  return {
    babysat: leafEntry?.entry_kind === "cycle" && leafEntry.state.intervened,
    inner: !isOuterView,
    innerHop,
    toOuter: () => navigate({ path: viewedPath.slice(0, 1) }),
    toInner: (campaignId: string, cycleId: string) =>
      navigate({ path: [...viewedPath, { campaignId, cycleId }] }),
    files,
    skipRefusal: dash.skip_refusal,
    caps: dash.caps.caps,
    overshoot: dash.run_limits.overshoot,
    overshot: dash.overshot,
    lookahead,
    heldCall: dash.held_call,
    providerHeld: dash.backpressure,
    arm,
    armCells,
    armAbreast,
    toggleMaxSpeed,
    skip: () =>
      void cmd.run("skip", () => commands["skip-searchpoint"]({ address: encodeCyclePath(viewedPath) })),
    pending: cmd.pending,
    failure: cmd.failure,
  };
}
