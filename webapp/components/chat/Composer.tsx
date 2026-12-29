import { useRef, useState, type ReactNode } from "react";
import { Icon, IconAttach } from "@/components/ui";
import { cx } from "@/lib/cx";

export function Composer({
  value,
  onChange,
  onSubmit,
  canSend,
  placeholder,
  onFiles,
  accept,
  attachLabel,
  attachDisabled,
  tools,
  under,
}: {
  value: string;
  onChange: (v: string) => void;
  onSubmit: () => void;
  canSend: boolean;
  // Must fit ONE line beside attach and send at 390px.
  placeholder: string;
  onFiles: (files: File[], folder?: boolean) => void;
  accept: string;
  attachLabel: string;
  attachDisabled: boolean;
  tools?: ReactNode;
  under?: ReactNode;
}) {
  const [dragging, setDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  return (
    <div
      className={cx("chat-input-row", dragging && "is-dragover")}
      // A disabled attach refuses a drop too: the browser's own drop would open the file instead.
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(!attachDisabled);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        const files = [...e.dataTransfer.files];
        const folder = [...e.dataTransfer.items].some((item) => item.webkitGetAsEntry()?.isDirectory);
        if (files.length > 0 && !attachDisabled) onFiles(files, folder);
      }}
    >
      <input
        ref={fileInputRef}
        type="file"
        hidden
        multiple
        accept={accept}
        onChange={(e) => {
          const files = [...(e.target.files ?? [])];
          if (files.length > 0) onFiles(files);
          e.target.value = "";
        }}
      />
      <button
        className="chat-attach"
        type="button"
        title={attachLabel}
        aria-label={attachLabel}
        disabled={attachDisabled}
        onClick={() => fileInputRef.current?.click()}
      >
        <IconAttach />
      </button>
      <div className="chat-field">
        <textarea
          className="chat-input"
          placeholder={placeholder}
          rows={1}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={(e) => {
            if (canSend && value.trim() && e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              onSubmit();
            }
          }}
          disabled={!canSend}
          aria-label="Chat input"
        />
        {tools}
      </div>
      <button
        className="chat-send"
        type="button"
        aria-label="Send"
        disabled={!canSend || !value.trim()}
        onClick={onSubmit}
      >
        <Icon size={18} strokeWidth={2}>
          <path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7z" />
        </Icon>
      </button>
      {under}
    </div>
  );
}
