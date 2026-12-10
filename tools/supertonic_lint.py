"""Check (and optionally auto-fix) a film.json Hindi/Supertonic script before voicing it.

  python tools/supertonic_lint.py episodes/<T>/film.json [--fix]
Errors stop the render; warnings are expression advice. --fix converts danda to '.', drops stray spaces before punctuation and caps tags.
"""
import argparse, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'studio'))
from hinglish import unknown_words
TAGS = {'laugh', 'breath', 'sigh'}  # documented tags; others exist (10 total) but are unlisted, test by ear before using
def words(t): return re.sub(r'<[a-z_]+>', '', t).split()
def lint(film):
    errs, warns = [], []; beats = film['beats']; n = len(beats); pron = film.get('pronounce', {})
    for i, b in enumerate(beats):
        t = b['spoken']; where = f"beat {i + 1} ({b['id']})"; w = words(t); tags = re.findall(r'<([a-z_]+)>', t)
        if re.search(r'\d', t): errs.append(f'{where}: digits found. The model has no number normalizer; spell numbers in Hindi words (पाँच सौ, दो हज़ार छब्बीस).')
        if film.get('narrator', {}).get('lang', 'hi').startswith('hi'):
            for wd, g in unknown_words(t, pron): warns.append(f'{where}: "{wd}" is not in the Hinglish dictionary; the voice will guess "{g}". Add "pronounce": {{"{wd}": "<Devanagari>"}} to film.json if that is wrong.')
        if '।' in t or '॥' in t: warns.append(f'{where}: danda is not a sentence end for the model; use "." (--fix does it).')
        if not re.search(r'[.!?…]$', re.sub(r'<[a-z_]+>\s*$', '', t.strip()).strip()): warns.append(f'{where}: no final . ! ? ... (the engine appends "." for you).')
        if len(t) > 300: errs.append(f'{where}: {len(t)} chars, over the 300-char chunk; split at a breath.')
        if len(w) > 16: warns.append(f'{where}: {len(w)} words. One idea per line, 6-14 words sounds most human.')
        if len(w) < 3 and b.get('delivery') not in ('hit', 'final', 'whisper'): warns.append(f'{where}: very short line; give it delivery hit/whisper or merge it.')
        bad = [x for x in tags if x not in TAGS]
        if bad: warns.append(f'{where}: tag(s) {bad} are not in the documented set {sorted(TAGS)}; audition before using.')
        if len(tags) > 1: warns.append(f'{where}: {len(tags)} tags; use at most one per beat or it sounds staged.')
        if tags and (i == 0 or b.get('clue')): warns.append(f'{where}: tag on hook/clue line; keep those clean.')
        if '!' in t and t.count('!') > 1: warns.append(f'{where}: several "!"; the voice already lifts on one.')
    nt = sum(len(re.findall(r'<[a-z_]+>', b['spoken'])) for b in beats)
    if nt == 0: warns.append('no expression tags at all: add <breath> before 2-3 confessions/reveals and one <sigh> on the tired/sad turn.')
    if nt > max(3, n // 3): warns.append(f'{nt} tags in {n} beats is too many (aim for about one per 5-8 beats).')
    d = [b.get('delivery') for b in beats]
    if len(set(x for x in d if x)) < 4: warns.append('fewer than 4 distinct delivery values; vary hook/story/reveal/confess/whisper/twist/final.')
    if beats[-1].get('pause', 2.1) < 1.2: warns.append('last beat pause < 1.2 s.')
    return errs, warns
def fix(film):
    for b in film['beats']:
        t = b['spoken'].replace('।', '.').replace('॥', '.'); t = re.sub(r'\s+([,.!?])', r'\1', t); b['spoken'] = re.sub(r'\s+', ' ', t).strip()
        tags = list(re.finditer(r'<[a-z_]+>', b['spoken']))
        for m in reversed(tags[1:]): b['spoken'] = b['spoken'][:m.start()] + b['spoken'][m.end():]
    return film
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('film', type=Path); ap.add_argument('--fix', action='store_true'); a = ap.parse_args()
    film = json.loads(a.film.read_text(encoding='utf-8'))
    if a.fix: a.film.write_text(json.dumps(fix(film), ensure_ascii=False, indent=2), encoding='utf-8')
    errs, warns = lint(film)
    for e in errs: print('ERROR  ', e)
    for w in warns: print('WARNING', w)
    print(f'{len(errs)} error(s), {len(warns)} warning(s)'); sys.exit(1 if errs else 0)
if __name__ == '__main__': main()
