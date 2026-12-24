import { createContext, useContext, useId, useState } from "react";
import { commands, namedStartRead } from "@/lib/api";
import type { CampaignAnswer, ListedCampaign } from "@/lib/api/types";
import { tagValue } from "@/lib/derivations";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { useIngest } from "@/lib/state/ingest-flow";
import { useViewedLineage } from "@/lib/state/lineage";
import { samePin } from "@/lib/address";
import { navigate, openWindow, pin, usePins, useViewed } from "@/lib/state/workspace";
import { Button, CommitInput, Dialog, FailureLine, Menu, MenuItem, ReadState, Said, Switch } from "@/components/ui";

// Where an edit's answer is drawn.
export const AnswerContext = createContext<(answer: CampaignAnswer) => void>(() => {});

export function CampaignMenu({ campaign }: { campaign: ListedCampaign }) {
  const cmd = useCommand<"archive" | "unarchive" | "edit" | "delete" | "clean">("campaign-menu", campaign.address);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [keepResults, setKeepResults] = useState(false);
  // Which edit its one dialog takes the words of.
  const [editing, setEditing] = useState<"label" | "campaign" | null>(null);
  const [draft, setDraft] = useState("");
  const editFormId = useId();
  // The copy's name while its dialog is open: one root from this one, nothing laid over it.
  // Held, it follows the line: the comparison reads its leader.
  const line = { address: campaign.address, lens: null, samples: null };
  const held = usePins().some((p) => samePin(p, line));
  const [copying, setCopying] = useState<string | null>(null);
  const dataset = tagValue(campaign, "dataset");
  const copy =
    copying === null || dataset === null
      ? null
      : { dataset_name: dataset, roots: [{ label: copying, from_: campaign.address }] };
  const previewed = useRead(copy && namedStartRead(copy));
  const launch = useLaunch<"duplicate">("campaign-menu", campaign.address, (cycle) =>
    navigate({ cycle }, { resume: true }),
  );
  // The top-level campaign: a drilled-in inner leaf still belongs to the campaign being deleted.
  const viewedCampaign = useViewed()?.rootCampaign ?? null;
  const flow = useIngest();
  // An unstarted campaign has no run to rename or archive: Delete is its one action.
  const unstarted = campaign.entry_kind === "unstarted";
  // Its forks that never ran, counted by the open run's read alone.
  const drawn = useViewedLineage().tree;
  const mine = drawn?.address === campaign.address ? drawn : null;
  const stubs = mine?.facts.deep?.deletable_stubs ?? null;
  const [cleaning, setCleaning] = useState(false);
  const runClean = () => {
    setCleaning(false);
    if (mine) void cmd.run("clean", () => commands["cleanup-empty-cycles"]({ address: mine.facts.root }));
  };
  // A delegate is offered only the acts its grant files.
  const files = useFiles("account");

  const runArchive = () =>
    void cmd.run("archive", () =>
      commands["archive-campaign"]({ campaign_id: campaign.address }),
    );

  const runUnarchive = () =>
    void cmd.run("unarchive", () =>
      commands["unarchive-campaign"]({ campaign_id: campaign.address }),
    );

  const answered = useContext(AnswerContext);
  const standsIn = tagValue(campaign, "campaign");
  const runEdit = (edit: { label: string } | { campaign: string | null }) => {
    setEditing(null);
    void cmd.run(
      "edit",
      () => commands["edit-campaign"]({ campaign_id: campaign.address, ...edit }),
      // A rename outside any campaign compares nothing.
      (answer) => {
        if ("campaign" in edit || answer.campaign !== null) answered(answer);
      },
    );
  };

  // The listing serves what Delete files, on every row it lists: the dialog presses it and decides nothing.
  const act = campaign.delete;
  const runDelete = () => {
    setConfirmDelete(false);
    if (act.kind === "discard-draft") {
      void cmd.run(
        "delete",
        () => commands["discard-draft"]({ draft_id: campaign.address }),
        () => flow.discarded(campaign.address),
      );
      return;
    }
    void cmd.run(
      "delete",
      () => commands["delete-campaign"]({ campaign_id: campaign.address, keep_results: keepResults }),
      // Lets go of the view BEFORE its reads are asked again, rather than discovering it by 404.
      () => {
        if (viewedCampaign === campaign.address) navigate(null);
      },
    );
  };

  const runDuplicate = () => {
    if (copy === null) return;
    setCopying(null);
    void launch.send("duplicate", () => commands["mint-campaign"](copy));
  };

  const pending = cmd.pending !== null || launch.sending !== null || launch.waiting;
  const archived = !unstarted && campaign.facts.lifecycle === "archived";
  const edits = !unstarted && files("edit-campaign");
  const archives = !unstarted && files(archived ? "unarchive-campaign" : "archive-campaign");
  const deletes = files(act.kind);
  const duplicates = !unstarted && files("mint-campaign");
  if (unstarted && !deletes) return null;

  return (
    <>
      <Menu
        align="right"
        renderTrigger={({ open, toggle }) => (
          <button
            type="button"
            className="campaign-menu-trigger"
            onClick={toggle}
            aria-haspopup="menu"
            aria-expanded={open}
            aria-label="Campaign actions"
            title="Campaign actions"
            disabled={pending}
            // The ROW is the tab stop: focus here would nest one tab stop in another.
            tabIndex={-1}
          >
            ⋯
          </button>
        )}
      >
        {({ close }) => (
          <>
            {!unstarted && (
              <MenuItem onClick={() => { close(); pin(line); if (!held) openWindow("compare"); }}>
                {held ? "Let go of it" : "Hold it to compare"}
              </MenuItem>
            )}
            {duplicates && (
              <MenuItem
                onClick={() => {
                  close();
                  // A root's name is letters, digits, "-" and "_"; the sheet takes another.
                  setCopying(`${campaign.label.replace(/[^A-Za-z0-9_-]+/g, "-")}-2`);
                }}
              >
                Start another like it
              </MenuItem>
            )}
            {edits && (
              <>
                <MenuItem
                  onClick={() => {
                    close();
                    cmd.clear();
                    setDraft(standsIn ?? "");
                    setEditing("campaign");
                  }}
                >
                  Put in a group…
                </MenuItem>
                {standsIn !== null && (
                  <MenuItem
                    onClick={() => {
                      close();
                      runEdit({ campaign: null });
                    }}
                  >
                    Take out of its group
                  </MenuItem>
                )}
                <MenuItem
                  onClick={() => {
                    close();
                    cmd.clear();
                    setDraft(standsIn === null ? (campaign.facts.label ?? "") : campaign.label);
                    setEditing("label");
                  }}
                >
                  Rename
                </MenuItem>
              </>
            )}
            {archives && (
              <MenuItem
                onClick={() => {
                  close();
                  if (archived) runUnarchive();
                  else runArchive();
                }}
              >
                {archived ? "Unarchive" : "Archive"}
              </MenuItem>
            )}
            {stubs !== null && stubs > 0 && files("cleanup-empty-cycles") && (
              <MenuItem
                onClick={() => {
                  close();
                  setCleaning(true);
                }}
              >
                Delete {stubs} {stubs === 1 ? "fork" : "forks"} that never ran
              </MenuItem>
            )}
            {deletes && (
              <MenuItem
                onClick={() => {
                  close();
                  setConfirmDelete(true);
                }}
              >
                <span className="campaign-menu-danger">Delete</span>
              </MenuItem>
            )}
          </>
        )}
      </Menu>
      <FailureLine failure={cmd.failure ?? launch.failure} className="campaign-menu-err" />
      <Dialog
        open={copying !== null}
        title={`Duplicate "${campaign.label}"`}
        onClose={() => setCopying(null)}
        footer={
          <>
            <Button onClick={() => setCopying(null)}>Cancel</Button>
            <Button variant="primary" disabled={!readyData(previewed)?.press} onClick={runDuplicate}>
              Start
            </Button>
          </>
        }
      >
        <p>The same setup and origin again, on the next draw, in the same campaign.</p>
        <label className="campaign-rename-field">
          <span>Name</span>
          <CommitInput value={copying ?? ""} onCommit={(name) => setCopying(name.trim())} />
        </label>
        <ReadState read={previewed} subject="what it may cost" className="mech-empty">
          {(start) => (start.refusal ? <Said tone="warn" label={start.refusal.message} /> : <p>{start.costs}</p>)}
        </ReadState>
      </Dialog>
      <Dialog
        open={editing !== null}
        title={editing === "campaign" ? `Move "${campaign.label}" to a campaign` : `Rename "${campaign.label}"`}
        onClose={() => setEditing(null)}
        footer={
          <>
            <Button onClick={() => setEditing(null)}>Cancel</Button>
            <Button variant="primary" type="submit" form={editFormId}>
              Save
            </Button>
          </>
        }
      >
        <form
          id={editFormId}
          onSubmit={(e) => {
            e.preventDefault();
            const said = draft.trim();
            // `""` is a real label: it clears the name back to the dataset-name fallback.
            runEdit(editing === "campaign" ? { campaign: said } : { label: said });
          }}
        >
          <label className="campaign-rename-field">
            <span>{editing === "campaign" ? "Campaign" : "Name"}</span>
            <input
              type="text"
              value={draft}
              maxLength={200}
              required={editing === "campaign"}
              placeholder={editing === "campaign" ? "letters, digits, - and _" : (dataset ?? undefined)}
              onChange={(e) => setDraft(e.target.value)}
            />
          </label>
        </form>
        <p className="campaign-rename-id">{campaign.address}</p>
      </Dialog>
      <Dialog
        open={cleaning}
        title="Delete the forks that never ran?"
        onClose={() => setCleaning(false)}
        footer={
          <>
            <Button onClick={() => setCleaning(false)}>Cancel</Button>
            <Button variant="danger" onClick={runClean}>Delete them</Button>
          </>
        }
      >
        <p>Each fork of this run without a round and without forks of its own goes. Whatever measured something, and the run at work, stay.</p>
      </Dialog>
      <Dialog
        open={confirmDelete}
        title={`Delete "${campaign.label}"?`}
        onClose={() => setConfirmDelete(false)}
        footer={
          <>
            <Button onClick={() => setConfirmDelete(false)}>Cancel</Button>
            <Button variant="danger" onClick={runDelete}>
              Delete
            </Button>
          </>
        }
      >
        <p>{act.says}</p>
        {act.keep_results != null && (
          <p>
            <Switch label="Keep its results" checked={keepResults} onChange={() => setKeepResults(!keepResults)} />
            Keep its results: {act.keep_results}
          </p>
        )}
      </Dialog>
    </>
  );
}
