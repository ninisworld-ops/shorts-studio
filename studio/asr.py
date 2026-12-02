"""Offline English speech recognition (Whisper tiny.en via sherpa-onnx) used to verify narration."""
import os, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

MODELS = os.environ.get('MODELS', '/home/claude/models')
_d = os.path.join(MODELS, 'asr', 'sherpa-onnx-whisper-tiny.en') + '/'
_rec = None


def recognizer():
    global _rec
    if _rec is None:
        import sherpa_onnx
        _rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=_d + 'tiny.en-encoder.int8.onnx', decoder=_d + 'tiny.en-decoder.int8.onnx',
                                                          tokens=_d + 'tiny.en-tokens.txt', language='en', task='transcribe')
    return _rec


def tr(x, sr):
    if x.ndim > 1:
        x = x.mean(1)
    if sr != 16000:
        x = resample_poly(x, 16000, sr)
    s = recognizer().create_stream()
    s.accept_waveform(16000, x.astype(np.float32))
    recognizer().decode_stream(s)
    return s.result.text.strip()


if __name__ == '__main__':
    for f in sys.argv[1:]:
        x, sr = sf.read(f)
        print(f, '->', tr(np.concatenate([x if x.ndim == 1 else x.mean(1), np.zeros(sr // 2)]), sr))
