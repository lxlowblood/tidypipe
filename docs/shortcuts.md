# Pipe keyboard shortcut

RStudio inserts `%>%` with **Ctrl+Shift+M** (Cmd+Shift+M on macOS). These snippets give you the same keys for ` >> ` in Python editors.

## VS Code (files and notebooks)

Command Palette → **Preferences: Open Keyboard Shortcuts (JSON)**, then add:

```json
{
  "key": "ctrl+shift+m",
  "mac": "cmd+shift+m",
  "command": "editor.action.insertSnippet",
  "when": "editorTextFocus && editorLangId == 'python'",
  "args": { "snippet": " >> " }
}
```

This overrides the default "Toggle Problems panel" binding only while you type in a Python editor or notebook cell.

## JupyterLab 4

Settings → **Settings Editor** → **Keyboard Shortcuts** → JSON editor, then add to `shortcuts`:

```json
{
  "command": "notebook:replace-selection",
  "selector": ".jp-Notebook",
  "keys": ["Ctrl Shift M"],
  "args": { "text": " >> " }
},
{
  "command": "fileeditor:replace-selection",
  "selector": ".jp-FileEditor",
  "keys": ["Ctrl Shift M"],
  "args": { "text": " >> " }
}
```

Use `Accel Shift M` instead of `Ctrl Shift M` on macOS.

## PyCharm / IntelliJ

1. Settings → Editor → **Live Templates** → `+` → Live Template.
2. Abbreviation `pp`, template text ` >> `, applicable in Python.
3. Type `pp` then Tab.

For a true keystroke: Edit → Macros → Start Recording, type ` >> `, stop, name it, then bind it to Ctrl+Shift+M in Settings → Keymap → Macros.
