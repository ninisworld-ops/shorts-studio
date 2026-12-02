# shorts-studio

Automated YouTube Shorts studio for the owner's US channel (Metricool brand 8514617, YouTube linked).
For a production run, follow **RUNBOOK.md** exactly – it is the source of truth.

Rules:
- Never schedule/publish a video unless `studio/verify.py` printed PASS for that exact final.mp4.
- Max 20 published posts per calendar month (Metricool free plan); 1 per weekday at 4:00 PM America/New_York.
- Stories must be original: no copyrighted characters, songs, brands or real people.
- Job work dirs live in /home/claude/jobs (not committed). Commit only code, `history/`, and per-job brief/script.
- Videos are hosted only on the force-pushed orphan `media` branch (studio/publish.py); never commit videos to `main`.
- Commit messages end with the session attribution lines the environment provides.
