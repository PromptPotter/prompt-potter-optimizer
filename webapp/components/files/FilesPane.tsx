import { Pane } from "@/components/ui";
import { useViewed } from "@/lib/state/workspace";
import { FileTree, useFilePick } from "./FileTree";
import { FileViewer } from "./FileViewer";

// The viewed cycle's record as a tree; the picked file reads in the detail.
export function FilesPane() {
  const root = useViewed()?.root ?? null;
  const [selected, setSelected] = useFilePick();
  const detail = root !== null && selected !== null ? {
    subject: selected,
    label: `${selected.scope}: ${selected.path}`,
    onClose: () => setSelected(null),
    children: <FileViewer address={root} selected={selected} />,
  } : null;
  return (
    <Pane detail={detail}>
      <div className="tree-pane box-full">
        <FileTree />
      </div>
    </Pane>
  );
}
