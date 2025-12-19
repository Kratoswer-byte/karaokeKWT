"""
Sincronizzazione SEMPLICE: Match parola-per-parola, poi ricostruisci righe
"""

import whisper
import os
from difflib import SequenceMatcher

def sync_lyrics_simple(audio_path, lyrics_text):
    """
    Strategia SEMPLICE:
    1. Estrai tutte le parole del testo (ignora righe)
    2. Matcha sequenzialmente con Whisper
    3. Ricostruisci la struttura originale
    """
    
    # STEP 1: Carica modello Whisper
    print("📦 Caricamento Whisper MEDIUM...")
    model = whisper.load_model("medium")
    
    # STEP 2: Trascrivi audio con word timestamps
    print("🎤 Trascrizione audio...")
    result = model.transcribe(
        audio_path,
        word_timestamps=True,
        language='it',
        verbose=False,
        fp16=False
    )
    
    # STEP 3: Estrai tutte le parole Whisper con timing
    whisper_words = []
    for segment in result.get('segments', []):
        for word_info in segment.get('words', []):
            whisper_words.append({
                'word': word_info['word'].strip().lower(),
                'start': round(word_info['start'], 2),
                'end': round(word_info['end'], 2)
            })
    
    print(f"✅ Whisper: {len(whisper_words)} parole riconosciute")
    
    # STEP 4: Estrai struttura originale del testo
    original_lines = [line.strip() for line in lyrics_text.split('\n') if line.strip()]
    
    # STEP 5: Estrai TUTTE le parole del testo (appiattito)
    all_text_words = []
    word_to_line = {}  # Mappa: indice_parola → numero_riga
    
    word_index = 0
    for line_num, line in enumerate(original_lines):
        words_in_line = line.split()
        for word in words_in_line:
            all_text_words.append(word)
            word_to_line[word_index] = line_num
            word_index += 1
    
    print(f"📝 Testo: {len(all_text_words)} parole in {len(original_lines)} righe")
    
    # STEP 6: Match SEQUENZIALE parola-per-parola
    print("\n🔗 Matching sequenziale parola-per-parola...")
    
    matched_words = []
    whisper_idx = 0
    
    for text_idx, text_word in enumerate(all_text_words):
        if whisper_idx >= len(whisper_words):
            # Finite parole Whisper, usa stima
            if matched_words:
                last_end = matched_words[-1]['end']
                matched_words.append({
                    'text_word': text_word,
                    'start': last_end + 0.2,
                    'end': last_end + 0.7,
                    'line': word_to_line[text_idx],
                    'matched': False
                })
            continue
        
        # Cerca match VICINO (max 20 parole avanti)
        best_match = None
        best_score = 0.0
        best_idx = whisper_idx
        
        for i in range(whisper_idx, min(whisper_idx + 20, len(whisper_words))):
            score = SequenceMatcher(None, text_word.lower(), whisper_words[i]['word']).ratio()
            
            # Boost per match parziali
            if len(text_word) > 5 and len(whisper_words[i]['word']) > 4:
                w_clean = whisper_words[i]['word'].strip('.,!?;:"\' ')
                t_clean = text_word.strip('.,!?;:"\' ')
                if w_clean in t_clean or t_clean in w_clean:
                    score = max(score, 0.9)
            
            if score > best_score:
                best_score = score
                best_match = whisper_words[i]
                best_idx = i
        
        # Accetta match se score > 0.4
        if best_score >= 0.4:
            matched_words.append({
                'text_word': text_word,
                'start': best_match['start'],
                'end': best_match['end'],
                'line': word_to_line[text_idx],
                'matched': True,
                'whisper_word': best_match['word'],
                'score': best_score
            })
            whisper_idx = best_idx + 1
            print(f"  ✓ '{text_word}' → '{best_match['word']}' @ {best_match['start']}s (score: {best_score:.2f})")
        else:
            # Nessun match, usa stima
            if matched_words:
                last_end = matched_words[-1]['end']
                matched_words.append({
                    'text_word': text_word,
                    'start': last_end + 0.2,
                    'end': last_end + 0.7,
                    'line': word_to_line[text_idx],
                    'matched': False
                })
                print(f"  ⚠ '{text_word}' non trovato, stima @ {last_end + 0.2}s")
    
    # STEP 7: Ricostruisci righe con timing
    print("\n📋 Ricostruzione righe originali...")
    
    synced_lines = []
    for line_num, line_text in enumerate(original_lines):
        # Trova tutte le parole di questa riga
        words_in_line = [w for w in matched_words if w['line'] == line_num]
        
        if words_in_line:
            line_start = words_in_line[0]['start']
            synced_lines.append({
                'time': line_start,
                'text': line_text,
                'words': words_in_line
            })
            
            # Conta matched vs estimated
            matched_count = sum(1 for w in words_in_line if w.get('matched', False))
            total_count = len(words_in_line)
            print(f"  Riga {line_num + 1} @ {line_start}s: '{line_text}' ({matched_count}/{total_count} matched)")
        else:
            # Riga vuota o senza match
            if synced_lines:
                last_time = synced_lines[-1]['time'] + 3.0
            else:
                last_time = 0.0
            synced_lines.append({
                'time': last_time,
                'text': line_text,
                'words': []
            })
            print(f"  Riga {line_num + 1} @ {last_time}s: '{line_text}' (nessun match)")
    
    # STEP 8: Statistiche finali
    total_matched = sum(1 for w in matched_words if w.get('matched', False))
    total_words = len(matched_words)
    precision = (total_matched / total_words * 100) if total_words > 0 else 0
    
    print(f"\n📊 STATISTICHE FINALI:")
    print(f"   • Parole totali: {total_words}")
    print(f"   • Parole matched: {total_matched} ({precision:.1f}%)")
    print(f"   • Righe: {len(synced_lines)}")
    
    return synced_lines


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 3:
        print("Uso: py sync_simple.py <audio.mp3> <lyrics.txt>")
        sys.exit(1)
    
    audio_path = sys.argv[1]
    lyrics_path = sys.argv[2]
    
    with open(lyrics_path, 'r', encoding='utf-8') as f:
        lyrics_text = f.read()
    
    result = sync_lyrics_simple(audio_path, lyrics_text)
    
    print("\n✅ COMPLETATO!")
    print(f"Prime 5 righe:")
    for i, line in enumerate(result[:5]):
        print(f"  {i+1}. [{line['time']}s] {line['text']}")
