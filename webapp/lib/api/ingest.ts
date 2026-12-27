import { commands } from "./commands";
import type { DraftCampaignWire } from "@/lib/api/types";

// A JSON body carries bytes base64 (`draft_edit.py::UploadedFile`).
async function uploaded(file: File): Promise<{ filename: string; blob: string }> {
  const bytes = new Uint8Array(await file.arrayBuffer());
  let binary = "";
  for (let i = 0; i < bytes.length; i += 0x8000)
    binary += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return { filename: file.name, blob: btoa(binary) };
}
export async function postUploadAnswerTerms(
  draftId: string,
  file: File,
): Promise<DraftCampaignWire> {
  return commands["edit-draft-campaign"]({
    draft_id: draftId,
    patch: { answer_terms_file: await uploaded(file) },
  });
}
export async function postFilesBeside(draftId: string, files: File[]): Promise<DraftCampaignWire> {
  return commands["edit-draft-campaign"]({
    draft_id: draftId,
    patch: { files: await Promise.all(files.map(uploaded)) },
  });
}
export function postBuildAnswerTermsFromColumn(
  draftId: string,
  column: string,
): Promise<DraftCampaignWire> {
  return commands["edit-draft-campaign"]({
    draft_id: draftId,
    patch: { answer_terms_column: column },
  });
}
// Opens a draft from the dataset's CURRENT config; no campaign exists until `start-checkin`.
export function postDraftFromDataset(name: string): Promise<DraftCampaignWire> {
  return commands["open-dataset-draft"]({ dataset_name: name });
}
// Unlike `postDraftFromDataset`, reproduces the origin's prompt verbatim.
export function postDraftFromOrigin(originId: string): Promise<DraftCampaignWire> {
  return commands["open-origin-draft"]({ origin_id: originId });
}
