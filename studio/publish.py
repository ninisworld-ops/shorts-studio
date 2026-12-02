"""Host the final MP4 (+ thumbnail) at a public URL Metricool can fetch, and log the post.

Usage: JOB=/path/job python3 studio/publish.py final.mp4 [thumb.png]
- force-pushes an orphan `media` branch that holds ONLY the current video, so the repo never grows
- prints JSON with the raw.githubusercontent.com URLs to pass to Metricool createScheduledPost (media / videoThumbnailUrl)
After Metricool confirms the schedule, record it with:  python3 studio/publish.py --log '<json>'
"""
import json, os, shutil, subprocess, sys, tempfile, time, urllib.request

REPO = os.environ.get('STUDIO_REPO', 'ninisworld-ops/shorts-studio')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def host(files):
    tmp = tempfile.mkdtemp()
    run = lambda *a: subprocess.run(a, cwd=tmp, check=True, capture_output=True, text=True)
    run('git', 'init', '-q'); run('git', 'checkout', '-q', '--orphan', 'media')
    stamp = time.strftime('%Y%m%d-%H%M%S')
    urls = []
    for f in files:
        name = f'{stamp}-{os.path.basename(f)}'
        shutil.copy(f, os.path.join(tmp, name))
        urls.append(f'https://raw.githubusercontent.com/{REPO}/media/{name}')
    run('git', 'add', '-A')
    run('git', '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m', f'media {stamp}')
    run('git', 'remote', 'add', 'origin', f'https://github.com/{REPO}')
    run('git', 'push', '-q', '-f', 'origin', 'media')
    for u in urls:            # wait until the CDN serves the file
        for _ in range(20):
            try:
                with urllib.request.urlopen(urllib.request.Request(u, method='HEAD'), timeout=20) as r:
                    if r.status == 200:
                        break
            except Exception:
                time.sleep(3)
    return urls


def log(entry):
    p = os.path.join(ROOT, 'history', 'posted.json')
    hist = json.load(open(p)) if os.path.exists(p) else []
    hist.append(entry)
    json.dump(hist, open(p, 'w'), indent=1, ensure_ascii=False)
    print(f'logged ({len(hist)} posts in history)')


if __name__ == '__main__':
    if sys.argv[1] == '--log':
        log(json.loads(sys.argv[2]))
    else:
        urls = host(sys.argv[1:])
        print(json.dumps(dict(video_url=urls[0], thumbnail_url=urls[1] if len(urls) > 1 else None)))
