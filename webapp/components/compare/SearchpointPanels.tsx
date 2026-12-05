import { useMemo } from "react";
import type { Evidence, HierarchyCandidate, SubjectReading } from "@/lib/api/types";
import { CardFrame, DataTable, Empty, ReadState, type Column } from "@/components/ui";
import { cx } from "@/lib/cx";
import { indexLineage, mainLineOf, readingAddress, type LineageIndex } from "@/lib/derivations";
import { campaignAddressOf, cycleAddressOf } from "@/lib/ids";
import { readingPath } from "@/lib/api/reads";
import { shownData } from "@/lib/hooks/useRead";
import { useLineageTree } from "@/lib/state/lineage";
import { seriesVar } from "@/lib/theme";
import { ChannelRestore, ConfigCell, pointKeyOf } from "./config-edit";

function configured(evidence: Evidence): SubjectReading[] {
  return evidence.subjects.filter((s) => s.config !== null);
}

function ConfigPanels({ evidence }: { evidence: Evidence }) {
  const rows = configured(evidence);

  const differs = evidence.config_keys?.differs ?? [];
  const oneSided = evidence.config_keys?.one_sided ?? [];
  const same = evidence.config_keys?.same ?? [];

  const withoutConfig = evidence.subjects.filter((s) => s.config === null);

  if (rows.length === 0) {
    return (
      <Empty>
        None of these searchpoints recorded a configuration. A proposed arm resolves none, and
        nothing here reconstructs one.
      </Empty>
    );
  }

  return (
    <div className="cmp-cfg-wrap">
      {rows.length === 1 && (
        <p className="note-info">
          One searchpoint, so there is nothing to line it up against — this is what it IS. Add a
          second channel to see which keys differ.
        </p>
      )}
      {withoutConfig.length > 0 && (
        <p className="note-info">
          Not in this table: {withoutConfig.map((s) => s.label).join(", ")} — read, but the round
          file at that point records no configuration, so there is nothing to line up.
        </p>
      )}
      <p className="l4-subtle">
        Edit any value to ask what it would have taken. Nothing ran under an edited one, so no
        measurement on that channel carries over — the numbers become <code>?</code> rather than
        being recomputed, and <code>↺</code> puts it back on the record. The two settings that CAN
        be re-read from what was measured are the scoring criterion and the sample subset, and both
        ride the scoring mask beside the chart above.
      </p>
      <DataTable
        ariaLabel="Configuration by searchpoint"
        className="cmp-cfg"
        columns={configColumns(rows, evidence.subjects)}
        groups={[
          {
            key: "differs",
            open: true,
            header: `${differs.length} key${differs.length === 1 ? "" : "s"} set differently`,
            rows: differs.map((name) => ({ name, differing: true })),
          },
          {
            key: "one-sided",
            open: true,
            header: `${oneSided.length} only one of these configures — not a disagreement, a different pipeline`,
            rows: oneSided.map((name) => ({ name, differing: false })),
          },
          {
            key: "same",
            header: `${same.length} identical`,
            rows: same.map((name) => ({ name, differing: false })),
          },
        ].filter((g) => g.rows.length > 0)}
        getRowId={(k) => k.name}
      />
    </div>
  );
}

interface ConfigKey {
  name: string;
  differing: boolean;
}

function configColumns(
  rows: readonly SubjectReading[],
  subjects: readonly SubjectReading[],
): Column<ConfigKey>[] {
  return [
    {
      id: "key",
      label: "key",
      width: "minmax(14ch, 1fr)",
      cell: (k) => (
        <span className={cx("cmp-cfg-key", k.differing && "cmp-cfg-differs")} title={k.name}>
          {k.name}
        </span>
      ),
    },
    ...rows.map(
      (r): Column<ConfigKey> => ({
        id: r.key,
        label: (
          <span className="cmp-cfg-head" title={r.key}>
            <span
              className="cmp-swatch"
              style={{ background: seriesVar(subjects.indexOf(r)) }}
              aria-hidden="true"
            />
            {r.label}
            <ChannelRestore subjectKey={pointKeyOf(r)} />
          </span>
        ),
        width: "minmax(16ch, 22rem)",
        wrap: true,
        cell: (k) => (
          <span className={cx("cmp-cfg-val", k.differing && "cmp-cfg-differs")}>
            <ConfigCell
              name={k.name}
              subjectKey={pointKeyOf(r)}
              label={r.label}
              served={r.config?.[k.name]}
            />
          </span>
        ),
      }),
    ),
  ];
}

interface Spine {
  // The head's cycle address.
  address: string;
  name: string;
  chain: HierarchyCandidate[];
  marked: Map<string, string[]>;
}

// By the campaign the subject's cycle sits in, read at its own address at any depth.
function AncestryPanels({ evidence }: { evidence: Evidence }) {
  const byCampaign = useMemo(() => {
    const out = new Map<string, SubjectReading[]>();
    for (const s of evidence.subjects) {
      const address = campaignAddressOf(readingPath(s));
      if (address !== null) out.set(address, [...(out.get(address) ?? []), s]);
    }
    return [...out.entries()];
  }, [evidence.subjects]);

  if (byCampaign.length === 0) return null;
  return (
    <div className="cmp-spines">
      {byCampaign.map(([address, subjects]) => (
        <CampaignSpines
          key={address}
          address={address}
          subjects={subjects}
          evidence={evidence}
        />
      ))}
    </div>
  );
}

function CampaignSpines({
  address,
  subjects,
  evidence,
}: {
  address: string;
  subjects: readonly SubjectReading[];
  evidence: Evidence;
}) {
  const read = useLineageTree(address, true);
  const root = shownData(read);
  const index = indexLineage(root);

  const spines = useMemo(() => buildSpines(index, subjects), [index, subjects]);

  if (root === null) {
    return (
      <ReadState read={read} subject={`${address}’s lineage`}>
        {() => null}
      </ReadState>
    );
  }
  if (spines.length === 0) {
    return (
      <p className="note-info">
        {root.facts.short_label}: no ancestry to draw — its channels read at points the tree does not
        place.
      </p>
    );
  }

  return (
    <>
      {spines.map((spine) => (
        <div className="cmp-spine" key={spine.chain[0]?.address ?? spine.address}>
          <span className="cmp-spine-name" title={spine.address}>
            {spine.name}
          </span>
          <ol className="cmp-spine-chain">
            {spine.chain.map((node) => {
              const marks = spine.marked.get(node.address) ?? [];
              return (
                <li
                  key={node.address}
                  className={cx("cmp-spine-node", marks.length > 0 && "is-marked")}
                  title={node.label}
                >
                  <span className="cmp-spine-label">{node.label}</span>
                  {marks.map((label) => (
                    <span
                      className="cmp-spine-mark"
                      key={label}
                      style={{
                        background: seriesVar(
                          evidence.subjects.findIndex((s) => s.label === label),
                        ),
                      }}
                    >
                      {label}
                    </span>
                  ))}
                </li>
              );
            })}
          </ol>
        </div>
      ))}
    </>
  );
}

function buildSpines(
  index: LineageIndex,
  subjects: readonly SubjectReading[],
): Spine[] {
  // Each subject's served `main_line`, by address; the longest first, so a prefix joins its spine.
  const lines = subjects
    .flatMap((s) => {
      const head = index.byAddress.get(readingAddress(s));
      if (head?.entry_kind !== "candidate") return [];
      const chain = mainLineOf(index, head).flatMap((step) => (step.kind === "step" ? [step.node] : []));
      return [{ s, head, chain }];
    })
    .sort((a, b) => b.chain.length - a.chain.length);
  const spines: { chain: HierarchyCandidate[]; marked: Map<string, string[]> }[] = [];
  for (const { s, head, chain } of lines) {
    let spine = spines.find((sp) => chain.every((node, i) => sp.chain[i]?.address === node.address));
    if (!spine) {
      spine = { chain, marked: new Map() };
      spines.push(spine);
    }
    spine.marked.set(head.address, [...(spine.marked.get(head.address) ?? []), s.label]);
  }

  // Named by the served nodes its head sits on: the campaign's short label, the cycle's label.
  return spines.map(({ chain, marked }) => {
    const head = chain.at(-1);
    const entry = head ? index.byAddress.get(cycleAddressOf(head.address)) : undefined;
    const cycle = entry?.entry_kind === "cycle" ? entry : null;
    const campaign = cycle?.parent ? index.byAddress.get(cycle.parent) : undefined;
    return {
      address: cycle?.address ?? "",
      name: [
        campaign?.entry_kind === "campaign" ? campaign.facts.short_label : null,
        cycle?.label ?? null,
      ]
        .filter(Boolean)
        .join(" · "),
      chain,
      marked,
    };
  });
}

export function SearchpointCards({ evidence }: { evidence: Evidence }) {
  return (
    <>
      <CardFrame title="How these searchpoints are configured" headingTag="h2">
        <ConfigPanels evidence={evidence} />
      </CardFrame>
      <CardFrame title="How we got here" headingTag="h2">
        <p className="note-lede">
          The parent chain to each point. Two points on one chain share a spine — the shorter one
          is a prefix of the longer, so both are marked on the same line rather than drawn twice.
        </p>
        <AncestryPanels evidence={evidence} />
      </CardFrame>
    </>
  );
}
