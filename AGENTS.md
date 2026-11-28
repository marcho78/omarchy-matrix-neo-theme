# For agents: setting up and changing Matrix Neo

You're a coding agent (Claude Code, Codex, ...) in omalauncher's Linux on someone's phone, asked to set up this
theme or to change it. Read README.md for what it is. This file is how to do either without breaking their phone.

## Where you are

- omalauncher is an Android launcher with Arch Linux ARM inside, under proot: you are root (no sudo), and there is
  no systemd and no cron. Install packages with `pacman`.
- The launcher loads every `*.owl` file directly in `~/.config/omalauncher/widgets/` within seconds of a save.
  `owl-check <file>` waits until it has, then prints the errors and the path of a PNG preview. The language is
  documented in `~/.config/omalauncher/widgets/README.md` and `docs/` next to it.
- The look is `~/.config/omalauncher/style/style.toml` (what it couldn't read goes to `errors.txt` there). Themes
  (colors and wallpaper) are folders in `~/.config/omarchy/themes/`. Home's pages are
  `~/.config/omalauncher/home/layout.toml`.

## Set it up

1. Clone this repo anywhere inside the phone's Linux (`~/matrix-neo` is fine).
2. Tell the user in a few words what will change, and how to undo it:
   - home opens on the Neo face, a new page left of their first page of tiles;
   - swipe up opens the Neo drawer, swipe down opens THE CHOICE;
   - the theme, wallpaper and terminal font switch to Matrix Neo;
   - the terminal key bar and the recent-apps strip get the Neo look (they're backed up first; `--no-bars` skips
     them, for someone who customized theirs);
   - `neo off` brings their look back, `./install.sh --uninstall` takes it all out.
3. Run `./install.sh` (`--dry-run` first shows every file it would write). It copies the theme to
   `~/.config/omarchy/themes/matrix-neo`, Share Tech Mono to `~/.local/share/fonts`, `neo` and `neo-operator` to
   `/usr/local/bin`, adds `fastfetch`, backs up and replaces `keybar.owl` and `strip.owl`, copies the face, the drawer
   and the swipe-down panel into `widgets/`, puts `style.neo.toml` in place, runs `neo on`, then owl-checks each file.
4. Check:
   - every file says "compiles";
   - `~/.config/omalauncher/style/errors.txt` has nothing new;
   - `neo status` says `on`.
   The face's preview (`widgets/.preview/matrix-neo.owl.png`) shows only the start of its boot ("> CONNEC"):
   previews draw the first 0.6 s, that's expected.
5. Tell the user what to try:
   - home: the rain clock; tap the red code to start a hunt; 1 to 5 in the top bar;
   - swipe up: the drawer; swipe down: tap the red pill or the blue pill.
   Taps, sounds and smoothness can only be judged by them, so ask.
6. ECHO (workspace 5) needs the `claude` CLI installed and logged in. Check it with
   `neo-operator "status report"`, then `cat ~/.local/share/matrix-neo/chat.json`.

## Where everything goes

| in this repo | on the phone |
|---|---|
| `colors.toml`, `backgrounds/` | `~/.config/omarchy/themes/matrix-neo/` |
| `omalauncher/matrix-neo.owl` (face) | `~/.config/omalauncher/widgets/`, and a `[[page]] face = ...` in `home/layout.toml` (`neo on` adds it) |
| `omalauncher/matrix-neo-drawer.owl`, `matrix-neo-choice.owl` | `widgets/`, picked by `[gestures]` in the style |
| `omalauncher/keybar.owl`, `strip.owl` | `widgets/` (they show the Neo look only while the theme is Matrix Neo) |
| `omalauncher/style.neo.toml` | `~/.config/omalauncher/style/style.neo.toml`; `neo on` makes it `style.toml` and keeps the old one as `style.before-neo.toml` |
| `omalauncher/fonts/` | `~/.local/share/fonts/ShareTechMono/` |
| `bin/neo`, `bin/neo-operator` | `/usr/local/bin/` |

`neo off` puts `style.before-neo.toml` back, saves the live style (with the user's Style menu changes) as
`style.neo.toml`, and moves the face to `~/.local/share/matrix-neo/` until `neo on`. Backups the installer makes go to
`~/.local/share/matrix-neo/backup/`.

## Change it

- **Built files.** `omalauncher/matrix-neo.owl`, `matrix-neo-drawer.owl` and `matrix-neo-choice.owl` are built from
  `src/neo-face.src.owl`, `src/neo-drawer.src.owl` and `src/neo-choice.src.owl` with `src/glyphs.agsl` plus each one's
  own shader (`face.agsl`, `drawer.agsl`, `choice.agsl`), the HUD font and the sounds. Edit those sources, then run
  `python3 src/build.py --install face|drawer|choice`: it writes `omalauncher/` and copies only files that changed to
  the phone. `keybar.owl`, `strip.owl` and `style.neo.toml` are edited where they are.
- **One install, announced.** Every install reloads that file on the phone. The face is the user's home page, and an
  install or a state change (`owl-send`) while they use it looks like a crash. Finish the change, install it once,
  and say so.
- **Never write or remove a panel's file while it's open** (the drawer, THE CHOICE). The launcher's loader can stop
  loading any changed file until the launcher restarts, and a restart ends your terminal session. If `owl-check`
  says "hasn't loaded this version yet" twice, that's what happened: save your work, then ask the user to force-stop
  and reopen the launcher.
- **Look before you install.** `python3 src/tools/stage.py` builds THE CHOICE and puts it on the phone as
  `zz-stage.owl`, a panel no gesture opens, then owl-checks it. Its options:
  - `--late N` lets the preview render N seconds in. A heavy shader's first frame misses the 0.6 s window and
    shows as "rendering its screen failed".
  - `--rk T` or `--bk T` pin the red or blue sequence at T seconds. Keep T under the preview's time.
  - `--words` shows the text fully typed.
  - `--bench` logs frame times. At most 16.7 ms is 60 fps.

  Delete `zz-stage.owl` and its files in `.check/`, `.preview/` and `.errors/` afterwards. To see another file
  after its boot, copy it under a `zz-` name with a source that takes N seconds (`cmd("sleep 6; echo 1")`).
- **Shaders off the phone.** In a venv, run `pip install skia-python numpy`. Then:
  `cat src/glyphs.agsl src/choice.agsl > /tmp/c.agsl` and
  `python src/tools/shade.py /tmp/c.agsl out.png --w 720 --h 1560 --t 3 --u '{"ink":"#00ff41","hot":"#c9ffd4","pl":[-0.13,0.26,0.13,-0.24],"rkAt":-1,"bkAt":-1}'`.
  To render the red sequence at T seconds, pass `rkAt` = t − T. The phone's renderer matches skia's closely.
- **Sounds.** `cd src && python3 tools/choice_sounds.py sounds/` makes THE CHOICE's (numpy and soundfile), and
  `tools/sounds.py sounds/` the face's. They're timed to the sequences in `choice.agsl`: change both together.

## Launcher and OWL facts that bit us

- `time` restarts at 0 when a panel opens and when a page is rebuilt, but states keep their values. Every state that
  holds a `time` stamp has to be reset in the `if time < lastT` block of `every frame`, or what fades in from it
  never shows.
- A Shader whose code mentions the word `time` anywhere (comments too) is redrawn every frame. AGSL here is strict
  ES2: constant loop bounds, at most 1000 loop turns a pixel, no dynamic array indexing, `out` is reserved. The
  output is premultiplied, so there's no additive blending: return glow with alpha = its brightest channel.
- Hash with arithmetic (`h11`, `h21` in the shaders), not `fract(sin(x) * k)`: that differs between GPUs.
- A Canvas draws at most 2000 operations a frame, and anything whose drawing averages over 4 ms runs at half rate.
- `bright_foreground` is not a color name. Used in a Canvas, it made the whole Canvas draw nothing, with no error.
  Use `mix(foreground, #ffffff, 0.35)`.
- `sound()` on the home screen only plays from a tap, one sound at a time per file.
- A face can't hold an `Input`: it keeps the keyboard up whenever home shows. ECHO types in the face's `screen { }`.
- Tap positions: `onTap`'s x and y on the full-screen Box with `padding: 0` match the Shader's pixels divided by the
  density.
- Publishing: the store (github.com/SimonSchubert/omarchy-widgets) takes faces, apps and widgets, not panels, key
  bars, strips or themes. Those ship through this repo.
