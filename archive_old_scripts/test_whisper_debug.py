#!/usr/bin/env python3
"""
Debug Whisper - Verifica cosa riconosce esattamente
"""

import whisper
import json

print("🔍 DEBUG WHISPER")
print("=" * 60)

audio_path = "temp_youtube_audio.mp3"

print(f"\n📂 Audio: {audio_path}")
print(f"🎤 Caricamento Whisper MEDIUM...")

model = whisper.load_model('medium')

# Prova senza word_timestamps prima
print(f"\n🔄 Trascrizione SENZA word_timestamps...")
result_simple = model.transcribe(audio_path, language='it', verbose=False)

print(f"\n📝 TESTO COMPLETO RICONOSCIUTO:")
print("=" * 60)
print(result_simple['text'])
print("=" * 60)

print(f"\n📊 Numero di segmenti: {len(result_simple['segments'])}")

print(f"\n📋 PRIMI 10 SEGMENTI:")
for i, seg in enumerate(result_simple['segments'][:10], 1):
    print(f"\n{i}. [{seg['start']:.1f}s - {seg['end']:.1f}s]")
    print(f"   Testo: {seg['text']}")

# Ora con word_timestamps
print(f"\n\n🔄 Trascrizione CON word_timestamps...")
result_words = model.transcribe(audio_path, word_timestamps=True, language='it', verbose=False)

# Conta parole
total_words = 0
for seg in result_words['segments']:
    if 'words' in seg:
        total_words += len(seg['words'])

print(f"\n📊 Parole totali con timestamp: {total_words}")

# Mostra prime 50 parole
print(f"\n📋 PRIME 50 PAROLE:")
word_count = 0
for seg in result_words['segments']:
    if 'words' in seg:
        for w in seg['words']:
            word_count += 1
            if word_count <= 50:
                print(f"{word_count:3d}. [{w['start']:6.2f}s] '{w['word']}'")

# Salva tutto
with open('whisper_full_debug.json', 'w', encoding='utf-8') as f:
    json.dump({
        'simple': result_simple,
        'with_words': result_words
    }, f, indent=2, ensure_ascii=False)

print(f"\n💾 Debug completo salvato in: whisper_full_debug.json")
