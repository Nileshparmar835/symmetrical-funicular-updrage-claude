"""Hinglish pronunciation layer for the Supertonic Hindi voice.

Write scripts the way people actually talk: Hindi in Devanagari, everyday English words in Latin
("यार, मेरा phone गिर गया, screen टूट गई"). Captions keep the Latin words (easy to read); the voice gets
Devanagari, because Supertonic reads raw characters with no phonemizer, so Devanagari spelling = Indian pronunciation.

  from hinglish import speakable, unknown_words
  speakable("मेरा phone गिरा", extra={"Cherrapunji": "चेरापूंजी"})  -> "मेरा फ़ोन गिरा"

Order of lookup: film.json "pronounce" map > built-in dictionary (how an Indian speaker says it) > rule-based guess.
Guesses are reported by tools/supertonic_lint.py so you can add them to "pronounce" in film.json.
    python studio/hinglish.py "Boss, ये steel का bridge है"     # quick check from the command line
"""
import re, sys

# How the word is said in everyday Indian English / Hinglish (not British, not textbook).
DICT = {
 'a': 'अ', 'ok': 'ओके', 'okay': 'ओके', 'yes': 'यस', 'no': 'नो', 'sorry': 'सॉरी', 'please': 'प्लीज़', 'thanks': 'थैंक्स', 'thank': 'थैंक',
 'hello': 'हेलो', 'hi': 'हाय', 'bye': 'बाय', 'boss': 'बॉस', 'bro': 'ब्रो', 'sir': 'सर', 'madam': 'मैडम', 'uncle': 'अंकल', 'aunty': 'आंटी',
 'phone': 'फ़ोन', 'mobile': 'मोबाइल', 'call': 'कॉल', 'message': 'मैसेज', 'screen': 'स्क्रीन', 'battery': 'बैटरी', 'charge': 'चार्ज',
 'charger': 'चार्जर', 'network': 'नेटवर्क', 'signal': 'सिग्नल', 'internet': 'इंटरनेट', 'wifi': 'वाईफ़ाई', 'online': 'ऑनलाइन', 'video': 'वीडियो',
 'photo': 'फ़ोटो', 'camera': 'कैमरा', 'radio': 'रेडियो', 'tv': 'टीवी', 'computer': 'कंप्यूटर', 'laptop': 'लैपटॉप', 'app': 'ऐप', 'google': 'गूगल',
 'youtube': 'यूट्यूब', 'button': 'बटन', 'switch': 'स्विच', 'light': 'लाइट', 'power': 'पावर', 'machine': 'मशीन', 'engine': 'इंजन', 'motor': 'मोटर',
 'police': 'पुलिस', 'army': 'आर्मी', 'officer': 'ऑफ़िसर', 'doctor': 'डॉक्टर', 'engineer': 'इंजीनियर', 'engineers': 'इंजीनियर्स', 'contractor': 'कॉन्ट्रैक्टर',
 'scientist': 'साइंटिस्ट', 'scientists': 'साइंटिस्ट्स', 'teacher': 'टीचर', 'driver': 'ड्राइवर', 'pilot': 'पायलट', 'captain': 'कैप्टन', 'manager': 'मैनेजर',
 'company': 'कंपनी', 'office': 'ऑफ़िस', 'school': 'स्कूल', 'college': 'कॉलेज', 'hospital': 'हॉस्पिटल', 'station': 'स्टेशन', 'market': 'मार्केट',
 'hotel': 'होटल', 'road': 'रोड', 'highway': 'हाईवे', 'bridge': 'ब्रिज', 'bridges': 'ब्रिजेस', 'tower': 'टावर', 'building': 'बिल्डिंग', 'city': 'सिटी',
 'train': 'ट्रेन', 'bus': 'बस', 'car': 'कार', 'truck': 'ट्रक', 'bike': 'बाइक', 'cycle': 'साइकिल', 'plane': 'प्लेन', 'ship': 'शिप', 'track': 'ट्रैक',
 'chain': 'चेन', 'steel': 'स्टील', 'iron': 'आयरन', 'metal': 'मेटल', 'plastic': 'प्लास्टिक', 'glass': 'ग्लास', 'cement': 'सीमेंट', 'concrete': 'कंक्रीट',
 'bolt': 'बोल्ट', 'bolts': 'बोल्ट्स', 'pipe': 'पाइप', 'wire': 'वायर', 'shiny': 'शाइनी', 'design': 'डिज़ाइन', 'model': 'मॉडल', 'system': 'सिस्टम',
 'plan': 'प्लान', 'project': 'प्रोजेक्ट', 'budget': 'बजट', 'test': 'टेस्ट', 'result': 'रिज़ल्ट', 'level': 'लेवल', 'number': 'नंबर', 'percent': 'परसेंट',
 'minute': 'मिनट', 'minutes': 'मिनट', 'second': 'सेकंड', 'seconds': 'सेकंड', 'hour': 'आवर', 'kilometre': 'किलोमीटर', 'kilometer': 'किलोमीटर',
 'monsoon': 'मॉनसून', 'storm': 'स्टॉर्म', 'cyclone': 'साइक्लोन', 'weather': 'वेदर', 'world': 'वर्ल्ड', 'record': 'रिकॉर्ड', 'news': 'न्यूज़',
 'problem': 'प्रॉब्लम', 'tension': 'टेंशन', 'idea': 'आइडिया', 'logic': 'लॉजिक', 'science': 'साइंस', 'secret': 'सीक्रेट', 'trick': 'ट्रिक',
 'jugaad': 'जुगाड़', 'mistake': 'मिस्टेक', 'chance': 'चांस', 'risk': 'रिस्क', 'danger': 'डेंजर', 'safe': 'सेफ़', 'full': 'फ़ुल', 'free': 'फ़्री',
 'simple': 'सिंपल', 'easy': 'ईज़ी', 'normal': 'नॉर्मल', 'strong': 'स्ट्रॉन्ग', 'stronger': 'स्ट्रॉन्गर', 'weak': 'वीक', 'fast': 'फ़ास्ट', 'slow': 'स्लो',
 'perfect': 'परफ़ेक्ट', 'smart': 'स्मार्ट', 'super': 'सुपर', 'best': 'बेस्ट', 'new': 'न्यू', 'old': 'ओल्ड', 'modern': 'मॉडर्न', 'natural': 'नैचुरल',
 'seriously': 'सीरियसली', 'basically': 'बेसिकली', 'actually': 'एक्चुअली', 'literally': 'लिटरली', 'exactly': 'एग्ज़ैक्टली', 'obviously': 'ऑब्वियसली',
 'wait': 'वेट', 'start': 'स्टार्ट', 'stop': 'स्टॉप', 'check': 'चेक', 'fail': 'फ़ेल', 'pass': 'पास', 'repair': 'रिपेयर', 'fix': 'फ़िक्स', 'try': 'ट्राई',
 'ready': 'रेडी', 'done': 'डन', 'finish': 'फ़िनिश', 'fit': 'फ़िट', 'set': 'सेट', 'sure': 'श्योर', 'confirm': 'कन्फ़र्म', 'cancel': 'कैंसल',
 'team': 'टीम', 'family': 'फ़ैमिली', 'friend': 'फ़्रेंड', 'friends': 'फ़्रेंड्स', 'life': 'लाइफ़', 'game': 'गेम', 'match': 'मैच', 'cricket': 'क्रिकेट',
 'shop': 'शॉप', 'party': 'पार्टी', 'class': 'क्लास', 'exam': 'एग्ज़ाम', 'marks': 'मार्क्स', 'rank': 'रैंक', 'topper': 'टॉपर', 'lottery': 'लॉटरी',
 'ticket': 'टिकट', 'money': 'मनी', 'rupees': 'रुपीज़', 'dollar': 'डॉलर', 'bank': 'बैंक', 'card': 'कार्ड', 'office-boy': 'ऑफ़िस बॉय',
 'tree': 'ट्री', 'root': 'रूट', 'roots': 'रूट्स', 'river': 'रिवर', 'rain': 'रेन', 'water': 'वॉटर', 'rust': 'रस्ट', 'shortcut': 'शॉर्टकट',
 'twist': 'ट्विस्ट', 'story': 'स्टोरी', 'scene': 'सीन', 'hero': 'हीरो', 'villain': 'विलेन', 'level-up': 'लेवल अप', 'upgrade': 'अपग्रेड',
 'unesco': 'यूनेस्को', 'india': 'इंडिया', 'indian': 'इंडियन', 'america': 'अमेरिका', 'japan': 'जापान', 'china': 'चाइना', 'europe': 'यूरोप',
 'wow': 'वाओ', 'what': 'व्हाट', 'the': 'द', 'and': 'एंड', 'is': 'इज़', 'it': 'इट', 'this': 'दिस', 'that': 'दैट', 'one': 'वन', 'man': 'मैन',
}
LATIN = re.compile(r"[A-Za-z][A-Za-z'\-]*")

# rule-based fallback, longest match first. Only a guess: lint prints it so you can confirm or override it.
_RULES = [('tion', 'शन'), ('sion', 'ज़न'), ('ture', 'चर'), ('ough', 'फ़'), ('igh', 'आइ'), ('ing', 'िंग'), ('ph', 'फ़'), ('sh', 'श'), ('ch', 'च'),
          ('th', 'थ'), ('kh', 'ख'), ('gh', 'घ'), ('ck', 'क'), ('qu', 'क्व'), ('ee', 'ी'), ('ea', 'ी'), ('oo', 'ू'), ('ou', 'ाउ'), ('ow', 'ाउ'),
          ('ai', 'े'), ('ay', 'े'), ('oa', 'ो'), ('oi', 'ॉय'), ('au', 'ॉ'), ('er', 'र'), ('ar', 'ार'), ('or', 'ॉर'), ('ir', 'र'), ('ur', 'र')]
_CONS = {'b': 'ब', 'c': 'क', 'd': 'ड', 'f': 'फ़', 'g': 'ग', 'h': 'ह', 'j': 'ज', 'k': 'क', 'l': 'ल', 'm': 'म', 'n': 'न', 'p': 'प', 'q': 'क',
         'r': 'र', 's': 'स', 't': 'ट', 'v': 'व', 'w': 'व', 'x': 'क्स', 'y': 'य', 'z': 'ज़'}
_VOW = {'a': ('अ', ''), 'e': ('ए', 'े'), 'i': ('इ', 'ि'), 'o': ('ओ', 'ो'), 'u': ('अ', ''), 'y': ('ई', 'ी')}
_INDEP = {'ी': 'ई', 'ू': 'ऊ', 'ाउ': 'आउ', 'े': 'ए', 'ो': 'ओ', 'ॉय': 'ऑय', 'ॉ': 'ऑ', 'ार': 'आर', 'ॉर': 'ऑर', 'ि': 'इ', 'िंग': 'इंग', 'ा': 'आ'}
_MATRA_START = ('ि', 'ी', 'ू', 'े', 'ो', 'ा', 'ॉ', 'ै')

def guess(word):
    """Approximate Devanagari for an unknown English word (consonant + inherent vowel, digraphs first)."""
    w = word.lower().replace("'", ''); out = ''; i = 0; prev_cons = False
    while i < len(w):
        for k, v in _RULES:
            if w.startswith(k, i):
                if v.startswith(_MATRA_START) and not prev_cons: v = _INDEP.get(v, v)
                out += v; i += len(k); prev_cons = not v.startswith(_MATRA_START) and v[-1] not in 'ाीूेोॉै'; break
        else:
            c = w[i]
            if c in _CONS and not (c == 'y' and prev_cons):
                if prev_cons and c != 'h': out += '्'
                out += _CONS[c]; prev_cons = True
            elif c in _VOW:
                if c == 'e' and i == len(w) - 1 and prev_cons: pass  # silent final e
                else: out += _VOW[c][1] if prev_cons else _VOW[c][0]
                prev_cons = False
            i += 1
    return out

def lookup(word, extra=None):
    """Return (devanagari, source) where source is 'film', 'dict' or 'guess'."""
    extra = extra or {}
    for k in (word, word.lower()):
        if k in extra: return extra[k], 'film'
    lw = word.lower()
    if lw in DICT: return DICT[lw], 'dict'
    if lw.endswith("'s") and lw[:-2] in DICT: return DICT[lw[:-2]] + 'स', 'dict'
    if lw.endswith('s') and lw[:-1] in DICT: return DICT[lw[:-1]] + 'स', 'dict'
    if '-' in lw and all(p in DICT for p in lw.split('-')): return ' '.join(DICT[p] for p in lw.split('-')), 'dict'
    return guess(word), 'guess'

def speakable(text, extra=None):
    """Text for the voice: every Latin word replaced by its Devanagari pronunciation. Tags like <breath> are kept."""
    parts = re.split(r'(<[a-z_]+>)', text)
    return ''.join(p if p.startswith('<') else LATIN.sub(lambda m: lookup(m.group(0), extra)[0], p) for p in parts)

def unknown_words(text, extra=None):
    """Latin words that are not in the film map or the dictionary, with the guessed pronunciation."""
    body = re.sub(r'<[a-z_]+>', '', text)
    return [(m.group(0), lookup(m.group(0), extra)[0]) for m in LATIN.finditer(body) if lookup(m.group(0), extra)[1] == 'guess']

if __name__ == '__main__':
    s = ' '.join(sys.argv[1:]) or 'यार, मेरा phone गिरा और screen टूट गई. Seriously!'
    print(speakable(s)); [print('guess:', w, '->', d) for w, d in unknown_words(s)]
