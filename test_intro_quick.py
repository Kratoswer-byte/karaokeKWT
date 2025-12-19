# -*- coding: utf-8 -*-
"""Test rapido intro detection con file esistenti"""

import json
from karaoke_dp_optimized import DPAlignerOptimized

# Carica lyrics
with open('temp_lyrics.txt', 'r', encoding='utf-8') as f:
    lines = [l.strip() for l in f if l.strip()]

all_words = []
for line in lines:
    all_words.extend(line.split())

# Carica Whisper
with open('whisper_result_temp.json', 'r', encoding='utf-8') as f:
    result = json.load(f)

whisper_words = []
for seg in result['segments']:
    if 'words' in seg:
        for w in seg['words']:
            whisper_words.append({
                'word': w['word'].strip(),
                'start': w['start'],
                'end': w['end']
            })

print(f"📝 Lyrics: {len(all_words)} parole")
print(f"🎤 Whisper: {len(whisper_words)} parole")
print(f"Prime 5 lyrics: {all_words[:5]}")
print(f"Prime 5 Whisper: {[w['word'] for w in whisper_words[:5]]}")
print()

# Test intro detection
aligner = DPAlignerOptimized(skip_intro=True)
text_tokens = aligner.index_occurrences(all_words)

intro_timestamp = aligner.detect_singing_start(text_tokens, whisper_words)

print()
if intro_timestamp > 0:
    print(f"✅ SUCCESSO! Intro rilevata: {intro_timestamp:.1f}s")
else:
    print(f"❌ FALLITO: Nessun intro rilevato")
