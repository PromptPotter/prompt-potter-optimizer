import { Pane } from "@/components/ui";
import { useViewed } from "@/lib/state/workspace";
import { FileTree, useFilePick } from "./FileTree";
import { FileViewer } from "./FileViewer";

// The viewed cycle's record as a tree, an inner run's its own; the picked file reads in the detail.
export function FilesPane() {
  const address = useViewed()?.address ?? null;
  const [selected, setSelected] = useFilePick();
  const detail = address !== null && selected !== null ? {
    subject: selected,
    label: `${selected.scope}: ${selected.path}`,
    onClose: () => setSelected(null),
    children: <FileViewer address={address} selected={selected} />,
  } : null;
  return (
    <Pane detail={detail}>
      <div className="tree-pane box-full">
        <FileTree />
      </div>
    </Pane>
  );
}
