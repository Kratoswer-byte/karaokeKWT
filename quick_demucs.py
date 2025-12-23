# -*- coding: utf-8 -*-
"""
Separazione voce usando API Demucs direttamente
Evita problema torchaudio salvando con soundfile
"""

import torch
import soundfile as sf
import numpy as np
from demucs.pretrained import get_model
from demucs.apply import apply_model
import subprocess
import os
import sys
import io

# Fix encoding per Windows (emoji UTF-8)
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

print("=" * 60)
print("SEPARAZIONE VOCE con Demucs (API diretta)")
print("=" * 60)

input_file = "temp_youtube_audio.mp3"
output_vocals = "processed_vocals_demucs.wav"  # Per Whisper
output_instrumental = "processed_instrumental_demucs.wav"  # Per player (karaoke)

# Verifica che il file di input esista
if not os.path.exists(input_file):
    print(f"\n❌ ERRORE: File non trovato: {input_file}")
    print("   Assicurati che il download YouTube sia completato.")
    sys.exit(1)

file_size_mb = os.path.getsize(input_file) / 1024 / 1024
print(f"\n✅ File trovato: {input_file} ({file_size_mb:.2f} MB)")

try:
    # Step 1: Carica audio con soundfile (evita problema torchcodec)
    print(f"\nStep 1: Caricamento audio...")
    audio_data, sr = sf.read(input_file, always_2d=True)
    # Converti a tensor PyTorch (channels, samples)
    waveform = torch.from_numpy(audio_data.T).float()
    print(f"   Sample rate: {sr} Hz")
    print(f"   Canali: {waveform.shape[0]}")
    print(f"   Durata: {waveform.shape[1] / sr:.1f}s")
    
    # Step 2: Carica modello Demucs
    print(f"\nStep 2: Caricamento modello Demucs htdemucs...")
    print("   (Prima volta scarica ~700MB)")
    model = get_model('htdemucs')
    model.eval()
    print("   Modello caricato!")
    
    # Step 3: Separazione
    print(f"\nStep 3: Separazione voce/musica...")
    print("   (Questo richiede 1-2 minuti)")
    
    with torch.no_grad():
        # Demucs richiede stereo (2 canali)
        if waveform.shape[0] == 1:
            # Mono -> Stereo (duplica canale)
            waveform = waveform.repeat(2, 1)
        elif waveform.shape[0] > 2:
            # Se più di 2 canali, prendi primi 2
            waveform = waveform[:2, :]
        
        # Resample se necessario
        if sr != model.samplerate:
            print(f"   Resampling {sr} -> {model.samplerate} Hz...")
            from scipy import signal
            num_samples = int(waveform.shape[1] * model.samplerate / sr)
            waveform_np = waveform.numpy()
            resampled = signal.resample(waveform_np, num_samples, axis=1)
            waveform = torch.from_numpy(resampled).float()
            sr = model.samplerate
        
        # Aggiungi batch dimension
        waveform = waveform.unsqueeze(0)
        
        # Applica modello
        sources = apply_model(model, waveform)
        
        # Estrai voce E strumentale
        vocals = sources[0, model.sources.index('vocals')]
        
        # Crea mix strumentale (tutto tranne voce)
        # htdemucs ha: drums, bass, other, vocals
        instrumental = sources[0].sum(0) - vocals  # Somma tutto e togli voce
    
    print("   Separazione completata!")
    
    # Step 4: Salva VOCALS (per Whisper) - 16kHz mono
    print(f"\nStep 4a: Salvataggio VOCALS per Whisper (16kHz mono)...")
    
    temp_vocals = "temp_vocals_raw.wav"
    sf.write(temp_vocals, vocals.T.cpu().numpy(), sr)
    
    cmd_vocals = [
        r'C:\ffmpeg\bin\ffmpeg.exe',
        '-i', temp_vocals,
        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
        '-ar', '16000',
        '-ac', '1',
        '-acodec', 'pcm_s16le',
        '-y',
        output_vocals
    ]
    
    result = subprocess.run(cmd_vocals, capture_output=True, text=True)
    os.remove(temp_vocals)
    
    if result.returncode != 0:
        print(f"   ERRORE ffmpeg vocals: {result.stderr}")
        sys.exit(1)
    
    size_vocals = os.path.getsize(output_vocals) / (1024 * 1024)
    print(f"   ✓ {output_vocals} ({size_vocals:.2f} MB)")
    
    # Step 4b: Salva INSTRUMENTAL (per player) - qualità originale
    print(f"\nStep 4b: Salvataggio INSTRUMENTAL per player (qualità alta)...")
    
    temp_instrumental = "temp_instrumental_raw.wav"
    sf.write(temp_instrumental, instrumental.T.cpu().numpy(), sr)
    
    cmd_instrumental = [
        r'C:\ffmpeg\bin\ffmpeg.exe',
        '-i', temp_instrumental,
        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
        '-ar', '44100',  # Mantieni qualità alta per playback
        '-ac', '2',      # Stereo per player
        '-acodec', 'pcm_s16le',
        '-y',
        output_instrumental
    ]
    
    result = subprocess.run(cmd_instrumental, capture_output=True, text=True)
    os.remove(temp_instrumental)
    
    if result.returncode != 0:
        print(f"   ERRORE ffmpeg instrumental: {result.stderr}")
        sys.exit(1)
    
    size_instr = os.path.getsize(output_instrumental) / (1024 * 1024)
    print(f"   ✓ {output_instrumental} ({size_instr:.2f} MB)")
    
    print(f"\n{'='*60}")
    print(f"SUCCESSO! Creati 2 file:")
    print(f"  1. {output_vocals} - Per Whisper/analisi")
    print(f"  2. {output_instrumental} - Per player karaoke (senza voce)")
    print(f"{'='*60}")

except Exception as e:
    print(f"\nERRORE: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
