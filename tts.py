"""Offline neural TTS for English Trainer (Piper -> mp3).

The voice model lives in voices/*.onnx; nothing goes to the internet.
Generated files are cached in media/ and reused on every build.

    python tts.py --samples          # samples/<voice>.mp3 to compare voices
    python tts.py "to come up with"  # quick test -> samples/test.mp3
"""
import hashlib
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
VOICES = ROOT / "voices"
MEDIA = ROOT / "media"

DEFAULT_VOICE = "en_US-lessac-high"
_loaded = {}


def speakable(text):
    """Field text -> what the voice should say."""
    t = re.sub(r"<[^>]+>", " ", text or "")
    t = html.unescape(t).replace(" ", " ")
    t = re.split(r"[;\n|]", t)[0]  # first alternative only
    t = re.sub(r"\bsth\b", "something", t)
    t = re.sub(r"\b(sb|smb)\b", "somebody", t)
    t = re.sub(r"\bone's\b", "one's", t)
    return re.sub(r"\s+", " ", t).strip()


def _voice(name):
    if name not in _loaded:
        from piper import PiperVoice
        model = VOICES / f"{name}.onnx"
        if not model.exists():
            raise SystemExit(f"Нет голоса {model}. Скачай: python -m piper.download_voices --download-dir voices {name}")
        _loaded[name] = PiperVoice.load(model)
    return _loaded[name]


def synth_mp3(text, out_path, voice=DEFAULT_VOICE, speed=1.0):
    import lameenc
    from piper import SynthesisConfig

    v = _voice(voice)
    cfg = SynthesisConfig(length_scale=1.0 / speed)
    pcm, rate = b"", 22050
    for chunk in v.synthesize(text, syn_config=cfg):
        pcm += chunk.audio_int16_bytes
        rate = chunk.sample_rate
    pad = b"\x00\x00" * int(rate * 0.12)  # some players clip the first ~100 ms
    enc = lameenc.Encoder()
    enc.set_bit_rate(64)
    enc.set_in_sample_rate(rate)
    enc.set_channels(1)
    enc.set_quality(2)
    data = enc.encode(pad + pcm + pad) + enc.flush()
    Path(out_path).write_bytes(data)


def audio_for(text, voice=DEFAULT_VOICE, speed=1.0):
    """Return media filename for text, generating it if not cached."""
    say = speakable(text)
    if not say:
        return None
    slug = re.sub(r"[^a-z0-9]+", "_", say.lower()).strip("_")[:40] or "x"
    h = hashlib.sha1(f"{voice}|{speed}|{say}".encode()).hexdigest()[:8]
    name = f"et_{slug}_{h}.mp3"
    MEDIA.mkdir(exist_ok=True)
    path = MEDIA / name
    if not path.exists():
        synth_mp3(say, path, voice, speed)
    return name


if __name__ == "__main__":
    out = ROOT / "samples"
    out.mkdir(exist_ok=True)
    if "--samples" in sys.argv:
        phrase = "Reluctant. She was reluctant to admit her mistake. To come up with a better plan."
        for model in sorted(VOICES.glob("*.onnx")):
            synth_mp3(phrase, out / f"{model.stem}.mp3", model.stem)
            print("sample:", out / f"{model.stem}.mp3")
    elif len(sys.argv) > 1:
        synth_mp3(sys.argv[1], out / "test.mp3")
        print("ok:", out / "test.mp3")
