#!/usr/bin/env python3
"""
Check multiple YouTube URLs at once
"""

import yt_dlp

urls = [
    "https://www.youtube.com/watch?v=5MuIMqhT8DM",
    "https://www.youtube.com/watch?v=BHY0FxzoKZE",
    "https://www.youtube.com/watch?v=hJP5GqnTrNo",
    "https://www.youtube.com/watch?v=P6FORpg0KVo",
    "https://www.youtube.com/watch?v=arj7oStGLkU"
]

def check_video(url, index):
    """Check video info without downloading"""
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            print(f"\n{'='*70}")
            print(f"VIDEO {index + 1}")
            print(f"{'='*70}")
            print(f"Title:    {info.get('title', 'N/A')}")
            print(f"Channel:  {info.get('uploader', 'N/A')}")
            print(f"Duration: {info.get('duration', 0) // 60} min {info.get('duration', 0) % 60} sec")
            print(f"Views:    {info.get('view_count', 0):,}")
            print(f"URL:      {url}")
            
            return {
                'url': url,
                'title': info.get('title'),
                'channel': info.get('uploader'),
                'duration': info.get('duration', 0),
                'id': info.get('id'),
            }
            
    except Exception as e:
        print(f"\n❌ Error checking video {index + 1}: {e}")
        return None

if __name__ == "__main__":
    print("\n🔍 Checking your videos (NO downloads)...\n")
    
    videos = []
    for i, url in enumerate(urls):
        video_info = check_video(url, i)
        if video_info:
            videos.append(video_info)
    
    print(f"\n{'='*70}")
    print(f"✅ Found {len(videos)} valid videos")
    print(f"Total duration: {sum(v['duration'] for v in videos) // 60} minutes")
    print(f"{'='*70}")
