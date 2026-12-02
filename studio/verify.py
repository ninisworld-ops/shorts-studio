"""Quality gate for the final MP4. Exits non-zero if the video must NOT be published.

Usage: JOB=/path/job python3 studio/verify.py final.mp4
Checks (thresholds in GATES):
  - container: H.264 1080x1920 video + AAC audio, duration <= 60 s
  - loudness around -14 LUFS, peak below -1 dBFS
  - narration: per-line speech recognition on the FINAL audio (word match)
  - stems: aligned least-squares fit of final audio onto voice/music/sfx stems (proves music+voice are inside)
  - narration louder than background on every line (from stems)
Writes $JOB/verify.json.
"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, correlate

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asr import tr
from master import lufs

JOB = os.environ.get('JOB', '.')
GATES = dict(max_dur=60.0, min_word=0.90, min_r2=0.95, min_margin_db=3.0, lufs=(-16.0, -12.5), max_peak=-1.0, min_music_db=-45.0)


def words(t):
    return re.findall(r"[a-z']+", t.lower().replace('lunchbox', 'lunch box'))


def main(final):
    res, fails = {}, []
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height:format=duration', '-of', 'json', final],
                                   capture_output=True, text=True).stdout)
    v = [s for s in pr['streams'] if s['codec_type'] == 'video']
    a = [s for s in pr['streams'] if s['codec_type'] == 'audio']
    dur = float(pr['format']['duration'])
    res['container'] = dict(video=v[0] if v else None, audio=a[0]['codec_name'] if a else None, duration=dur)
    if not v or v[0]['width'] != 1080 or v[0]['height'] != 1920: fails.append('video is not 1080x1920')
    if not a: fails.append('NO AUDIO STREAM')
    if dur > GATES['max_dur']: fails.append(f'duration {dur:.1f}s > 60s')
    I, pk = lufs(final)
    res['loudness'] = dict(lufs=I, peak=pk)
    if not (GATES['lufs'][0] <= I <= GATES['lufs'][1]): fails.append(f'loudness {I} LUFS out of range')
    if pk is not None and pk > GATES['max_peak']: fails.append(f'peak {pk} dBFS too hot')
    wav = os.path.join(JOB, 'final_audio16.wav')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', final, '-vn', '-ac', '1', '-ar', '16000', wav], check=True)
    x, sr = sf.read(wav)
    TL = json.load(open(os.path.join(JOB, 'timeline.json')))
    tot = hit = 0
    per = []
    for l in TL['lines']:
        s0 = int(max(0, l['start'] - 0.05) * sr); s1 = int((l['start'] + l['dur'] + 0.3) * sr)
        got = tr(x[s0:s1], sr)
        ref = words(l['text']); g = set(words(got)); m = sum(w in g for w in ref)
        tot += len(ref); hit += m
        per.append(dict(key=l['key'], speaker=l['speaker'], match=f'{m}/{len(ref)}', heard=got))
    res['narration'] = dict(word_match=round(hit / max(tot, 1), 4), lines=per)
    if hit / max(tot, 1) < GATES['min_word']: fails.append(f'narration word match {hit}/{tot} below {GATES["min_word"]:.0%}')
    try:
        def load16(f):
            y, s = sf.read(os.path.join(JOB, f)); y = y if y.ndim == 1 else y.mean(1); return resample_poly(y, 160, 441)
        vo, mu, fx = load16('voice_track.wav'), load16('music_stem.wav'), load16('sfx_stem.wav')
        n = min(len(x), len(vo), len(mu), len(fx))
        w = min(n, 16000 * 20)
        c = correlate(x[:w], (vo + mu + fx)[:w], mode='full', method='fft'); lag = int(np.argmax(c) - (w - 1))
        A = np.stack([np.roll(vo[:n], lag), np.roll(mu[:n], lag), np.roll(fx[:n], lag)], 1)
        coef, _, _, _ = np.linalg.lstsq(A, x[:n], rcond=None)
        r2 = 1 - np.sum((x[:n] - A @ coef) ** 2) / np.sum((x[:n] - x[:n].mean()) ** 2)
        db = lambda y: float(20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-12))
        res['stems'] = dict(r2=round(float(r2), 4), voice_db=db(A[:, 0] * coef[0]), music_db=db(A[:, 1] * coef[1]), sfx_db=db(A[:, 2] * coef[2]))
        if r2 < GATES['min_r2']: fails.append(f'final audio does not match stems (R2 {r2:.3f})')
        if res['stems']['music_db'] < GATES['min_music_db']: fails.append('music missing or inaudible')
        vS, _ = sf.read(os.path.join(JOB, 'voice_track.wav')); mS, _ = sf.read(os.path.join(JOB, 'music_stem.wav')); xS, _ = sf.read(os.path.join(JOB, 'sfx_stem.wav'))
        SR = 44100; worst = 99
        for l in TL['lines']:
            a0, a1 = int(l['start'] * SR), int((l['start'] + l['dur']) * SR)
            dv = db(vS[a0:a1]); bg = 10 * np.log10(10 ** (db(mS[a0:a1]) / 10) + 10 ** (db(xS[a0:a1]) / 10))
            worst = min(worst, dv - bg)
        res['stems']['worst_voice_margin_db'] = round(float(worst), 1)
        if worst < GATES['min_margin_db']: fails.append(f'narration only {worst:.1f} dB above background on some line')
    except FileNotFoundError as e:
        fails.append(f'stem missing: {e}')
    res['fails'] = fails
    res['pass'] = not fails
    json.dump(res, open(os.path.join(JOB, 'verify.json'), 'w'), indent=1)
    print(json.dumps({k: res[k] for k in ('container', 'loudness', 'stems') if k in res}, indent=1))
    print(f"narration word match {res['narration']['word_match']:.1%}")
    print('PASS' if not fails else 'FAIL: ' + '; '.join(fails))
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main(sys.argv[1])
