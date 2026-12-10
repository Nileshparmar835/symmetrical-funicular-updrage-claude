"""Supertonic 3 narration (multilingual, Hindi-capable) for a film.json. Same outputs as voice.py.

  python supertonic_voice.py film.json output
film.json: "narrator": {"engine": "supertonic", "lang": "hi", "voice": "F2", "steps": 12}
Writes narration.wav (44.1 kHz), words.json, beats.json, VoiceReport.txt.
Hinglish: English words may be written in Latin (captions keep them); studio/hinglish.py turns them into Devanagari for
the voice. Per-film fixes go in film.json "pronounce": {"Cherrapunji": "चेरापूंजी"}.
Weights: python tools/get_supertonic.py (verifies SHA256). Word timing is estimated from phoneme-weighted text length
because Supertonic has no aligner; chunk boundaries and pauses are exact.
"""
import argparse, json, os, re, sys, wave
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from hinglish import speakable, unknown_words
TAG = re.compile(r'<(?:laugh|breath|sigh|[a-z_]+)>')
# delivery -> (speed, pause after, steps bonus). Supertonic speed 0.9-1.5; below ~0.95 sounds dragged, so slow beats lean on pauses and tags.
DELIVERY = {'hook': (1.10, .16), 'rush': (1.15, .18), 'story': (1.05, .24), 'setup': (1.00, .36), 'reveal': (.97, .40), 'confess': (.95, .50),
            'hit': (.95, .55), 'hold': (.98, .55), 'whisper': (.95, .45), 'twist': (.97, .45), 'build': (1.04, .24), 'final': (.95, 2.10)}
def clean(t): return re.sub(r'\s+', ' ', TAG.sub('', t)).strip()
def prepare(text):
    """Match what the model was built for: it reads raw Unicode characters, treats only . ! ? as sentence ends (the danda is NOT one and would
    also get a stray '.' appended), and has no number normalizer. So: danda -> '.', dashes -> commas, keep '...' (measured: adds ~0.3 s of hesitation)."""
    t = text.replace('॥', '.').replace('।', '.').replace('…', '...').replace('—', ', ').replace('–', ', ').replace(' - ', ', ')
    t = re.sub(r'\.{4,}', '...', t)
    return re.sub(r'\s+', ' ', t).strip()
def word_marks(caption, n_samples, sr, lead, tail):
    words = clean(caption).split()
    if not words: return []
    span = max(1, n_samples - lead - tail)
    w = np.array([len(x) + 2 for x in words], float); cum = np.concatenate([[0], np.cumsum(w)]) / w.sum()
    return [dict(text=x, start=(lead + cum[i] * span) / sr, end=(lead + cum[i + 1] * span) / sr) for i, x in enumerate(words)]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('film', type=Path); ap.add_argument('folder', type=Path); a = ap.parse_args()
    from supertonic import TTS
    film = json.loads(a.film.read_text(encoding='utf-8')); narr = film.get('narrator', {})
    lang = narr.get('lang', 'en').split('-')[0]; voice = narr.get('voice', 'F2'); steps = int(narr.get('steps', 12)); sil = float(narr.get('chunk_silence', .28))
    tts = TTS(auto_download=False); styles = {}
    def style(v):
        if v not in styles: styles[v] = tts.get_voice_style(voice_name=v)
        return styles[v]
    SR = 44100; pieces = []; words = []; beats = []; n = 0; report = []; rows = film['beats']
    for i, row in enumerate(rows):
        d = row.get('delivery') or ('hook' if i == 0 else 'final' if i == len(rows) - 1 else 'story'); sp0, pa0 = DELIVERY.get(d, DELIVERY['story'])
        speed = min(1.5, max(.9, row.get('speed', sp0))); pause = row.get('pause', pa0); v = row.get('voice', voice)
        said = speakable(row['spoken'], film.get('pronounce')); text = prepare(said); lg = row.get('lang', lang)
        guessed = unknown_words(row['spoken'], film.get('pronounce'))
        wav, dur = tts.synthesize(text=text, voice_style=style(v), total_steps=int(row.get('steps', steps)), speed=speed, max_chunk_length=300, silence_duration=sil, lang=lg)
        y = np.asarray(wav, np.float32).ravel()
        act = np.flatnonzero(abs(y) > .003)
        if not len(act): raise ValueError('Silent take: ' + row['spoken'])
        lo = max(0, act[0] - 600); hi = min(len(y), act[-1] + 1200); y = y[lo:hi].copy(); y[:96] *= np.linspace(0, 1, 96); y[-96:] *= np.linspace(1, 0, 96)
        ms = word_marks(row.get('caption', row['spoken']), len(y), SR, 600, 1200)
        beats.append(dict(id=row['id'], start=round(n / SR, 5), speech_end=round((n + len(y)) / SR, 5), text=row['spoken'], delivery=d, speed=round(speed, 3), pause=pause))
        words.extend(dict(text=m['text'], start=round(m['start'] + n / SR, 4), end=round(m['end'] + n / SR, 4)) for m in ms)
        pieces.extend([y, np.zeros(round(SR * pause), np.float32)]); n += len(y) + round(SR * pause)
        report.append(f"{i + 1:02d} {row['id']:<12} {d:<8} speed {speed:.2f} pause {pause:.2f} voice {v} steps {steps} {len(y) / SR:5.2f}s")
        if said != row['spoken']: report.append(f"   voice read: {said}")
        for w_, g_ in guessed: report.append(f"   GUESSED pronunciation {w_} -> {g_}; add it to film.json pronounce if wrong")
    audio = np.concatenate(pieces); audio *= .86 / max(.001, np.abs(audio).max())
    a.folder.mkdir(parents=True, exist_ok=True)
    with wave.open(str(a.folder / 'narration.wav'), 'wb') as f:
        f.setparams((1, 2, SR, 0, 'NONE', '')); f.writeframes((audio * 32767).astype('<i2').tobytes())
    (a.folder / 'words.json').write_text(json.dumps(words, indent=2, ensure_ascii=False)); (a.folder / 'beats.json').write_text(json.dumps(beats, indent=2, ensure_ascii=False))
    sp = [b['speed'] for b in beats]; warn = []
    if np.std(sp) < .03: warn.append('WARNING: delivery is monotone (speed std %.3f). Vary delivery per beat.' % np.std(sp))
    if beats[-1]['pause'] < 1.2: warn.append('NOTE: last beat pause < 1.2 s; hold the final image about 2 s.')
    (a.folder / 'VoiceReport.txt').write_text('\n'.join(report + [f'total {n / SR:.2f}s, speed std {np.std(sp):.3f}'] + warn) + '\n', encoding='utf-8')
    print(f'{n / SR:.2f} s, {len(words)} timed words'); [print(w) for w in warn]
if __name__ == '__main__': main()
