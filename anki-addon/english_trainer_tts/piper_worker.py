"""Piper worker: runs in the project's .venv (not inside Anki).

Server mode (used by the add-on; the model is loaded once per Anki session):
    python piper_worker.py --serve <model.onnx> [speed]
    stdin : one JSON per line  {"text": "...", "out": "C:/.../x.wav"}
    stdout: one line per job   "ok" | "err <message>"

Batch mode (tests / manual use):
    python piper_worker.py <model.onnx> <jobs.json> [speed]     jobs = [[text, out], ...]
"""
import html
import json
import os
import re
import sys
import wave


def speakable(text):
    t = re.sub(r"<[^>]+>", " ", text or "")
    t = html.unescape(t).replace("\u00a0", " ")
    parts = [p for p in re.split(r"[;\n|]", t) if p.strip()]
    if parts and all(len(p.split()) <= 5 for p in parts):
        t = parts[0]                       # a list of alternatives: say the first one (not a sentence)
    t = re.sub(r"(^|\s)[—–-](?=\s)", " ", t)  # dialogue dashes in examples
    t = re.sub(r"\bsth\b", "something", t)
    t = re.sub(r"\b(sb|smb)\b", "somebody", t)
    return re.sub(r"\s+", " ", t).strip()


class Synth:
    def __init__(self, model, speed=1.0):
        from piper import PiperVoice, SynthesisConfig
        self.voice = PiperVoice.load(model)
        self.cfg = SynthesisConfig(length_scale=1.0 / speed)

    def to_wav(self, text, out):
        say = speakable(text) or "."
        pcm, rate = b"", 22050
        for chunk in self.voice.synthesize(say, syn_config=self.cfg):
            pcm += chunk.audio_int16_bytes
            rate = chunk.sample_rate
        pad = b"\x00\x00" * int(rate * 0.08)
        tmp = out + ".part"
        with wave.open(tmp, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(pad + pcm + pad)
        os.replace(tmp, out)


def serve(model, speed):
    synth = Synth(model, speed)
    sys.stdout.write("ready\n")
    sys.stdout.flush()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            job = json.loads(line)
            synth.to_wav(job["text"], job["out"])
            sys.stdout.write("ok\n")
        except Exception as e:  # keep serving
            sys.stdout.write("err " + str(e).replace("\n", " ") + "\n")
        sys.stdout.flush()


def batch(model, jobs_path, speed):
    with open(jobs_path, encoding="utf-8") as f:
        jobs = json.load(f)
    synth = Synth(model, speed)
    for text, out in jobs:
        synth.to_wav(text, out)


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "--serve":
        serve(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
    else:
        batch(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
