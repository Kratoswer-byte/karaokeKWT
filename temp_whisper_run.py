
import whisper
import json
import sys
import time
import io

# Fix encoding per Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

print("▶️  Caricamento modello...", flush=True)
start = time.time()
model = whisper.load_model('medium')
print(f"✓ Modello caricato in {time.time()-start:.1f}s", flush=True)

print("▶️  Analisi audio...", flush=True)
result = model.transcribe('processed_vocals_demucs.wav', word_timestamps=True, language='it', verbose=False)

print("▶️  Salvataggio risultati...", flush=True)
with open('whisper_result_temp.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False)

total_words = sum(len(seg.get('words', [])) for seg in result['segments'])
print(f"✓ Parole riconosciute: {total_words}", flush=True)
print(f"✓ Segmenti: {len(result['segments'])}", flush=True)
