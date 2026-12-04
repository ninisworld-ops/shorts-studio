# Failures

## 2026-12-04 (Fri) – run skipped at pre-flight, nothing published
- Reason: Metricool connector unavailable in the scheduled session (no createScheduledPost / getScheduledPosts tools; ListConnectors returned no Metricool connector). The 4:00 PM ET slot could not be checked and no post could be scheduled.
- Also: the add_repo tool was not offered; the repo was already cloned at /home/claude/shorts-studio, so that step was fine.
- Monthly count unchanged: 2/20 for December 2026.
- Fix: reconnect/enable the Metricool connector for this scheduled task in claude.ai connector settings, then fire the task again (or wait for Monday's run).
