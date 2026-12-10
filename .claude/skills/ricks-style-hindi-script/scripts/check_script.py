#!/usr/bin/env python3
"""Check a Ricks-style Hindi script.
Usage: python check_script.py <script.txt | film.json>
.txt: one beat (or line) per paragraph/line. film.json: reads beats[].spoken.
English words in Latin are allowed (Hinglish); more than 1 in 4 words is flagged.
Prints errors (must fix) and warnings (fix or justify). Exit code 1 if any error."""
import json, re, sys
from pathlib import Path

HEAVY = ['भर्ती','भयानक','विकराल','ख़ामोश','खामोश','निःशब्द','ठहाका','अत्यंत','अतिशय','परंतु','किंतु','अतः','प्रारंभ','उपरांत','तत्पश्चात',
         'अर्थात','समस्त','आश्चर्यचकित','दूरभाष','आरक्षी','अनुपयोगी','महोदय','कदापि','सर्वप्रथम','प्रतीक्षा','उत्तरदायी','विस्मय']
BANNED = ['दर्शकों','आज हम जानेंगे','क्या आप जानते हैं','आइए जानते हैं','like और subscribe','सब्सक्राइब','लाइक और']
MORAL = ['सीख','सिखाता है','सिखाती है','हमें याद रखना','इसलिए हमेशा','कहानी का सार','निष्कर्ष','moral']
YEAR = re.compile(r'(?<!\d)(1[5-9]\d\d|20\d\d)(?!\d)')

def load(p):
    p = Path(p)
    if p.suffix == '.json':
        f = json.loads(p.read_text(encoding='utf-8'))
        return [b['spoken'] for b in f['beats'] if b.get('spoken')]
    return [l.strip() for l in p.read_text(encoding='utf-8').splitlines() if l.strip() and not l.lstrip().startswith('#')]

def clean(s): return re.sub(r'<[^>]+>', '', s).strip()
def words(s): return [w for w in re.split(r'\s+', re.sub(r'[.,?!…"“”\-—:;]', ' ', s)) if w]

def main(path):
    lines = [clean(l) for l in load(path)]
    errs, warns = [], []
    allw = sum(len(words(l)) for l in lines)
    est = allw / 3.0 + 0.3 * len(lines)  # calibrated on Police-Ke-Kabootar: 180 words, 15 lines -> 64.9 s
    print(f'{len(lines)} lines, {allw} words, estimated {est:.0f} s (target 150-190 words, 55-70 s)')
    if not 140 <= allw <= 200: warns.append(f'word count {allw} is outside 140-200')
    if not 52 <= est <= 74: warns.append(f'estimated runtime {est:.0f}s is outside 52-74s')
    first = len(words(lines[0]))
    if not 8 <= first <= 14: warns.append(f'hook has {first} words; aim for 9-14: "{lines[0]}"')
    for i, l in enumerate(lines, 1):
        for s in re.split(r'(?<=[.?!])\s+|\.{3}', l):
            n = len(words(s))
            if n > 16: warns.append(f'line {i}: sentence of {n} words, split it: "{s.strip()[:60]}..."')
        for w in HEAVY:
            if w in l: warns.append(f'line {i}: heavy word "{w}", see references/hindi-everyday.md')
        for b in BANNED:
            if b in l: errs.append(f'line {i}: banned phrase "{b}"')
        if YEAR.search(l): errs.append(f'line {i}: a year/date in narration, remove it')
        if re.search(r'\d', l) and not re.search(r'11:11|\d+ ?(%|km)', l): warns.append(f'line {i}: digits in narration; write numbers as words')
        if '।' in l: warns.append(f'line {i}: danda used; use "." instead')
    text = ' '.join(lines)
    eng = sum(1 for l in lines for w in words(l) if re.fullmatch(r"[A-Za-z'\-]+", w))
    if eng > allw / 4: warns.append(f'{eng} of {allw} words are English; keep Hindi grammar and about one English word in four')
    if 'देखो' not in text: warns.append('no "देखो..." explanation beat found')
    if '?' not in text: warns.append('no question or quoted mocker line found')
    last = lines[-1]
    if len(words(last)) > 18: warns.append(f'last line has {len(words(last))} words; make it shorter and slower')
    tail = ' '.join(lines[-2:])
    for m in MORAL:
        if m in tail: errs.append(f'moral/closing lesson near the end ("{m}"), the last line must be the reveal')
    firstw = set(words(lines[0])); lastw = set(words(last))
    if not (firstw & lastw): warns.append('last line shares no word with the hook; echo the hook object so the loop closes')
    for e in errs: print('ERROR  ', e)
    for w in warns: print('WARNING', w)
    print(f'{len(errs)} error(s), {len(warns)} warning(s)')
    sys.exit(1 if errs else 0)

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
