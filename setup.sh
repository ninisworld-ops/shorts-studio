#!/bin/bash
# One-time setup for a fresh cloud session (~2-3 min). Safe to re-run.
set -e
MODELS=${MODELS:-/home/claude/models}
mkdir -p "$MODELS/asr"
pip install --break-system-packages -q kokoro-onnx soundfile scipy sherpa-onnx numpy pillow 2>&1 | grep -v -i warn || true
cd "$MODELS"
[ -s kokoro-v1.0.onnx ] || curl -sSL -m 900 -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s voices-v1.0.bin ] || curl -sSL -m 300 -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
cd "$MODELS/asr"
[ -d sherpa-onnx-whisper-tiny.en ] || (curl -sSL -m 300 -o w.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-tiny.en.tar.bz2 && tar xjf w.tar.bz2 && rm w.tar.bz2)
which ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
ffmpeg -hide_banner -filters 2>/dev/null | grep -q rubberband || echo "WARN: ffmpeg has no rubberband filter; character voices fall back to asetrate"
python3 -c "import kokoro_onnx, sherpa_onnx, scipy, soundfile; print('setup OK')"
ls -la "$MODELS" "$MODELS/asr"
