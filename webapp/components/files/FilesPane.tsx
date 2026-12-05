import { Pane } from "@/components/ui";
import { useViewed } from "@/lib/state/workspace";
import { FileTree, useFilePick } from "./FileTree";
import { FileViewer } from "./FileViewer";

// The root cycle's record as a tree; the picked file reads in the detail.
export function FilesPane() {
  const viewed = useViewed();
  const campaignId = viewed?.root.campaignId ?? null;
  const cycleId = viewed?.root.cycleId ?? null;
  const [selected, setSelected] = useFilePick();
  const detail = selected && {
    label: `${selected.scope}: ${selected.path}`,
    onClose: () => setSelected(null),
    children: <FileViewer campaignId={campaignId} cycleId={cycleId} selected={selected} />,
  };
  return (
    <Pane detail={detail}>
      <div className="tree-pane box-full" role="navigation" aria-label="Files">
        <FileTree campaignId={campaignId} cycleId={cycleId} />
      </div>
    </Pane>
  );
}
