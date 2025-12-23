#!/usr/bin/env python3
"""Controlla i timing nel file KTW"""

import zipfile
import json
import sys

ktw_file = "E tu Testo.ktw"

print(f"📂 Analizzando {ktw_file}...\n")

with zipfile.ZipFile(ktw_file, 'r') as z:
    # Leggi lyrics
    lyrics = json.loads(z.read('lyrics.json'))
    
    print(f"📊 Totale righe: {len(lyrics)}\n")
    print("=" * 80)
    print("PRIME 3 RIGHE CON TIMING:")
    print("=" * 80)
    
    for i, lyric in enumerate(lyrics[:3]):
        print(f"\n🎵 Riga {i}:")
        print(f"   Time: {lyric['time']:.2f}s")
        print(f"   Text: '{lyric['text']}'")
        
        words = lyric.get('words', [])
        print(f"   Parole: {len(words)}")
        
        if words:
            print(f"\n   Prime 5 parole:")
            for j, word in enumerate(words[:5]):
                start = word.get('start', 0)
                end = word.get('end', 0)
                duration = end - start
                print(f"      {j+1}. '{word['word']}': {start:.2f}s → {end:.2f}s (durata: {duration:.2f}s)")
    
    print("\n" + "=" * 80)
    print("VERIFICA SINCRONIZZAZIONE:")
    print("=" * 80)
    
    # Controlla se i timing delle parole sono coerenti con il tempo della riga
    for i in range(min(3, len(lyrics))):
        lyric = lyrics[i]
        words = lyric.get('words', [])
        
        if words:
            first_word_start = words[0].get('start', 0)
            line_time = lyric['time']
            diff = abs(first_word_start - line_time)
            
            print(f"\nRiga {i}: tempo riga={line_time:.2f}s, prima parola={first_word_start:.2f}s, diff={diff:.2f}s")
            
            if diff > 1.0:
                print(f"   ⚠️  ATTENZIONE: differenza troppo grande!")
            else:
                print(f"   ✅ OK")
