#!/usr/bin/env python3
"""
SYNC FINALE: Approccio definitivo
1. Flatten testo → sequenza unica di parole
2. Whisper → parole con timing
3. Match fonetico con tolleranza
4. Ricostruisci struttura righe originale
"""
import whisper
import sys
from difflib import SequenceMatcher
import re
import json

def normalizza(parola):
    """Rimuove punteggiatura e minuscolo"""
    return re.sub(r'[^\w]', '', parola.lower())

def similarita_fonetica(parola_testo, parola_whisper):
    """
    Calcola similarità fonetica (0-1)
    Considera anche substring matches per gestire fusioni/split
    """
    t = normalizza(parola_testo)
    w = normalizza(parola_whisper)
    
    if not t or not w:
        return 0.0
    
    # Match esatto
    if t == w:
        return 1.0
    
    # Uno contiene l'altro (es: "nudi" in "piedi nudi")
    if t in w or w in t:
        return 0.9
    
    # Similarità base
    return SequenceMatcher(None, t, w).ratio()

def whisper_estrai_parole(audio_path):
    """Estrae parole con timing da Whisper"""
    print("📦 Caricamento Whisper MEDIUM...")
    model = whisper.load_model("medium")
    
    print("🎤 Trascrizione audio...")
    result = model.transcribe(audio_path, word_timestamps=True, language='it')
    
    parole_whisper = []
    for segment in result['segments']:
        if 'words' in segment:
            for w in segment['words']:
                parole_whisper.append({
                    'word': w['word'].strip(),
                    'start': w['start'],
                    'end': w['end']
                })
    
    print(f"✅ Whisper: {len(parole_whisper)} parole estratte\n")
    return parole_whisper

def prepara_testo_utente(testo):
    """
    Flatten testo mantenendo mappatura riga→parole
    Returns: (parole_flat, struttura_righe)
    """
    righe = [r.strip() for r in testo.strip().split('\n') if r.strip()]
    
    parole_flat = []
    struttura_righe = []
    
    indice_globale = 0
    for num_riga, testo_riga in enumerate(righe):
        parole_riga = testo_riga.split()
        
        # Salva struttura riga
        struttura_righe.append({
            'num': num_riga,
            'testo': testo_riga,
            'inizio_idx': indice_globale,
            'fine_idx': indice_globale + len(parole_riga)
        })
        
        # Flatten parole
        for parola in parole_riga:
            parole_flat.append({
                'word': parola,
                'riga': num_riga,
                'idx_globale': indice_globale
            })
            indice_globale += 1
    
    print(f"📝 Testo utente: {len(parole_flat)} parole in {len(righe)} righe\n")
    return parole_flat, struttura_righe

def match_sequenziale(parole_testo, parole_whisper, tolleranza=0.65):
    """
    Match sequenziale con tolleranza fonetica
    Gestisce anche fusioni Whisper (es: "apiedinudi" → "a piedi nudi")
    """
    whisper_idx = 0
    risultati = []
    
    print("🔗 Matching sequenziale parola-per-parola...\n")
    
    for idx_testo, info_testo in enumerate(parole_testo):
        parola_testo = info_testo['word']
        best_match = None
        best_score = 0
        best_idx = whisper_idx
        
        # Finestra di ricerca: prossime 50 parole Whisper
        finestra = min(50, len(parole_whisper) - whisper_idx)
        
        for offset in range(finestra):
            if whisper_idx + offset >= len(parole_whisper):
                break
            
            w = parole_whisper[whisper_idx + offset]
            score = similarita_fonetica(parola_testo, w['word'])
            
            # Bonus per vicinanza (preferisce match sequenziali)
            bonus_posizione = (finestra - offset) / finestra * 0.3
            score_finale = score + bonus_posizione
            
            if score_finale > best_score:
                best_score = score_finale
                best_match = w
                best_idx = whisper_idx + offset
        
        # Accetta match con soglia >= tolleranza
        if best_match and best_score >= tolleranza:
            risultati.append({
                'word_testo': parola_testo,
                'word_whisper': best_match['word'],
                'start': best_match['start'],
                'end': best_match['end'],
                'riga': info_testo['riga'],
                'matched': True,
                'score': best_score
            })
            whisper_idx = best_idx + 1
            print(f"  ✓ '{parola_testo}' → '{best_match['word']}' @ {best_match['start']:.2f}s (score: {best_score:.2f})")
        else:
            # Non trovato: stima timing
            if risultati:
                stima = risultati[-1]['end'] + 0.5
            else:
                stima = 0.0
            
            risultati.append({
                'word_testo': parola_testo,
                'word_whisper': None,
                'start': stima,
                'end': stima + 0.4,
                'riga': info_testo['riga'],
                'matched': False,
                'score': best_score
            })
            print(f"  ⚠ '{parola_testo}' non trovato (best: {best_score:.2f}), stima @ {stima:.2f}s")
    
    return risultati

def ricostruisci_righe(risultati_match, struttura_righe):
    """
    Ricostruisce le righe originali con timing
    """
    print("\n📋 Ricostruzione righe originali...\n")
    
    righe_sincronizzate = []
    
    for info_riga in struttura_righe:
        num_riga = info_riga['num']
        testo_riga = info_riga['testo']
        
        # Trova tutte le parole di questa riga nei risultati
        parole_riga = [r for r in risultati_match if r['riga'] == num_riga]
        
        if not parole_riga:
            continue
        
        # Timing riga = start prima parola
        timing_riga = parole_riga[0]['start']
        
        # Conta matched
        matched_count = sum(1 for p in parole_riga if p['matched'])
        
        righe_sincronizzate.append({
            'time': timing_riga,
            'text': testo_riga,
            'words': parole_riga,
            'matched': matched_count,
            'total': len(parole_riga)
        })
        
        print(f"  Riga {num_riga+1} @ {timing_riga:.2f}s: '{testo_riga[:50]}...' ({matched_count}/{len(parole_riga)} matched)")
    
    return righe_sincronizzate

def main(audio_path, testo_path):
    """Pipeline completa"""
    
    # 1. Carica testo utente
    with open(testo_path, 'r', encoding='utf-8') as f:
        testo = f.read()
    
    # 2. Flatten testo
    parole_testo, struttura_righe = prepara_testo_utente(testo)
    
    # 3. Estrai parole da Whisper
    parole_whisper = whisper_estrai_parole(audio_path)
    
    # 4. Match sequenziale
    risultati = match_sequenziale(parole_testo, parole_whisper, tolleranza=0.65)
    
    # 5. Ricostruisci righe
    righe_finali = ricostruisci_righe(risultati, struttura_righe)
    
    # Statistiche
    total_parole = len(parole_testo)
    matched_parole = sum(1 for r in risultati if r['matched'])
    precisione = matched_parole / total_parole * 100
    
    print(f"\n📊 STATISTICHE FINALI:")
    print(f"   • Parole totali: {total_parole}")
    print(f"   • Parole matched: {matched_parole} ({precisione:.1f}%)")
    print(f"   • Righe: {len(righe_finali)}")
    print(f"   • Whisper estratti: {len(parole_whisper)}")
    
    print(f"\n✅ COMPLETATO!")
    print(f"\nPrime 10 righe sincronizzate:")
    for i, riga in enumerate(righe_finali[:10], 1):
        print(f"  {i}. [{riga['time']:.2f}s] {riga['text'][:60]}")
    
    # Salva output
    output_file = audio_path.replace('.mp3', '_synced.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(righe_finali, f, ensure_ascii=False, indent=2)
    print(f"\n💾 Salvato in: {output_file}")
    
    return righe_finali

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: py sync_final.py <audio.mp3> <lyrics.txt>")
        sys.exit(1)
    
    main(sys.argv[1], sys.argv[2])
