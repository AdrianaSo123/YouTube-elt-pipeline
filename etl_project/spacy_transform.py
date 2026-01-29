#!/usr/bin/env python3
"""
Step 3: Transform transcripts with spaCy
Extract structured data from unstructured text
"""

import json
import spacy
from pathlib import Path
from collections import Counter


class SpacyTransformer:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.transcripts_dir = self.data_dir / "transcripts"
        self.structured_dir = self.data_dir / "structured"
        self.structured_dir.mkdir(exist_ok=True)
        
        # Load spaCy model
        print("📦 Loading spaCy model...")
        try:
            self.nlp = spacy.load("en_core_web_sm")
            print("✅ spaCy model loaded!")
        except OSError:
            print("❌ spaCy model not found. Installing...")
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")
            print("✅ spaCy model installed and loaded!")
    
    def process_transcript(self, transcript_file):
        """
        Transform unstructured transcript into structured data using spaCy
        """
        print(f"\n{'='*70}")
        print(f"🔄 PROCESSING: {transcript_file.name}")
        print(f"{'='*70}")
        
        # Load transcript
        with open(transcript_file, 'r', encoding='utf-8') as f:
            text = f.read()
        
        print(f"📝 Text length: {len(text)} characters")
        print(f"📊 Processing with spaCy...")
        
        # Process with spaCy
        doc = self.nlp(text)
        
        # Extract structured information
        entities = []
        for ent in doc.ents:
            entities.append({
                'text': ent.text,
                'label': ent.label_,
                'start': ent.start_char,
                'end': ent.end_char,
            })
        
        # Count entity types
        entity_counts = Counter([ent.label_ for ent in doc.ents])
        
        # Extract sentences
        sentences = [sent.text.strip() for sent in doc.sents]
        
        # Extract noun chunks (key phrases)
        noun_chunks = [chunk.text for chunk in doc.noun_chunks]
        
        # Part-of-speech statistics
        pos_counts = Counter([token.pos_ for token in doc])
        
        # Get tokens (words)
        tokens = [token.text for token in doc if not token.is_space]
        
        # Create structured data
        structured_data = {
            'source_file': transcript_file.name,
            'statistics': {
                'char_count': len(text),
                'word_count': len(tokens),
                'sentence_count': len(sentences),
                'entity_count': len(entities),
                'noun_chunk_count': len(noun_chunks),
            },
            'entities': entities,
            'entity_types': dict(entity_counts),
            'pos_distribution': dict(pos_counts),
            'sentences': sentences[:10],  # First 10 sentences
            'noun_chunks': noun_chunks[:50],  # Top 50 noun chunks
            'key_insights': self._extract_insights(doc, entity_counts),
        }
        
        # Save structured data
        output_file = self.structured_dir / f"{transcript_file.stem}_structured.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(structured_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Structured data saved!")
        print(f"   Entities found: {len(entities)}")
        print(f"   Sentences: {len(sentences)}")
        print(f"   Output: {output_file}")
        
        self._print_summary(structured_data)
        
        return structured_data
    
    def _extract_insights(self, doc, entity_counts):
        """Extract key insights from the document"""
        insights = {
            'most_common_entity_type': entity_counts.most_common(1)[0][0] if entity_counts else None,
            'has_person_mentions': 'PERSON' in entity_counts,
            'has_organization_mentions': 'ORG' in entity_counts,
            'has_location_mentions': 'GPE' in entity_counts or 'LOC' in entity_counts,
            'has_date_time_mentions': 'DATE' in entity_counts or 'TIME' in entity_counts,
        }
        return insights
    
    def _print_summary(self, data):
        """Print a summary of the structured data"""
        print(f"\n📊 SUMMARY:")
        print(f"   Words: {data['statistics']['word_count']:,}")
        print(f"   Sentences: {data['statistics']['sentence_count']}")
        print(f"   Named Entities: {data['statistics']['entity_count']}")
        
        if data['entity_types']:
            print(f"\n🏷️  TOP ENTITY TYPES:")
            for entity_type, count in sorted(
                data['entity_types'].items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:5]:
                print(f"      {entity_type}: {count}")
    
    def process_all_transcripts(self):
        """Process all transcript files"""
        print("\n" + "="*70)
        print("SPACY NLP PROCESSING - TRANSFORM STEP")
        print("="*70)
        
        # Find all transcript text files
        transcript_files = list(self.transcripts_dir.glob("*.txt"))
        
        if not transcript_files:
            print("❌ No transcript files found!")
            print(f"   Looking in: {self.transcripts_dir}")
            return []
        
        print(f"\n📁 Found {len(transcript_files)} transcript(s)")
        
        results = []
        for i, transcript_file in enumerate(transcript_files, 1):
            print(f"\n{'█'*70}")
            print(f"█ TRANSCRIPT {i}/{len(transcript_files)}")
            print(f"{'█'*70}")
            
            result = self.process_transcript(transcript_file)
            results.append(result)
        
        print(f"\n\n{'='*70}")
        print(f"✅ TRANSFORMATION COMPLETE!")
        print(f"{'='*70}")
        print(f"Processed: {len(results)} transcripts")
        print(f"Structured data saved in: {self.structured_dir}")
        print(f"{'='*70}\n")
        
        return results


def main():
    transformer = SpacyTransformer(data_dir="data")
    transformer.process_all_transcripts()


if __name__ == "__main__":
    main()
