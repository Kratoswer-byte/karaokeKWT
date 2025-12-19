"""
Script per correggere i timing anomali nel file .ktw esistente
"""
import zipfile
import json
import shutil
import os

def validate_and_fix_word_timings(lyrics):
    """
    Corregge timing anomali nelle lyrics (stessa logica del player)
    """
    if not lyrics:
        return lyrics
    
    MAX_LINE_DURATION = 10.0  # Massimo 10 secondi per riga
    MAX_WORD_DURATION = 3.0   # Massimo 3 secondi per parola
    
    corrections = 0
    
    for i, lyric in enumerate(lyrics):
        if 'words' not in lyric or not lyric['words']:
            continue
        
        # Calcola durata della riga
        first_word_start = lyric['words'][0]['start']
        last_word_end = lyric['words'][-1]['end']
        line_duration = last_word_end - first_word_start
        
        # Se la riga dura più di MAX_LINE_DURATION, correggi
        if line_duration > MAX_LINE_DURATION:
            corrections += 1
            print(f"  ⚠ Riga {i} ha durata anomala: {line_duration:.1f}s")
            print(f"    '{lyric['text'][:60]}'")
            
            # Determina il tempo di fine corretto
            num_words = len(lyric['words'])
            estimated_duration = (num_words * 0.5) + 1.0
            
            # Se c'è una riga successiva vicina (entro 8s), usa quella come riferimento
            if i + 1 < len(lyrics):
                next_line_time = lyrics[i + 1]['time']
                time_to_next = next_line_time - first_word_start
                
                if time_to_next <= 8.0:
                    # Usa la riga successiva meno 0.5s
                    correct_end = next_line_time - 0.5
                    correct_duration = correct_end - first_word_start
                else:
                    # La riga successiva è troppo lontana, usa la stima
                    correct_duration = estimated_duration
                    correct_end = first_word_start + correct_duration
            else:
                # Ultima riga, usa stima
                correct_duration = estimated_duration
                correct_end = first_word_start + correct_duration
            
            # Ridistribuisci le parole uniformemente nel tempo corretto
            time_per_word = correct_duration / num_words
            
            print(f"    Correzione: {line_duration:.1f}s → {correct_duration:.1f}s")
            
            for j, word in enumerate(lyric['words']):
                new_start = first_word_start + (j * time_per_word)
                new_end = new_start + min(time_per_word, MAX_WORD_DURATION)
                
                if j == 0:
                    print(f"      '{word['word']}': {word['start']:.2f}s-{word['end']:.2f}s → {new_start:.2f}s-{new_end:.2f}s")
                elif j == num_words - 1:
                    print(f"      '{word['word']}': {word['start']:.2f}s-{word['end']:.2f}s → {new_start:.2f}s-{new_end:.2f}s")
                
                word['start'] = round(new_start, 2)
                word['end'] = round(new_end, 2)
    
    if corrections > 0:
        print(f"✓ Corrette {corrections} righe con timing anomali")
    else:
        print(f"✓ Tutti i timing sono validi")
    
    return lyrics


def fix_ktw_file(input_path, output_path=None):
    """
    Legge un file .ktw, corregge i timing e salva un nuovo file
    """
    if output_path is None:
        # Sostituisci il file originale (dopo backup)
        output_path = input_path
        backup_path = input_path.replace('.ktw', '_BACKUP.ktw')
        shutil.copy(input_path, backup_path)
        print(f"📦 Backup creato: {backup_path}")
    
    print(f"\n📂 Caricamento {input_path}...")
    
    # Leggi il file .ktw
    with zipfile.ZipFile(input_path, 'r') as ktw:
        # Leggi audio
        audio_data = ktw.read('audio.mp3')
        
        # Leggi lyrics
        lyrics_json = ktw.read('lyrics.json').decode('utf-8')
        lyrics = json.loads(lyrics_json)
        
        # Leggi metadati
        meta_json = ktw.read('meta.json').decode('utf-8')
        meta = json.loads(meta_json)
    
    print(f"✓ Caricato: {len(lyrics)} righe")
    
    # Correggi timing
    print("\n🔧 Correzione timing anomali...")
    lyrics = validate_and_fix_word_timings(lyrics)
    
    # Salva nuovo file .ktw
    print(f"\n💾 Salvataggio {output_path}...")
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as ktw:
        # Scrivi audio
        ktw.writestr('audio.mp3', audio_data)
        
        # Scrivi lyrics corretti
        ktw.writestr('lyrics.json', json.dumps(lyrics, indent=2, ensure_ascii=False))
        
        # Scrivi metadati
        ktw.writestr('meta.json', json.dumps(meta, indent=2, ensure_ascii=False))
    
    print(f"✅ File corretto salvato!")
    return output_path


if __name__ == '__main__':
    # Correggi il file
    ktw_file = 'E tu... (Testo).ktw'
    
    if os.path.exists(ktw_file):
        print("="*80)
        print("CORREZIONE TIMING FILE .KTW")
        print("="*80)
        
        fixed_file = fix_ktw_file(ktw_file)
        
        print("\n" + "="*80)
        print("✅ COMPLETATO!")
        print("="*80)
        print(f"\nFile originale: {ktw_file}_BACKUP.ktw (backup)")
        print(f"File corretto:  {ktw_file}")
        print("\nOra riavvia il player per usare il file corretto!")
    else:
        print(f"❌ File non trovato: {ktw_file}")
