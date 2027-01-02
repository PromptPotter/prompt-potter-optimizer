import { Pane } from "@/components/ui";
import { useViewed } from "@/lib/state/workspace";
import { FileTree, useFilePick } from "./FileTree";
import { FileViewer } from "./FileViewer";

// The viewed cycle's record as a tree, an inner run's its own, and beside it the file picked in it.
export function FilesPane() {
  const address = useViewed()?.address ?? null;
  const [selected, setSelected] = useFilePick();
  return (
    <Pane
      name={
        selected && (
          <>
            <button type="button" className="quiet-btn" onClick={() => setSelected(null)}>
              Files ›
            </button>{" "}
            {selected.path}
          </>
        )
      }
    >
      <div className="tree-pane box-full">
        <FileTree />
      </div>
      {address !== null && selected !== null && <FileViewer address={address} selected={selected} />}
    </Pane>
  );
}
