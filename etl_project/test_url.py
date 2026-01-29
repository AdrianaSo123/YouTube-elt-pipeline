#!/usr/bin/env python3
"""
Test YouTube URL safety - Shows video info WITHOUT downloading
"""

import yt_dlp

def check_video_info(url):
    """Check what video this URL points to WITHOUT downloading"""
    print(f"\n🔍 Checking URL: {url}\n")
    
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,  # Don't download, just get info
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            print("=" * 60)
            print("VIDEO INFORMATION (No Download)")
            print("=" * 60)
            print(f"Title: {info.get('title', 'N/A')}")
            print(f"Channel: {info.get('uploader', 'N/A')}")
            print(f"Duration: {info.get('duration', 0)} seconds")
            print(f"Upload Date: {info.get('upload_date', 'N/A')}")
            print(f"View Count: {info.get('view_count', 'N/A'):,}")
            print(f"Description Preview: {info.get('description', 'N/A')[:200]}...")
            print("=" * 60)
            
            confirm = input("\n✅ Does this look correct? Download this video? (yes/no): ")
            return confirm.lower() == 'yes'
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    url = input("Enter YouTube URL to check: ").strip()
    if url:
        check_video_info(url)
    else:
        print("No URL provided")
