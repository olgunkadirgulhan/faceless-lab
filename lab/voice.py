"""Kokoro-82M (Apache-2.0) yerel seslendirme: sahne başına bir wav. Model ~/.cache/kokoro (CI'da önbellekli)."""
import os
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

BASE = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
CACHE = Path(os.environ.get('KOKORO_DIR', Path.home() / '.cache' / 'kokoro'))
VOICE = os.environ.get('LAB_VOICE', 'am_michael')
_k = None


def model():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        CACHE.mkdir(parents=True, exist_ok=True)
        for n in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
            if not (CACHE / n).exists():
                print('downloading', n, flush=True)
                urllib.request.urlretrieve(BASE + n, CACHE / n)
        _k = Kokoro(str(CACHE / 'kokoro-v1.0.onnx'), str(CACHE / 'voices-v1.0.bin'))
    return _k


def say(text, out, speed=1.05, voice=None, lang='en-us'):
    samples, sr = model().create(text, voice=voice or VOICE, speed=speed, lang=lang)
    samples = np.asarray(samples, dtype=np.float32)
    peak = float(np.max(np.abs(samples))) or 1.0
    sf.write(out, samples * (0.89 / peak), sr)
    return len(samples) / sr
