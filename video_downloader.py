#!/usr/bin/env python3
"""
Video Downloader Script for YouTube, TikTok, and other platforms
Automatically downloads videos from URLs in video-urls.md
"""

import os
import re
import subprocess
import json
from pathlib import Path
from typing import List, Set, Dict
import sys
import glob

class VideoDownloader:
    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.urls_file = self.script_dir / "video-urls.md"
        self.download_dir = self.script_dir / "Downloaded videos"
        self.progress_file = self.script_dir / ".download_progress.json"
        
        # Ensure download directory exists
        self.download_dir.mkdir(exist_ok=True)
        
        # Load or create progress tracking
        self.completed_urls = self.load_progress()
    
    def load_progress(self) -> Set[str]:
        """Load completed URLs from progress file"""
        if self.progress_file.exists():
            try:
                with open(self.progress_file, 'r') as f:
                    data = json.load(f)
                    return set(data.get('completed_urls', []))
            except (json.JSONDecodeError, KeyError):
                return set()
        return set()
    
    def save_progress(self):
        """Save completed URLs to progress file"""
        data = {
            'completed_urls': list(self.completed_urls),
            'last_run': str(Path().cwd())
        }
        with open(self.progress_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def cleanup_urls_file(self):
        """Remove downloaded URLs from the markdown file"""
        if not self.urls_file.exists():
            return
        
        try:
            with open(self.urls_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Remove completed URLs from content
            lines = content.split('\n')
            cleaned_lines = []
            
            for line in lines:
                # Check if this line contains a URL that was downloaded
                line_has_completed_url = False
                for completed_url in self.completed_urls:
                    if completed_url in line:
                        line_has_completed_url = True
                        print(f"🗑️  Removing completed URL: {completed_url}")
                        break
                
                if not line_has_completed_url:
                    cleaned_lines.append(line)
            
            # Write the cleaned content back
            cleaned_content = '\n'.join(cleaned_lines)
            with open(self.urls_file, 'w', encoding='utf-8') as f:
                f.write(cleaned_content)
            
            print(f"✅ Cleaned up URLs file: {self.urls_file}")
            
        except Exception as e:
            print(f"❌ Error cleaning up URLs file: {e}")
    
    def cleanup_non_mp4_files(self):
        """Remove non-MP4 files from the download directory"""
        if not self.download_dir.exists():
            return
        
        try:
            # Find all non-MP4 files
            all_files = list(self.download_dir.glob('*'))
            non_mp4_files = [f for f in all_files if f.is_file() and not f.name.lower().endswith('.mp4')]
            
            if not non_mp4_files:
                print("ℹ️  No non-MP4 files to clean up")
                return
            
            print(f"🧹 Cleaning up {len(non_mp4_files)} non-MP4 files...")
            
            for file_path in non_mp4_files:
                try:
                    file_path.unlink()  # Delete the file
                    print(f"🗑️  Removed: {file_path.name}")
                except Exception as e:
                    print(f"❌ Could not remove {file_path.name}: {e}")
            
            print("✅ Non-MP4 file cleanup complete")
            
        except Exception as e:
            print(f"❌ Error during cleanup: {e}")
    
    def extract_urls_from_markdown(self) -> List[str]:
        """Extract URLs from the markdown file"""
        if not self.urls_file.exists():
            print(f"❌ URLs file not found: {self.urls_file}")
            return []
        
        urls = []
        try:
            with open(self.urls_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Find URLs using regex - looking for http/https URLs
            url_pattern = r'https?://[^\s<>"\'`]+[^\s<>"\'`,.]'
            found_urls = re.findall(url_pattern, content)
            
            # Clean and validate URLs
            for url in found_urls:
                url = url.strip()
                if self.is_valid_video_url(url):
                    urls.append(url)
        
        except Exception as e:
            print(f"❌ Error reading URLs file: {e}")
        
        return urls
    
    def is_valid_video_url(self, url: str) -> bool:
        """Check if URL is from a supported video platform"""
        supported_domains = [
            'youtube.com', 'youtu.be', 'tiktok.com', 'instagram.com',
            'twitter.com', 'x.com', 'facebook.com', 'vimeo.com',
            'dailymotion.com', 'twitch.tv'
        ]
        
        return any(domain in url.lower() for domain in supported_domains)
    
    def download_video(self, url: str) -> bool:
        """Download a single video using yt-dlp"""
        if url in self.completed_urls:
            print(f"⏭️  Skipping already downloaded: {url}")
            return True
        
        print(f"📥 Downloading: {url}")
        
        # yt-dlp options for best quality with fallback
        cmd = [
            'yt-dlp',
            '--format', 'best[height<=1080]/best',  # Best quality up to 1080p
            '--output', str(self.download_dir / '%(title)s.%(ext)s'),
            '--restrict-filenames',  # Safe filenames
            '--no-playlist',  # Download single video even if it's in a playlist
            url
        ]
        
        try:
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=300  # 5 minute timeout per video
            )
            
            if result.returncode == 0:
                print(f"✅ Successfully downloaded: {url}")
                self.completed_urls.add(url)
                return True
            else:
                print(f"❌ Failed to download {url}")
                print(f"Error: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            print(f"⏰ Download timeout for: {url}")
            return False
        except Exception as e:
            print(f"❌ Unexpected error downloading {url}: {e}")
            return False
    
    def run(self):
        """Main execution function"""
        print("🎬 Video Downloader Starting...")
        print(f"📁 Download directory: {self.download_dir}")
        print(f"📄 URLs file: {self.urls_file}")
        
        # Extract URLs from markdown
        urls = self.extract_urls_from_markdown()
        
        if not urls:
            print("ℹ️  No valid video URLs found in video-urls.md")
            print("Add YouTube, TikTok, or other video URLs to the file and run again.")
            return
        
        print(f"🔍 Found {len(urls)} URL(s)")
        new_urls = [url for url in urls if url not in self.completed_urls]
        
        if not new_urls:
            print("✨ All URLs have already been downloaded!")
            return
        
        print(f"📥 Downloading {len(new_urls)} new video(s)...")
        
        successful = 0
        failed = 0
        
        for i, url in enumerate(new_urls, 1):
            print(f"\n[{i}/{len(new_urls)}] Processing...")
            if self.download_video(url):
                successful += 1
            else:
                failed += 1
            
            # Save progress after each download
            self.save_progress()
        
        print(f"\n🎉 Download complete!")
        print(f"✅ Successful: {successful}")
        print(f"❌ Failed: {failed}")
        print(f"📁 Videos saved to: {self.download_dir}")
        
        # Cleanup phase
        if successful > 0:
            print("\n🧹 Starting cleanup...")
            
            # Clean up downloaded URLs from the markdown file
            self.cleanup_urls_file()
            
            # Clean up non-MP4 files
            self.cleanup_non_mp4_files()
            
            print("✨ Cleanup complete!")

def main():
    """Entry point"""
    try:
        downloader = VideoDownloader()
        downloader.run()
    except KeyboardInterrupt:
        print("\n🛑 Download interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"💥 Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()