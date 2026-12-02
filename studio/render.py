"""Render a job's scenes module to a silent 1080x1920 H.264 video using both CPU cores.

Usage: JOB=/path/job python3 studio/render.py scenes.py out.mp4 [start_s end_s]
The scenes module must define render_frame(i) -> PIL RGB image (1080x1920), TOTAL (seconds) and FPS.
Run long renders in the background and poll; ~0.4 s/frame/core for 2D scenes.
"""
import importlib.util, os, subprocess, sys, time
from multiprocessing import Pool

MOD = None


def load(path):
    spec = importlib.util.spec_from_file_location('scenes', path)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    spec.loader.exec_module(m)
    return m


def init(path):
    global MOD
    MOD = load(path)


def job(i):
    return MOD.render_frame(i).tobytes()


if __name__ == '__main__':
    path, out = sys.argv[1], sys.argv[2]
    m = load(path)
    fps = m.FPS
    t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    t1 = float(sys.argv[4]) if len(sys.argv) > 4 else m.TOTAL
    frames = range(int(round(t0 * fps)), int(round(t1 * fps)))
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(fps), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    st = time.time()
    with Pool(2, initializer=init, initargs=(path,)) as p:
        for k, b in enumerate(p.imap(job, frames, chunksize=4)):
            ff.stdin.write(b)
            if k % 150 == 0:
                print(f'{k}/{len(frames)} frames {time.time() - st:.0f}s', flush=True)
    ff.stdin.close(); ff.wait()
    print('done', out, f'{time.time() - st:.0f}s')
