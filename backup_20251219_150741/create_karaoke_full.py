# -*- coding: utf-8 -*-
"""
Pipeline COMPLETA per creare karaoke:
1. Demucs: separa vocals + instrumental
2. Whisper: trascrizione con timestamps
3. DP: allineamento testo
4. Gap Detection: aggiunge INSTRUMENTAL nelle pause
5. Export: crea KTW ZIP con audio strumentale
"""

import whisper
import json
import os
import sys
import subprocess


def detect_instrumental_gaps(lyrics, min_gap_seconds=5.0):
    """Aggiunge righe INSTRUMENTAL nelle pause lunghe"""
    if not lyrics or len(lyrics) < 2:
        return lyrics
    
    result = []
    added_count = 0
    
    for i in range(len(lyrics)):
        result.append(lyrics[i])
        
        if i < len(lyrics) - 1:
            current_time = lyrics[i]['words'][0]['start'] if lyrics[i].get('words') else 0
            next_time = lyrics[i + 1]['words'][0]['start'] if lyrics[i + 1].get('words') else 0
            gap = next_time - current_time
            
            if gap >= min_gap_seconds:
                instrumental_time = current_time + (gap / 2)
                result.append({
                    'text': '♪ INSTRUMENTAL ♪',
                    'words': [{
                        'word': '♪ INSTRUMENTAL ♪',
                        'start': instrumental_time,
                        'end': instrumental_time + 1.0,
                        'confidence': 1.0
                    }]
                })
                added_count += 1
                print(f"  + INSTRUMENTAL a {instrumental_time:.1f}s (gap {gap:.1f}s)")
    
    return result, added_count


def create_karaoke_complete(
    audio_path,
    lyrics_path,
    output_ktw,
    title="Unknown",
    artist="Unknown",
    use_demucs=True,
    min_instrumental_gap=5.0
):
    """
    Pipeline completa per creare file karaoke
    
    Args:
        audio_path: File audio originale (MP3/WAV)
        lyrics_path: File testo lyrics (.txt)
        output_ktw: Nome file output (.ktw)
        title: Titolo canzone
        artist: Artista
        use_demucs: Se True, usa separazione vocale Demucs
        min_instrumental_gap: Secondi minimi per aggiungere INSTRUMENTAL
    """
    
    print("\n" + "="*70)
    print("PIPELINE KARAOKE COMPLETA")
    print("="*70)
    
    # STEP 1: Preprocessing audio con Demucs (se richiesto)
    if use_demucs:
        print("\n[1/5] 🎵 SEPARAZIONE VOCALE CON DEMUCS")
        print("-" * 70)
        
        vocals_file = "processed_vocals_demucs.wav"
        instrumental_file = "processed_instrumental_demucs.wav"
        
        if os.path.exists(vocals_file) and os.path.exists(instrumental_file):
            print(f"  ✓ File già esistenti:")
            print(f"    - {vocals_file}")
            print(f"    - {instrumental_file}")
            use_existing = input("\n  Vuoi usare questi file? (s/n): ").lower()
            
            if use_existing != 's':
                print("\n  Eseguo Demucs...")
                result = subprocess.run(['py', 'quick_demucs.py'], capture_output=True, text=True)
                if result.returncode != 0:
                    print(f"  ✗ ERRORE Demucs: {result.stderr}")
                    return False
                print(result.stdout)
        else:
            print("  Eseguo Demucs (richiede 1-2 minuti)...")
            # Copia audio_path a temp_youtube_audio.mp3 per quick_demucs.py
            import shutil
            shutil.copy2(audio_path, "temp_youtube_audio.mp3")
            
            result = subprocess.run(['py', 'quick_demucs.py'], capture_output=True, text=True)
            if result.returncode != 0:
                print(f"  ✗ ERRORE Demucs: {result.stderr}")
                return False
            print(result.stdout)
        
        # Usa vocals per Whisper, instrumental per player
        whisper_audio = vocals_file
        player_audio = instrumental_file
    else:
        print("\n[1/5] ⏭️  SKIP DEMUCS (audio originale)")
        whisper_audio = audio_path
        player_audio = audio_path
    
    # STEP 2: Whisper trascrizione
    print("\n[2/5] 🎤 TRASCRIZIONE CON WHISPER")
    print("-" * 70)
    
    whisper_json = "whisper_result_temp.json"
    
    if os.path.exists(whisper_json):
        print(f"  ✓ File Whisper esistente: {whisper_json}")
        use_existing = input("  Vuoi usare questo file? (s/n): ").lower()
        
        if use_existing != 's':
            print("\n  Caricamento modello Whisper MEDIUM...")
            model = whisper.load_model('medium')
            
            print(f"  Trascrizione di: {whisper_audio}")
            print("  (Richiede 3-4 minuti)")
            result = model.transcribe(whisper_audio, word_timestamps=True, language='it', verbose=False)
            
            with open(whisper_json, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            
            print(f"  ✓ Salvato: {whisper_json}")
    else:
        print("  Caricamento modello Whisper MEDIUM...")
        model = whisper.load_model('medium')
        
        print(f"  Trascrizione di: {whisper_audio}")
        print("  (Richiede 3-4 minuti)")
        result = model.transcribe(whisper_audio, word_timestamps=True, language='it', verbose=False)
        
        with open(whisper_json, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        print(f"  ✓ Salvato: {whisper_json}")
    
    # STEP 3: DP Allineamento
    print("\n[3/5] 🔗 ALLINEAMENTO DP")
    print("-" * 70)
    
    print("  Esecuzione karaoke_dp_optimized.py...")
    
    # Usa script esistente per DP alignment
    temp_ktw = output_ktw.replace('.ktw', '_temp_dp.ktw')
    
    result = subprocess.run([
        'py', 'karaoke_dp_optimized.py',
        lyrics_path,
        whisper_audio,
        temp_ktw
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"  ✗ ERRORE DP: {result.stderr}")
        return False
    
    print(result.stdout)
    
    # Carica risultato DP
    with open(temp_ktw, 'r', encoding='utf-8') as f:
        ktw_data = json.load(f)
    
    aligned_lyrics = ktw_data['lyrics']
    stats = {
        'match_rate': ktw_data['diagnostics']['match_rate'],
        'matched_count': ktw_data['diagnostics']['matched_count'],
        'interpolated_count': ktw_data['diagnostics']['interpolated_count'],
        'low_confidence_count': ktw_data['diagnostics']['low_confidence_count']
    }
    
    print(f"  ✓ Match rate: {stats['match_rate']:.1f}%")
    print(f"    - Matched: {stats['matched_count']}")
    print(f"    - Interpolated: {stats['interpolated_count']}")
    print(f"    - Low confidence: {stats['low_confidence_count']}")
    
    # STEP 4: Gap Detection (INSTRUMENTAL)
    print("\n[4/5] 🎹 RILEVAMENTO PAUSE STRUMENTALI")
    print("-" * 70)
    print(f"  Soglia minima: {min_instrumental_gap}s")
    
    enhanced_lyrics, added_count = detect_instrumental_gaps(aligned_lyrics, min_instrumental_gap)
    
    print(f"  ✓ Aggiunte {added_count} sezioni INSTRUMENTAL")
    print(f"  ✓ Righe totali: {len(enhanced_lyrics)}")
    
    # STEP 5: Export KTW con audio strumentale
    print("\n[5/5] 💾 EXPORT FILE KTW")
    print("-" * 70)
    
    # Calcola durata
    import wave
    import contextlib
    
    try:
        with contextlib.closing(wave.open(player_audio, 'r')) as f:
            frames = f.getnframes()
            rate = f.getframerate()
            duration = frames / float(rate)
    except:
        # Fallback: usa ultimo timestamp
        duration = enhanced_lyrics[-1]['words'][0]['end'] if enhanced_lyrics[-1].get('words') else 0
    
    # Aggiorna struttura KTW con enhanced_lyrics
    ktw_data['lyrics'] = enhanced_lyrics
    ktw_data['metadata']['title'] = title
    ktw_data['metadata']['artist'] = artist
    ktw_data['metadata']['duration'] = duration
    ktw_data['diagnostics']['instrumental_gaps_added'] = added_count
    
    # Salva come JSON temporaneo
    temp_json = output_ktw.replace('.ktw', '_temp.json')
    with open(temp_json, 'w', encoding='utf-8') as f:
        json.dump(ktw_data, f, indent=2, ensure_ascii=False)
    
    print(f"  ✓ Struttura JSON: {temp_json}")
    
    # Converti a ZIP con audio strumentale
    import zipfile
    
    # Converte audio a MP3 se è WAV
    if player_audio.endswith('.wav'):
        print(f"  Conversione {player_audio} → MP3...")
        player_mp3 = player_audio.replace('.wav', '.mp3')
        
        cmd = [
            'ffmpeg',
            '-i', player_audio,
            '-codec:a', 'libmp3lame',
            '-b:a', '192k',
            '-y',
            player_mp3
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"  ⚠️  Errore conversione MP3, uso WAV")
            player_mp3 = player_audio
    else:
        player_mp3 = player_audio
    
    # Crea ZIP KTW
    z = zipfile.ZipFile(output_ktw, 'w', zipfile.ZIP_DEFLATED)
    
    # Lyrics: converti struttura per player
    player_lyrics = []
    for line in enhanced_lyrics:
        if line.get('words'):
            time = line['words'][0]['start']
        else:
            time = 0
        
        player_lyrics.append({
            'time': time,
            'text': line['text']
        })
    
    z.writestr('lyrics.json', json.dumps(player_lyrics, ensure_ascii=False))
    
    # Metadata
    meta = {
        'title': title,
        'artist': artist,
        'duration': duration,
        'match_rate': stats['match_rate'],
        'has_instrumental_gaps': added_count > 0,
        'instrumental_count': added_count
    }
    z.writestr('meta.json', json.dumps(meta, ensure_ascii=False))
    
    # Audio strumentale
    z.write(player_mp3, 'audio.mp3')
    z.close()
    
    size_mb = os.path.getsize(output_ktw) / (1024 * 1024)
    print(f"  ✓ File KTW ZIP: {output_ktw} ({size_mb:.1f} MB)")
    
    print("\n" + "="*70)
    print("✅ PIPELINE COMPLETATA!")
    print("="*70)
    print(f"\nFile creato: {output_ktw}")
    print(f"Match rate: {stats['match_rate']:.1f}%")
    print(f"Righe totali: {len(player_lyrics)}")
    print(f"Sezioni INSTRUMENTAL: {added_count}")
    print(f"\nPer riprodurre:")
    print(f"  py -m karaoke_player.cli play \"{output_ktw}\"")
    
    return True


def main():
    if len(sys.argv) < 4:
        print("Uso: python create_karaoke_full.py <audio> <lyrics.txt> <output.ktw> [title] [artist]")
        print("\nEsempio:")
        print("  python create_karaoke_full.py temp_youtube_audio.mp3 uomo_ragno_lyrics.txt LUomo_Ragno.ktw \"L'Uomo Ragno\" \"883\"")
        sys.exit(1)
    
    audio_path = sys.argv[1]
    lyrics_path = sys.argv[2]
    output_ktw = sys.argv[3]
    title = sys.argv[4] if len(sys.argv) > 4 else "Unknown"
    artist = sys.argv[5] if len(sys.argv) > 5 else "Unknown"
    
    success = create_karaoke_complete(
        audio_path,
        lyrics_path,
        output_ktw,
        title,
        artist,
        use_demucs=True,
        min_instrumental_gap=5.0
    )
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
