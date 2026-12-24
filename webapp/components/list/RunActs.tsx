// What one can do with a whole run: run it again, name it, group it, put it away, delete it.

import { useState } from "react";
import { commands, namedStartRead } from "@/lib/api";
import type { ListedCampaign } from "@/lib/api/types";
import { tagValue } from "@/lib/derivations";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { useIngest } from "@/lib/state/ingest-flow";
import { navigate, useViewed } from "@/lib/state/workspace";
import { Button, Check, CommitInput, Dialog, FailureLine, IconMore, ReadState, Rows } from "@/components/ui";

type Doing = "menu" | "copy" | "label" | "campaign" | "delete" | null;

export function RunActs({ campaign }: { campaign: ListedCampaign }) {
  const cmd = useCommand<"archive" | "unarchive" | "edit" | "delete">("campaign-menu", campaign.address);
  const [doing, setDoing] = useState<Doing>(null);
  const [draft, setDraft] = useState("");
  const [keep, setKeep] = useState(false);
  const dataset = tagValue(campaign, "dataset");
  const group = tagValue(campaign, "campaign");
  // One more root from this one, nothing laid over it.
  const copy = doing !== "copy" || dataset === null ? null : { dataset_name: dataset, roots: [{ label: draft, from_: campaign.address }] };
  const preview = useRead(copy && namedStartRead(copy));
  const launch = useLaunch<"duplicate">("campaign-menu", campaign.address, (cycle) => navigate({ cycle }, { resume: true }));
  const viewed = useViewed()?.rootCampaign ?? null;
  const flow = useIngest();
  const files = useFiles("account");

  const unstarted = campaign.entry_kind === "unstarted";
  const archived = !unstarted && campaign.facts.lifecycle === "archived";
  const act = campaign.delete;
  const pending = cmd.pending !== null || launch.sending !== null || launch.waiting;
  const id = campaign.address;
  const begin = (what: Doing, text = "") => {
    cmd.clear();
    setDraft(text);
    setDoing(what);
  };
  const edit = (change: { label: string } | { campaign: string | null }) => {
    setDoing(null);
    void cmd.run("edit", () => commands["edit-campaign"]({ campaign_id: id, ...change }));
  };
  const remove = () => {
    setDoing(null);
    if (act.kind === "discard-draft") {
      void cmd.run("delete", () => commands["discard-draft"]({ draft_id: id }), () => flow.discarded(id));
      return;
    }
    void cmd.run(
      "delete",
      () => commands["delete-campaign"]({ campaign_id: id, keep_results: keep }),
      // The view lets go before its reads are asked again.
      () => {
        if (viewed === id) navigate(null, { open: { kind: "all", key: null } });
      },
    );
  };
  const items = [
    !unstarted && files("mint-campaign") && { key: "copy", label: "Run it again", note: "The same setup and the same start, on the next draw.", onPress: () => begin("copy", `${campaign.label.replace(/[^A-Za-z0-9_-]+/g, "-")}-2`) },
    !unstarted && files("edit-campaign") && { key: "label", label: "Rename", onPress: () => begin("label", group === null ? (campaign.facts.label ?? "") : campaign.label) },
    !unstarted && files("edit-campaign") && { key: "group", label: "Move beside other runs", note: group ? `It stands in ${group}.` : "Runs of one name stand together in the list.", onPress: () => begin("campaign", group ?? "") },
    !unstarted && group !== null && files("edit-campaign") && { key: "ungroup", label: `Take it out of ${group}`, onPress: () => edit({ campaign: null }) },
    !unstarted &&
      files(archived ? "unarchive-campaign" : "archive-campaign") && {
        key: "archive",
        label: archived ? "Bring it back" : "Put it away",
        onPress: () => {
          setDoing(null);
          void (archived ? cmd.run("unarchive", () => commands["unarchive-campaign"]({ campaign_id: id })) : cmd.run("archive", () => commands["archive-campaign"]({ campaign_id: id })));
        },
      },
    files(act.kind) && { key: "delete", label: <span className="is-wrong">Delete…</span>, onPress: () => begin("delete") },
  ].filter((i) => i !== false);
  if (items.length === 0) return null;
  const close = () => setDoing(null);

  return (
    <>
      <FailureLine failure={cmd.failure ?? launch.failure} />
      <Button variant="icon" aria-label={`More for ${campaign.label}`} disabled={pending} onClick={() => begin("menu")}><IconMore /></Button>
      <Dialog open={doing === "menu"} title={campaign.label} onClose={close}>
        <Rows items={items} />
      </Dialog>
      <Dialog
        open={doing === "copy"}
        title={`Run "${campaign.label}" again`}
        onClose={close}
        footer={
          <>
            <Button onClick={close}>Cancel</Button>
            <Button
              variant="primary"
              disabled={!readyData(preview)?.press}
              onClick={() => {
                if (copy === null) return;
                setDoing(null);
                void launch.send("duplicate", () => commands["mint-campaign"](copy));
              }}
            >
              Start
            </Button>
          </>
        }
      >
        <label className="field"><span>Its name</span><CommitInput value={draft} onCommit={(name) => setDraft(name.trim())} /></label>
        <ReadState read={preview} subject="what it may cost">
          {(start) => <p className={start.refusal ? "note-failure" : undefined}>{start.refusal ? start.refusal.message : start.costs}</p>}
        </ReadState>
      </Dialog>
      <Dialog open={doing === "label" || doing === "campaign"} title={doing === "campaign" ? "Move beside other runs" : `Rename "${campaign.label}"`} onClose={close}>
        <form
          className="form"
          onSubmit={(e) => {
            e.preventDefault();
            const said = draft.trim();
            // An empty label is a real one: it falls back to the dataset's name.
            edit(doing === "campaign" ? { campaign: said } : { label: said });
          }}
        >
          <label className="field">
            <span>{doing === "campaign" ? "Name of the group" : "Name"}</span>
            <input value={draft} maxLength={200} required={doing === "campaign"} placeholder={doing === "campaign" ? "letters, digits, - and _" : (dataset ?? undefined)} onChange={(e) => setDraft(e.target.value)} />
          </label>
          <Button variant="primary" type="submit">Save</Button>
        </form>
      </Dialog>
      <Dialog open={doing === "delete"} title={`Delete "${campaign.label}"?`} onClose={close} footer={<><Button onClick={close}>Keep it</Button><Button variant="danger" onClick={remove}>Delete</Button></>}>
        <p>{act.says}</p>
        {act.keep_results != null && <Check checked={keep} onChange={setKeep}>Keep its results: {act.keep_results}</Check>}
      </Dialog>
    </>
  );
}
