#!/usr/bin/env python3
"""
YouTube ETL Pipeline
Extract → Transform → Load

This script downloads YouTube videos/transcripts and processes them with NLP.
"""

import os
import json
from pathlib import Path
import yt_dlp


class YouTubeETL:
    def __init__(self, output_dir="data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        self.videos_dir = self.output_dir / "videos"
        self.transcripts_dir = self.output_dir / "transcripts"
        self.structured_dir = self.output_dir / "structured"
        
        for dir in [self.videos_dir, self.transcripts_dir, self.structured_dir]:
            dir.mkdir(exist_ok=True)
    
    def download_transcript_only(self, url, video_id=None):
        """
        Extract: Download transcript without downloading video.
        Returns path to transcript file if successful.
        """
        print(f"\n📥 Extracting transcript from: {url}")
        
        ydl_opts = {
            'skip_download': True,
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitlesformat': 'vtt',
            'outtmpl': str(self.transcripts_dir / '%(id)s_%(title)s'),
            'quiet': False,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                video_id = info.get('id', 'unknown')
                title = info.get('title', 'unknown')
                
                print(f"✅ Transcript downloaded: {title}")
                return video_id, title
                
        except Exception as e:
            print(f"❌ Error downloading transcript: {e}")
            return None, None
    
    def download_video(self, url):
        """
        Extract: Download video for Whisper transcription.
        """
        print(f"\n📥 Downloading video from: {url}")
        
        ydl_opts = {
            'format': 'bestaudio/best',  # Just audio for Whisper
            'outtmpl': str(self.videos_dir / '%(id)s_%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': False,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                video_id = info.get('id', 'unknown')
                title = info.get('title', 'unknown')
                
                print(f"✅ Video downloaded: {title}")
                return video_id, title
                
        except Exception as e:
            print(f"❌ Error downloading video: {e}")
            return None, None


def main():
    print("=" * 60)
    print("YouTube ETL Pipeline - Step 1: Extract")
    print("=" * 60)
    
    # Initialize ETL pipeline
    etl = YouTubeETL(output_dir="data")
    
    # Test with a sample video (you can change this)
    test_url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"  # First TED Talk
    
    print("\nChoose extraction method:")
    print("1. Download transcript only (fast, no video)")
    print("2. Download video for Whisper transcription (requires ~10GB)")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "1":
        video_id, title = etl.download_transcript_only(test_url)
    elif choice == "2":
        video_id, title = etl.download_video(test_url)
    else:
        print("Invalid choice!")
        return
    
    if video_id:
        print(f"\n✅ Extraction complete!")
        print(f"Video ID: {video_id}")
        print(f"Title: {title}")
        print(f"\nFiles saved in: {etl.output_dir}")


if __name__ == "__main__":
    main()
