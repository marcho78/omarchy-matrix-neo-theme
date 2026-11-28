# Matrix Neo

A full Matrix theme for [omalauncher](https://github.com/SimonSchubert/omalauncher), the Android launcher with Arch
Linux inside: green phosphor on black, digital rain, and the whole phone in it.

<p>
  <img src="docs/the-choice.jpg" width="270" alt="Swipe down: the red pill or the blue pill">
  <img src="docs/home.jpg" width="270" alt="Home: the time built out of the rain, an agent falling, the FASTFETCH window and the dock">
</p>

## What's in it

- **Home face**: live rain with the time built out of the rain's own cells, decoding each time home comes back. A
  top bar with real workspaces: **1 NEO** (clock, date, an operator typing live news, a FASTFETCH window), **2 BTOP**
  (cpu graph, memory, disk, network, power, the busiest processes), **3 SIGNAL** (what's playing, notifications, the
  next alarm), **4 HUNT** (the game, full screen), **5 OPERATOR** (chat with ECHO, see below). A dock of your most
  used apps. Tap the rain for a ripple.
- **Agent hunt**: red code falling is an agent. Tap it to purge it: a hunt starts (3 lives, combos, a kept best
  score). A x5 combo drops into bullet time. Agents and glitches also come on their own.
- **Drawer** (swipe up): the launcher's own drawer, search and menus included, in a bracketed APPS window over slow
  rain; app names decode out of the code as it opens.
- **THE CHOICE** (swipe down): two gel pills floating in the dark, ray traced, the code streaming in their gloss.
  Red: the camera dives into it, down a rabbit hole of code, a white flash, the real world, and back. Blue: the
  story ends. With sound.
- **Key bar and strip**: square green-outlined keys over the keyboard in terminals, the recent apps as a dock.
- **Theme**: the palette (`colors.toml`), a wallpaper of rain falling onto a grid of light, Share Tech Mono in the
  terminals.

Everything animates on the GPU; the face and THE CHOICE were measured at 60 fps on a phone.

## Install

Inside omalauncher's Linux (open a terminal on the launcher):

```sh
git clone https://github.com/marcho78/omarchy-matrix-neo-theme ~/matrix-neo
cd ~/matrix-neo
./install.sh
```

It backs up your terminal key bar and recent-apps strip first (`./install.sh --no-bars` leaves them alone), copies
everything into place and turns Matrix Neo on. `./install.sh --dry-run` shows what it would do.

Or let your coding agent do it: point it at this repo and [AGENTS.md](AGENTS.md).

Only the colors and the wallpaper: install this repo as a theme from the launcher's theme settings, like any Omarchy
theme (it works on Omarchy itself too).

## Use

- `neo` switches between Matrix Neo and the look you had (`neo on`, `neo off`, `neo status`).
- `./install.sh --uninstall` takes it all out and gives you your key bar and strip back.
- **ECHO** (workspace 5) is an operator you can chat with, answered by Claude on the phone through
  `neo-operator`. It needs [Claude Code](https://claude.com/claude-code) installed and logged in; without it the
  rest of the theme works the same.

## Requirements

- omalauncher with OWL level 27 or newer, Android 13 or newer (for the GPU shaders).
- `fastfetch` (the installer adds it). The weather comes from wttr.in by IP; nothing about your location is stored.

## Change it

The `.owl` files in `omalauncher/` for the face, the drawer and THE CHOICE are built from `src/` by `src/build.py`
(shaders, font and sounds go into them). [AGENTS.md](AGENTS.md) has the workflow, the tools and the launcher's
quirks.

```
colors.toml, backgrounds/   the theme (Omarchy layout)
omalauncher/                the launcher's files, ready to copy: face, drawer, swipe-down, key bar, strip,
                            style.neo.toml, the terminals' font
bin/                        neo (the switch), neo-operator (ECHO's line to Claude)
install.sh                  install, update, uninstall
src/                        sources: *.src.owl, *.agsl shaders, build.py, tools/, fonts/, sounds/
docs/                       pictures
```

## Credits and licenses

Code, shaders, pictures and sounds: MIT (see [LICENSE](LICENSE)). Share Tech Mono (Carrois Type Design) and the
rain's glyphs, mirrored from DotGothic16's bitmaps (Fontworks), are under the SIL Open Font License 1.1
(`omalauncher/fonts/OFL.txt`).

A fan-made theme, not affiliated with or endorsed by the makers of The Matrix.
