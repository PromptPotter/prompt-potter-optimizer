import { cellsRead } from "../api/reads";
import type { CellStatus, CellsResponse, HardSamplesScope } from "@/lib/api/types";
import type { ReadResult } from "../read-cache";
import { setViewState, useViewState, type SubjectView } from "../state/view-state";
import { useMomentAt, useViewed } from "@/lib/state/workspace";
import { tagValue } from "@/lib/derivations";
import { useCycleAt } from "@/lib/state/lineage";
import { useRead } from "./useRead";

// IDENTITY only: an unset field is the viewed unit's or the roster's scope.
export interface CellsPreset {
  address?: string;
  candidateId?: string | undefined;
  round?: number;
  scope?: HardSamplesScope;
}

interface Cells {
  // The dataset its own cycle measured, never the viewed one's where the preset names another.
  datasetName: string | null;
  // `CellRow.candidate` joins `CellCandidate.key`. Served chronologically; bucket, never re-sort.
  // Answered null where its cells are not there or not the reader's. Consumers MUST render its failure: an empty roster
  // and a broken read spell the rows the same way.
  read: ReadResult<CellsResponse | null>;
  // The roster's controls on its cycle. `rankedBy` moves on click, while every LABEL names the served
  // `order` until the rows land; the optimizer's picker runs on the dataset scope regardless of `scope`.
  view: SubjectView["cells"];
  setView: (view: SubjectView["cells"]) => void;
}

// The address of the cycle a preset's cells are read on: what their view is kept under.
export function useCellsSubject(preset: CellsPreset | null): string | null {
  const viewed = useViewed()?.address ?? null;
  return preset?.address ?? viewed;
}

// Every list of measured cells reads here: `useCells({})` is the viewed unit's roster, and a pane
// naming the same preset shares its read.
export function useCells(preset: CellsPreset | null, status?: CellStatus): Cells {
  const subject = useCellsSubject(preset);
  const datasetName = tagValue(useCycleAt(subject), "dataset");
  const view = useViewState(subject, "cells");
  const { scope, rankedBy } = view;
  const at = useMomentAt(subject);
  const read = useRead(
    preset !== null && subject && datasetName
      ? cellsRead(
          datasetName,
          subject,
          preset.scope ?? scope,
          rankedBy,
          { candidateId: preset.candidateId, round: preset.round, status },
          at,
        )
      : null,
  );
  return { datasetName, read, view, setView: (cells) => setViewState(subject, { cells }) };
}
