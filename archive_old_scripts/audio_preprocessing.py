"""
Audio Preprocessing per migliorare Whisper ASR
- Separazione voce/musica con Demucs
- Normalizzazione loudness
- Conversione in formato ottimale
"""

import subprocess
import os
import sys

def preprocess_audio_for_whisper(input_audio, output_audio="processed_vocals.wav"):
    """
    Preprocessing completo dell'audio per migliorare Whisper
    
    Args:
        input_audio: File audio di input (MP3, WAV, etc.)
        output_audio: File audio di output (WAV ottimizzato)
    
    Returns:
        Path del file processato
    """
    
    print("=" * 60)
    print("🎵 AUDIO PREPROCESSING PER WHISPER")
    print("=" * 60)
    
    # ========================================================================
    # STEP 1: Separazione voce/musica con Demucs
    # ========================================================================
    print("\n🎤 STEP 1: Separazione voce con Demucs...")
    print("   (Questo può richiedere 1-2 minuti)")
    
    try:
        # Demucs salva in: separated/htdemucs/<nome_file>/vocals.wav
        cmd = [
            'demucs',
            '--two-stems=vocals',  # Solo voce
            '-n', 'htdemucs',      # Modello Hybrid Transformer
            input_audio
        ]
        
        print(f"   Comando: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"   ⚠️  Demucs non disponibile o errore:")
            print(f"   {result.stderr}")
            print(f"   Procedo senza separazione voce...")
            vocals_file = input_audio
        else:
            # Trova il file vocals generato
            base_name = os.path.splitext(os.path.basename(input_audio))[0]
            vocals_file = os.path.join('separated', 'htdemucs', base_name, 'vocals.wav')
            
            if os.path.exists(vocals_file):
                print(f"   ✅ Voce separata: {vocals_file}")
            else:
                print(f"   ⚠️  File vocals non trovato, uso originale")
                vocals_file = input_audio
    
    except FileNotFoundError:
        print(f"   ⚠️  Demucs non installato!")
        print(f"   Installa con: pip install demucs")
        print(f"   Procedo senza separazione voce...")
        vocals_file = input_audio
    
    # ========================================================================
    # STEP 2: Normalizzazione loudness + Conversione formato
    # ========================================================================
    print(f"\n🔊 STEP 2: Normalizzazione e conversione...")
    
    # Formato ottimale per Whisper:
    # - WAV (non compresso)
    # - 16 kHz sample rate (ottimale per speech)
    # - Mono (riduce dimensione senza perdere info)
    # - Loudness normalizzata a -14 LUFS
    
    try:
        cmd = [
            'ffmpeg',
            '-i', vocals_file,
            '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',  # Normalizzazione loudness
            '-ar', '16000',      # 16 kHz (ottimale per speech/singing)
            '-ac', '1',          # Mono
            '-acodec', 'pcm_s16le',  # WAV 16-bit
            '-y',                # Sovrascrivi se esiste
            output_audio
        ]
        
        print(f"   Conversione a WAV 16kHz mono con loudnorm...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"   ⚠️  Errore ffmpeg:")
            print(f"   {result.stderr}")
            return None
        
        print(f"   ✅ Audio processato: {output_audio}")
        
        # Mostra dimensione file
        size_mb = os.path.getsize(output_audio) / (1024 * 1024)
        print(f"   📊 Dimensione: {size_mb:.2f} MB")
        
        return output_audio
    
    except FileNotFoundError:
        print(f"   ❌ FFmpeg non trovato!")
        print(f"   Installa FFmpeg: https://ffmpeg.org/download.html")
        return None
    
    except Exception as e:
        print(f"   ❌ Errore: {e}")
        return None


def preprocess_simple(input_audio, output_audio="processed_simple.wav"):
    """
    Preprocessing semplice senza Demucs (più veloce)
    Solo normalizzazione + conversione formato
    """
    
    print("=" * 60)
    print("🎵 AUDIO PREPROCESSING SEMPLICE")
    print("=" * 60)
    
    try:
        cmd = [
            'ffmpeg',
            '-i', input_audio,
            '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,highpass=f=80',  # Loudnorm + filtro bassi
            '-ar', '16000',      # 16 kHz
            '-ac', '1',          # Mono
            '-acodec', 'pcm_s16le',
            '-y',
            output_audio
        ]
        
        print(f"\n🔊 Conversione + Normalizzazione...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"   ⚠️  Errore ffmpeg: {result.stderr}")
            return None
        
        print(f"   ✅ Audio processato: {output_audio}")
        size_mb = os.path.getsize(output_audio) / (1024 * 1024)
        print(f"   📊 Dimensione: {size_mb:.2f} MB")
        
        return output_audio
    
    except Exception as e:
        print(f"   ❌ Errore: {e}")
        return None


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Uso:")
        print("  py audio_preprocessing.py <input.mp3> [output.wav]")
        print("\nOpzioni:")
        print("  --simple    Preprocessing semplice (senza Demucs)")
        print("  --full      Preprocessing completo con Demucs (default)")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) >= 3 else "processed_audio.wav"
    
    use_simple = '--simple' in sys.argv
    
    if use_simple:
        result = preprocess_simple(input_file, output_file)
    else:
        result = preprocess_full(input_file, output_file)
    
    if result:
        print(f"\n✅ PREPROCESSING COMPLETATO!")
        print(f"   Usa questo file con Whisper: {result}")
    else:
        print(f"\n❌ PREPROCESSING FALLITO")
        sys.exit(1)
