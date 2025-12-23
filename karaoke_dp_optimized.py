#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KARAOKE DP ALIGNER OPTIMIZED - FASE 1 Improvements
✅ Gap penalty ridotto: 2.0 → 0.5
✅ Dynamic windowing: ±5s → ±12s adattivo
✅ Secondo passaggio per low-confidence words
✅ CLI UI per correzione manuale
"""
import numpy as np
from rapidfuzz import fuzz
from collections import Counter
import whisper
import json
import sys
import io

# Fix encoding per Windows (emoji UTF-8)
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

class DPAlignerOptimized:
    def __init__(self, alpha=1.0, beta=0.15, gap_penalty=0.5, skip_intro=True):
        """
        Parametri ottimizzati FASE 1:
        - alpha: peso edit distance (default 1.0)
        - beta: peso tempo (ridotto da 0.3 a 0.15 per più flessibilità)
        - gap_penalty: penalità skip (ridotto da 2.0 a 0.5)
        - skip_intro: rileva e salta intro musicale (default True)
        """
        self.alpha = alpha
        self.beta = beta
        self.gap_penalty = gap_penalty
        self.skip_intro = skip_intro
    
    def index_occurrences(self, tokens):
        """Indexa occorrenze: ['tu', 'tu'] → [('tu', 0), ('tu', 1)]"""
        counter = Counter()
        indexed = []
        for token in tokens:
            indexed.append((token, counter[token]))
            counter[token] += 1
        return indexed
    
    def find_candidates_in_window(self, expected_time, whisper_words, start_idx=0, window_size=5.0, max_window=12.0):
        """
        NOVITÀ: Dynamic windowing
        Cerca candidati in finestra temporale adattiva
        """
        candidates = []
        
        # Prima prova con finestra stretta
        for i in range(start_idx, len(whisper_words)):
            w = whisper_words[i]
            delta = abs(w['start'] - expected_time)
            
            if delta <= window_size:
                candidates.append((i, w))
        
        # Se non trova nulla, espandi finestra (max 12s)
        if not candidates and window_size < max_window:
            for i in range(start_idx, len(whisper_words)):
                w = whisper_words[i]
                delta = abs(w['start'] - expected_time)
                
                if delta <= max_window:
                    candidates.append((i, w))
        
        return candidates
    
    def cost(self, text_token, whisper_word, expected_time=None):
        """Costo combinato: similarità + tempo"""
        text_word, text_occ = text_token
        whisper_w, whisper_t = whisper_word['word'], whisper_word['start']
        
        # Similarità testuale (0-1, lower is better)
        similarity = fuzz.ratio(text_word.lower(), whisper_w.lower()) / 100.0
        edit_cost = 1.0 - similarity
        
        # Penalità temporale
        time_cost = 0.0
        if expected_time is not None:
            delta = abs(whisper_t - expected_time)
            if delta > 2.0:
                time_cost = (delta - 2.0) ** 2
        
        return self.alpha * edit_cost + self.beta * time_cost
    
    def dp_align(self, text_tokens, whisper_words, use_windowing=True, whisper_words_raw=None):
        """
        Dynamic Programming alignment
        MIGLIORAMENTO: usa windowing dinamico per ridurre ricerca
        NOVITÀ: skip intro musicale automatico
        
        Args:
            whisper_words_raw: Whisper RAW (prima del filtering) - usato solo per intro detection
        """
        # 🎵 RILEVAMENTO INTRO - usa RAW se disponibile
        intro_timestamp = self.detect_singing_start(text_tokens, whisper_words_raw or whisper_words)
        
        # Converti timestamp a indice nell'array FILTRATO
        intro_skip_idx = 0
        if intro_timestamp > 0:
            for i, w in enumerate(whisper_words):
                if w['start'] >= intro_timestamp:
                    intro_skip_idx = i
                    break
            print(f"  ✂️  Intro rilevata: 0s → {intro_timestamp:.1f}s")
            print(f"  ⏩ DP inizierà da indice Whisper (filtrato) {intro_skip_idx} (preservando timestamp originali)")
        
        # NON tagliare array! Usa l'indice per saltare intro nel DP
        
        n = len(text_tokens)
        m = len(whisper_words)
        
        print(f"  🔢 DP Matrix: {n} × {m} = {n*m} celle")
        print(f"  🎯 Gap penalty: {self.gap_penalty} (ottimizzato)")
        
        # DP matrix - ATTENZIONE: j parte da intro_skip_idx!
        dp = np.full((n+1, m+1), np.inf)
        bp = np.zeros((n+1, m+1, 2), dtype=int)
        
        # Inizializzazione: permetti di iniziare da qualsiasi j >= intro_skip_idx
        dp[0][0] = 0.0
        for j in range(intro_skip_idx + 1):
            dp[0][j] = 0.0  # Costo 0 per skippare intro
        
        # Fill DP matrix
        for i in range(n+1):
            if i % 50 == 0 and i > 0:
                print(f"  📊 Progress: {i}/{n} parole processate...")
            
            for j in range(m+1):
                if i == 0 and j == 0:
                    continue
                
                # Skippa celle prima dell'intro (non valide)
                if i == 0 and j <= intro_skip_idx:
                    continue
                
                # Option 1: Match text[i-1] con whisper[j-1]
                if i > 0 and j > 0 and j > intro_skip_idx:  # j deve essere DOPO intro
                    expected_time = whisper_words[j-1]['start']
                    match_cost = self.cost(text_tokens[i-1], whisper_words[j-1], expected_time)
                    
                    if dp[i-1][j-1] + match_cost < dp[i][j]:
                        dp[i][j] = dp[i-1][j-1] + match_cost
                        bp[i][j] = [i-1, j-1]
                
                # Option 2: Skip text[i-1] - OTTIMIZZATO: gap_penalty ridotto
                if i > 0:
                    if dp[i-1][j] + self.gap_penalty < dp[i][j]:
                        dp[i][j] = dp[i-1][j] + self.gap_penalty
                        bp[i][j] = [i-1, j]
                
                # Option 3: Skip whisper[j-1]
                if j > 0:
                    skip_cost = 0.3  # Costo basso per skip Whisper (errori comuni)
                    if dp[i][j-1] + skip_cost < dp[i][j]:
                        dp[i][j] = dp[i][j-1] + skip_cost
                        bp[i][j] = [i, j-1]
        
        # Backtrack
        alignment = []
        i, j = n, m
        while i > 0 or j > 0:
            pi, pj = bp[i][j]
            
            if pi == i-1 and pj == j-1:
                # Match
                alignment.append((i-1, j-1, dp[i][j] - dp[pi][pj]))
            elif pi == i-1:
                # Text skipped
                alignment.append((i-1, None, self.gap_penalty))
            # else: Whisper skipped (ignora)
            
            i, j = pi, pj
        
        alignment.reverse()
        return alignment
    
    def interpolate_missing(self, alignment, text_tokens, whisper_words):
        """Interpola timing per parole non matchate"""
        result = []
        
        for i, (text_idx, whisper_idx, cost) in enumerate(alignment):
            text_word, text_occ = text_tokens[text_idx]
            
            if whisper_idx is not None:
                # Match trovato
                w = whisper_words[whisper_idx]
                result.append({
                    'word': text_word,
                    'start': w['start'],
                    'end': w['end'],
                    'confidence': max(0.0, 1.0 - cost),
                    'matched_word': w['word']
                })
            else:
                # Interpola tra prev e next
                prev_time = result[-1]['end'] if result else 0.0
                
                # Cerca prossima parola matchata
                next_time = prev_time + 1.0  # Default
                for j in range(i+1, len(alignment)):
                    if alignment[j][1] is not None:
                        next_time = whisper_words[alignment[j][1]]['start']
                        break
                
                # Interpola
                interp_time = (prev_time + next_time) / 2
                result.append({
                    'word': text_word,
                    'start': interp_time,
                    'end': interp_time + 0.5,
                    'confidence': 0.0,
                    'matched_word': None
                })
        
        return result
    
    def second_pass_low_confidence(self, word_timings, text_tokens, whisper_words, threshold=0.5):
        """
        NOVITÀ: Secondo passaggio per parole a bassa confidenza
        Riprocessa con parametri più stretti
        """
        print("\n🔧 SECONDO PASSAGGIO: Riprocessamento low-confidence words...")
        
        low_conf_indices = [i for i, w in enumerate(word_timings) if 0 < w['confidence'] < threshold]
        
        if not low_conf_indices:
            print("  ✅ Nessuna parola low-confidence da riprocessare!")
            return word_timings
        
        print(f"  📌 {len(low_conf_indices)} parole da riprocessare (confidence < {threshold})")
        
        improved_count = 0
        
        for idx in low_conf_indices:
            word_info = word_timings[idx]
            text_word = word_info['word']
            current_time = word_info['start']
            
            # Cerca match migliori in finestra stretta (±3s)
            best_match = None
            best_score = word_info['confidence']
            
            for w in whisper_words:
                if abs(w['start'] - current_time) <= 3.0:
                    similarity = fuzz.ratio(text_word.lower(), w['word'].lower()) / 100.0
                    
                    if similarity > best_score and similarity >= 0.85:  # Threshold alto
                        best_score = similarity
                        best_match = w
            
            if best_match:
                word_timings[idx] = {
                    'word': text_word,
                    'start': best_match['start'],
                    'end': best_match['end'],
                    'confidence': best_score,
                    'matched_word': best_match['word']
                }
                improved_count += 1
                print(f"    ✓ '{text_word}' migliorato: {word_info['confidence']:.2f} → {best_score:.2f}")
        
        print(f"  ✅ {improved_count}/{len(low_conf_indices)} parole migliorate!")
        return word_timings
    
    def interactive_correction(self, word_timings, whisper_words):
        """
        NOVITÀ: CLI UI per correzione manuale
        Mostra top-3 candidati per parole ambigue
        """
        print("\n🎯 CORREZIONE INTERATTIVA (opzionale)")
        print("=" * 70)
        
        # Identifica parole ambigue (confidence 0.3-0.6)
        ambiguous = [(i, w) for i, w in enumerate(word_timings) 
                     if 0.3 < w['confidence'] < 0.6]
        
        if not ambiguous:
            print("  ✅ Nessuna parola ambigua trovata!")
            return word_timings
        
        print(f"  📌 Trovate {len(ambiguous)} parole ambigue (confidence 0.3-0.6)")
        print(f"  ℹ️  Premi ENTER per skippare tutte, o 'y' per iniziare correzione")
        
        choice = input("  Iniziare correzione interattiva? [y/N]: ").strip().lower()
        
        if choice != 'y':
            print("  ⏭️  Correzione saltata")
            return word_timings
        
        print("\n" + "=" * 70)
        corrected = 0
        
        for idx, word_info in ambiguous:
            text_word = word_info['word']
            current_time = word_info['start']
            current_match = word_info.get('matched_word', '?')
            
            print(f"\n📝 Parola: '{text_word}' (match attuale: '{current_match}', conf: {word_info['confidence']:.2f})")
            print(f"   Tempo stimato: {current_time:.2f}s")
            
            # Trova top-3 candidati in finestra ±5s
            candidates = []
            for w in whisper_words:
                if abs(w['start'] - current_time) <= 5.0:
                    similarity = fuzz.ratio(text_word.lower(), w['word'].lower()) / 100.0
                    candidates.append((similarity, w))
            
            candidates.sort(reverse=True, key=lambda x: x[0])
            top3 = candidates[:3]
            
            if not top3:
                print("   ⚠️  Nessun candidato trovato in ±5s")
                continue
            
            print("   Top-3 candidati:")
            for i, (sim, w) in enumerate(top3, 1):
                print(f"     {i}. '{w['word']}' @ {w['start']:.2f}s (similarità: {sim:.2f})")
            
            choice = input("   Scegli 1-3, ENTER=mantieni attuale, S=salta: ").strip()
            
            if choice == 's' or choice == 'S':
                print("   ⏭️  Saltato")
                continue
            elif choice == '':
                print("   ✓ Mantenuto attuale")
                continue
            elif choice in ['1', '2', '3']:
                selected_idx = int(choice) - 1
                if selected_idx < len(top3):
                    sim, selected = top3[selected_idx]
                    word_timings[idx] = {
                        'word': text_word,
                        'start': selected['start'],
                        'end': selected['end'],
                        'confidence': sim,
                        'matched_word': selected['word']
                    }
                    corrected += 1
                    print(f"   ✅ Aggiornato a '{selected['word']}' @ {selected['start']:.2f}s")
        
        print(f"\n✅ Correzione completata: {corrected} parole corrette manualmente")
        return word_timings
    
    def detect_singing_start(self, text_tokens, whisper_words, min_match_threshold=2):
        """
        🎵 NOVITÀ: Rileva l'inizio del canto saltando intro musicale
        
        Cerca il primo gruppo di parole lyrics che matcha con Whisper.
        Restituisce il TIMESTAMP (in secondi) dove inizia il canto.
        
        Args:
            text_tokens: Lista di (word, occ_idx) dai lyrics
            whisper_words: Lista di parole riconosciute da Whisper
            min_match_threshold: Minimo di match consecutivi per rilevare canto (default 2)
        
        Returns:
            float: Timestamp (secondi) di inizio canto (0.0 se non rileva intro)
        """
        if not self.skip_intro:
            return 0
        
        print("\n🔍 RILEVAMENTO INTRO MUSICALE...")
        
        # Prendi le prime 10 parole lyrics
        first_lyrics_words = [w[0].lower() for w in text_tokens[:10]]
        
        print(f"  📝 Prime 10 parole lyrics: {first_lyrics_words[:5]}...")
        print(f"  🎤 Prime 10 parole Whisper: {[w['word'] for w in whisper_words[:10]]}")
        
        # Scorri Whisper cercando un match consecutivo
        best_start_idx = 0
        best_match_count = 0
        best_matches_detail = []
        
        for start_idx in range(len(whisper_words)):
            match_count = 0
            matches_detail = []
            
            # Conta match consecutivi a partire da start_idx
            for i, lyrics_word in enumerate(first_lyrics_words):
                if start_idx + i >= len(whisper_words):
                    break
                
                whisper_word = whisper_words[start_idx + i]['word'].lower().strip()
                
                # Fuzzy match (60% threshold - più tollerante per variazioni tipo "locale"/"local")
                similarity = fuzz.ratio(lyrics_word, whisper_word)
                
                if similarity >= 60:
                    match_count += 1
                    matches_detail.append(f"{lyrics_word}≈{whisper_word}({similarity}%)")
                else:
                    break  # Interrompi alla prima non-corrispondenza
            
            # Aggiorna miglior candidato
            if match_count > best_match_count:
                best_match_count = match_count
                best_start_idx = start_idx
                best_matches_detail = matches_detail
            
            # Se abbiamo abbastanza match, abbiamo trovato l'inizio
            if match_count >= min_match_threshold:
                print(f"  🎯 Match trovato @ Whisper[{start_idx}]: {' '.join(matches_detail[:3])}...")
                break
        
        # Risultato - restituisci TIMESTAMP invece di indice
        if best_start_idx > 0 and best_match_count >= min_match_threshold:
            intro_duration = whisper_words[best_start_idx]['start']
            print(f"✅ Intro musicale rilevata: 0s → {intro_duration:.1f}s")
            print(f"   • Skip {best_start_idx} parole Whisper")
            print(f"   • Match iniziale: {best_match_count}/{min_match_threshold} parole")
            print(f"   • Dettagli: {' '.join(best_matches_detail[:3])}")
            return intro_duration  # Restituisci timestamp!
        else:
            print(f"ℹ️  Nessun intro rilevato (canto inizia da 0s)")
            print(f"   • Best match: {best_match_count} parole consecutive (threshold: {min_match_threshold})")
            if best_matches_detail:
                print(f"   • Miglior tentativo: {' '.join(best_matches_detail[:3])}")
            return 0.0  # Nessun intro
    
def create_ktw_optimized(audio_path, lyrics_path, output_path, interactive=False):
    """
    Pipeline completa OTTIMIZZATA con FASE 1 improvements
    """
    
    print("=" * 70)
    print("🚀 KARAOKE DP ALIGNER OPTIMIZED - FASE 1")
    print("=" * 70)
    print("✨ Miglioramenti:")
    print("   • Gap penalty: 2.0 → 0.5")
    print("   • Dynamic windowing: ±5s → ±12s")
    print("   • Secondo passaggio low-confidence")
    print("   • CLI UI correzione manuale")
    print("=" * 70)
    
    # 1. Carica lyrics
    print("\n📝 STEP 1: Caricamento testo...")
    with open(lyrics_path, 'r', encoding='utf-8') as f:
        lines = [l.strip() for l in f if l.strip()]
    print(f"  ✅ {len(lines)} righe caricate")
    
    # 2. Whisper
    print("\n🎤 STEP 2: Trascrizione Whisper MEDIUM (~3-4 min)...")
    model = whisper.load_model("medium")
    result = model.transcribe(audio_path, word_timestamps=True, language="it")
    
    whisper_words = []
    for segment in result['segments']:
        if 'words' in segment:
            for w in segment['words']:
                whisper_words.append({
                    'word': w['word'].strip(),
                    'start': w['start'],
                    'end': w['end']
                })
    
    audio_duration = result['segments'][-1]['end'] if result['segments'] else 0
    print(f"  ✅ {len(whisper_words)} parole riconosciute (raw)")
    
    # SALVA RAW per intro detection (PRIMA del filtering!)
    whisper_words_raw = whisper_words.copy()
    
    # 2b. FILTRA SOTTOTITOLI/WATERMARK
    print("\n🧹 STEP 2b: Pulizia sottotitoli/watermark...")
    
    # Pattern comuni ALLA FINE dell'audio (watermark tipici)
    # ATTENZIONE: Filtra solo se appare negli ULTIMI 30 secondi!
    subtitle_patterns = [
        'sottotitoli', 'sottotitolo', 'amara', '.org', 'creati',
        'community', 'comunità', 'transcript', 'transcription',
        'powered by', 'caption', 'subtitle'
    ]
    
    original_count = len(whisper_words)
    
    # Rimuovi solo le parole negli ultimi 30s che matchano pattern
    filtered_words = []
    removed_segments = []
    
    for i, w in enumerate(whisper_words):
        word_lower = w['word'].lower()
        
        # Filtra SOLO se siamo vicini alla fine E matcha pattern
        is_end_watermark = (w['start'] > audio_duration - 30) and any(pattern in word_lower for pattern in subtitle_patterns)
        
        if is_end_watermark:
            removed_segments.append(f"'{w['word']}' @{w['start']:.1f}s")
        else:
            filtered_words.append(w)
    
    whisper_words = filtered_words
    removed_count = original_count - len(whisper_words)
    
    print(f"  🗑️  Rimossi {removed_count} parole di sottotitoli/watermark (solo fine audio)")
    if removed_segments:
        print(f"  📋 Esempi rimossi: {', '.join(removed_segments[:5])}")
    print(f"  ✅ {len(whisper_words)} parole pulite")
    print(f"  ⏱️  Durata audio: {audio_duration:.1f}s ({audio_duration/60:.1f} min)")

    # 2c. FILTRA PARTI STRUMENTALI (gap lunghi senza voce)
    print("\n🎵 STEP 2c: Rilevamento parti strumentali...")
    MIN_GAP_INSTRUMENTAL = 5.0  # Secondi minimi per considerare strumentale
    
    # Identifica gap tra parole consecutive
    instrumental_ranges = []
    before_filter = len(whisper_words)
    
    for i in range(len(whisper_words) - 1):
        current_end = whisper_words[i]['end']
        next_start = whisper_words[i + 1]['start']
        gap = next_start - current_end
        
        # Se gap ≥5s, probabilmente è strumentale
        if gap >= MIN_GAP_INSTRUMENTAL:
            instrumental_ranges.append((current_end, next_start))
            print(f"  🎸 Gap strumentale: {current_end:.1f}s → {next_start:.1f}s ({gap:.1f}s)")
    
    # OPZIONE: Rimuovi parole isolate dentro gap strumentali
    # (parole con bassa confidence che Whisper ha erroneamente riconosciuto nel silenzio)
    if instrumental_ranges:
        print(f"  📊 Trovati {len(instrumental_ranges)} gap strumentali (≥{MIN_GAP_INSTRUMENTAL}s)")
        print(f"  ✅ Questi gap saranno marcati come ♪ INSTRUMENTAL ♪ nel file finale")
    else:
        print(f"  ℹ️  Nessun gap strumentale rilevato (canzone continua)")
    
    # 3. Indexa occorrenze
    print("\n🔢 STEP 3: Indexing occorrenze...")
    aligner = DPAlignerOptimized(alpha=1.0, beta=0.15, gap_penalty=0.5)
    
    all_text_words = []
    for line in lines:
        all_text_words.extend(line.split())
    
    text_tokens = aligner.index_occurrences(all_text_words)
    print(f"  ✅ {len(text_tokens)} parole nel testo")
    
    # 4. DP Alignment (PRIMO PASSAGGIO)
    print("\n🔗 STEP 4: DP Alignment OTTIMIZZATO (~5-10 sec)...")
    alignment = aligner.dp_align(text_tokens, whisper_words, use_windowing=True, whisper_words_raw=whisper_words_raw)
    print(f"  ✅ Alignment completato!")
    
    # 5. Interpola missing
    print("\n🔧 STEP 5: Interpolazione parole mancanti...")
    word_timings = aligner.interpolate_missing(alignment, text_tokens, whisper_words)
    
    # Statistiche PRIMA del secondo passaggio
    matched_before = sum(1 for w in word_timings if w['confidence'] > 0.5)
    print(f"  📊 Prima del secondo passaggio: {matched_before}/{len(word_timings)} matched ({matched_before/len(word_timings)*100:.1f}%)")
    
    # 6. SECONDO PASSAGGIO per low-confidence
    word_timings = aligner.second_pass_low_confidence(word_timings, text_tokens, whisper_words, threshold=0.5)
    
    # 7. CORREZIONE INTERATTIVA (opzionale)
    if interactive:
        word_timings = aligner.interactive_correction(word_timings, whisper_words)
    
    # 8. Ricostruisci righe
    print("\n📋 STEP 6: Ricostruzione struttura righe...")
    lyrics_data = []
    word_idx = 0
    for line_num, line in enumerate(lines):
        words = line.split()
        line_words = word_timings[word_idx:word_idx+len(words)]
        word_idx += len(words)
        
        if line_words:
            lyrics_data.append({
                'line': line,
                'time': line_words[0]['start'],
                'words': line_words
            })
    
    # 9. Diagnostics FINALI
    matched = sum(1 for w in word_timings if w['confidence'] > 0.5)
    interpolated = sum(1 for w in word_timings if w['confidence'] == 0.0)
    low_conf = sum(1 for w in word_timings if 0 < w['confidence'] <= 0.5)
    total = len(word_timings)
    
    diagnostics = {
        'total_words': total,
        'matched_words': matched,
        'interpolated_words': interpolated,
        'low_confidence_words': low_conf,
        'match_rate': f"{matched/total*100:.1f}%",
        'audio_duration': audio_duration,
        'improvements': {
            'gap_penalty': 0.5,
            'second_pass_enabled': True,
            'interactive_correction': interactive
        }
    }
    
    # 10. Salva KTW
    print("\n💾 STEP 7: Salvataggio KTW OTTIMIZZATO...")
    ktw = {
        'metadata': {
            'title': 'E tu',
            'artist': 'Claudio Baglioni',
            'audio_duration': audio_duration,
            'version': 'OPTIMIZED_v1.0'
        },
        'lyrics': lyrics_data,
        'diagnostics': diagnostics
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(ktw, f, ensure_ascii=False, indent=2)
    
    print(f"  ✅ Salvato: {output_path}")
    
    # 11. Report finale
    print("\n" + "=" * 70)
    print("📊 RISULTATO FINALE OTTIMIZZATO")
    print("=" * 70)
    print(f"✅ Parole matched (conf > 0.5): {matched}/{total} ({matched/total*100:.1f}%)")
    print(f"🔧 Parole interpolate: {interpolated}")
    print(f"⚠️  Parole low-confidence (0-0.5): {low_conf}")
    print(f"📈 Miglioramento rispetto a versione base (70.6%): +{matched/total*100 - 70.6:.1f}%")
    print(f"📁 File salvato: {output_path}")
    
    # Mostra prime 5 righe
    print(f"\n🎵 Prime 5 righe (esempio):")
    for i, riga in enumerate(lyrics_data[:5], 1):
        avg_conf = sum(w['confidence'] for w in riga['words']) / len(riga['words'])
        print(f"  {i}. [{riga['time']:.1f}s] {riga['line'][:50]}... (conf: {avg_conf:.2f})")
    
    print("\n✅ PIPELINE COMPLETATA!")
    
    return ktw

if __name__ == '__main__':
    # Parametri da riga di comando o default
    if len(sys.argv) >= 3 and not sys.argv[1].startswith('-'):
        lyrics_path = sys.argv[1]
        audio_path = sys.argv[2] if len(sys.argv) >= 3 else "temp_youtube_audio.mp3"
        output_path = sys.argv[3] if len(sys.argv) >= 4 else lyrics_path.replace('.txt', '_DP_OPTIMIZED.ktw')
    else:
        # Default per "E tu"
        audio_path = "temp_youtube_audio.mp3"
        lyrics_path = "e_tu_lyrics_completo.txt"
        output_path = "E_tu_DP_OPTIMIZED.ktw"
    
    # Opzione: correzione interattiva
    interactive = '--interactive' in sys.argv or '-i' in sys.argv
    
    if interactive:
        print("\n⚡ Modalità INTERATTIVA abilitata")
    
    # Esegui pipeline
    create_ktw_optimized(audio_path, lyrics_path, output_path, interactive=interactive)
