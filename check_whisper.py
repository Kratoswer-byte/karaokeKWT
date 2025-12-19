import whisper
import json

print("Caricamento Whisper MEDIUM...")
model = whisper.load_model('medium')

print("Trascrizione in corso...")
result = model.transcribe('temp_youtube_audio.mp3', word_timestamps=True, language='it')

words = []
for seg in result['segments']:
    if 'words' in seg:
        for w in seg['words']:
            words.append({
                'word': w['word'].strip(),
                'start': w['start'],
                'end': w['end']
            })

print(f"\n=== WHISPER OUTPUT ===")
print(f"Parole totali: {len(words)}")
print(f"\nPrime 50 parole:")
for i, w in enumerate(words[:50], 1):
    print(f"{i:3d}. [{w['start']:6.1f}s] {w['word']}")

json.dump({'text': result['text'], 'words': words}, 
          open('whisper_debug.json', 'w', encoding='utf-8'), 
          ensure_ascii=False, indent=2)

print(f"\n\nSalvato in whisper_debug.json")
print(f"\nTesto completo riconosciuto:")
print(result['text'])
