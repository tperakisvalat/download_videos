# Download Videos Command

Run the video downloader script to automatically download all videos from the URLs in video-urls.md.

## Usage
This command will:
- Read all URLs from `video-urls.md`
- Download videos to the `Downloaded videos/` folder
- Track progress to avoid re-downloading
- Support YouTube, TikTok, Instagram, Twitter, and many other platforms

## Execution
```bash
python3 video_downloader.py
```

## How it works
1. Scans `video-urls.md` for valid video URLs
2. Uses yt-dlp to download videos in best available quality (up to 1080p)
3. Saves videos with clean filenames in the `Downloaded videos/` folder
4. Tracks completed downloads in `.download_progress.json` to avoid duplicates
5. Embeds thumbnails and saves metadata when possible

Just add your video URLs to `video-urls.md` and run this command!