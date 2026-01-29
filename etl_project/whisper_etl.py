#!/usr/bin/env python3
"""
YouTube ETL Pipeline with Whisper
Step 1: Extract (Download videos)
Step 2: Transform with Whisper (Audio → Text)
Step 3: Transform with spaCy (Text → Structured Data)
"""

import os
import json
from pathlib import Path
import yt_dlp
import whisper
from datetime import datetime


class YouTubeWhisperETL:
    def __init__(self, output_dir="data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        self.audio_dir = self.output_dir / "audio"
        self.transcripts_dir = self.output_dir / "transcripts"
        self.structured_dir = self.output_dir / "structured"
        
        for dir in [self.audio_dir, self.transcripts_dir, self.structured_dir]:
            dir.mkdir(exist_ok=True)
        
        print("📁 Directory structure created:")
        print(f"   Audio files: {self.audio_dir}")
        print(f"   Transcripts: {self.transcripts_dir}")
        print(f"   Structured data: {self.structured_dir}")
        
        # Whisper model (we'll load it when needed)
        self.whisper_model = None
    
    def download_video_audio(self, url):
        """
        EXTRACT: Download video as audio file (saves space vs full video)
        """
        print(f"\n{'='*70}")
        print(f"📥 STEP 1: EXTRACTING AUDIO")
        print(f"{'='*70}")
        print(f"URL: {url}")
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': str(self.audio_dir / '%(id)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': False,
            'no_warnings': False,
            # Fix for 403 errors
            'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                
                video_id = info.get('id')
                title = info.get('title')
                channel = info.get('uploader')
                duration = info.get('duration')
                
                audio_file = self.audio_dir / f"{video_id}.mp3"
                
                print(f"\n✅ Audio downloaded successfully!")
                print(f"   Title: {title}")
                print(f"   Channel: {channel}")
                print(f"   Duration: {duration // 60}:{duration % 60:02d}")
                print(f"   File: {audio_file}")
                
                return {
                    'video_id': video_id,
                    'title': title,
                    'channel': channel,
                    'duration': duration,
                    'audio_file': str(audio_file),
                    'url': url,
                }
                
        except Exception as e:
            print(f"\n❌ Error downloading audio: {e}")
            return None
    
    def transcribe_with_whisper(self, audio_file, video_info):
        """
        TRANSFORM: Use Whisper to transcribe audio to text
        """
        print(f"\n{'='*70}")
        print(f"🎤 STEP 2: TRANSCRIBING WITH WHISPER")
        print(f"{'='*70}")
        print(f"Audio file: {audio_file}")
        
        # Load Whisper model if not already loaded
        if self.whisper_model is None:
            print("📦 Loading Whisper model (this may take a moment)...")
            # Using 'base' model - good balance of speed and accuracy
            # Options: tiny, base, small, medium, large
            self.whisper_model = whisper.load_model("base")
            print("✅ Whisper model loaded!")
        
        try:
            print("🔄 Transcribing... (this may take a few minutes)")
            result = self.whisper_model.transcribe(audio_file)
            
            transcript_text = result["text"]
            
            # Save transcript
            video_id = video_info['video_id']
            transcript_file = self.transcripts_dir / f"{video_id}.txt"
            
            with open(transcript_file, 'w', encoding='utf-8') as f:
                f.write(transcript_text)
            
            # Save detailed transcript with metadata
            detailed_file = self.transcripts_dir / f"{video_id}_detailed.json"
            transcript_data = {
                'video_id': video_id,
                'title': video_info['title'],
                'channel': video_info['channel'],
                'url': video_info['url'],
                'transcript': transcript_text,
                'language': result.get('language'),
                'segments': result.get('segments', []),
                'transcribed_at': datetime.now().isoformat(),
            }
            
            with open(detailed_file, 'w', encoding='utf-8') as f:
                json.dump(transcript_data, f, indent=2, ensure_ascii=False)
            
            print(f"\n✅ Transcription complete!")
            print(f"   Text length: {len(transcript_text)} characters")
            print(f"   Word count: ~{len(transcript_text.split())} words")
            print(f"   Language: {result.get('language', 'unknown')}")
            print(f"   Saved to: {transcript_file}")
            
            return transcript_data
            
        except Exception as e:
            print(f"\n❌ Error during transcription: {e}")
            return None
    
    def process_video(self, url):
        """
        Complete pipeline for one video: Download → Transcribe
        """
        print(f"\n{'#'*70}")
        print(f"# PROCESSING VIDEO")
        print(f"{'#'*70}")
        
        # Check if already processed
        # Extract video ID from URL
        import re
        video_id_match = re.search(r'[?&]v=([^&]+)', url)
        if video_id_match:
            video_id = video_id_match.group(1)
            transcript_file = self.transcripts_dir / f"{video_id}.txt"
            
            if transcript_file.exists():
                print(f"⏭️  SKIPPING: Transcript already exists for {video_id}")
                print(f"   File: {transcript_file}")
                return {'skipped': True, 'video_id': video_id}
        
        # Step 1: Download audio
        video_info = self.download_video_audio(url)
        if not video_info:
            return None
        
        # Step 2: Transcribe with Whisper
        transcript_data = self.transcribe_with_whisper(
            video_info['audio_file'],
            video_info
        )
        
        return transcript_data


def main():
    print("\n" + "="*70)
    print("YOUTUBE → WHISPER → SPACY ETL PIPELINE")
    print("="*70)
    
    # Your 10 TED videos
    urls = [
        "https://www.youtube.com/watch?v=5MuIMqhT8DM",  # Sleep
        "https://www.youtube.com/watch?v=BHY0FxzoKZE",  # Exercise
        "https://www.youtube.com/watch?v=hJP5GqnTrNo",  # AI Education
        "https://www.youtube.com/watch?v=P6FORpg0KVo",  # Duolingo
        "https://www.youtube.com/watch?v=arj7oStGLkU",  # Procrastination
        "https://www.youtube.com/watch?v=P_6vDLq64gE",  # Spotting liars
        "https://www.youtube.com/watch?v=h3M00JI8Iwo",  # Reading minds
        "https://www.youtube.com/watch?v=LsM8fyov0iI",  # Blood flow
        "https://www.youtube.com/watch?v=ZkXrTHpnQrQ",  # ChatGPT language
        "https://www.youtube.com/watch?v=y4vurv9usYA",  # Autism
    ]
    
    etl = YouTubeWhisperETL(output_dir="data")
    
    print("\n🎯 Ready to process 10 videos")
    print("⚠️  This will:")
    print("   - Download audio files (~200-350 MB)")
    print("   - Run Whisper transcription (~20-30 minutes total)")
    print("   - Require ~2-3 GB for Whisper model + data")
    
    choice = input("\nContinue? (yes/no): ").strip().lower()
    
    if choice != 'yes':
        print("❌ Cancelled.")
        return
    
    results = []
    
    for i, url in enumerate(urls, 1):
        print(f"\n\n{'█'*70}")
        print(f"█ VIDEO {i}/{len(urls)}")
        print(f"{'█'*70}")
        
        result = etl.process_video(url)
        if result:
            results.append(result)
    
    print(f"\n\n{'='*70}")
    print(f"✅ EXTRACTION & TRANSCRIPTION COMPLETE!")
    print(f"{'='*70}")
    print(f"Successfully processed: {len(results)}/{len(urls)} videos")
    print(f"Next step: Process transcripts with spaCy for NLP")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
