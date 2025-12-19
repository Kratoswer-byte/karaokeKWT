"""
Script per testare rapidamente se Whisper + Matching funzionano
"""
import sys
sys.path.insert(0, '.')

from karaoke_player.utils import sync_lyrics_with_audio

# Leggi testo
with open("E tu... (Testo).txt", 'r', encoding='utf-8') as f:
    lyrics_text = f.read()

print("🚀 Test Whisper + Matching MIGLIORATO")
print("="*80)

# Esegui sincronizzazione
result = sync_lyrics_with_audio(
    "E tu... (Testo).mp3",
    lyrics_text,
    method='whisper'
)

print("\n" + "="*80)
print(f"✅ COMPLETATO: {len(result)} righe processate")

# Conta parole
total_words = 0
estimated_words = 0
for line in result:
    if 'words' in line:
        for word in line['words']:
            total_words += 1
            if 'timings' in word and word['timings']:
                if word['timings'][0].get('similarity', 1.0) == 0.0:
                    estimated_words += 1

print(f"📊 Parole totali: {total_words}")
print(f"⚠ Parole stimate: {estimated_words} ({estimated_words/total_words*100:.1f}%)")
print(f"✓ Parole valide: {total_words - estimated_words} ({(total_words-estimated_words)/total_words*100:.1f}%)")
