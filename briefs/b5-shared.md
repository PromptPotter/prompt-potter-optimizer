# b5-shared: batch 5 deletes layers (binds every `b5-*` brief)

**BASE.** Each brief names its own BASE. Run `common.md`'s ancestor check against it and report it, then read
`git log -8 700a462b9a8bf573163c891aac6033dbf02cb22b` first.

**The done rule (operator, 11-29).** A chain is done when two things hold:
- the old code it names is at 0, by def;
- its files are at the size its brief names.

Rows do not measure it: close what the collapse closes, file what you see, and never count rows.
- **Account for every deleted def's lines.** A new def, module, field, protocol or record that absorbs them is a
  relocation, and a relocation fails the brief. Name any growth and why it is the end-state shape.
- **Check every claim before you push.** Each number and row a commit message names must be true of the tree. An
  audit of the last 16 landings found ten that overclaimed.

**The rest of `wr2-shared.md` binds you as written:**
- the data rules;
- equals-main against your BASE over every leg, with `--digests` run on its own (it prints and exits);
- the report's extra items.

Its done rule and its "Running together" table do not bind you. Each brief names any file it shares, by def.
