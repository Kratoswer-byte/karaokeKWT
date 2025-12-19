"""
Test: Ricrea il file KTW "E tu..." con il nuovo sistema di timing multipli
"""
import os
import sys

print("🎯 RICREAZIONE FILE KTW CON SISTEMA TIMING MULTIPLI")
print("=" * 70)
print()

# Verifica che i file necessari esistano
audio_file = "test_audio.mp3"  # Devi avere l'audio originale
ktw_file = "E tu... (Testo).ktw"

if not os.path.exists(audio_file):
    print("❌ ERRORE: File audio 'test_audio.mp3' non trovato!")
    print()
    print("Per testare il sistema, devi:")
    print("1. Estrarre l'audio dal file .ktw esistente:")
    print("   import zipfile")
    print("   with zipfile.ZipFile('E tu... (Testo).ktw') as z:")
    print("       z.extract('audio.mp3')")
    print("       # Rinomina in test_audio.mp3")
    print()
    print("2. Oppure usa AVVIA_GUI.py per creare un nuovo karaoke")
    sys.exit(1)

# Estrai il testo dal file esistente per usarlo nel test
print("📖 Estrazione testo dal file KTW esistente...")
import zipfile
import json

try:
    with zipfile.ZipFile(ktw_file, 'r') as ktw:
        lyrics_json = ktw.read('lyrics.json').decode('utf-8')
        lyrics = json.loads(lyrics_json)
    
    # Ricostruisci il testo
    text_lines = [line['text'] for line in lyrics[:20]]  # Prime 20 righe (fino a dove ha audio)
    lyrics_text = '\n'.join(text_lines)
    
    print(f"✅ Estratto testo: {len(text_lines)} righe")
    print()
    print("Testo estratto:")
    print("-" * 70)
    print(lyrics_text[:300] + "...")
    print("-" * 70)
    print()
    
except Exception as e:
    print(f"❌ Errore estrazione: {e}")
    sys.exit(1)

# Ora crea un nuovo file KTW con il sistema migliorato
print("🚀 Creazione nuovo file KTW con timing multipli...")
print()

from karaoke_player.pipeline import create_ktw_from_audio

def my_progress(percent, status):
    bar_length = 40
    filled = int(bar_length * percent / 100)
    bar = '█' * filled + '░' * (bar_length - filled)
    print(f"\r{bar} {percent}% - {status}", end='', flush=True)

try:
    output_file = "E tu... (Testo)_NUOVO.ktw"
    
    create_ktw_from_audio(
        audio_path=audio_file,
        lyrics_text=lyrics_text,
        output_path=output_file,
        title="E tu... (TEST TIMING MULTIPLI)",
        artist="Claudio Baglioni",
        theme="neon",
        separate_vocals=False,
        auto_sync=True,
        progress_callback=my_progress
    )
    
    print()
    print()
    print("=" * 70)
    print("✅ FILE CREATO CON SUCCESSO!")
    print(f"   Nuovo file: {output_file}")
    print()
    print("🔍 Verifica il nuovo file:")
    print(f"   1. Analizza: py quick_check.py")
    print(f"   2. Gioca: py gui_modern.py")
    print("=" * 70)
    
except Exception as e:
    print()
    print(f"❌ ERRORE: {e}")
    import traceback
    traceback.print_exc()
