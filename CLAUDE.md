# Video Download Automation Setup

This directory contains an automated video download system that runs when you start Claude Code.

## Files Created
- `video-urls.md` - Add your video URLs here (YouTube, TikTok, etc.)
- `video_downloader.py` - Main download script using yt-dlp
- `Downloaded videos/` - Folder where videos are saved
- `.claude/commands/download-videos.md` - Slash command for manual runs

## How to Use
1. **Add URLs**: Edit `video-urls.md` and add video URLs you want to download
2. **Auto-download**: Run `/download-videos` slash command or `python3 video_downloader.py`
3. **Track progress**: The system remembers what's been downloaded to avoid duplicates

## Supported Platforms
- YouTube
- TikTok
- Instagram
- Twitter/X
- Facebook
- Vimeo
- Twitch
- And 1500+ other sites via yt-dlp

## Features
- ✅ Automatic duplicate detection
- ✅ Progress tracking between runs
- ✅ Best quality downloads (up to 1080p)
- ✅ Safe filename handling
- ✅ Metadata and thumbnail embedding
- ✅ Timeout protection (5 min per video)

## Quick Commands
- `/download-videos` - Download all new videos from video-urls.md
- `python3 video_downloader.py` - Run the downloader directly

The system is ready to use! Just add URLs to `video-urls.md` and run the download command.