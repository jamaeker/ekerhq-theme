#!/usr/bin/env python3
"""Generate every port from palette.json.

    python3 scripts/build.py          write the files
    python3 scripts/build.py --check  fail if contrast or generated files are off
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PALETTE = json.loads((ROOT / "palette.json").read_text())
THEMES = PALETTE["themes"]
VERSION = PALETTE["version"]


def dumps(data):
    return json.dumps(data, indent=2) + "\n"


def token_colors(theme):
    ui, s = theme["ui"], theme["syntax"]
    rules = [
        (["comment", "punctuation.definition.comment"], s["comment"], "italic"),
        (["keyword", "storage"], s["keyword"], None),
        (["string"], s["string"], None),
        (["constant", "constant.numeric", "variable.language"], s["number"], None),
        (["entity.name.function", "support.function"], s["function"], None),
        (["entity.name.type", "entity.name.class", "support.type", "support.class"], s["type"], None),
        (["entity.name.tag", "support.type.property-name"], s["tag"], None),
        (["entity.other.attribute-name"], s["attribute"], None),
        (["keyword.operator", "punctuation"], ui["textSecondary"], None),
        (["variable"], ui["text"], None),
    ]
    return [
        {"scope": scope, "settings": {"foreground": color, **({"fontStyle": style} if style else {})}}
        for scope, color, style in rules
    ]


def orca_app(mode, theme):
    ui = theme["ui"]
    tokens = {
        "--background": ui["background"],
        "--editor-surface": ui["background"],
        "--card": ui["surface"],
        "--popover": ui["surface"],
        "--sidebar": ui["surface"],
        "--muted": ui["surface"],
        "--secondary": ui["raised"],
        "--accent": ui["raised"],
        "--border": ui["border"],
        "--sidebar-border": ui["border"],
        "--input": ui["borderStrong"],
        "--primary": ui["accent"],
        "--ring": ui["accent"],
        "--foreground": ui["text"],
        "--card-foreground": ui["text"],
        "--popover-foreground": ui["text"],
        "--accent-foreground": ui["text"],
        "--sidebar-foreground": ui["text"],
        "--secondary-foreground": ui["textSecondary"],
        "--muted-foreground": ui["textMuted"],
        "--primary-foreground": ui["onAccent"],
    }
    return dumps({"schemaVersion": 1, "base": mode, "tokens": tokens, "tokenColors": token_colors(theme)})


def orca_terminal(mode, theme):
    ui = theme["ui"]
    terminal = {"background": ui["background"], "foreground": ui["text"], "cursor": ui["accent"], **theme["ansi"]}
    return dumps({"schemaVersion": 1, "mode": mode, "terminal": terminal})


def orca_manifest():
    def entries(folder):
        return [
            {"id": f"ekerhq-{mode}", "title": f"EkerHQ {t['label']}", "path": f"{folder}/{mode}.json"}
            for mode, t in THEMES.items()
        ]

    return dumps({
        "manifestVersion": 2,
        "id": "ekerhq-theme",
        "name": "EkerHQ Theme",
        "version": VERSION,
        "description": "A calm dark and light palette with checked text contrast.",
        "license": "MIT",
        "engines": {"orca": ">=1.4.246"},
        "execution": "data",
        "contributes": {"themes": entries("themes"), "terminalThemes": entries("terminal")},
    })


def ghostty(theme):
    ui = theme["ui"]
    lines = [
        f"background = {ui['background']}",
        f"foreground = {ui['text']}",
        f"cursor-color = {ui['accent']}",
        f"selection-background = {ui['selection']}",
        f"selection-foreground = {ui['text']}",
    ]
    lines += [f"palette = {i}={color}" for i, color in enumerate(theme["ansi"].values())]
    return "\n".join(lines) + "\n"


def vscode_theme(mode, theme):
    ui = theme["ui"]
    colors = {
        "foreground": ui["text"],
        "focusBorder": ui["accent"],
        "descriptionForeground": ui["textMuted"],
        "editor.background": ui["background"],
        "editor.foreground": ui["text"],
        "editor.selectionBackground": ui["selection"],
        "editorCursor.foreground": ui["accent"],
        "editorLineNumber.foreground": ui["textMuted"],
        "editorWidget.background": ui["surface"],
        "sideBar.background": ui["surface"],
        "sideBar.border": ui["border"],
        "activityBar.background": ui["surface"],
        "activityBar.foreground": ui["text"],
        "statusBar.background": ui["surface"],
        "statusBar.foreground": ui["textSecondary"],
        "titleBar.activeBackground": ui["surface"],
        "titleBar.activeForeground": ui["text"],
        "tab.activeBackground": ui["background"],
        "tab.inactiveBackground": ui["surface"],
        "tab.inactiveForeground": ui["textMuted"],
        "panel.border": ui["border"],
        "input.background": ui["surface"],
        "input.border": ui["borderStrong"],
        "list.activeSelectionBackground": ui["raised"],
        "list.activeSelectionForeground": ui["text"],
        "list.hoverBackground": ui["raised"],
        "button.background": ui["accent"],
        "button.foreground": ui["onAccent"],
        "terminal.background": ui["background"],
        "terminal.foreground": ui["text"],
    }
    for name, color in theme["ansi"].items():
        colors["terminal.ansi" + name[0].upper() + name[1:]] = color
    return dumps({"name": f"EkerHQ {theme['label']}", "type": mode, "colors": colors, "tokenColors": token_colors(theme)})


def vscode_manifest():
    return dumps({
        "name": "ekerhq-theme",
        "displayName": "EkerHQ Theme",
        "description": "A calm dark and light palette with checked text contrast.",
        "version": VERSION,
        "publisher": "jamaeker",
        "license": "MIT",
        "engines": {"vscode": "^1.80.0"},
        "categories": ["Themes"],
        "contributes": {"themes": [
            {
                "label": f"EkerHQ {t['label']}",
                "uiTheme": "vs-dark" if mode == "dark" else "vs",
                "path": f"./themes/ekerhq-{mode}.json",
            }
            for mode, t in THEMES.items()
        ]},
    })


def css():
    def kebab(name):
        return "".join("-" + c.lower() if c.isupper() else c for c in name)

    def block(selector, mode):
        t = THEMES[mode]
        rows = [f"  color-scheme: {mode};"]
        for prefix, group in (("", t["ui"]), ("syntax-", t["syntax"]), ("ansi-", t["ansi"])):
            rows += [f"  --ekerhq-{prefix}{kebab(k)}: {v};" for k, v in group.items()]
        return f"{selector} {{\n" + "\n".join(rows) + "\n}\n"

    auto = block(':root:not([data-theme="dark"])', "light")
    auto = "".join("  " + line + "\n" for line in auto.splitlines())
    return "\n".join([
        block(":root", "dark"),
        "@media (prefers-color-scheme: light) {\n" + auto + "}\n",
        block(':root[data-theme="light"]', "light"),
    ])


def preview():
    width, half = 960, 480
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="360" viewBox="0 0 {width} 360" '
           'font-family="Menlo, Consolas, monospace" font-size="14">']
    for index, (mode, t) in enumerate(THEMES.items()):
        ui, s, x = t["ui"], t["syntax"], index * half
        out.append(f'<rect x="{x}" width="{half}" height="360" fill="{ui["background"]}"/>')
        out.append(f'<text x="{x + 24}" y="36" fill="{ui["text"]}" font-size="18" font-weight="bold">EkerHQ {t["label"]}</text>')
        out.append(f'<text x="{x + 24}" y="60" fill="{ui["textMuted"]}">background {ui["background"]}</text>')
        out.append(f'<rect x="{x + 16}" y="78" width="{half - 32}" height="150" rx="10" fill="{ui["surface"]}" stroke="{ui["border"]}"/>')
        code = [
            [("// Settings for the reader", "comment")],
            [("function ", "keyword"), ("greet", "function"), ("(name: ", None), ("string", "type"), (") {", None)],
            [("  const ", "keyword"), ("size = ", None), ("18", "number")],
            [("  return ", "keyword"), ('"Hello, "', "string"), (" + name", None)],
            [("}", None)],
        ]
        for row, parts in enumerate(code):
            spans = "".join(f'<tspan fill="{s[k] if k else ui["text"]}">{text}</tspan>' for text, k in parts)
            out.append(f'<text x="{x + 32}" y="{108 + row * 26}" xml:space="preserve">{spans}</text>')
        for i, color in enumerate(t["ansi"].values()):
            out.append(f'<rect x="{x + 24 + (i % 8) * 54}" y="{248 + (i // 8) * 36}" width="46" height="28" rx="6" fill="{color}"/>')
        out.append(f'<rect x="{x + 24}" y="320" width="96" height="28" rx="8" fill="{ui["accent"]}"/>')
        out.append(f'<text x="{x + 46}" y="339" fill="{ui["onAccent"]}">Button</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


TYPORA = """/* EkerHQ @Label for Typora. Generated from palette.json by scripts/build.py. */
:root {
  color-scheme: @mode;
  --bg-color: @background;
  --side-bar-bg-color: @surface;
  --text-color: @text;
  --control-text-color: @textMuted;
  --control-text-hover-color: @text;
  --meta-content-color: @textMuted;
  --primary-color: @accent;
  --primary-btn-border-color: @accent;
  --primary-btn-text-color: @onAccent;
  --select-text-bg-color: @selection;
  --select-text-font-color: @text;
  --item-hover-bg-color: @raised;
  --item-hover-text-color: @text;
  --active-file-bg-color: @raised;
  --active-file-text-color: @text;
  --active-file-border-color: @accent;
  --search-select-bg-color: @accent;
  --search-select-text-color: @onAccent;
  --rawblock-edit-panel-bd: @surface;
  --window-border: 1px solid @border;
}

html { font-size: 17px; }
html, body { background: var(--bg-color); color: var(--text-color); }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Helvetica Neue", Arial, sans-serif;
  line-height: 1.7;
}
#write { max-width: 860px; margin: 0 auto; padding: 30px 30px 100px; caret-color: @accent; }
::selection, *.in-text-selection { background: @selection; color: @text; }

h1, h2, h3, h4, h5, h6 { color: @text; font-weight: 700; line-height: 1.3; margin: 1.4em 0 0.6em; }
h1 { font-size: 2em; padding-bottom: 0.3em; border-bottom: 1px solid @border; }
h2 { font-size: 1.55em; padding-bottom: 0.25em; border-bottom: 1px solid @border; }
h3 { font-size: 1.3em; }
h4 { font-size: 1.12em; }
h5 { font-size: 1em; }
h6 { font-size: 1em; }
h1 { color: @keyword; }
h2 { color: @function; }
h3 { color: @tag; }
h4 { color: @string; }
h5 { color: @type; }
h6 { color: @number; }
p, ul, ol, blockquote, table, pre.md-fences { margin: 0.9em 0; }
ul, ol { padding-left: 1.8em; }
a { color: @accent; text-decoration: underline; }
strong { color: @number; }
em { color: @keyword; }
h1 strong, h2 strong, h3 strong, h4 strong, h5 strong, h6 strong,
h1 em, h2 em, h3 em, h4 em, h5 em, h6 em { color: inherit; }
hr { height: 2px; border: 0; background: @border; margin: 1.8em 0; }
mark { background: @selection; color: @text; padding: 0 0.2em; border-radius: 3px; }
blockquote { border-left: 4px solid @accent; padding: 0.1em 1em; color: @attribute; }

table { border-collapse: collapse; width: 100%; }
th, td { border: 1px solid @borderStrong; padding: 6px 12px; }
th { background: @surface; font-weight: 700; }

code, tt, kbd { font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace; font-size: 0.9em; }
code, tt {
  background: @surface; color: @string;
  border: 1px solid @border; border-radius: 4px; padding: 1px 5px;
  -webkit-box-decoration-break: clone; box-decoration-break: clone;
}
kbd { background: @surface; border: 1px solid @borderStrong; border-radius: 4px; padding: 2px 6px; }
pre.md-fences {
  background: @codeBackground; border: 1px solid @borderStrong; border-radius: 8px; padding: 12px 14px;
}
pre.md-meta-block, .md-rawblock, .md-math-block { color: @textMuted; }
sup.md-footnote { background: @raised; color: @textSecondary; }
.md-meta, .md-comment { color: @textMuted; }
.md-task-list-item > input { accent-color: @accent; }

/* Code blocks */
.cm-s-inner.CodeMirror, .cm-s-inner .CodeMirror-gutters { background: transparent; color: @text; border: 0; }
.cm-s-inner .CodeMirror-linenumber { color: @textMuted; }
.cm-s-inner div.CodeMirror-cursor { border-left: 2px solid @accent; }
.cm-s-inner .CodeMirror-selected, .cm-s-inner .CodeMirror-selectedtext { background: @selection; }
.cm-s-inner .cm-comment { color: @comment; font-style: italic; }
.cm-s-inner .cm-keyword { color: @keyword; }
.cm-s-inner .cm-string, .cm-s-inner .cm-string-2 { color: @string; }
.cm-s-inner .cm-number, .cm-s-inner .cm-atom { color: @number; }
.cm-s-inner .cm-def { color: @function; }
.cm-s-inner .cm-variable-2, .cm-s-inner .cm-variable { color: @text; }
.cm-s-inner .cm-variable-3, .cm-s-inner .cm-type, .cm-s-inner .cm-builtin { color: @type; }
.cm-s-inner .cm-property, .cm-s-inner .cm-tag { color: @tag; }
.cm-s-inner .cm-attribute, .cm-s-inner .cm-qualifier { color: @attribute; }
.cm-s-inner .cm-operator, .cm-s-inner .cm-bracket, .cm-s-inner .cm-meta { color: @textSecondary; }
.cm-s-inner .cm-header { color: @function; }
.cm-s-inner .cm-link { color: @attribute; }
.cm-s-inner .cm-positive { color: @string; }
.cm-s-inner .cm-negative { color: @keyword; }

/* Source code mode */
#typora-source, .cm-s-typora-default.CodeMirror { background: @background; color: @text; }
.cm-s-typora-default div.CodeMirror-cursor { border-left: 2px solid @accent; }
.cm-s-typora-default .cm-header-1 { color: @keyword; }
.cm-s-typora-default .cm-header-2 { color: @function; }
.cm-s-typora-default .cm-header-3 { color: @tag; }
.cm-s-typora-default .cm-header-4 { color: @string; }
.cm-s-typora-default .cm-header-5 { color: @type; }
.cm-s-typora-default .cm-header-6 { color: @number; }
.cm-s-typora-default .cm-comment, .cm-s-typora-default .cm-code { color: @string; }
.cm-s-typora-default .cm-strong { color: @number; }
.cm-s-typora-default .cm-em { color: @keyword; }
.cm-s-typora-default .cm-quote { color: @attribute; }
.cm-s-typora-default .cm-string { color: @string; }
.cm-s-typora-default .cm-link, .cm-s-typora-default .cm-url { color: @attribute; }
.cm-s-typora-default .cm-tag, .cm-s-typora-default .cm-property { color: @tag; }
.cm-s-typora-default .cm-atom, .cm-s-typora-default .cm-number { color: @number; }
.cm-s-typora-default .CodeMirror-selected, .cm-s-typora-default .CodeMirror-selectedtext { background: @selection; }

/* Sidebar, footer and dialogs */
#typora-sidebar { background: @surface; border-right: 1px solid @border; }
footer.ty-footer { background: @background; border-color: @border; color: @textMuted; }
#typora-quick-open, #typora-quick-open input, .auto-suggest-container, .dropdown-menu,
.modal-content, div.code-tooltip, div.code-tooltip-content, .md-hover-tip .md-arrow:after {
  background: @surface; color: @text; border-color: @borderStrong;
}
.typora-quick-open-item.active, .typora-quick-open-item:hover { background: @raised; color: @text; }
input, select, textarea { background: @surface; color: @text; border-color: @borderStrong; }
.btn-primary { background: @accent; border-color: @accent; color: @onAccent; }
"""


def typora(mode, theme):
    ui = theme["ui"]
    # Syntax colors are only checked against surfaces at least as contrasting as the background.
    code_background = ui["surface"] if mode == "light" else ui["background"]
    values = {**ui, **theme["syntax"], "mode": mode, "Label": theme["label"], "codeBackground": code_background}
    return re.sub(r"@([A-Za-z]+)", lambda m: values.get(m[1], m[0]), TYPORA)


def outputs():
    files = {
        "orca-plugin.json": orca_manifest(),
        "vscode/package.json": vscode_manifest(),
        "css/ekerhq.css": css(),
        "preview.svg": preview(),
    }
    for mode, theme in THEMES.items():
        files[f"themes/{mode}.json"] = orca_app(mode, theme)
        files[f"terminal/{mode}.json"] = orca_terminal(mode, theme)
        files[f"typora/ekerhq-{mode}.css"] = typora(mode, theme)
        files[f"ghostty/ekerhq-{mode}"] = ghostty(theme)
        files[f"vscode/themes/ekerhq-{mode}.json"] = vscode_theme(mode, theme)
    return files


def luminance(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def contrast_failures():
    failures = []
    for mode, t in THEMES.items():
        ui, bg = t["ui"], t["ui"]["background"]
        pairs = [(f"{k} on {s}", ui[k], ui[s])
                 for k in ("text", "textSecondary", "textMuted")
                 for s in ("background", "surface", "raised")]
        pairs.append(("onAccent on accent", ui["onAccent"], ui["accent"]))
        pairs += [(f"syntax {k}", v, bg) for k, v in t["syntax"].items()]
        # ANSI black on the dark background is a fill color, not text.
        pairs += [(f"ansi {k}", v, bg) for k, v in t["ansi"].items() if not (mode == "dark" and k == "black")]
        failures += [f"{mode}: {name} {contrast(a, b):.2f}" for name, a, b in pairs if contrast(a, b) < 4.5]
    return failures


def main():
    files = outputs()
    if "--check" in sys.argv:
        stale = [p for p, text in files.items() if not (ROOT / p).exists() or (ROOT / p).read_text() != text]
        problems = contrast_failures() + [f"stale: {p}" for p in stale]
        print("\n".join(problems) or "ok: contrast >= 4.5:1 and generated files up to date")
        sys.exit(1 if problems else 0)
    for path, text in files.items():
        target = ROOT / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    print(f"wrote {len(files)} files")


if __name__ == "__main__":
    main()
