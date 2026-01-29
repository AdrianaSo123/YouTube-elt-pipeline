#!/usr/bin/env python3
import yt_dlp

urls = [
    "https://www.youtube.com/watch?v=P_6vDLq64gE",
    "https://www.youtube.com/watch?v=h3M00JI8Iwo",
    "https://www.youtube.com/watch?v=LsM8fyov0iI",
    "https://www.youtube.com/watch?v=ZkXrTHpnQrQ",
    "https://www.youtube.com/watch?v=y4vurv9usYA",
]

ydl_opts = {'quiet': True, 'no_warnings': True}

for i, url in enumerate(urls, 1):
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            print(f"\n{'='*70}")
            print(f"VIDEO {i}")
            print(f"{'='*70}")
            print(f"Title:    {info.get('title')}")
            print(f"Channel:  {info.get('uploader')}")
            print(f"Duration: {info.get('duration', 0) // 60} min {info.get('duration', 0) % 60} sec")
            print(f"Views:    {info.get('view_count', 0):,}")
    except Exception as e:
        print(f"\n❌ Error checking video {i}: {e}")
