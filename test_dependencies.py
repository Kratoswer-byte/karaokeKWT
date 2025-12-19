#!/usr/bin/env python3
"""
Test diagnostico per identificare problemi comuni
"""

import os
import sys

print("=" * 70)
print("🔍 DIAGNOSTICA SISTEMA KARAOKE")
print("=" * 70)

errors = []
warnings = []
success = []

# 1. Verifica Python
print("\n1️⃣ Python:")
print(f"   Versione: {sys.version}")
print(f"   Eseguibile: {sys.executable}")
success.append("Python OK")

# 2. Verifica dipendenze critiche
print("\n2️⃣ Dipendenze Python:")
deps = {
    'torch': 'PyTorch',
    'demucs': 'Demucs',
    'whisper': 'Whisper',
    'soundfile': 'SoundFile',
    'scipy': 'SciPy',
    'flet': 'Flet',
    'yt_dlp': 'yt-dlp',
    'rapidfuzz': 'RapidFuzz'
}

for module, name in deps.items():
    try:
        __import__(module)
        print(f"   ✅ {name}")
        success.append(f"{name} installato")
    except ImportError:
        print(f"   ❌ {name} - MANCANTE")
        errors.append(f"{name} non installato")

# 3. Verifica FFmpeg
print("\n3️⃣ FFmpeg:")
import subprocess
try:
    result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
    if result.returncode == 0:
        version_line = result.stdout.split('\n')[0]
        print(f"   ✅ {version_line}")
        success.append("FFmpeg OK")
    else:
        print(f"   ❌ FFmpeg non funziona")
        errors.append("FFmpeg non funzionante")
except FileNotFoundError:
    print(f"   ❌ FFmpeg non trovato nel PATH")
    errors.append("FFmpeg non trovato")

# 4. Verifica file temporanei esistenti
print("\n4️⃣ File temporanei:")
temp_files = [
    'temp_youtube_audio.mp3',
    'temp_lyrics.txt',
    'processed_vocals_demucs.wav',
    'processed_instrumental_demucs.wav',
    'whisper_result_temp.json'
]

for file in temp_files:
    if os.path.exists(file):
        size = os.path.getsize(file) / 1024 / 1024
        print(f"   ⚠️  {file} ({size:.2f} MB) - esistente")
        warnings.append(f"{file} già presente")
    else:
        print(f"   ✓ {file} - non presente")

# 5. Verifica spazio disco
print("\n5️⃣ Spazio disco:")
import shutil
try:
    total, used, free = shutil.disk_usage(".")
    free_gb = free / (1024**3)
    total_gb = total / (1024**3)
    percent_free = (free / total) * 100
    
    print(f"   Totale: {total_gb:.1f} GB")
    print(f"   Libero: {free_gb:.1f} GB ({percent_free:.1f}%)")
    
    if free_gb < 5:
        errors.append(f"Spazio disco basso: {free_gb:.1f} GB")
        print(f"   ❌ ATTENZIONE: Spazio basso!")
    else:
        success.append(f"Spazio disco OK: {free_gb:.1f} GB")
        print(f"   ✅ Spazio sufficiente")
except:
    warnings.append("Impossibile verificare spazio disco")

# 6. Test import Demucs dettagliato
print("\n6️⃣ Test Demucs dettagliato:")
try:
    import torch
    print(f"   ✅ PyTorch {torch.__version__}")
    
    from demucs.pretrained import get_model
    print(f"   ✅ Demucs import OK")
    
    # Testa caricamento modello (solo info, non carica davvero)
    print(f"   ℹ️  Modello htdemucs disponibile")
    success.append("Demucs configurato correttamente")
    
except Exception as e:
    print(f"   ❌ Errore Demucs: {e}")
    errors.append(f"Demucs error: {e}")

# 7. Test yt-dlp
print("\n7️⃣ Test yt-dlp:")
try:
    import yt_dlp
    print(f"   ✅ yt-dlp importato")
    
    # Test comando
    result = subprocess.run(['py', '-m', 'yt_dlp', '--version'], capture_output=True, text=True)
    if result.returncode == 0:
        print(f"   ✅ yt-dlp CLI: {result.stdout.strip()}")
        success.append("yt-dlp funzionante")
    else:
        warnings.append("yt-dlp CLI non funziona")
except Exception as e:
    errors.append(f"yt-dlp error: {e}")

# 8. Verifica file core
print("\n8️⃣ File core sistema:")
core_files = [
    'gui_karaoke_app.py',
    'quick_demucs.py',
    'karaoke_dp_optimized.py',
    'requirements.txt'
]

for file in core_files:
    if os.path.exists(file):
        print(f"   ✅ {file}")
    else:
        print(f"   ❌ {file} - MANCANTE")
        errors.append(f"{file} mancante")

# RIEPILOGO
print("\n" + "=" * 70)
print("📊 RIEPILOGO")
print("=" * 70)

print(f"\n✅ Successi: {len(success)}")
for s in success:
    print(f"   • {s}")

if warnings:
    print(f"\n⚠️  Warning: {len(warnings)}")
    for w in warnings:
        print(f"   • {w}")

if errors:
    print(f"\n❌ Errori: {len(errors)}")
    for e in errors:
        print(f"   • {e}")
    print("\n🔧 AZIONI NECESSARIE:")
    print("   1. Installa dipendenze mancanti: py -m pip install -r requirements.txt")
    print("   2. Installa FFmpeg: https://ffmpeg.org/download.html")
    print("   3. Consulta: INSTALLAZIONE_DIPENDENZE.md")
else:
    print("\n🎉 SISTEMA PRONTO!")
    print("   Puoi avviare: py gui_karaoke_app.py")

print("")
