import { Button, Pane } from "@/components/ui";
import { useViewed } from "@/lib/state/workspace";
import { FileTree, useFilePick } from "./FileTree";
import { FileViewer } from "./FileViewer";

// The viewed cycle's record as a tree; the picked file reads under it.
export function FilesPane() {
  const root = useViewed()?.root ?? null;
  const [selected, setSelected] = useFilePick();
  return (
    <Pane>
      <div className="tree-pane">
        <FileTree />
      </div>
      {root !== null && selected !== null && (
        <section className="file-open" aria-label={selected.path}>
          <header className="better-head">
            <h3>{selected.path}</h3>
            <Button variant="ghost" onClick={() => setSelected(null)}>Close the file</Button>
          </header>
          <FileViewer address={root} selected={selected} />
        </section>
      )}
    </Pane>
  );
}
