import { Pane } from "@/components/ui";
import { useViewed } from "@/lib/state/workspace";
import { FileTree, useFilePick } from "./FileTree";
import { FileViewer } from "./FileViewer";

// The viewed cycle's record as a tree; the picked file reads in the detail.
export function FilesPane() {
  const viewed = useViewed();
  const [selected, setSelected] = useFilePick();
  const detail = viewed && selected && {
    label: `${selected.scope}: ${selected.path}`,
    onClose: () => setSelected(null),
    children: <FileViewer path={[viewed.root]} selected={selected} />,
  };
  return (
    <Pane detail={detail}>
      <div className="tree-pane box-full">
        <FileTree />
      </div>
    </Pane>
  );
}
