"""Script/SRT, encode and QA for a studio film.  python finish.py film.json [--script-only]  (run inside the film folder)"""
import json, math, subprocess as sp, sys, unicodedata, wave, zipfile
from pathlib import Path
import numpy as np
film = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')); out = Path('output'); name = film['title']
D = json.loads((out / 'stage.json').read_text()); beats = json.loads((out / 'beats.json').read_text()); T = D['live'][-1]
def fmt(s):
    ms = round(s * 1000); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
G = D['groups']
(out / 'Film.srt').write_text(''.join(f'{j + 1}\n{fmt(a)} --> {fmt(min(b + .13, G[j + 1][0] - .001 if j + 1 < len(G) else T))}\n{w}\n\n' for j, (a, b, w) in enumerate(G)), encoding='utf8')
(out / 'Script.md').write_text('# ' + name + f'\n\nNarrator: {film.get("narrator", {}).get("engine", "kokoro").title()} {film.get("narrator", {}).get("voice", "am_michael")}. Running time {T:.2f} s.\n\n' + ''.join(f"**{b['start']:05.2f}s**  _{b['delivery']}, speed {b['speed']}_  {b['text']}\n\n" for b in beats) + '## Shot order\n\n' + ''.join(f"{j + 1}. {D['cuts'][j]:.2f}s  {s['name']}\n" for j, s in enumerate(D['shots'])), encoding='utf8')
print('script and captions written')
if '--script-only' in sys.argv: sys.exit()
n = math.ceil(T * 30); frames = [Path(f'output/frames/{i:05d}.jpg') for i in range(n)]
missing = [f for f in frames if not f.exists()]
if missing: raise SystemExit(f'{len(missing)} frames missing: run render.py --full')
mp4 = out / 'Film.mp4'
sp.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', 'output/frames/%05d.jpg', '-i', 'output/mix.wav', '-frames:v', str(n),
        '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-c:v', 'libx264', '-preset', 'medium', '-tune', 'film', '-crf', '23', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(mp4)], check=True)
# keep Devanagari vowel signs (category M): isalnum() alone dropped them and broke Hindi file names
safe = film.get('file') or ''.join(c for c in name if unicodedata.category(c)[0] in 'LMN' or c in ' ._-').strip()
sp.run(['cp', str(mp4), str(out / f'{safe}.mp4')], check=True)
with zipfile.ZipFile('Demo-Frames.zip', 'w', zipfile.ZIP_STORED) as z:
    for i, f in enumerate(frames): z.write(f, f'demo-frames/{i:05d}.jpg')
# ---- QA
info = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(mp4)])); v, a = info['streams']
assert (v['width'], v['height'], v['r_frame_rate'], v['codec_name'], a['codec_name']) == (720, 1280, '30/1', 'h264', 'aac')
assert abs(float(v['duration']) - float(a['duration'])) < .06
with zipfile.ZipFile('Demo-Frames.zip') as z: assert len(z.namelist()) == int(v['nb_frames']) and z.testzip() is None
r = sp.run(['ffmpeg', '-xerror', '-nostats', '-i', str(mp4), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, check=True, text=True)
tail = r.stderr.split('Summary:')[-1]
tp = float(tail.split('Peak:')[-1].split('dBFS')[0]); lufs = float(tail.split('I:')[1].split('LUFS')[0])
cuts = D['cuts']; lens = np.diff(cuts); notes = []
if tp > -1.5: notes.append(f'FAIL true peak {tp} dBFS above -1.5')
if abs(lufs + 14) > 1.0: notes.append(f'WARN loudness {lufs} LUFS')
if lens.min() < 0.4: notes.append(f'WARN shortest shot {lens.min():.2f}s')
if lens.mean() > 2.0: notes.append(f'WARN average shot {lens.mean():.2f}s (playbook 1.0-1.6)')
from PIL import Image
dark = [i for i in range(0, n, 15) if np.asarray(Image.open(frames[i]).convert('L').resize((24, 40))).mean() < 6]
if len(dark) > n // 15 * 0.12: notes.append(f'WARN {len(dark)} sampled frames are nearly black')
s = f"Full decode passed. H.264 720x1280 30 fps, AAC {a['sample_rate']} Hz. Video {v['duration']} s, audio {a['duration']} s. {v['nb_frames']} frames, archive CRC passed.\n{len(lens)} shots, mean {lens.mean():.2f}s, min {lens.min():.2f}s, max {lens.max():.2f}s.\n" + tail + ('\n'.join(notes) + '\n' if notes else 'All playbook checks passed.\n')
print(s); (out / 'QA.txt').write_text(s)
if any(x.startswith('FAIL') for x in notes): sys.exit(1)
