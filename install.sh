#!/usr/bin/env bash
# Matrix Neo for omalauncher: puts the theme, the launcher's pieces and the `neo` switch in place, then turns it on.
# Run it inside omalauncher's Linux (Arch Linux ARM under proot, where you are root), from anywhere:
#   ./install.sh               install or update, then turn Matrix Neo on
#   ./install.sh --no-bars     leave your terminal key bar and recent-apps strip as they are
#   ./install.sh --dry-run     only say what it would do
#   ./install.sh --uninstall   turn it off and take it out again (your key bar and strip come back)
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
L="$HOME/.config/omalauncher"
W="$L/widgets"
S="$L/style"
THEME="$HOME/.config/omarchy/themes/matrix-neo"
FONTS="$HOME/.local/share/fonts/ShareTechMono"
DATA="$HOME/.local/share/matrix-neo"
BACKUP="$DATA/backup"
BIN="/usr/local/bin"
OWLS="matrix-neo-drawer.owl matrix-neo-choice.owl matrix-neo.owl"
BARS="keybar.owl strip.owl"

bars=1 dry=0 mode=install
for a in "$@"; do
  case "$a" in
    --no-bars) bars=0 ;;
    --dry-run) dry=1 ;;
    --uninstall) mode=uninstall ;;
    -h|--help) sed -n '2,7p' "$0"; exit 0 ;;
    *) echo "install.sh: unknown option $a (try --help)" >&2; exit 2 ;;
  esac
done

say() { echo "  $*"; }
do_() { if [ "$dry" = 1 ]; then say "would run: $*"; else "$@"; fi; }
is_on() { grep -q '^theme = "matrix-neo"' "$S/style.toml" 2>/dev/null; }
ours() { grep -q 'matrix neo' "$1" 2>/dev/null; }

# Copies $1 to $2 in one step, so the launcher never reads half a file, and only when it changed: each new
# version of an .owl file makes the launcher reload it.
put() {
  if [ -f "$2" ] && cmp -s "$1" "$2"; then say "same    $2"; return; fi
  say "write   $2"
  [ "$dry" = 1 ] && return
  mkdir -p "$(dirname "$2")"
  cp "$1" "$2.new" && mv "$2.new" "$2"
}

if [ ! -d "$W" ]; then
  echo "There's no $W here: run this inside omalauncher's Linux." >&2
  exit 1
fi

install() {
  echo "The theme: colors and wallpaper"
  put "$here/colors.toml" "$THEME/colors.toml"
  for f in "$here"/backgrounds/*; do put "$f" "$THEME/backgrounds/$(basename "$f")"; done

  echo "The terminals' font: Share Tech Mono"
  put "$here/omalauncher/fonts/ShareTechMono-Regular.ttf" "$FONTS/ShareTechMono-Regular.ttf"
  put "$here/omalauncher/fonts/OFL.txt" "$FONTS/OFL.txt"
  [ "$dry" = 1 ] || fc-cache -f "$FONTS" >/dev/null 2>&1 || true

  echo "The switch (neo) and ECHO's line (neo-operator)"
  put "$here/bin/neo" "$BIN/neo"
  put "$here/bin/neo-operator" "$BIN/neo-operator"
  do_ chmod +x "$BIN/neo" "$BIN/neo-operator"

  echo "fastfetch, for the face's FASTFETCH window"
  if command -v fastfetch >/dev/null; then say "have    fastfetch"
  else do_ pacman -S --noconfirm --needed fastfetch || say "couldn't install it: a tap on the window won't run it"; fi

  echo "The launcher's files"
  if [ "$bars" = 1 ]; then
    for b in $BARS; do
      # keep what was there before Matrix Neo, once: a second install must not back up our own file
      if [ -f "$W/$b" ] && ! ours "$W/$b" && [ ! -f "$BACKUP/$b" ]; then
        say "backup  $W/$b -> $BACKUP/$b"
        [ "$dry" = 1 ] || { mkdir -p "$BACKUP"; cp "$W/$b" "$BACKUP/$b"; }
      fi
      put "$here/omalauncher/$b" "$W/$b"
    done
  fi
  for f in $OWLS; do put "$here/omalauncher/$f" "$W/$f"; done

  echo "The look (style.toml while Matrix Neo is on)"
  if [ -f "$S/style.neo.toml" ] && ! cmp -s "$here/omalauncher/style.neo.toml" "$S/style.neo.toml"; then
    say "backup  $S/style.neo.toml -> $BACKUP/style.neo.toml"
    [ "$dry" = 1 ] || { mkdir -p "$BACKUP"; cp "$S/style.neo.toml" "$BACKUP/style.neo.toml"; }
  fi
  put "$here/omalauncher/style.neo.toml" "$S/style.neo.toml"
  if is_on; then
    # already on: the look in use is style.toml itself (what you changed in the Style menu is kept in the backup)
    if ! cmp -s "$here/omalauncher/style.neo.toml" "$S/style.toml"; then
      say "backup  $S/style.toml -> $BACKUP/style.toml"
      [ "$dry" = 1 ] || { mkdir -p "$BACKUP"; cp "$S/style.toml" "$BACKUP/style.toml"; }
    fi
    put "$here/omalauncher/style.neo.toml" "$S/style.toml"
  else
    echo "Turning it on"
    [ "$dry" = 1 ] || sleep 2
    do_ "$BIN/neo" on
  fi

  if [ "$dry" = 0 ] && command -v owl-check >/dev/null; then
    echo "Checking each file as the launcher loaded it"
    files=""
    for f in $OWLS; do files="$files $W/$f"; done
    if [ "$bars" = 1 ]; then for b in $BARS; do files="$files $W/$b"; done; fi
    # shellcheck disable=SC2086
    owl-check $files | grep -E '^[^ ]|error|problem' || true
  fi
  if ! command -v claude >/dev/null; then
    echo "Note: ECHO (the face's workspace 5) answers through Claude Code; install it and log in to talk to it."
  fi
  echo "Done. Back to your own look: neo off. Matrix Neo again: neo on."
}

uninstall() {
  if is_on; then
    echo "Turning it off (your look from before comes back)"
    do_ "$BIN/neo" off
    [ "$dry" = 1 ] || sleep 2
  fi
  echo "Taking out the launcher's files"
  for f in $OWLS; do
    if [ -f "$W/$f" ]; then say "remove  $W/$f"; do_ rm -f "$W/$f"; fi
  done
  if [ -f "$DATA/matrix-neo.owl" ]; then say "remove  $DATA/matrix-neo.owl"; do_ rm -f "$DATA/matrix-neo.owl"; fi
  for b in $BARS; do
    if [ -f "$W/$b" ] && ours "$W/$b"; then
      if [ -f "$BACKUP/$b" ]; then put "$BACKUP/$b" "$W/$b"
      else say "remove  $W/$b (the launcher's own comes back)"; do_ rm -f "$W/$b"; fi
    fi
  done
  echo "Taking out the theme, the switch and the saved looks"
  do_ rm -rf "$THEME"
  do_ rm -f "$BIN/neo" "$BIN/neo-operator" "$S/style.neo.toml" "$S/style.before-neo.toml"
  echo "Left in place: the font ($FONTS) and $DATA (backups, ECHO's chat). Delete them if you like."
}

"$mode"
