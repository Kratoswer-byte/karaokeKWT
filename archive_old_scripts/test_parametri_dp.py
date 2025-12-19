# -*- coding: utf-8 -*-
"""
Test vari parametri DP per trovare l'ottimale
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import whisper
import json
import numpy as np
from rapidfuzz import fuzz
import re

lyrics_path = "uomo_ragno_lyrics.txt"
audio_path = "processed_vocals.wav"

# Carica testo
with open(lyrics_path, 'r', encoding='utf-8') as f:
    lines = [line.strip() for line in f if line.strip()]

text_words = []
for line_idx, line in enumerate(lines):
    for word in line.split():
        text_words.append({'word': word, 'line': line_idx})

# Carica Whisper (una volta sola)
print("Caricamento Whisper...")
model = whisper.load_model('medium')
result = model.transcribe(audio_path, word_timestamps=True, language='it', verbose=False)

whisper_words = []
for seg in result['segments']:
    if 'words' in seg:
        for w in seg['words']:
            if w['word'].strip():
                whisper_words.append({
                    'word': w['word'].strip(),
                    'start': w['start'],
                    'end': w['end']
                })

print(f"Whisper: {len(whisper_words)} parole")
print(f"Testo: {len(text_words)} parole")

# Funzione similarita
def similarity(text_word, whisper_word):
    tw = re.sub(r'[^\w\s]', '', text_word.lower())
    ww = re.sub(r'[^\w\s]', '', whisper_word.lower())
    return fuzz.ratio(tw, ww) / 100.0

# Test varie combinazioni
configs = [
    # (alpha, beta, gap, nome)
    (1.0, 0.15, 0.5, "Attuale (E tu)"),
    (1.0, 0.10, 0.5, "Meno peso temporale"),
    (1.0, 0.20, 0.5, "Piu peso temporale"),
    (1.2, 0.15, 0.5, "Alpha aumentato"),
    (1.0, 0.15, 0.3, "Gap ridotto"),
    (1.0, 0.15, 0.7, "Gap aumentato"),
    (1.2, 0.10, 0.4, "Bilanciato custom"),
]

print("\n" + "=" * 70)
print("TEST PARAMETRI DP")
print("=" * 70)

best_config = None
best_score = 0

for alpha, beta, gap, name in configs:
    N = len(text_words)
    M = len(whisper_words)
    
    dp = np.zeros((N + 1, M + 1))
    path = [[None] * (M + 1) for _ in range(N + 1)]
    
    for i in range(1, N + 1):
        dp[i][0] = -i * gap
        path[i][0] = ('gap_text', i-1, None)
    
    for j in range(1, M + 1):
        dp[0][j] = -j * gap
        path[0][j] = ('gap_whisper', None, j-1)
    
    for i in range(1, N + 1):
        for j in range(1, M + 1):
            sim = similarity(text_words[i-1]['word'], whisper_words[j-1]['word'])
            
            match_score = dp[i-1][j-1] + alpha * sim
            gap_text = dp[i-1][j] - gap
            gap_whisper = dp[i][j-1] - gap
            
            if match_score >= gap_text and match_score >= gap_whisper:
                dp[i][j] = match_score
                path[i][j] = ('match', i-1, j-1)
            elif gap_text >= gap_whisper:
                dp[i][j] = gap_text
                path[i][j] = ('gap_text', i-1, j)
            else:
                dp[i][j] = gap_whisper
                path[i][j] = ('gap_whisper', i, j-1)
    
    # Backtrack
    alignment = []
    i, j = N, M
    
    while i > 0 or j > 0:
        move, prev_i, prev_j = path[i][j]
        
        if move == 'match':
            sim = similarity(text_words[prev_i]['word'], whisper_words[prev_j]['word'])
            alignment.append(('match', prev_i, prev_j, sim))
            i, j = prev_i, prev_j
        elif move == 'gap_text':
            alignment.append(('gap_text', prev_i, None, 0))
            i = prev_i
        else:
            alignment.append(('gap_whisper', None, prev_j, 0))
            j = prev_j
    
    alignment.reverse()
    
    matched = sum(1 for a in alignment if a[0] == 'match' and a[3] >= 0.7)
    match_rate = matched / len(text_words) * 100
    
    print(f"\n{name:30s} | alpha={alpha:.1f} beta={beta:.2f} gap={gap:.1f}")
    print(f"   Match: {matched}/{len(text_words)} = {match_rate:.1f}%")
    
    if match_rate > best_score:
        best_score = match_rate
        best_config = (alpha, beta, gap, name)

print("\n" + "=" * 70)
print(f"MIGLIORE: {best_config[3]}")
print(f"   alpha={best_config[0]:.1f}, beta={best_config[1]:.2f}, gap={best_config[2]:.1f}")
print(f"   Match rate: {best_score:.1f}%")
print("=" * 70)
