"""Placeholder narration with a Windows voice (System.Speech), for testing timing before the real voiceover.
Usage: python tts.py lines.txt "0,2,4,5"   (one spoken line per row; the second argument lists the rows where a beat starts)
Writes vo.wav + vo.mp3 and prints SPANS / BEATS / DURATION to paste into timing.py. Spans are exact (no silence detection)."""
import os, sys, subprocess, wave, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.environ.get("TTS_VOICE", "Microsoft Maria Desktop")   # pt-BR; "Microsoft Zira Desktop" for English
src = os.path.abspath(sys.argv[1]); beats = [int(x) for x in sys.argv[2].split(",")]
tmp = os.path.join(HERE, "tts"); os.makedirs(tmp, exist_ok=True)
ps = f"""Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.SelectVoice('{VOICE}'); $s.Rate = -1; $i = 0
foreach ($l in [IO.File]::ReadAllLines('{src}', [Text.Encoding]::UTF8)) {{ if ($l.Trim()) {{ $s.SetOutputToWaveFile(('{tmp}\\l{{0:D2}}.wav' -f $i)); $s.Speak($l); $i++ }} }}
$s.SetOutputToNull()"""
subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
lines = [l for l in open(src, encoding="utf-8").read().split("\n") if l.strip()]
chunks, spans, t, SR = [], [], 0.15, 22050
for i, l in enumerate(lines):
    w = wave.open(os.path.join(tmp, f"l{i:02d}.wav")); SR = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    env = np.convolve(np.abs(a), np.ones(200) / 200, "same"); idx = np.nonzero(env > 300)[0]
    a = a[max(0, idx[0] - 200):idx[-1] + 400]
    gap = 0.15 if i == 0 else (0.55 if i in beats else 0.22)
    chunks.append(np.zeros(int(gap * SR))); t += 0 if i == 0 else gap
    d = len(a) / SR; spans.append((round(t + 0.01, 3), round(t + d - 0.02, 3), l)); chunks.append(a); t += d
chunks.append(np.zeros(int(0.3 * SR)))
v = np.concatenate(chunks); v = v / np.abs(v).max() * 0.9 * 32767
with wave.open(os.path.join(HERE, "vo.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(v.astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, "vo.wav"), "-b:a", "160k", os.path.join(HERE, "vo.mp3")], check=True)
print("SPANS = ["); [print(f"    {s!r},") for s in spans]; print("]")
print("BEATS =", beats); print("DURATION =", round(t, 2))
