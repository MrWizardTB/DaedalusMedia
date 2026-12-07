# Each scene's line -> voice/<film>/<scene>.wav with Piper (free, offline), and
# voice/<film>/timing.json: each scene's start and length, for the film to follow.
import json, subprocess, wave, pathlib, sys
V = pathlib.Path(__file__).parent; T = V.parent.parent / 'tools'
PIPER = T / 'piper-venv/bin/piper'; MODEL = T / 'voices/en_US-ryan-high.onnx'
GAP_IN, GAP = 0.5, 0.75      # silence before the first line, and between scenes
for film, scenes in json.load(open(V / 'script.json')).items():
    if len(sys.argv) > 1 and film not in sys.argv[1:]: continue
    d = V / film; d.mkdir(exist_ok=True); t = GAP_IN; timing = []
    for sid, text in scenes:
        wav = d / f'{sid}.wav'
        subprocess.run([str(PIPER), '-m', str(MODEL), '-f', str(wav), '--length-scale', '1.04', '--sentence-silence', '0.25'],
                       input=text, text=True, check=True, capture_output=True)
        with wave.open(str(wav)) as w: dur = w.getnframes() / w.getframerate()
        timing.append({'id': sid, 'text': text, 'start': round(t, 3), 'dur': round(dur, 3)})
        t += dur + GAP
    (d / 'timing.json').write_text(json.dumps(timing, indent=1))
    # one track: every line at its start
    inputs, filt = [], []
    for i, s in enumerate(timing):
        inputs += ['-i', str(d / f"{s['id']}.wav")]; filt.append(f"[{i}]adelay={int(s['start']*1000)}|{int(s['start']*1000)}[a{i}]")
    filt.append(''.join(f'[a{i}]' for i in range(len(timing))) + f'amix=inputs={len(timing)}:normalize=0[m]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filt), '-map', '[m]', '-ar', '48000', str(d / 'voice.wav')], check=True)
    print(f'{film}: {len(timing)} lines, {t:.1f}s')
