import { useRef, useState, type ComponentProps } from "react";
import { PromptFieldsEditor, type PromptFieldsHandle } from "./PromptFieldsEditor";
import { SnippetLibrary } from "./SnippetLibrary";

type Props = Omit<ComponentProps<typeof PromptFieldsEditor>, "ref" | "target" | "onTarget">;

// One node's prompt under the hand, the library of proven phrases beside it: a tap lands one in the field last opened.
export function PromptWithLibrary(props: Props) {
  const [opened, setField] = useState<string | null>(null);
  // The field last opened while the node still has it, else its first: a field gone takes nothing.
  const field = opened !== null && props.fields.includes(opened) ? opened : (props.fields[0] ?? null);
  const editor = useRef<PromptFieldsHandle>(null);
  return (
    // Stacked on a phone; side by side on a wide screen, the library beside the prompt it feeds.
    <div className="prompt-lib">
      <PromptFieldsEditor
        {...props}
        ref={editor}
        target={field}
        onTarget={setField}
      />
      {field === null ? null : (
        <SnippetLibrary
          field={field}
          onPick={(s) => editor.current?.insert(field, s.text)}
        />
      )}
    </div>
  );
}
