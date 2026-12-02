"""Generate all voice lines for a job with Kokoro (local, free) and build timeline.json.

Usage:  JOB=/path/to/job python3 studio/tts.py
Input:  $JOB/script.json
{
  "voices": {"N": "af_heart", "B": "am_echo", ...},            # Kokoro voice per speaker
  "fx":     {"B": "rubberband=pitch=1.3:formant=shifted:pitchq=quality"},   # optional ffmpeg -af per speaker
  "max_total": 59.5,                                           # hard cap for the Short
  "lines": [ {"scene": "intro", "key": "intro", "speaker": "N", "text": "...", "speed": 1.0, "gap": 0.3}, ... ]
}
Output: $JOB/vo_<key>.wav, $JOB/timeline.json {total, lines:[..., start, dur]}
If the total runs long it first raises the narrator speed (up to x1.15), then shrinks gaps.
Dialogue lines (speaker != N) are checked with speech recognition and reported.
"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf

JOB = os.environ.get('JOB', '.')
MODELS = os.environ.get('MODELS', '/home/claude/models')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def compress_pauses(x, sr, max_pause=0.32, keep=0.24):
    env = np.convolve(np.abs(x), np.ones(480) / 480, 'same')
    quiet = env < 0.006
    keepm = np.ones(len(x), bool)
    i, n, mx = 0, len(x), int(keep * sr)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if j - i > int(max_pause * sr) and i > 0 and j < n:
                keepm[i + mx // 2:j - mx // 2] = False
            i = j
        else:
            i += 1
    return x[keepm]


def render(spec, speed_mult=1.0, gap_mult=1.0):
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(MODELS, 'kokoro-v1.0.onnx'), os.path.join(MODELS, 'voices-v1.0.bin'))
    out = []
    for l in spec['lines']:
        sp = l['speaker']
        spd = l.get('speed', 1.0) * (speed_mult if sp == 'N' else 1.0)
        s, sr = k.create(l['text'], voice=spec['voices'][sp], speed=round(min(spd, 1.35), 3), lang='en-us')
        s = np.asarray(s, np.float32)
        idx = np.where(np.abs(s) > 0.01)[0]
        s = s[max(idx[0] - 240, 0):idx[-1] + 2400]
        raw = f"{JOB}/raw_{l['key']}.wav"
        fn = f"{JOB}/vo_{l['key']}.wav"
        sf.write(raw, s, sr)
        af = spec.get('fx', {}).get(sp, 'anull')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', af, fn], check=True)
        x, _ = sf.read(fn)
        x = compress_pauses(x, sr)
        sf.write(fn, x, sr)
        gap = l.get('gap', 0.3) * (gap_mult if l is not spec['lines'][-1] else 1.0)
        out.append(dict(scene=l['scene'], key=l['key'], speaker=sp, text=l['text'], dur=round(len(x) / sr, 3), gap=round(gap, 3)))
    t = spec.get('lead_in', 0.35)
    for o in out:
        o['start'] = round(t, 3)
        t += o['dur'] + o['gap']
    return out, round(t, 2)


def main():
    spec = json.load(open(f'{JOB}/script.json'))
    cap = spec.get('max_total', 59.5)
    sm, gm = 1.0, 1.0
    for attempt in range(6):
        lines, total = render(spec, sm, gm)
        print(f'attempt {attempt}: total {total}s (speed x{sm:.2f}, gaps x{gm:.2f})')
        if total <= cap:
            break
        over = total - cap
        if sm < 1.15:
            sm = min(1.15, sm * (1 + over / max(total, 1) * 1.25))
        else:
            gm = max(0.4, gm * 0.75)
    else:
        print(f'ERROR: still {total}s > {cap}s. Shorten the script (cut a non-essential sentence) and re-run.')
        sys.exit(2)
    json.dump(dict(total=total, lines=lines), open(f'{JOB}/timeline.json', 'w'), indent=1)
    from asr import tr
    bad = 0
    for l in lines:
        if l['speaker'] == 'N':
            continue
        x, sr = sf.read(f"{JOB}/vo_{l['key']}.wav")
        got = tr(np.concatenate([x, np.zeros(sr // 2)]), sr)
        ref = re.findall(r"[a-z']+", l['text'].lower())
        hit = sum(w in set(re.findall(r"[a-z']+", got.lower())) for w in ref)
        print(f"dialogue {l['key']} [{l['speaker']}]: {hit}/{len(ref)} -> {got}")
        bad += hit < len(ref) * 0.8
    print(f'TOTAL {total}s, {len(lines)} lines' + ('' if not bad else f'  WARNING: {bad} dialogue line(s) unclear - reword or change voice'))


if __name__ == '__main__':
    main()
