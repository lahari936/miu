# The bunny is the entry point

The previous pet click, tray action and shortcut in main.py all opened an 820 × 740 workspace. The website's demo.js keeps an in-memory list separate from this desktop data. These observations come directly from the source at 7fe6306. Following REA's source-repository routing, no binary decompilation was required.

## Reference decisions

- [QuickLog](https://github.com/sigurdeye/QuickLog/blob/main/main.py#L176-L223) demonstrates a floating entry and Escape. Miu focuses the text caret and saves a new draft locally on dismissal.
- [Xpad](https://github.com/hamonikr/xpad/blob/master/src/xpad-pad.c#L541-L608) separates toolbar visibility from writing. Keep three common actions visible and defer tags, exports and scheduling to the workspace.
- [Deskpet](https://github.com/SpacervalLam/Deskpet/blob/main/demo111.py#L600-L638) separates wheel handling from movement. Use Ctrl plus wheel to avoid accidental changes.
- [OpenAI's desktop pet guide](https://learn.chatgpt.com/docs/pets) describes size and reset controls. Use the same settings pattern without copying a character or depending on Codex internals.
- The requested Unflop UI repository was not identifiable. The closest design reference was [Unslop by Damir Sokolovsky](https://github.com/heydamir/unslop/blob/main/skills/unslop/SKILL.md). Miu uses its own icons and artwork, one surface and a single accented save action.

## Interaction

Click the bunny, type, then press Ctrl+Enter or Save. Enter adds a line. Pin keeps the panel ready for another note. Press Escape to return from Settings or Recent, cancel an edit, or tuck the note away. New unsaved text uses a single scratch row in local SQLite. This draft is separate from the saved archive. Escape during editing discards changes to that saved item. Click the recent icon or Ctrl+K to search. The sliders icon or Ctrl+comma opens Settings. Use Reset to return to 128 pixels. Drag the header independently. Right-click the pet for Workspace or Quit.

The design reflects the owner's feedback and direct interaction tests. No profiling or personal feed access. Research was a targeted comparison, not a market census. Native Windows checks cover focus, click, save, sizing and registration. Physical multi-monitor use, screen readers and external dictation still need verification.
