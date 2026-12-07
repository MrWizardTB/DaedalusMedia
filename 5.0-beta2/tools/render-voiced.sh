#!/usr/bin/env bash
# Render each voiced film (silent, 30 fps, 1920x1080), then mux its Piper voice and
# a soft whoosh at each scene change, normalised to -14 LUFS. One film at a time.
set -eu
M=$(cd "$(dirname "$0")/.." && pwd); R=~/.claude/skills/html-explainer-video/scripts/render.mjs
SND=~/.claude/skills/html-explainer-video/sounds/whoosh-short_1.mp3
mkdir -p "$M/videos/voiced" "$M/tools/tmp"
for f in ${FILMS:-v1-beta2-overview v2-academy v3-local-history v4-editor-keys v5-editions}; do
  (cd ~/.claude/skills/gstack && nice node "$R" "$M/src/$f.voice.html" --shape 16:9 --whole --fps 30 --scale 1 --out "$M/tools/tmp/$f.mp4" | tail -1)
  # whoosh 0.45 s before each scene after the first (that is when the scene slides in)
  starts=$(python3 -c "import json;print(' '.join(str(max(0,s['start']-0.45)) for s in json.load(open('$M/src/voice/$f/timing.json'))[1:]))")
  args=(-i "$M/tools/tmp/$f.mp4" -i "$M/src/voice/$f/voice.wav"); filt=""; mix="[v]"; n=2
  filt="[1]volume=1.0[v];"
  for s in $starts; do args+=(-i "$SND"); ms=$(python3 -c "print(int($s*1000))"); filt+="[$n]volume=0.12,adelay=${ms}|${ms}[s$n];"; mix+="[s$n]"; n=$((n+1)); done
  k=$(( n - 1 ))
  filt+="${mix}amix=inputs=$k:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
  ffmpeg -nostdin -v error -y "${args[@]}" -filter_complex "$filt" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k "$M/videos/voiced/$f.mp4"
  echo "done $f $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$M/videos/voiced/$f.mp4")s"
done
