// The boxes for what a run leaves behind: the prompt taken elsewhere, its files, its name and its end.

import { useState } from "react";
import { commands } from "@/lib/api";
import { campaignStorageRead, cycleFileRead, exportText, exportUrl, filesRead, namedStartRead } from "@/lib/api/reads";
import { EXPORT_TIER_INFO, LEAF_INFO, type FileEntry, type LeafBytes } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import { refusalText, tagValue } from "@/lib/derivations";
import { fmtAgo, fmtBytes } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { useAccountFiles, useRound, useRun, useTree } from "@/lib/run";
import { openThread } from "@/lib/thread";
import { asks, type BoxDef } from "../box";
import { Act, Copy, Failure, Field, Fig, Figs, Fold, List, Markdown, Pre, Quiet, Reading, Say } from "../ui";
import { useAnswer } from "./answer";
import { ASKS } from "./asks";

// ── Take it with you ──────────────────────────────────────────────────────────────────────────

// What each export is for, before its exact name.
const TIER_USE: Record<keyof typeof EXPORT_TIER_INFO, string> = {
  chat: "Every candidate as text, to paste in a chat",
  report: "The same with where it came from",
  notebook: "Every candidate as data, for a notebook",
  deploy: "The best prompt as a file your program reads",
  package: "The best prompt as a skill for another agent",
};

function TakeBody() {
  const { address } = useRun();
  const { pick } = useAnswer();
  // With no pick yet the start is what there is to take.
  const round = useRound(pick === null ? 0 : pick.round);
  const arm = pick ? round.arm(pick.key) : (round.view?.candidates[0] ?? null);
  const prompts = Object.entries(arm?.prompts ?? {});
  const tiers = wordRows(EXPORT_TIER_INFO);
  return (
    <>
      <h3>The prompt</h3>
      <Reading read={round.read} what="the prompt">
        {() =>
          prompts.map(([node, p]) => {
            const text = Object.values(p.fields).filter(Boolean).join("\n\n");
            return (
              <div key={node}>
                {prompts.length > 1 ? <h4>{node}</h4> : null}
                <Pre>{text}</Pre>
                <Copy text={text} label="Copy the prompt" />
              </div>
            );
          })
        }
      </Reading>
      <h3>As a file</h3>
      <ul className="list">
        {tiers.map(([id, tier]) => (
          <li key={id}>
            <div className="row">
              <span className="line">
                <span>{TIER_USE[id]}</span>
                <small>{tier.label}</small>
              </span>
              {tier.pasted ? <Copy text={() => exportText(address, id)} /> : <Download address={address} tier={id} />}
            </div>
          </li>
        ))}
      </ul>
      <h3>A link to this conversation</h3>
      <Quiet>It opens for whoever may read this account, and shows what stands open now.</Quiet>
      <Copy text={() => Promise.resolve(window.location.href)} label="Copy the link" />
    </>
  );
}
function Download({ address, tier }: { address: string; tier: keyof typeof EXPORT_TIER_INFO }) {
  const url = exportUrl(address, tier);
  return url === null ? (
    <span className="quiet">opens in the app</span>
  ) : (
    <a className="act" href={url} download>
      Download
    </a>
  );
}
export const take: BoxDef = { Ask: asks(ASKS.take.ask), Line: () => <>Copy the prompt, or take a file</>, Body: TakeBody };

// ── Its files ─────────────────────────────────────────────────────────────────────────────────

function FilesBody() {
  const { address } = useRun();
  const read = useRead(filesRead(address));
  const [picked, setPicked] = useState<FileEntry | null>(null);
  const [find, setFind] = useState("");
  return (
    <>
      {picked ? (
        <section aria-label={picked.path}>
          <h3>{picked.path}</h3>
          <OneFile key={picked.scope + picked.path} file={picked} />
          <Act label="Back to the files" onPress={() => setPicked(null)} />
        </section>
      ) : (
        <Reading read={read} what="its files">
          {({ entries }) => (
            <>
              {entries.length > 12 ? <Field name="Find a file" value={find} onCommit={setFind} /> : null}
              <List
                name="Its files"
                empty="It has written none yet."
                rows={entries.filter((f) => f.path.toLowerCase().includes(find.toLowerCase())).map((f) => ({ key: `${f.scope}/${f.path}`, line: f.path, sub: `${f.scope === "campaign" ? "of the campaign, " : ""}${fmtAgo(f.mtime)}`, fig: fmtBytes(f.size), onPress: () => setPicked(f) }))}
              />
            </>
          )}
        </Reading>
      )}
    </>
  );
}
function OneFile({ file }: { file: FileEntry }) {
  const { address } = useRun();
  const read = useRead(cycleFileRead(address, file.scope, file.path));
  return (
    <Reading read={read} what={file.path}>
      {({ content, content_type }) =>
        content === null ? (
          <Quiet>It is no text this page can show.</Quiet>
        ) : (
          <>
            {content_type === "markdown" ? <Markdown text={content} /> : <Pre>{content}</Pre>}
            <Copy text={content} />
          </>
        )
      }
    </Reading>
  );
}
export const files: BoxDef = { Ask: asks(ASKS.files.ask), Line: () => <>Everything it wrote, as it wrote it</>, Body: FilesBody };

export function Leaves({ bytes }: { bytes: LeafBytes }) {
  return <List name="Where the space goes" rows={bytes.leaves.map((l) => ({ key: l.leaf, line: LEAF_INFO[l.leaf].label, sub: LEAF_INFO[l.leaf].description, fig: fmtBytes(l.bytes) }))} />;
}

// ── Its name, its place, its end ──────────────────────────────────────────────────────────────

function useListed() {
  const { campaign } = useRun();
  return useRegistry().started.find((c) => c.address === campaign) ?? null;
}

function AboutLine() {
  const listed = useListed();
  if (listed === null) return <>…</>;
  const group = tagValue(listed, "campaign");
  return (
    <>
      {listed.label}
      {group ? `, in ${group}` : ""}
    </>
  );
}

function AboutBody() {
  const { campaign } = useRun();
  const { cycle } = useTree();
  const listed = useListed();
  const may = useAccountFiles();
  const cmd = useCommand<"edit" | "archive" | "delete">("campaign", campaign);
  const [keep, setKeep] = useState(false);
  const [said, setSaid] = useState<string | null>(null);
  const size = useRead(campaignStorageRead(campaign));
  if (listed === null) return <Quiet>It is not on your list.</Quiet>;
  const archived = listed.facts.lifecycle === "archived";
  const group = tagValue(listed, "campaign");
  const edit = (change: { label: string } | { campaign: string | null }) =>
    void cmd.run(
      "edit",
      () => commands["edit-campaign"]({ campaign_id: campaign, ...change }),
      // What the change made of the group it now stands in, in the server's words.
      (answer) => setSaid(answer.campaign === null ? null : answer.said),
    );
  const edits = may("edit-campaign");
  const act = listed.delete;
  return (
    <>
      {edits ? (
        <>
          <Field name="Its name" value={listed.label} onCommit={(label) => edit({ label })} hint="Leave it empty to take its first name back." />
          <Field name="The group it stands in" value={group ?? ""} placeholder="none" onCommit={(g) => edit({ campaign: g.trim() === "" ? null : g.trim() })} hint="Runs in one group are compared with each other." />
        </>
      ) : null}
      {said ? <Say said={{ tone: "quiet", label: said }} /> : null}
      <Figs>
        <Fig name="Task" value={tagValue(listed, "dataset") ?? "?"} />
        <Fig name="Started" value={fmtAgo(cycle?.span.opened_at)} />
        <Fig name="Address" value={<code>{campaign}</code>} />
      </Figs>
      <Copy text={campaign} label="Copy the address" />
      <Fold name="The space it takes">
        <Reading read={size} what="its size">
          {(s) => <Leaves bytes={s} />}
        </Reading>
      </Fold>
      {may("mint-campaign") ? <Again dataset={tagValue(listed, "dataset")} label={listed.label} /> : null}
      <div className="acts">
        {may(archived ? "unarchive-campaign" : "archive-campaign") ? (
          <Act label={archived ? "Take it out again" : "Put it away"} busy={cmd.pending === "archive" && "Moving"} onPress={() => void cmd.run("archive", () => commands[archived ? "unarchive-campaign" : "archive-campaign"]({ campaign_id: campaign }))} />
        ) : null}
        {may("delete-campaign") ? (
          <Act
            label="Delete it"
            busy={cmd.pending === "delete" && "Deleting"}
            ask={
              <>
                <p>{act.says}</p>
                {act.keep_results ? <Field name={act.keep_results} kind="tick" value={String(keep)} onCommit={(v) => setKeep(v === "true")} /> : null}
              </>
            }
            onPress={() => void cmd.run("delete", () => commands["delete-campaign"]({ campaign_id: campaign, keep_results: keep }), () => openThread(null))}
          />
        ) : null}
      </div>
      <Failure failure={cmd.failure} />
    </>
  );
}

// The same start once more, under a name of its own, at the server's price.
function Again({ dataset, label }: { dataset: string | null; label: string }) {
  const { campaign } = useRun();
  const [name, setName] = useState(`${label.replace(/[^A-Za-z0-9_-]+/g, "-")}-2`);
  const launch = useLaunch<"duplicate">("campaign-again", campaign, openThread);
  const copy = dataset === null ? null : { dataset_name: dataset, roots: [{ label: name, from_: campaign }] };
  return copy === null ? null : (
    <Fold name="Start it once more">
      <Field name="The new one's name" value={name} onCommit={setName} hint="Letters, digits, - and _." />
      <Price ask={copy}>
        {(ready, why) => <Act label="Start it" main off={why} busy={(launch.sending !== null || launch.waiting) && (launch.said ?? "Starting")} failure={launch.failure} onPress={() => ready && void launch.send("duplicate", () => commands["mint-campaign"](copy))} />}
      </Price>
    </Fold>
  );
}
function Price({ ask, children }: { ask: Parameters<typeof namedStartRead>[0]; children: (ready: boolean, why: string | null) => React.ReactNode }) {
  const read = useRead(namedStartRead(ask));
  const preview = readyData(read);
  const refused = preview?.refusal ? refusalText(preview.refusal) : null;
  return (
    <>
      <Reading read={read} what="what it may cost">
        {(p) => (p.costs ? <p>{p.costs}</p> : null)}
      </Reading>
      {children(preview !== null && refused === null, preview === null ? "Working out what it may cost." : refused)}
    </>
  );
}
export const about: BoxDef = { Ask: asks(ASKS.about.ask), Line: AboutLine, Body: AboutBody };
