#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test completo per L'Uomo Ragno - 883
Basato su karaoke_dp_optimized.py
"""

import sys
import io
# Fix encoding per Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import whisper
import json
import numpy as np
from rapidfuzz import fuzz
import re
import os
import subprocess

# ============================================================================
# STEP 1: Carica il testo
# ============================================================================
print("=" * 60)
print("TEST COMPLETO: L'Uomo Ragno - 883")
print("=" * 60)

lyrics_path = "uomo_ragno_lyrics.txt"
audio_path_original = "temp_youtube_audio.mp3"

# Priorita per Whisper: Demucs vocals > Preprocessing semplice > Originale
if os.path.exists("processed_vocals_demucs.wav"):
    audio_path = "processed_vocals_demucs.wav"
    preprocessing_type = "Demucs (voce separata)"
elif os.path.exists("processed_vocals.wav"):
    audio_path = "processed_vocals.wav"
    preprocessing_type = "Normalizzazione semplice"
else:
    audio_path = audio_path_original
    preprocessing_type = "Nessuno (originale)"

# Audio per il player (STRUMENTALE senza voce)
if os.path.exists("processed_instrumental_demucs.wav"):
    player_audio_path = "processed_instrumental_demucs.wav"
    player_audio_type = "Strumentale Demucs (senza voce)"
else:
    player_audio_path = audio_path_original
    player_audio_type = "Originale (con voce)"

output_path = "LUomo_Ragno_DP_TEST.ktw"

# ============================================================================
# STEP 0: Audio preprocessing info
# ============================================================================

print(f"\n📁 STEP 0: Audio preprocessing")
print(f"   Whisper (analisi): {audio_path}")
print(f"   Tipo: {preprocessing_type}")
print(f"   Player (karaoke): {player_audio_path}")
print(f"   Tipo: {player_audio_type}")

print(f"\n📝 STEP 1: Caricamento testo da {lyrics_path}")
with open(lyrics_path, 'r', encoding='utf-8') as f:
    lines = [line.strip() for line in f if line.strip()]

print(f"   ✅ {len(lines)} righe caricate")

# Conta parole nel testo
total_text_words = sum(len(line.split()) for line in lines)
print(f"   📊 {total_text_words} parole totali nel testo")

# ============================================================================
# STEP 2: Whisper trascrizione
# ============================================================================
print(f"\n🎤 STEP 2: Trascrizione audio con Whisper MEDIUM")
print(f"   📂 Audio: {audio_path}")

model = whisper.load_model('medium')
result = model.transcribe(
    audio_path,
    word_timestamps=True,
    language='it',
    verbose=False
)

# Estrai parole con timestamp
whisper_words = []
for segment in result['segments']:
    if 'words' in segment:
        for w in segment['words']:
            word = w['word'].strip()
            if word:
                whisper_words.append({
                    'word': word,
                    'start': w['start'],
                    'end': w['end']
                })

print(f"   ✅ {len(whisper_words)} parole riconosciute da Whisper")
print(f"   ⏱️  Durata audio: {result['segments'][-1]['end']:.1f}s")

# Mostra prime 20 parole riconosciute
print(f"\n   📋 Prime 20 parole riconosciute:")
for i, w in enumerate(whisper_words[:20], 1):
    print(f"      {i:2d}. '{w['word']}' @ {w['start']:.2f}s")

# DIAGNOSI: Coverage
coverage = len(whisper_words) / total_text_words * 100 if total_text_words > 0 else 0
print(f"\n   📊 COVERAGE: {len(whisper_words)}/{total_text_words} = {coverage:.1f}%")

if coverage < 50:
    print(f"\n   ⚠️  WARNING: Coverage troppo bassa!")
    print(f"      Whisper ha riconosciuto solo {coverage:.1f}% delle parole.")
    print(f"      L'audio potrebbe essere:")
    print(f"      - Versione strumentale")
    print(f"      - Audio corrotto")
    print(f"      - Video sbagliato (credits/sottotitoli)")
    print(f"\n   💡 Prova a scaricare un altro video YouTube!")
    
    # Salva diagnosi
    with open('DIAGNOSI_UOMO_RAGNO_2.md', 'w', encoding='utf-8') as f:
        f.write("# DIAGNOSI: L'Uomo Ragno - Test Fallito\n\n")
        f.write(f"## Coverage Whisper: {coverage:.1f}%\n\n")
        f.write(f"- **Testo**: {total_text_words} parole\n")
        f.write(f"- **Whisper**: {len(whisper_words)} parole\n")
        f.write(f"- **Coverage**: {coverage:.1f}%\n\n")
        f.write("## Prime 30 parole riconosciute:\n\n")
        for i, w in enumerate(whisper_words[:30], 1):
            f.write(f"{i}. '{w['word']}' @ {w['start']:.2f}s\n")
        f.write("\n## Conclusione:\n\n")
        f.write("L'audio scaricato NON contiene la canzone completa!\n")
        f.write("Bisogna trovare un altro video YouTube con l'audio corretto.\n")
    
    print(f"\n   📄 Diagnosi salvata in: DIAGNOSI_UOMO_RAGNO_2.md")
    print(f"\n   ❌ STOP: Coverage insufficiente per continuare")
    exit(1)

print(f"   ✅ Coverage OK! Procedo con il matching...")

# ============================================================================
# STEP 3: Prepara parole del testo
# ============================================================================
print(f"\n🔢 STEP 3: Preparazione parole del testo")

text_words = []
for line_idx, line in enumerate(lines):
    words = line.split()
    for word in words:
        text_words.append({
            'word': word,
            'line': line_idx,
            'original_line': line
        })

print(f"   ✅ {len(text_words)} parole nel testo preparate")

# ============================================================================
# STEP 4: Dynamic Programming Alignment
# ============================================================================
print(f"\n🔗 STEP 4: Dynamic Programming Alignment")

N = len(text_words)
M = len(whisper_words)

print(f"   📐 Matrice DP: {N} × {M} = {N*M} celle")

# Parametri ottimizzati (da E tu)
ALPHA = 1.0      # Peso match
BETA = 0.15      # Peso temporale
GAP_PENALTY = 0.5

# Funzione di similarità
def similarity(text_word, whisper_word):
    tw = re.sub(r'[^\w\s]', '', text_word.lower())
    ww = re.sub(r'[^\w\s]', '', whisper_word.lower())
    ratio = fuzz.ratio(tw, ww) / 100.0
    return ratio

# DP Matrix
dp = np.zeros((N + 1, M + 1))
path = [[None] * (M + 1) for _ in range(N + 1)]

# Inizializzazione
for i in range(1, N + 1):
    dp[i][0] = -i * GAP_PENALTY
    path[i][0] = ('gap_text', i-1, None)

for j in range(1, M + 1):
    dp[0][j] = -j * GAP_PENALTY
    path[0][j] = ('gap_whisper', None, j-1)

# Riempimento matrice
for i in range(1, N + 1):
    for j in range(1, M + 1):
        sim = similarity(text_words[i-1]['word'], whisper_words[j-1]['word'])
        
        # Match/mismatch
        match_score = dp[i-1][j-1] + ALPHA * sim
        
        # Gap nel testo
        gap_text = dp[i-1][j] - GAP_PENALTY
        
        # Gap in whisper
        gap_whisper = dp[i][j-1] - GAP_PENALTY
        
        # Scegli il massimo
        if match_score >= gap_text and match_score >= gap_whisper:
            dp[i][j] = match_score
            path[i][j] = ('match', i-1, j-1)
        elif gap_text >= gap_whisper:
            dp[i][j] = gap_text
            path[i][j] = ('gap_text', i-1, j)
        else:
            dp[i][j] = gap_whisper
            path[i][j] = ('gap_whisper', i, j-1)

print(f"   ✅ DP Matrix completata")

# Backtrack
print(f"   🔙 Backtracking...")

alignment = []
i, j = N, M

while i > 0 or j > 0:
    move, prev_i, prev_j = path[i][j]
    
    if move == 'match':
        sim = similarity(text_words[prev_i]['word'], whisper_words[prev_j]['word'])
        alignment.append(('match', prev_i, prev_j, sim))
        i, j = prev_i, prev_j
    elif move == 'gap_text':
        alignment.append(('gap_text', prev_i, None, 0))
        i = prev_i
    else:  # gap_whisper
        alignment.append(('gap_whisper', None, prev_j, 0))
        j = prev_j

alignment.reverse()

# Conta matched
matched = sum(1 for a in alignment if a[0] == 'match' and a[3] >= 0.7)
total = len(text_words)

print(f"\n📊 RISULTATO ALIGNMENT:")
print(f"   ✅ Matched (sim >= 0.7): {matched}/{total} ({matched/total*100:.1f}%)")
print(f"   🔧 Gap testo: {sum(1 for a in alignment if a[0] == 'gap_text')}")
print(f"   ⚠️  Gap whisper: {sum(1 for a in alignment if a[0] == 'gap_whisper')}")

# ============================================================================
# STEP 5: Rilevamento pause strumentali
# ============================================================================
print(f"\n🎹 STEP 5: Rilevamento pause strumentali")

MIN_GAP_SECONDS = 5.0  # Soglia minima per considerare una pausa come strumentale

# Crea lista di righe con timestamp
line_timestamps = []
for move_type, text_idx, whisper_idx, sim in alignment:
    if move_type == 'match':
        tw = text_words[text_idx]
        ww = whisper_words[whisper_idx]
        
        if not line_timestamps or line_timestamps[-1]['line_idx'] != tw['line']:
            line_timestamps.append({
                'line_idx': tw['line'],
                'start': ww['start'],
                'end': ww['end']
            })
        else:
            line_timestamps[-1]['end'] = ww['end']

# Trova gap tra righe
instrumental_gaps = []
for i in range(len(line_timestamps) - 1):
    current_end = line_timestamps[i]['end']
    next_start = line_timestamps[i + 1]['start']
    gap = next_start - current_end
    
    if gap >= MIN_GAP_SECONDS:
        instrumental_time = current_end + (gap / 2)
        instrumental_gaps.append({
            'line_idx': line_timestamps[i]['line_idx'] + 0.5,  # Tra due righe
            'time': instrumental_time,
            'gap_duration': gap
        })
        print(f"   ♪ Gap {gap:.1f}s rilevato: {current_end:.1f}s → {next_start:.1f}s")
        print(f"     INSTRUMENTAL inserito a {instrumental_time:.1f}s")

if instrumental_gaps:
    print(f"   ✅ {len(instrumental_gaps)} sezioni INSTRUMENTAL aggiunte")
else:
    print(f"   ℹ️  Nessun gap >= {MIN_GAP_SECONDS}s rilevato")

# ============================================================================
# STEP 6: Crea KTW
# ============================================================================
print(f"\n💾 STEP 6: Creazione file KTW")

ktw_data = {
    'version': '1.0',
    'title': "L'Uomo Ragno",
    'artist': '883',
    'audio_file': audio_path,
    'duration': result['segments'][-1]['end'],
    'lines': []
}

# Assegna timestamp per riga
current_line = -1
line_words = []

for move_type, text_idx, whisper_idx, sim in alignment:
    if move_type == 'match':
        tw = text_words[text_idx]
        ww = whisper_words[whisper_idx]
        
        # Nuova riga?
        if tw['line'] != current_line:
            if line_words:
                ktw_data['lines'].append({
                    'text': lines[current_line],
                    'words': line_words
                })
            current_line = tw['line']
            line_words = []
        
        line_words.append({
            'word': tw['word'],
            'start': ww['start'],
            'end': ww['end'],
            'confidence': sim
        })
    
    elif move_type == 'gap_text':
        tw = text_words[text_idx]
        
        if tw['line'] != current_line:
            if line_words:
                ktw_data['lines'].append({
                    'text': lines[current_line],
                    'words': line_words
                })
            current_line = tw['line']
            line_words = []
        
        # Interpola timestamp
        prev_time = line_words[-1]['end'] if line_words else 0.0
        next_time = prev_time + 0.3
        
        line_words.append({
            'word': tw['word'],
            'start': prev_time,
            'end': next_time,
            'confidence': 0.0,
            'interpolated': True
        })

# Ultima riga
if line_words:
    ktw_data['lines'].append({
        'text': lines[current_line],
        'words': line_words
    })

# Inserisci righe INSTRUMENTAL nei gap
for gap_info in instrumental_gaps:
    insert_idx = int(gap_info['line_idx']) + 1  # Dopo la riga corrente
    
    ktw_data['lines'].insert(insert_idx, {
        'text': '♪ INSTRUMENTAL ♪',
        'words': [{
            'word': '♪ INSTRUMENTAL ♪',
            'start': gap_info['time'],
            'end': gap_info['time'] + 1.0,
            'confidence': 1.0
        }]
    })

print(f"   ✅ Righe totali (con INSTRUMENTAL): {len(ktw_data['lines'])}")

# Salva come ZIP con audio strumentale
import zipfile
import shutil

print(f"   💿 Preparazione audio per player...")

# Converti audio strumentale a MP3 se necessario
if player_audio_path.endswith('.wav'):
    player_mp3 = "temp_player_audio.mp3"
    print(f"   🔄 Conversione WAV → MP3...")
    
    cmd = [
        'ffmpeg',
        '-i', player_audio_path,
        '-codec:a', 'libmp3lame',
        '-b:a', '192k',
        '-y',
        player_mp3
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"   ⚠️  Errore conversione, uso file originale")
        player_mp3 = audio_path_original
else:
    player_mp3 = player_audio_path

# Crea struttura per player (semplificata)
player_lyrics = []
for line in ktw_data['lines']:
    if line['words']:
        time = line['words'][0]['start']
    else:
        time = 0
    
    player_lyrics.append({
        'time': time,
        'text': line['text']
    })

# Metadata
meta = {
    'title': ktw_data['title'],
    'artist': ktw_data['artist'],
    'duration': ktw_data['duration'],
    'preprocessing': preprocessing_type,
    'player_audio': player_audio_type,
    'instrumental_gaps': len(instrumental_gaps)
}

# Crea ZIP
z = zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED)
z.writestr('lyrics.json', json.dumps(player_lyrics, ensure_ascii=False))
z.writestr('meta.json', json.dumps(meta, ensure_ascii=False))
z.write(player_mp3, 'audio.mp3')
z.close()

size_mb = os.path.getsize(output_path) / (1024 * 1024)
print(f"   ✅ File ZIP salvato: {output_path} ({size_mb:.1f} MB)")

# Salva anche versione JSON dettagliata per analisi
json_output = output_path.replace('.ktw', '_detailed.json')
with open(json_output, 'w', encoding='utf-8') as f:
    json.dump(ktw_data, f, indent=2, ensure_ascii=False)
print(f"   📄 Dettagli salvati: {json_output}")

# ============================================================================
# STEP 7: Statistiche finali
# ============================================================================
print(f"\n📊 STATISTICHE FINALI:")
print(f"   📝 Righe nel KTW: {len(ktw_data['lines'])}")
print(f"   🎹 Sezioni INSTRUMENTAL: {len(instrumental_gaps)}")
print(f"   ✅ Match rate: {matched/total*100:.1f}%")
print(f"   ⏱️  Durata: {ktw_data['duration']:.1f}s")
print(f"   🎵 Audio player: {player_audio_type}")

low_conf = sum(1 for line in ktw_data['lines'] 
               for w in line['words'] 
               if w['confidence'] < 0.7)
interpolated = sum(1 for line in ktw_data['lines'] 
                   for w in line['words'] 
                   if w.get('interpolated', False))

print(f"   ⚠️  Low confidence: {low_conf}")
print(f"   🔧 Interpolated: {interpolated}")

print(f"\n✅ TEST COMPLETATO!")
print(f"   Output: {output_path}")
