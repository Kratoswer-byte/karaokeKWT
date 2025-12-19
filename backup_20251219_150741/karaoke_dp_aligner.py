#!/usr/bin/env python3
"""
KARAOKE DP ALIGNER - Dynamic Programming con vincolo temporale
"""
import numpy as np
from rapidfuzz import fuzz
from collections import Counter
import whisper
import json

class DPAligner:
    def __init__(self, alpha=1.0, beta=0.3, gamma=0.2):
        self.alpha = alpha  # Edit distance weight
        self.beta = beta    # Time penalty weight
        self.gamma = gamma  # Context bonus weight
    
    def index_occurrences(self, tokens):
        """Indexa occorrenze: ['tu', 'tu'] → [('tu', 0), ('tu', 1)]"""
        counter = Counter()
        indexed = []
        for token in tokens:
            indexed.append((token, counter[token]))
            counter[token] += 1
        return indexed
    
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
            if delta > 2.0:  # Soglia: 2 secondi OK
                time_cost = (delta - 2.0) ** 2
        
        return self.alpha * edit_cost + self.beta * time_cost
    
    def dp_align(self, text_tokens, whisper_words):
        """Dynamic Programming alignment con vincolo temporale"""
        n = len(text_tokens)
        m = len(whisper_words)
        
        print(f"  🔢 DP Matrix: {n} × {m} = {n*m} celle")
        
        # DP matrix: dp[i][j] = (cost, backpointer)
        dp = np.full((n+1, m+1), np.inf)
        bp = np.zeros((n+1, m+1, 2), dtype=int)
        
        dp[0][0] = 0.0
        
        # Fill DP matrix
        for i in range(n+1):
            if i % 50 == 0 and i > 0:
                print(f"  📊 Progress: {i}/{n} parole processate...")
            
            for j in range(m+1):
                if i == 0 and j == 0:
                    continue
                
                expected_time = None
                if j > 0:
                    expected_time = whisper_words[j-1]['start']
                
                # Option 1: Match text[i-1] con whisper[j-1]
                if i > 0 and j > 0:
                    match_cost = self.cost(text_tokens[i-1], whisper_words[j-1], expected_time)
                    if dp[i-1][j-1] + match_cost < dp[i][j]:
                        dp[i][j] = dp[i-1][j-1] + match_cost
                        bp[i][j] = [i-1, j-1]
                
                # Option 2: Skip text[i-1] (parola non cantata)
                if i > 0:
                    skip_cost = 2.0
                    if dp[i-1][j] + skip_cost < dp[i][j]:
                        dp[i][j] = dp[i-1][j] + skip_cost
                        bp[i][j] = [i-1, j]
                
                # Option 3: Skip whisper[j-1]
                if j > 0:
                    skip_cost = 1.0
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
                alignment.append((i-1, None, 2.0))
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
                    'confidence': max(0.0, 1.0 - cost)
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
                    'confidence': 0.0  # Marca come interpolato
                })
        
        return result

def create_ktw_dp(audio_path, lyrics_path, output_path):
    """Pipeline completa con DP alignment"""
    
    print("=" * 70)
    print("🚀 KARAOKE DP ALIGNER - Pipeline Avanzata")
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
            whisper_words.extend(segment['words'])
    
    audio_duration = result['segments'][-1]['end'] if result['segments'] else 0
    print(f"  ✅ {len(whisper_words)} parole riconosciute")
    print(f"  ⏱️  Durata audio: {audio_duration:.1f}s ({audio_duration/60:.1f} min)")
    
    # 3. Indexa occorrenze
    print("\n🔢 STEP 3: Indexing occorrenze...")
    aligner = DPAligner(alpha=1.0, beta=0.3, gamma=0.2)
    
    all_text_words = []
    for line in lines:
        all_text_words.extend(line.split())
    
    text_tokens = aligner.index_occurrences(all_text_words)
    print(f"  ✅ {len(text_tokens)} parole nel testo")
    
    # 4. DP Alignment
    print("\n🔗 STEP 4: DP Alignment (~5-10 sec)...")
    alignment = aligner.dp_align(text_tokens, whisper_words)
    print(f"  ✅ Alignment completato!")
    
    # 5. Interpola missing
    print("\n🔧 STEP 5: Interpolazione parole mancanti...")
    word_timings = aligner.interpolate_missing(alignment, text_tokens, whisper_words)
    
    # 6. Ricostruisci righe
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
    
    # 7. Diagnostics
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
        'audio_duration': audio_duration
    }
    
    # 8. Salva KTW
    print("\n💾 STEP 7: Salvataggio KTW...")
    ktw = {
        'metadata': {
            'title': 'E tu',
            'artist': 'Claudio Baglioni',
            'audio_duration': audio_duration
        },
        'lyrics': lyrics_data,
        'diagnostics': diagnostics
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(ktw, f, indent=2, ensure_ascii=False)
    
    # Report
    print("\n" + "=" * 70)
    print("📊 RISULTATO FINALE")
    print("=" * 70)
    print(f"✅ Parole matched con alta confidenza: {matched}/{total} ({diagnostics['match_rate']})")
    print(f"🔧 Parole interpolate: {interpolated}")
    print(f"⚠️  Parole con bassa confidenza: {low_conf}")
    print(f"📁 File salvato: {output_path}")
    print("=" * 70)
    
    # Prime 5 righe di esempio
    print("\n🎵 Prime 5 righe (esempio):")
    for i, ld in enumerate(lyrics_data[:5]):
        avg_conf = sum(w['confidence'] for w in ld['words']) / len(ld['words'])
        print(f"  {i+1}. [{ld['time']:.1f}s] {ld['line'][:50]}... (conf: {avg_conf:.2f})")
    
    return ktw

if __name__ == "__main__":
    create_ktw_dp(
        "temp_youtube_audio.mp3",
        "e_tu_lyrics_completo.txt",
        "E_tu_DP_aligned.ktw"
    )
