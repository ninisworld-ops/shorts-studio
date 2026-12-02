"""Master the mix to YouTube loudness and mux it with the silent video.

Usage: JOB=/path/job python3 studio/master.py video_silent.mp4 mix.wav final.mp4
- gain to -14.3 LUFS integrated, true-peak-safe limiter (~-1.8 dBFS after AAC)
- re-encodes video at CRF 24 so the file stays well under GitHub's 100 MB limit (target < 45 MB)
- also writes voiceover.mp3 from $JOB/voice_track.wav when present
"""
import os, re, subprocess, sys

JOB = os.environ.get('JOB', '.')


def lufs(path):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    i = re.findall(r'^\s+I:\s+(-?[\d.]+) LUFS', out, re.M)
    pk = re.findall(r'^\s+Peak:\s+(-?[\d.]+) dBFS', out, re.M)
    return float(i[-1]), (float(pk[-1]) if pk else None)


def main(video, mix, final):
    I, _ = lufs(mix)
    g = round(-14.3 - I, 2)
    norm = os.path.join(JOB, 'mix_norm.wav')
    subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', mix, '-af',
                    f'aresample=192000,volume={g}dB,alimiter=limit=0.78:attack=2:release=60:level=false,aresample=48000', norm], check=True)
    for crf in (24, 27, 30):
        subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', video, '-i', norm, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                        '-shortest', '-movflags', '+faststart', final], check=True)
        if os.path.getsize(final) < 45e6:
            break
    vt = os.path.join(JOB, 'voice_track.wav')
    if os.path.exists(vt):
        subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', vt, '-af', 'loudnorm=I=-16:TP=-1.5', '-ar', '44100',
                        '-c:a', 'libmp3lame', '-b:a', '192k', os.path.join(JOB, 'voiceover.mp3')], check=True)
    I2, pk = lufs(final)
    print(f'final {final}: {os.path.getsize(final) / 1e6:.1f} MB, {I2} LUFS, peak {pk} dBFS (mix gain {g} dB)')


if __name__ == '__main__':
    main(*sys.argv[1:4])
