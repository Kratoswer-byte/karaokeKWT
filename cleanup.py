#!/usr/bin/env python3
"""
Script di pulizia automatica - Rimuove file temporanei e di test
"""

import os
import shutil
from pathlib import Path

print("🧹 PULIZIA WORKSPACE")
print("=" * 60)

# File temporanei da eliminare
temp_files = [
    "temp_youtube_audio.mp3",
    "temp_youtube_audio_synced.json",
    "temp_lyrics.txt",
    "temp_whisper_run.py",
    "temp_output.ktw",
    "processed_vocals.wav",
    "processed_vocals_demucs.wav",
    "processed_instrumental_demucs.wav",
    "whisper_debug.json",
    "whisper_full_debug.json",
    "whisper_result_temp.json",
]

# Cartelle temporanee da eliminare
temp_dirs = [
    "temp_ktw_check",
    "separated",
]

# File di test obsoleti (manteniamo solo quelli utili)
obsolete_tests = [
    "test_whisper_raw.py",
    "test_whisper_debug.py",
    "test_sync_quick.py",
    "test_ricrea_ktw.py",
    "test_partial_match.py",
    "test_parametri_dp.py",
    "test_matching_improved.py",
    "test_editor_workflow.py",
    "test_timing_multipli.py",
    "sync_simple.py",
    "sync_final.py",
    "test.py",
    "examples.py",
    "show_structure.py",
]

# File vecchi da spostare in archivio
old_scripts = [
    "analizza_ktw.py",
    "analyze_low_conf.py",
    "audio_preprocessing.py",
    "check_whisper.py",
    "estrai_da_ktw.py",
    "fix_ktw_timings.py",
    "fix_riga9.py",
    "quick_check.py",
    "preprocess_demucs.py",
    "lyrics_editor.py",
    "lyrics_editor_kivy.py",
    "lyrics_editor_integrated.py",
    "ktw_viewer.py",
    "gui_modern.py",  # Sostituito da gui_karaoke_app.py
]

# Documentazione obsoleta
old_docs = [
    "DIAGNOSI_UOMO_RAGNO.md",
    "DIAGNOSI_UOMO_RAGNO_2.md",
    "TEST_UOMO_RAGNO_FALLITO.md",
    "CONFRONTO_DUE_RUN.md",
    "FIX_DEMUCS.md",
    "NUOVE_LIBRERIE_AI.md",
    "OTTIMIZZAZIONI_FASE1_COMPLETATE.md",
    "ANALISI_LOW_CONFIDENCE.md",
    "FORMATO_TESTO.md",
    "PREPROCESSING_GUIDE.md",
    "lyrics_example.md",
    "LEGGIMI.txt",
    "START_HERE.txt",
    "INIZIA_QUI.txt",
]

deleted_count = 0
moved_count = 0
skipped_count = 0

# 1. Elimina file temporanei
print("\n📁 Eliminazione file temporanei...")
for file in temp_files:
    if os.path.exists(file):
        try:
            os.remove(file)
            print(f"  ✅ Eliminato: {file}")
            deleted_count += 1
        except Exception as e:
            print(f"  ⚠️ Errore eliminando {file}: {e}")
            skipped_count += 1
    else:
        print(f"  ⏭️ Non trovato: {file}")

# 2. Elimina cartelle temporanee
print("\n📂 Eliminazione cartelle temporanee...")
for dir_name in temp_dirs:
    if os.path.exists(dir_name):
        try:
            shutil.rmtree(dir_name)
            print(f"  ✅ Eliminata: {dir_name}/")
            deleted_count += 1
        except Exception as e:
            print(f"  ⚠️ Errore eliminando {dir_name}: {e}")
            skipped_count += 1

# 3. Crea cartella archivio
archive_dir = "archive_old_scripts"
if not os.path.exists(archive_dir):
    os.makedirs(archive_dir)
    print(f"\n📦 Creata cartella: {archive_dir}/")

# 4. Sposta test obsoleti in archivio
print(f"\n📦 Spostamento test obsoleti in {archive_dir}/...")
for file in obsolete_tests:
    if os.path.exists(file):
        try:
            shutil.move(file, f"{archive_dir}/{file}")
            print(f"  ✅ Spostato: {file}")
            moved_count += 1
        except Exception as e:
            print(f"  ⚠️ Errore spostando {file}: {e}")
            skipped_count += 1

# 5. Sposta script vecchi in archivio
print(f"\n📦 Spostamento script obsoleti in {archive_dir}/...")
for file in old_scripts:
    if os.path.exists(file):
        try:
            shutil.move(file, f"{archive_dir}/{file}")
            print(f"  ✅ Spostato: {file}")
            moved_count += 1
        except Exception as e:
            print(f"  ⚠️ Errore spostando {file}: {e}")
            skipped_count += 1

# 6. Sposta documentazione vecchia in archivio
print(f"\n📦 Spostamento documentazione obsoleta in {archive_dir}/...")
for file in old_docs:
    if os.path.exists(file):
        try:
            shutil.move(file, f"{archive_dir}/{file}")
            print(f"  ✅ Spostato: {file}")
            moved_count += 1
        except Exception as e:
            print(f"  ⚠️ Errore spostando {file}: {e}")
            skipped_count += 1

# 7. Riepilogo
print("\n" + "=" * 60)
print("📊 RIEPILOGO PULIZIA")
print("=" * 60)
print(f"✅ File eliminati: {deleted_count}")
print(f"📦 File archiviati: {moved_count}")
print(f"⚠️ File saltati: {skipped_count}")

print("\n✨ WORKSPACE PULITO!")
print("\n📂 Struttura finale:")
print("  - Script principali: gui_karaoke_app.py, quick_demucs.py, karaoke_dp_optimized.py")
print("  - Test utili: test_uomo_ragno_completo.py, test_dependencies.py")
print("  - Documentazione: README_V2.md, SISTEMA_PRONTO.md, COMPLETAMENTO_V2.md")
print(f"  - Archivio: {archive_dir}/")
print("  - Backup: backup_*/")
print("  - Player: karaoke_player/")
