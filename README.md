# EkerHQ theme

A calm dark and light color palette for reading and writing code. [Léelo en español](README.es.md).

![EkerHQ dark and light preview](preview.svg)

I built it for my own app and kept it because it is comfortable for me, and I have vision problems.
That is one person's experience, not a medical claim: eyes differ, and some people need far more
contrast than this.

## Contrast

Lowest WCAG contrast ratio against the background. WCAG AA asks 4.5:1 for normal text.

| | Dark | Light |
|---|---|---|
| Body text | 10.2 | 12.0 |
| Muted text | 6.8 | 5.4 |
| Syntax colors (lowest) | 4.5 | 4.5 |
| Terminal ANSI colors (lowest) | 4.6 | 4.5 |
| Button text | 5.1 | 6.3 |

One exception: ANSI `black` in the dark theme is a fill color and is not meant for text.
Color blindness has not been tested.

## Install

### Orca

```sh
orca plugin install jamaeker/ekerhq-theme   # or a path to a local clone
```

Then pick the theme in Settings (appearance for the app, terminal for the terminal).

### Ghostty

```sh
mkdir -p ~/.config/ghostty/themes && cp ghostty/ekerhq-* ~/.config/ghostty/themes/
```

Add to your Ghostty config:

```
theme = light:ekerhq-light,dark:ekerhq-dark
```

### VS Code

```sh
cp -R vscode ~/.vscode/extensions/jamaeker.ekerhq-theme-0.1.0
```

Restart VS Code and choose **EkerHQ Dark** or **EkerHQ Light** with *Preferences: Color Theme*.

### Typora

In Typora, open *Settings > Appearance > Open Theme Folder*, copy both files from `typora/` there and
restart Typora. Then choose **Ekerhq Dark** or **Ekerhq Light** in the *Themes* menu.

### Rex

```sh
mkdir -p ~/.config/rex/themes && cp rex/* ~/.config/rex/themes/
```

Then pick the theme in Rex.

### Zed

```sh
mkdir -p ~/.config/zed/themes && cp zed/ekerhq.json ~/.config/zed/themes/
```

Choose **EkerHQ Dark** or **EkerHQ Light** with *theme selector: toggle*.

### Neovim

The palette overrides [catppuccin/nvim](https://github.com/catppuccin/nvim). Copy
`nvim/ekerhq_palette.lua` to `~/.config/nvim/lua/` and set:

```lua
require("catppuccin").setup({ color_overrides = require("ekerhq_palette") })
vim.cmd.colorscheme("catppuccin-frappe") -- or "catppuccin-latte" for light
```

### CSS

Include [`css/ekerhq.css`](css/ekerhq.css) and use the variables, such as
`var(--ekerhq-background)` and `var(--ekerhq-text)`. It follows the system setting;
`data-theme="dark"` or `data-theme="light"` on the root element overrides it.

## Change a color

[`palette.json`](palette.json) is the only source. Every other color file is generated:

```sh
python3 scripts/build.py          # regenerate
python3 scripts/build.py --check  # verify contrast and that nothing is stale
```

## Credits and license

MIT, see [LICENSE](LICENSE). The dark accents come from
[Catppuccin Frappé](https://github.com/catppuccin/catppuccin) and many light accents from the
[Tailwind CSS](https://github.com/tailwindlabs/tailwindcss) palette, both MIT.
See [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
