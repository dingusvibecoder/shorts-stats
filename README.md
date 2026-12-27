# shorts-stats

A small free tool for YouTube Shorts channels. Every 3 hours GitHub runs it and rewrites **[REPORT.md](REPORT.md)**:

- how each video does compared with the channel's usual video, and views per hour
- what to do with it: wait, new title, new hook, or make another one like it
- a title score with reasons
- which posting times did best
- breakout videos on channels you watch, and the words that keep showing up

It needs no keys and no login: it only reads YouTube's public feeds (the latest 15 videos per channel). It can't see private numbers such as "stayed to watch"; those are only in YouTube Studio.

**Your channel:** edit `channels.txt`.
**Score a title:** `python tool.py score "Why Claw Machines Let You Almost Win 🧸"`, or Actions > stats > Run workflow.
**Test:** `python test_tool.py`
