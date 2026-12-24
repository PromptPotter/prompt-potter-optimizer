// One set-up in progress: the draft as the server holds it, what is typed for its start, and the three sends that
// move it. Every edit waits for the one before it and is built on the draft that one left.

import { createContext, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { commands } from "@/lib/api";
import { draftRead, startPreviewRead } from "@/lib/api/reads";
import type { DraftCampaignWire, DraftPatch, DraftReopenResponse, StartCheckinPayload, StartPreview } from "@/lib/api/types";
import { childOf, seedForm, startAsk, type FieldSchema, type StartForm } from "@/lib/derivations";
import { useCommand, type CommandFailure } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { reaskRead, readResult, retireRead, type ReadResult } from "@/lib/read-cache";
import { createModuleStore } from "@/lib/state/module-store";
import { parseCapIn } from "@/lib/run-limits";
import { openThread } from "@/lib/thread";

// What is typed for a start and stored nowhere on the server, by draft: it outlives a look at another conversation.
const forms = createModuleStore<{ byDraft: Readonly<Record<string, StartForm>> }>({ byDraft: {} });

export type Edit = DraftPatch | ((draft: DraftCampaignWire) => DraftPatch | null);

export interface Setup {
  id: string;
  read: ReadResult<DraftReopenResponse>;
  served: DraftReopenResponse | null;
  draft: DraftCampaignWire | null;
  form: StartForm | null;
  editForm: (next: (form: StartForm) => StartForm) => void;
  // An edit of the draft, filed after every edit pressed before it; true once it stands.
  edit: (patch: Edit) => Promise<boolean>;
  // Any other send that answers the draft as it left it, on the same queue.
  file: (send: () => Promise<unknown>) => Promise<boolean>;
  saving: boolean;
  failure: CommandFailure | null;
  // One paid turn of the assistant: it reads the task and the rows and proposes what is missing.
  resolve: (rerun: boolean) => void;
  thinking: boolean;
  preview: ReadResult<StartPreview>;
  previewed: StartPreview | null;
  press: StartCheckinPayload | null;
  // Why Start cannot be pressed, in words; null where it can.
  held: string | null;
  start: () => void;
  // Start is out, waiting for the machine or being minted.
  starting: string | null;
}

const SetupContext = createContext<Setup | null>(null);
export function useSetup(): Setup {
  const s = useContext(SetupContext);
  if (s === null) throw new Error("useSetup must be used inside <SetupProvider>");
  return s;
}
export const useSetupMaybe = (): Setup | null => useContext(SetupContext);

export function SetupProvider({ draftId, children }: { draftId: string; children: ReactNode }) {
  const descriptor = useMemo(() => draftRead(draftId), [draftId]);
  const read = useRead(descriptor);
  const served = shownData(read);
  const draft = served?.draft ?? null;
  const typed = forms.useStore((s) => s.byDraft[draftId]);
  const form = useMemo(() => typed ?? (draft === null ? null : seedForm(draft)), [typed, draft]);

  const slot = useCommand<"edit" | "resolve">("setup", draftId);
  const queue = useRef<Promise<unknown>>(Promise.resolve());
  const [waiting, setWaiting] = useState(0);
  const file = (send: () => Promise<unknown>) => {
    setWaiting((n) => n + 1);
    const mine = queue.current.then(() => slot.run("edit", send)).finally(() => setWaiting((n) => n - 1));
    queue.current = mine;
    return mine.then((r) => r.ok);
  };
  const edit = (patch: Edit) =>
    file(async () => {
      const now = shownData(readResult(descriptor))?.draft;
      if (now === undefined) return;
      const built = typeof patch === "function" ? patch(now) : patch;
      if (built !== null) await commands["edit-draft-campaign"]({ draft_id: draftId, patch: built });
    });

  const resolve = (rerun: boolean) => {
    queue.current = queue.current.then(() => slot.run("resolve", () => commands["resolve-origin"]({ draft_id: draftId, rerun })));
  };
  // The first turn is asked for by the task itself, once: a turn that failed is asked again by hand alone.
  const owed = served?.turn_owed === true && served.turn_refusal === null && !!draft?.held.raw_task_description;
  const asked = useRef<string | null>(null);
  useEffect(() => {
    if (!owed || asked.current === draftId) return;
    asked.current = draftId;
    resolve(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [owed, draftId]);

  const complete = draft?.readiness.complete === true && form !== null;
  const preview = useRead(complete ? startPreviewRead(draftId, startAsk(form)) : null);
  const previewed = shownData(preview);
  const press = previewed?.press && "draft_id" in previewed.press ? previewed.press : null;

  const launch = useLaunch<"start">("setup", draftId, openThread);
  // A start another tab pressed, or this one before it was left, is followed to the run it becomes.
  const command = served?.start?.command_id ?? null;
  useEffect(() => {
    if (command !== null) launch.follow(command, draftId);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [command, draftId]);
  const ended = launch.launch.stage === "ended";
  useEffect(() => {
    if (ended) reaskRead(draftRead(draftId).id);
  }, [ended, draftId]);

  const start = () => {
    void (async () => {
      // Start posts what the last edit left.
      let tail;
      do {
        tail = queue.current;
        await tail;
      } while (tail !== queue.current);
      const asking = forms.get().byDraft[draftId] ?? form;
      if (asking === null) return;
      const at = readResult(startPreviewRead(draftId, startAsk(asking)));
      const posted = shownData(at)?.press ?? press;
      if (posted === null || !("draft_id" in posted)) return;
      await launch.send("start", () => commands["start-checkin"](posted));
      // The mint takes the draft with it: a reopened address asks again.
      retireRead(draftRead(draftId).id);
    })();
  };

  const starting = launch.sending !== null || launch.waiting ? (launch.said ?? "Starting…") : null;
  const gap = draft?.readiness.gaps[0]?.hint ?? null;
  const held = draft === null ? "Reading the draft." : (gap ?? draft.launch_refusal?.message ?? previewed?.refusal?.message ?? (press === null ? "Working out what this costs." : null));

  const value: Setup = {
    id: draftId,
    read,
    served,
    draft,
    form,
    editForm: (next) => {
      if (form !== null) forms.set({ byDraft: { ...forms.get().byDraft, [draftId]: next(forms.get().byDraft[draftId] ?? form) } });
    },
    edit,
    file,
    saving: waiting > 0,
    failure: slot.failure ?? launch.failure,
    resolve,
    thinking: slot.pending === "resolve",
    preview,
    previewed,
    press,
    held,
    start,
    starting,
  };
  return <SetupContext.Provider value={value}>{children}</SetupContext.Provider>;
}

type Json = Record<string, unknown>;

// The draft patch setting one stored field. A blank is sent as the field's served `blank`, else as null, which
// drops the draft's own value: a key left out would keep it.
export const patchAt = (path: readonly string[], value: unknown): DraftPatch =>
  path.reduceRight<unknown>((inner, key) => ({ [key]: inner }), value) as DraftPatch;

// On the start's form, stored nowhere, a blank field is the absent value.
export function setIn<T extends object>(target: T, path: readonly string[], value: unknown): T {
  const [head, ...rest] = path;
  if (head === undefined) return target;
  const out: Json = { ...(target as Json) };
  const next = rest.length > 0 ? setIn((childOf(target, head) as Json | undefined) ?? {}, rest, value) : value;
  if (next === null || next === undefined) delete out[head];
  else out[head] = next;
  return out as T;
}

// What a typed text is on the wire, or undefined where the field refuses it.
export function parseField(field: FieldSchema, text: string, required: boolean, scale: number): unknown {
  const s = text.trim();
  if (s === "") return required ? undefined : (field.blank ?? null);
  if (field.type === "integer" || field.type === "number") {
    const cap = parseCapIn(s, { integer: field.type === "integer", minimum: field.minimum, maximum: field.maximum, exclusive_minimum: field.exclusiveMinimum, scale });
    return "value" in cap ? cap.value : undefined;
  }
  return field.pattern && !new RegExp(`^(?:${field.pattern})$`).test(s) ? undefined : s;
}
