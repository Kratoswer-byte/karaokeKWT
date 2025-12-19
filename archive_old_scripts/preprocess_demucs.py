# -*- coding: utf-8 -*-
"""
Preprocessing con Demucs per separare voce
"""

import subprocess
import os
import sys

print("=" * 60)
print("SEPARAZIONE VOCE con Demucs")
print("=" * 60)

input_file = "temp_youtube_audio.mp3"
output_file = "processed_vocals_demucs.wav"

# Step 1: Demucs separation
print("\nStep 1: Separazione voce con Demucs...")
print("(Questo richiede 1-2 minuti)")

try:
    cmd = [
        sys.executable,  # Python interpreter
        '-m', 'demucs',
        '--two-stems=vocals',
        '-n', 'htdemucs',
        input_file
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"ERRORE Demucs:")
        print(result.stderr)
        print("\nInstalla con: pip install demucs")
        sys.exit(1)
    
    # Trova vocals
    base_name = os.path.splitext(os.path.basename(input_file))[0]
    vocals_path = os.path.join('separated', 'htdemucs', base_name, 'vocals.wav')
    
    if not os.path.exists(vocals_path):
        print(f"ERRORE: File vocals non trovato in {vocals_path}")
        sys.exit(1)
    
    print(f"OK! Voce separata: {vocals_path}")
    
    # Step 2: Normalizzazione + 16kHz mono
    print("\nStep 2: Normalizzazione + conversione...")
    
    cmd = [
        'ffmpeg',
        '-i', vocals_path,
        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
        '-ar', '16000',
        '-ac', '1',
        '-acodec', 'pcm_s16le',
        '-y',
        output_file
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"ERRORE ffmpeg:")
        print(result.stderr)
        sys.exit(1)
    
    size_mb = os.path.getsize(output_file) / (1024 * 1024)
    print(f"\nSUCCESSO!")
    print(f"File: {output_file}")
    print(f"Dimensione: {size_mb:.2f} MB")
    print(f"\nUsa questo file per il test!")

except Exception as e:
    print(f"ERRORE: {e}")
    sys.exit(1)
