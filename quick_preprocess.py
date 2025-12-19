# -*- coding: utf-8 -*-
"""Test preprocessing audio veloce"""

import subprocess
import os

print("=" * 60)
print("PREPROCESSING AUDIO per Whisper")
print("=" * 60)

input_file = "temp_youtube_audio.mp3"
output_file = "processed_vocals.wav"

if os.path.exists(output_file):
    print(f"\nFile gia' esistente: {output_file}")
    size_mb = os.path.getsize(output_file) / (1024 * 1024)
    print(f"Dimensione: {size_mb:.2f} MB")
else:
    print(f"\nProcessing: {input_file}")
    print("Applicando: normalizzazione loudness + highpass + 16kHz mono")
    
    cmd = [
        'ffmpeg',
        '-i', input_file,
        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,highpass=f=80',
        '-ar', '16000',
        '-ac', '1',
        '-acodec', 'pcm_s16le',
        '-y',
        output_file
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        size_mb = os.path.getsize(output_file) / (1024 * 1024)
        print(f"\nSUCCESSO! File: {output_file}")
        print(f"Dimensione: {size_mb:.2f} MB")
    else:
        print(f"\nERRORE:")
        print(result.stderr)
