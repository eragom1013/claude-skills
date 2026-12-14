"""Word timings: each speech span (from TTS segment lengths or ffmpeg silencedetect) gets its words,
spread inside the span by syllable weight. Works for Portuguese and English; accents are ignored for cue matching."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import json, re, unicodedata

FPS = 30
SPANS = [
    (0.16, 1.49, 'Na Terceira Era,'),                                  # 0
    (1.74, 4.513, 'um hobbit do Condado herdou um anel.'),              # 1
    (5.093, 6.127, 'Era o Um Anel,'),                                    # 2
    (6.377, 8.747, 'forjado por Sauron em Mordor.'),                     # 3
    (9.327, 11.487, 'Frodo partiu para Valfenda.'),                       # 4
    (12.067, 16.262, 'Lá, nove caminhantes formaram a Sociedade do Anel.'), # 5
    (16.842, 18.946, 'Em Moria, Gandalf caiu.'),                           # 6
    (19.526, 22.918, 'Em Amon Hen, a Sociedade se partiu.'),               # 7
    (23.498, 26.019, 'Frodo e Sam seguiram para Mordor.'),                 # 8
    (26.599, 28.358, 'E no Monte da Perdição,'),                           # 9
    (28.608, 30.377, 'o Anel foi destruído.'),                             # 10
]
# span index where each beat (one script line) starts
BEATS = [0, 2, 4, 5, 6, 7, 8, 9]
DURATION = 30.4
SYL = {"sauron": 2, "mordor": 2, "gandalf": 2, "hobbit": 2, "valfenda": 3, "moria": 3}


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if not unicodedata.combining(c)))


def syl(w):
    w = norm(w)
    if w in SYL: return SYL[w]
    if w.isdigit(): return 2 * len(w)
    return max(1, len(re.findall(r"[aeiouy]+", w)))


words = []
for i, (a, b, text) in enumerate(SPANS):
    ws = text.split(); wt = [syl(w) for w in ws]; tot = sum(wt); t = a
    for w, k in zip(ws, wt):
        words.append({"w": norm(w), "raw": w, "t": round(t, 3), "f": round(t * FPS), "span": i})
        t += (b - a) * k / tot

json.dump({"words": words, "beats": BEATS, "spans": SPANS, "duration": DURATION}, open(os.path.join(HERE, "timing.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
if __name__ == "__main__":
    for w in words: print(f'{w["f"]:4d} {w["raw"]}')
