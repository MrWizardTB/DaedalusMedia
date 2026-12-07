#!/usr/bin/env bash
# Run each 5.0 Beta 2 app on an invisible X screen (:77) and capture only that screen.
# Never touches the real desktop: WAYLAND_DISPLAY is removed and DISPLAY points at Xvfb.
# Each app gets a throwaway HOME, so real settings and data are never read or written.
set -u
T=$(cd "$(dirname "$0")" && pwd); OUT="$T/../captures"; mkdir -p "$OUT"
D=:77
command -v Xvfb >/dev/null || { echo "Xvfb is not installed"; exit 1; }
Xvfb $D -screen 0 1440x900x24 -nolisten tcp >/dev/null 2>&1 & XPID=$!
trap 'kill $XPID 2>/dev/null' EXIT
sleep 1.5
# slug  binary  project-relative file to open  run it?
while read -r slug file run; do
  [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $slug "* ]] && continue
  if [ "$slug" = pad ]; then bin="$T/apps/pad/daedalus-pad"; else bin=$(ls "$T"/apps/$slug/*/bin/daedalus-$slug); fi
  H="$T/home/$slug"; rm -rf "$H"; mkdir -p "$H"
  arg=""; [ "$file" != "-" ] && arg="$T/projects/$slug/$file"
  echo "== $slug"
  env -u WAYLAND_DISPLAY -u XDG_SESSION_TYPE DISPLAY=$D HOME="$H" \
      XDG_CONFIG_HOME="$H/.config" XDG_DATA_HOME="$H/.local/share" XDG_CACHE_HOME="$H/.cache" XDG_STATE_HOME="$H/.local/state" \
      CARGO_HOME="${CARGO_HOME:-$HOME/.cargo}" RUSTUP_HOME="${RUSTUP_HOME:-$HOME/.rustup}" \
      WINIT_UNIX_BACKEND=x11 ${run:+$( [ "$run" = run ] && echo DAEDALUS_RUN=1 )} \
      "$bin" $arg < /dev/null > "$OUT/$slug.log" 2>&1 & APID=$!
  sleep "${WAIT:-12}"
  ffmpeg -nostdin -v error -y -f x11grab -video_size 1440x900 -draw_mouse 0 -i $D -frames:v 1 "$OUT/$slug.png"
  ffmpeg -nostdin -v error -y -f x11grab -framerate 30 -video_size 1440x900 -draw_mouse 0 -t 6 -i $D -c:v libx264 -pix_fmt yuv420p -crf 18 "$OUT/$slug.mp4"
  kill $APID 2>/dev/null; sleep 1; kill -9 $APID 2>/dev/null
  echo "   $(tail -1 "$OUT/$slug.log" | cut -c1-120)"
done <<'LIST'
web portfolio/src/app.ts -
java library/src/main/java/App.java -
cs Inventory/Program.cs -
cpp particles/src/main.cpp -
rust weather/src/main.rs run
python budget/main.py run
scripting quests/quests.lua -
go shortener/main.go run
mobile Habits/Sources/Habits/main.swift -
devops deploy/Dockerfile -
php shop/public/index.php run
data sales/queries.sql -
lite notes-site/build.py run
academy - -
pad notes/notes.md -
LIST
