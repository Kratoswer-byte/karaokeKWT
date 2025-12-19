#!/usr/bin/env python
"""
Test: Verifica quante parole Whisper REALMENTE riconosce
Senza fare matching con il testo - solo conta pura
"""

import whisper
import sys
import zipfile
import tempfile
import os

if len(sys.argv) < 2:
    print("Uso: py test_whisper_raw.py <file.ktw o audio.mp3>")
    sys.exit(1)

input_file = sys.argv[1]

# Se è un KTW, estrai l'audio
if input_file.endswith('.ktw'):
    print(f"📦 Estrazione audio da {input_file}...")
    with zipfile.ZipFile(input_file, 'r') as z:
        temp_dir = tempfile.mkdtemp()
        audio_path = os.path.join(temp_dir, 'audio.mp3')
        with open(audio_path, 'wb') as f:
            f.write(z.read('audio.mp3'))
    print(f"✓ Audio estratto in: {audio_path}")
else:
    audio_path = input_file

print("🔍 TEST RAW WHISPER - Quante parole riconosce VERAMENTE?")
print("="*80)

# Carica modello base
print("📦 Caricamento modello base...")
model = whisper.load_model("base")

# Trascrivi
print("🎤 Trascrizione in corso...")
result = model.transcribe(
    audio_path,
    word_timestamps=True,
    language='it',
    verbose=False,
    beam_size=3,
    best_of=3,
    temperature=0.0,
    no_speech_threshold=0.5,
    condition_on_previous_text=True
)

# Conta parole
total_words = 0
segments_count = len(result.get('segments', []))

print(f"\n📊 RISULTATI:")
print(f"Segmenti riconosciuti: {segments_count}")
print(f"\nDettaglio parole per segmento:")

for i, segment in enumerate(result.get('segments', [])):
    words = segment.get('words', [])
    total_words += len(words)
    
    print(f"\nSegmento {i+1} ({segment['start']:.1f}s - {segment['end']:.1f}s):")
    print(f"  Testo: \"{segment['text']}\"")
    print(f"  Parole riconosciute: {len(words)}")
    
    # Mostra prime 5 parole
    for j, w in enumerate(words[:5]):
        print(f"    {j+1}. '{w['word']}' @ {w['start']:.2f}s")
    if len(words) > 5:
        print(f"    ... e altre {len(words)-5} parole")

print(f"\n{'='*80}")
print(f"🎯 TOTALE PAROLE RICONOSCIUTE DA WHISPER: {total_words}")
print(f"{'='*80}\n")

# Durata totale
if result.get('segments'):
    last_segment = result['segments'][-1]
    duration = last_segment.get('end', 0)
    print(f"Durata audio analizzata: {duration:.1f} secondi")
    print(f"Media parole/minuto: {(total_words / duration * 60):.1f}")
