"""
🔬 TEST MATCHING MIGLIORATO
Verifica che il nuovo sistema usi TUTTE le 311 parole di Whisper
"""

import sys
import zipfile
import json
import os

def analyze_ktw_matching(ktw_path):
    """Analizza file KTW per vedere quante parole sono valide vs stimate"""
    
    print("="*80)
    print("🔬 ANALISI MATCHING MIGLIORATO")
    print("="*80)
    
    with zipfile.ZipFile(ktw_path, 'r') as z:
        lyrics_data = json.loads(z.read('lyrics.json').decode('utf-8'))
    
    # Gestisci entrambi i formati: array diretto o dict con 'lines'
    if isinstance(lyrics_data, list):
        lines = lyrics_data
    else:
        lines = lyrics_data.get('lines', [])
    
    total_words = 0
    valid_words = 0  # similarity > 0
    estimated_words = 0  # similarity == 0
    repeated_words = 0  # parole con timing multipli
    
    similarity_distribution = {
        '0.90-1.00': 0,  # Match perfetti
        '0.70-0.89': 0,  # Match buoni
        '0.50-0.69': 0,  # Match accettabili
        '0.35-0.49': 0,  # Match deboli
        '0.00-0.34': 0   # Stime
    }
    
    low_similarity_examples = []  # Esempi di match con similarity bassa
    
    print(f"\n📖 File: {os.path.basename(ktw_path)}")
    print(f"📊 Righe totali: {len(lines)}")
    print("\n" + "-"*80)
    
    for line_idx, line in enumerate(lines, 1):
        line_words = len(line.get('words', []))
        total_words += line_words
        
        line_valid = 0
        line_estimated = 0
        
        for word in line.get('words', []):
            # Controlla formato UNIFICATO con timings[]
            if 'timings' in word and word['timings']:
                # Conta occorrenze multiple
                if len(word['timings']) > 1:
                    repeated_words += 1
                
                # Prendi la prima occorrenza per analisi
                first_timing = word['timings'][0]
                sim = first_timing.get('similarity', 1.0)
                
                if sim == 0.0:
                    estimated_words += 1
                    line_estimated += 1
                else:
                    valid_words += 1
                    line_valid += 1
                
                # Distribuzione similarity
                if sim >= 0.90:
                    similarity_distribution['0.90-1.00'] += 1
                elif sim >= 0.70:
                    similarity_distribution['0.70-0.89'] += 1
                elif sim >= 0.50:
                    similarity_distribution['0.50-0.69'] += 1
                elif sim >= 0.35:
                    similarity_distribution['0.35-0.49'] += 1
                else:
                    similarity_distribution['0.00-0.34'] += 1
                
                # Raccogli esempi di match deboli (nuova feature!)
                if 0.35 <= sim < 0.70:
                    low_similarity_examples.append({
                        'line': line_idx,
                        'word': word['word'],
                        'sim': sim,
                        'time': first_timing['start']
                    })
        
        # Mostra solo righe problematiche
        if line_estimated > 0 or line_words == 0:
            print(f"⚠ Riga {line_idx} @ {line['time']}s: '{line['text']}'")
            print(f"   Parole: {line_words} totali, {line_valid} valide, {line_estimated} stimate")
    
    # Statistiche finali
    print("\n" + "="*80)
    print("📊 STATISTICHE GLOBALI")
    print("="*80)
    print(f"Parole totali: {total_words}")
    print(f"✓ Valide (similarity > 0): {valid_words} ({valid_words/total_words*100:.1f}%)")
    print(f"⚠ Stimate (similarity = 0): {estimated_words} ({estimated_words/total_words*100:.1f}%)")
    print(f"🔄 Ripetute (timing multipli): {repeated_words}")
    
    print("\n📊 DISTRIBUZIONE SIMILARITY:")
    for range_key, count in sorted(similarity_distribution.items(), reverse=True):
        if count > 0:
            percent = count / total_words * 100
            bar = "█" * int(percent / 2)
            print(f"  {range_key}: {count:4d} ({percent:5.1f}%) {bar}")
    
    # Mostra esempi di match deboli (NUOVO!)
    if low_similarity_examples:
        print("\n🔍 ESEMPI DI MATCH DEBOLI (nuova feature 0.35-0.69):")
        for ex in low_similarity_examples[:10]:  # Primi 10
            print(f"  Riga {ex['line']}: '{ex['word']}' @ {ex['time']}s (sim: {ex['sim']:.2f})")
        if len(low_similarity_examples) > 10:
            print(f"  ... e altri {len(low_similarity_examples) - 10} match deboli")
    
    print("\n" + "="*80)
    
    # Valutazione finale
    if estimated_words == 0:
        print("✅ PERFETTO! Zero parole stimate - tutte riconosciute!")
    elif estimated_words < total_words * 0.05:  # < 5%
        print("✅ OTTIMO! Meno del 5% di stime")
    elif estimated_words < total_words * 0.20:  # < 20%
        print("⚠ ACCETTABILE - Ancora troppe stime, serve ulteriore tuning")
    else:
        print("❌ PROBLEMA - Troppe stime, matching non funziona")
    
    print("="*80 + "\n")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Uso: py test_matching_improved.py <file.ktw>")
        sys.exit(1)
    
    ktw_path = sys.argv[1]
    
    if not os.path.exists(ktw_path):
        print(f"❌ File non trovato: {ktw_path}")
        sys.exit(1)
    
    analyze_ktw_matching(ktw_path)
