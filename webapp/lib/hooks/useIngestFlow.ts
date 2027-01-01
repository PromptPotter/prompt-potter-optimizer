import { useEffect, useRef, useState } from "react";
import { commands, failurePasses } from "@/lib/api";
import {
  DEFAULT_GOAL,
  type DatasetIndexEntry,
  type DraftCampaignWire,
  type DraftPatch,
  type DraftReopenResponse,
  type OriginEntry,
  type RunGoal,
  type Tone,
} from "@/lib/api/types";
import { read } from "@/lib/api/reads";
import { hopAddress } from "@/lib/address";
import { asker } from "@/lib/asker";
import * as threads from "@/lib/state/chat-thread";
import { navigate } from "@/lib/state/workspace";
import { useCommand, type CommandFailure } from "@/lib/hooks/useCommand";
import { shownData, useRead } from "@/lib/hooks/useRead";
import {
  type ReadFailure,
  dropCachedRead,
  readResult,
  reaskRead,
  retireRead,
} from "@/lib/read-cache";

type IngestPhase =
  | { stage: "idle" }
  | { stage: "uploading" }
  // A draft waiting on its read's first answer: one this flow did not hold, or one it just opened.
  | { stage: "reopening" }
  | { stage: "awaiting-context" }
  | { stage: "checkin" }
  | {
      stage: "collision";
      files: File[];
      chipIds: string[];
      existingSlug: string;
      suggestedSlug: string;
    }
  | { stage: "ready" };

/** The check-in the workspace views: a draft id, `NEW_CHECKIN` before one is minted, null off one. */
export type CheckinSubject = string | null;

// A draft edit; one built from what the draft holds (a list toggled) is a function of the served
// draft, evaluated at its turn in the write queue, never a value fixed at the press.
export type DraftEdit = DraftPatch | ((served: DraftCampaignWire) => DraftPatch);
export const NEW_CHECKIN = "";

type GoalEdit = Partial<RunGoal>;
// What a person moved of the goal *held*: a number nobody set is nothing to clear.
const goalPatch = (edit: GoalEdit, held: RunGoal | null): DraftPatch => ({
  config: {
    goal: Object.fromEntries(Object.entries(edit).filter(([key, to]) => held?.[key as keyof RunGoal] !== to)),
  },
});

// A JSON body carries bytes base64 (`draft_edit.py::UploadedFile`).
async function uploaded(file: File): Promise<{ filename: string; blob: string }> {
  const bytes = new Uint8Array(await file.arrayBuffer());
  let binary = "";
  for (let i = 0; i < bytes.length; i += 0x8000)
    binary += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return { filename: file.name, blob: btoa(binary) };
}

export interface IngestFlow {
  phase: IngestPhase;
  // The draft this flow holds; null before an upload or a pick mints one.
  draftId: string | null;
  // The held draft as its one read serves it, with what the last turn left: no phase keeps a copy. A proposal
  // of it is offered, never fired: only the operator's click sends `edit-draft-campaign`.
  served: DraftReopenResponse | null;
  inputText: string;
  setInputText: (v: string) => void;
  // The served draft's goal; before one, what was typed over none, sent as the draft lands. Null on an L4 draft.
  goal: RunGoal | null;
  setGoal: (edit: GoalEdit) => void;
  busy: boolean;
  // Never folded into `busy`: disabling Start eats the tap whose mousedown blurred the field.
  saving: boolean;
  asksTask: boolean;
  // The refused write, shown beside Start in review: the thread sits above the card, off a phone's screen.
  failure: CommandFailure | null;
  // The held draft's read, failed: a lost one retries on the reconnect beat, a refusal rests here.
  readFailure: ReadFailure | null;
  // Files dropped anywhere: a check-in in review or asking its task reads them beside its rows, else they open one.
  attachFiles: (files: File[], folder?: boolean) => void;
  pickDataset: (entry: DatasetIndexEntry) => void;
  openOrigin: (entry: OriginEntry) => void;
  // A `discard-draft` its row sent landed: the flow lets go of that draft and its thread.
  discarded: (draftId: string) => void;
  submitContext: () => void;
  // Answers to the check-in's questions on the task, by question; the turn they owe is bought.
  answerQuestions: (answers: Record<string, string>) => void;
  applyPatch: (edit: DraftEdit) => void;
  uploadAnswerTerms: (file: File) => void;
  buildAnswerTermsFromColumn: (column: string) => void;
  rerunCheckin: () => void;
  /** Refused where other keys would pay it now than *payers*, the ones its page showed. */
  startFromReady: (payers: string[] | null) => void;
  useExistingFromCollision: () => void;
  saveAsNew: () => void;
  cancelCollision: () => void;
}

// Instantiate ONCE, in `lib/state/ingest-flow.tsx`. It holds the check-in of `subject`: moving to another
// check-in resets it, and every continuation of the one left behind is dropped (`alive`).
export function useIngestFlow(subject: CheckinSubject): IngestFlow {
  // The subject on screen NOW, for the continuations that outlive the render that started them.
  const subjectRef = useRef(subject);
  useEffect(() => {
    subjectRef.current = subject;
  });
  const [phase, setPhase] = useState<IngestPhase>({ stage: "idle" });
  const [draftId, setDraftId] = useState<string | null>(null);
  const [inputText, setInputText] = useState("");
  const [typedGoal, setTypedGoal] = useState<GoalEdit | null>(null);
  const [minting, setMinting] = useState(false);
  // Every write rides a slot; a draft's edits are a queue on one, so overlapping blurs land in order.
  const opening = useCommand<"upload" | "dataset" | "origin">("checkin-open", subject);
  const resolving = useCommand<"resolve">("checkin-resolve", draftId);
  const writing = useCommand<"edit" | "library">("checkin-edit", draftId);
  const starting = useCommand<"start">("checkin-start", draftId);
  // The held draft's one read, held across stages.
  const draftNow = useRead(draftId !== null ? read("draft", { draft_id: draftId }) : null);
  const served = shownData(draftNow);
  // A counter, not a boolean: the first queued edit to land must not clear a sibling's flag.
  const [pendingPatches, setPendingPatches] = useState(0);
  const draftWrites = useRef<Promise<unknown>>(Promise.resolve());
  // Writes refused so far: a Start sends nothing where its queue held one.
  const unfiled = useRef(0);
  // The thread every message lands in: the held draft's, read at the call, never a stale closure's.
  const threadKey = useRef(threads.checkinThreadKey(null));
  const epoch = useRef(0);
  const [resets, setResets] = useState(0);

  // Another check-in viewed: this one is let go (it stays durable on the server, reopened by id).
  const [prevSubject, setPrevSubject] = useState(subject);
  if (subject !== prevSubject) {
    setPrevSubject(subject);
    const held = draftId ?? NEW_CHECKIN;
    if (subject !== null && subject !== held) {
      setPhase({ stage: "idle" });
      setDraftId(null);
      setInputText("");
      setTypedGoal(null);
      setMinting(false);
      setResets((n) => n + 1);
    }
  }
  useEffect(() => {
    epoch.current += 1;
    threadKey.current = threads.checkinThreadKey(null);
    // A fresh check-in starts empty, so an abandoned one's lines never greet the next.
    if (resets > 0) threads.clear(threads.checkinThreadKey(null));
  }, [resets]);
  const begin = () => {
    const at = epoch.current;
    return () => epoch.current === at;
  };

  const busy =
    phase.stage === "uploading" ||
    phase.stage === "reopening" ||
    phase.stage === "checkin" ||
    minting;
  // The task is the chat's to answer (`FieldGap.step` null), so its box stays open in review while none is on file.
  const asksTask =
    phase.stage === "awaiting-context" ||
    (phase.stage === "ready" && served !== null && !served.draft.fork && served.draft.held.raw_task_description === null);

  const say = (text: string, tone: Tone = "quiet") =>
    threads.append(threadKey.current, { kind: "message", role: "assistant", tone, text });
  const echo = (text: string) =>
    threads.append(threadKey.current, { kind: "message", role: "user", tone: "quiet", text });

  // The flow now holds *id*: a fresh check-in's thread moves under it, and the address follows.
  const hold = (id: string) => {
    const key = threads.checkinThreadKey(id);
    if (threadKey.current !== key) {
      threads.move(threadKey.current, key);
      threadKey.current = key;
    }
    setDraftId(id);
    // Only a fresh check-in still on screen follows its draft: a run viewed meanwhile stays viewed.
    if (subjectRef.current === NEW_CHECKIN) navigate({ draftId: id });
  };

  // The draft's read decides whether a turn is owed (`turn_owed`): only a re-run buys one it is not.
  const runCheckin = async (id: string, rerun = false) => {
    if (!rerun) {
      const was = shownData(readResult(read("draft", { draft_id: id })));
      if (!was) return setPhase({ stage: "reopening" });
      if (!was.turn_owed) {
        say(was.draft.recap);
        return setPhase({ stage: "ready" });
      }
    }
    const alive = begin();
    setPhase({ stage: "checkin" });
    const r = await resolving.run("resolve", () =>
      commands["resolve-origin"]({ draft_id: id, rerun }),
    );
    if (!alive()) return;
    // The ack answers once the draft's read stands on the turn, so the read is what lands; a
    // refused turn lands in review on the draft as served, its failure printed beside Start.
    const now = shownData(readResult(read("draft", { draft_id: id })));
    if (!now) return setPhase({ stage: "reopening" });
    // Served on the draft, where it goes once what it asks for is there.
    if (now.turn_refusal) resolving.clear();
    const turn = r.ok ? now.resolution : null;
    if (turn?.degraded_cause) say(turn.degraded_cause, "warn");
    say(turn?.last_resolution?.recap || now.draft.recap);
    // Even a complete draft lands in review: a launch spends money, so no path here mints.
    setPhase({ stage: "ready" });
  };

  // A fresh draft lands as a reopened one does: its read's `turn_owed` decides a turn.
  const advance = (draft: DraftCampaignWire) => {
    hold(draft.draft_id);
    setInputText("");
    say(
      draft.held.raw_task_description !== null
        ? `Parsed ${draft.held.n_samples} rows — task already on file.`
        : `Parsed ${draft.held.n_samples} rows. Describe the task — what should the model do with each row? The more you give me, the better I set up the prompt and pipeline. Or let me propose it from your files.`,
    );
    setPhase({ stage: "reopening" });
  };

  const chips = (files: File[]) =>
    files.map((file) => threads.append(threadKey.current, { kind: "file", name: file.name, detail: null }));
  // Each chip says what its file became: the rows, or what the check-in reads beside them.
  const settle = (ids: string[], files: File[], draft: DraftCampaignWire) =>
    files.forEach((file, i) => {
      const beside = draft.files.find((held) => held.filename === file.name);
      const quoted = beside?.rows_left_out ? `, without the ${beside.rows_left_out} of your rows it quotes` : "";
      threads.setFileDetail(
        threadKey.current,
        ids[i]!,
        beside?.block_set
          ? `prompt blocks, kept for block_pool.active as ${beside.kept}`
          : beside
            ? [`read by the check-in${quoted}`, beside.sheet].filter(Boolean).join(". ")
            : `${draft.held.n_samples} rows`,
      );
    });

  const ingestAndResolve = async (files: File[], slug?: string, chipIds?: string[]) => {
    // A refused drop must SAY so, or the previous campaign's draft reads as this file's.
    if (busy) {
      say(
        `“${files.map((file) => file.name).join("”, “")}” not picked up — the previous step was still loading. ` +
          `Nothing on screen is from this drop; drop it again.`,
        "warn",
      );
      return;
    }
    const alive = begin();
    const ids = chipIds ?? chips(files);
    setPhase({ stage: "uploading" });
    const r = await opening.run("upload", () => commands["ingest-upload"]({ files, slug: slug ?? null }));
    if (!alive()) return;
    if (!r.ok) {
      // The one refusal whose next step is a choice: it opens the collision card, not a failure line.
      const taken = r.failure?.code === "slug_collision" ? r.failure.details : null;
      if (typeof taken?.slug === "string" && typeof taken.suggested_slug === "string") {
        opening.clear();
        setPhase({
          stage: "collision",
          files,
          chipIds: ids,
          existingSlug: taken.slug,
          suggestedSlug: taken.suggested_slug,
        });
        return;
      }
      setPhase({ stage: "idle" });
      return;
    }
    settle(ids, files, r.value);
    advance(r.value);
  };

  const draftFrom = async (name: string, label: string) => {
    if (busy) return;
    const alive = begin();
    echo(label);
    setPhase({ stage: "uploading" });
    // The dataset's CURRENT config; no campaign exists until `start-checkin`.
    const r = await opening.run("dataset", () => commands["open-dataset-draft"]({ dataset_name: name }));
    if (!alive()) return;
    if (!r.ok) {
      setPhase({ stage: "idle" });
      return;
    }
    advance(r.value);
  };

  const pickDataset = (entry: DatasetIndexEntry) =>
    void draftFrom(entry.name, `Use dataset “${entry.title || entry.name}”`);

  const openOrigin = async (entry: OriginEntry) => {
    if (busy) return;
    const alive = begin();
    echo(`Reuse origin “${entry.label || entry.dataset_name}”`);
    setPhase({ stage: "uploading" });
    // Unlike a dataset's draft, reproduces the origin's prompt verbatim.
    const r = await opening.run("origin", () =>
      commands["open-origin-draft"]({ origin_id: entry.origin_id }),
    );
    if (!alive()) return;
    if (!r.ok) {
      setPhase({ stage: "idle" });
      return;
    }
    // Landed as a fresh draft is, by its read.
    hold(r.value.draft_id);
    say("Opened the origin — edit anything below, then Start.");
    setPhase({ stage: "reopening" });
  };

  // A reload's thread, told from what the draft serves: each line is its state, never a memory.
  const retell = ({ draft, resolution }: DraftReopenResponse) => {
    if (draft.fork) return void say(draft.recap);
    // The task on file is the draft card's to show: the thread echoes only what the operator typed.
    say(
      `Reopened your check-in on “${draft.held.slug}” — ${draft.held.n_samples} rows parsed` +
        (draft.held.raw_task_description !== null ? ", task already on file." : "."),
    );
    if (resolution.degraded_cause) say(resolution.degraded_cause, "warn");
    const turn = resolution.last_resolution;
    if (turn?.recap) say(turn.recap);
    if (draft.files.length > 0)
      say(`Beside your rows it reads ${draft.files.map((file) => file.filename).join(", ")}.`);
    if (draft.answer_terms_size > 0)
      say(`Answer terms attached — ${draft.answer_terms_size} targets.`);
  };

  // Where the served draft stands, landed: `told` is false where the thread already says it.
  const land = (res: DraftReopenResponse, told: boolean) => {
    const draft = res.draft;
    // No task on file and a turn still owed: asked for first; an empty Send is the ask.
    if (draft.held.raw_task_description === null && res.turn_owed) {
      if (told)
        say("Describe the task — what should the model do with each row? Send when ready.");
      setPhase({ stage: "awaiting-context" });
      return;
    }
    // The one unasked turn: the served rule (`DraftFile.resolver_owed`), never re-bought.
    if (res.turn_owed) {
      if (told) say("Picking up where the setup left off.");
      void runCheckin(draft.draft_id);
      return;
    }
    if (told) say("Finish the setup below, then Start.");
    setPhase({ stage: "ready" });
  };

  // A viewed draft this flow does not hold is read in: a deep link, a sidebar row, a reload.
  useEffect(() => {
    if (subject === null || subject === NEW_CHECKIN || subject === draftId) return;
    threadKey.current = threads.checkinThreadKey(subject);
    // A reopen lands on a fresh answer, never a body kept from an earlier visit.
    dropCachedRead(read("draft", { draft_id: subject }).id);
    // The address asks for a server read: the state it sets is that read's own start.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setDraftId(subject);
    setPhase({ stage: "reopening" });
  }, [subject, draftId]);

  // Every draft write rides this queue: Start awaits its tail, so no edit escapes the launch. A
  // write's answer lands nothing: it answers once the draft's read stands on it (`read-cache.ts::reached`),
  // so *send* is built at its turn from the served draft, which then holds every earlier write.
  const mutateDraft = (
    verb: "edit" | "library",
    id: string,
    send: (served: DraftCampaignWire) => Promise<DraftCampaignWire>,
  ): Promise<DraftCampaignWire | null> => {
    const alive = begin();
    const refused = asker();
    setPendingPatches((n) => n + 1);
    const landed = draftWrites.current.then(async () => {
      const served = shownData(readResult(read("draft", { draft_id: id })));
      const r = served && (await writing.run(verb, () => send(served.draft)));
      setPendingPatches((n) => n - 1);
      if (r && !r.ok) {
        unfiled.current += 1;
        // A failure that passes keeps the typed text, to send again.
        if (r.failure && !failurePasses(r.failure.kind) && refused?.(r.failure.message)) writing.clear();
      }
      return r?.ok && alive() ? r.value : null;
    });
    draftWrites.current = landed;
    return landed;
  };

  const sendGoal = (id: string, edit: GoalEdit) =>
    void mutateDraft("edit", id, ({ goal }) =>
      commands["edit-draft-campaign"]({ draft_id: id, patch: goalPatch(edit, goal) }),
    );
  const setGoal = (edit: GoalEdit) =>
    draftId === null ? setTypedGoal({ ...typedGoal, ...edit }) : sendGoal(draftId, edit);

  // A revisit continues its kept thread; an empty one (a reload, a deep link) is retold.
  useEffect(() => {
    if (phase.stage !== "reopening") return;
    // A refusal rests on `readFailure`, a lost read retries; a gone draft leaves the check-in idle.
    if (draftNow.status === "failed" && draftNow.failure.kind === "gone") {
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setPhase({ stage: "idle" });
      return;
    }
    if (draftNow.status !== "ready" || pendingPatches > 0) return;
    // Filed before the turn this landing may buy, which then reads it.
    if (typedGoal !== null) {
      setTypedGoal(null);
      sendGoal(draftNow.data.draft.draft_id, typedGoal);
      return;
    }
    const told = threads.threadOf(threadKey.current).length === 0;
    if (told) retell(draftNow.data);
    land(draftNow.data, told);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [phase.stage, draftNow, pendingPatches]);

  const submitContext = async () => {
    const id = draftId;
    if ((phase.stage !== "awaiting-context" && phase.stage !== "ready") || id === null) return;
    const text = inputText.trim();
    // Without one, the owed turn proposes the task from the rows: the one command `new <file>` sends.
    if (!text) return runCheckin(id);
    setInputText("");
    echo(text);
    const updated = await mutateDraft("edit", id, () =>
      commands["edit-draft-campaign"]({ draft_id: id, patch: { raw_task_description: text } }),
    );
    if (updated) await runCheckin(id);
  };

  const answerQuestions = async (answers: Record<string, string>) => {
    const id = draftId;
    if (phase.stage !== "ready" || id === null || busy) return;
    echo(
      Object.entries(answers)
        .map(([asked, said]) => `${asked} ${said}`)
        .join("\n"),
    );
    const updated = await mutateDraft("edit", id, () =>
      commands["edit-draft-campaign"]({ draft_id: id, patch: { answers } }),
    );
    if (updated) await runCheckin(id);
  };

  const applyPatch = (edit: DraftEdit) => {
    const id = draftId;
    if (phase.stage !== "ready" || id === null) return;
    void mutateDraft("edit", id, (served) =>
      commands["edit-draft-campaign"]({
        draft_id: id,
        patch: typeof edit === "function" ? edit(served) : edit,
      }),
    );
  };

  const uploadAnswerTerms = async (file: File) => {
    const id = draftId;
    if (phase.stage !== "ready" || id === null || busy) return;
    const updated = await mutateDraft("library", id, async () =>
      commands["edit-draft-campaign"]({
        draft_id: id,
        patch: { answer_terms_file: await uploaded(file) },
      }),
    );
    if (updated) say(`Answer terms attached — ${updated.answer_terms_size} targets.`);
  };

  const buildAnswerTermsFromColumn = async (column: string) => {
    const id = draftId;
    if (phase.stage !== "ready" || id === null || busy) return;
    const updated = await mutateDraft("library", id, () =>
      commands["edit-draft-campaign"]({ draft_id: id, patch: { answer_terms_column: column } }),
    );
    if (updated)
      say(`Answer terms built from “${column}” — ${updated.answer_terms_size} targets.`);
  };

  // Asked by the operator: the one turn bought whether or not the draft owes one.
  const rerunCheckin = () => {
    if (phase.stage !== "ready" || draftId === null || busy) return;
    void runCheckin(draftId, true);
  };

  const startFromReady = async (payers: string[] | null) => {
    if (phase.stage !== "ready" || !served?.draft.readiness.complete) return;
    const id = served.draft.draft_id;
    const alive = begin();
    setMinting(true);
    // The starting tap can be the blur that queued an edit: the queue drains before Start sends.
    const before = unfiled.current;
    let tail: Promise<unknown>;
    do {
      tail = draftWrites.current;
      await tail;
    } while (tail !== draftWrites.current);
    if (unfiled.current !== before) return setMinting(false);
    // A Start consumes the draft: its read asks nothing while one flies, and a refused one follows it again.
    const draftKey = read("draft", { draft_id: id }).id;
    retireRead(draftKey);
    const start = served.draft.fork ? commands["start-fork"] : commands["start-checkin"];
    const r = await starting.run("start", () => start({ draft_id: id, payers }));
    setMinting(false);
    if (!r.ok) return reaskRead(draftKey);
    const made = r.value.launches[0]?.hop;
    if (!alive() || !made) return;
    // The campaign stands, in line or running: the view moves onto it.
    letGo();
    navigate({ cycle: hopAddress(made) });
  };

  // The next check-in takes none of this one's lines.
  const letGo = () => {
    epoch.current += 1;
    setPhase({ stage: "idle" });
    setDraftId(null);
    threadKey.current = threads.checkinThreadKey(null);
  };

  const discarded = (id: string) => {
    threads.clear(threads.checkinThreadKey(id));
    if (draftId === id) letGo();
    if (subjectRef.current === id) navigate({ draftId: null });
  };

  const useExistingFromCollision = () => {
    if (phase.stage !== "collision") return;
    void draftFrom(phase.existingSlug, `Use existing dataset “${phase.existingSlug}”`);
  };

  const saveAsNew = () => {
    if (phase.stage !== "collision") return;
    void ingestAndResolve(phase.files, phase.suggestedSlug, phase.chipIds);
  };

  const cancelCollision = () => setPhase({ stage: "idle" });

  // Handed over once the fresh check-in is the subject, so the upload lands in its thread.
  const [pendingFiles, setPendingFiles] = useState<File[] | null>(null);
  const attachBeside = async (id: string, files: File[]) => {
    const asking = phase.stage === "awaiting-context";
    const ids = chips(files);
    const updated = await mutateDraft("edit", id, async () =>
      commands["edit-draft-campaign"]({
        draft_id: id,
        patch: { files: await Promise.all(files.map(uploaded)) },
      }),
    );
    if (!updated) return;
    settle(ids, files, updated);
    // A check-in still asking for its task reads them on that Send; one in review owes a turn now.
    if (!asking) await runCheckin(id);
  };
  const attachFiles = (files: File[], folder = false) => {
    if (folder) return void say("A folder cannot be read here: drop the files in it.", "warn");
    if ((phase.stage === "ready" || phase.stage === "awaiting-context") && draftId !== null) {
      void attachBeside(draftId, files);
      return;
    }
    if (subject === NEW_CHECKIN) {
      void ingestAndResolve(files);
      return;
    }
    setPendingFiles(files);
    navigate({ draftId: null });
  };
  useEffect(() => {
    if (pendingFiles === null || subject !== NEW_CHECKIN) return;
    // The upload the address move was waiting on: the state it sets is that upload's own landing.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void ingestAndResolve(pendingFiles);
    setPendingFiles(null);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pendingFiles, subject]);

  return {
    phase,
    draftId,
    served,
    inputText,
    setInputText,
    goal: served ? served.draft.goal : { ...DEFAULT_GOAL, ...typedGoal },
    setGoal,
    busy,
    saving: pendingPatches > 0,
    asksTask,
    failure: opening.failure ?? resolving.failure ?? writing.failure ?? starting.failure,
    readFailure: draftNow.status === "failed" ? draftNow.failure : null,
    attachFiles,
    pickDataset,
    openOrigin: (entry) => void openOrigin(entry),
    discarded,
    submitContext: () => void submitContext(),
    answerQuestions: (answers) => void answerQuestions(answers),
    applyPatch,
    uploadAnswerTerms: (file) => void uploadAnswerTerms(file),
    buildAnswerTermsFromColumn: (column) => void buildAnswerTermsFromColumn(column),
    rerunCheckin,
    startFromReady: (payers) => void startFromReady(payers),
    useExistingFromCollision,
    saveAsNew,
    cancelCollision,
  };
}
