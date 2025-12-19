"""
Analizza file KTW per trovare anomalie di timing
"""
import zipfile
import json

# Carica il file KTW
z = zipfile.ZipFile('E tu... (Testo).ktw')
lyrics = json.loads(z.read('lyrics.json'))

print("="*80)
print("🔍 ANALISI ANOMALIE TIMING NEL FILE KTW")
print("="*80)

anomalie = 0
righe_con_problemi = []

for i, lyric in enumerate(lyrics):
    line_time = lyric['time']
    line_text = lyric['text']
    
    problemi_riga = []
    
    for w in lyric.get('words', []):
        word = w['word']
        
        # Controlla formato classico (start/end diretti)
        if 'start' in w:
            word_start = w['start']
            gap = abs(word_start - line_time)
            
            # Anomalia: parola inizia più di 10 secondi dopo/prima della riga
            if gap > 10:
                problemi_riga.append({
                    'word': word,
                    'expected': line_time,
                    'actual': word_start,
                    'gap': gap
                })
                anomalie += 1
    
    if problemi_riga:
        righe_con_problemi.append({
            'line_num': i + 1,
            'time': line_time,
            'text': line_text,
            'problemi': problemi_riga
        })

print(f"\n📊 Trovate {anomalie} anomalie in {len(righe_con_problemi)} righe:\n")

for riga in righe_con_problemi:
    print(f"❌ Riga {riga['line_num']} @ {riga['time']}s:")
    print(f"   Testo: '{riga['text']}'")
    for p in riga['problemi']:
        print(f"   • '{p['word']}': previsto ~{p['expected']:.1f}s, trovato {p['actual']:.1f}s (salto: {p['gap']:.1f}s)")
    print()

# Analisi dettagliata riga 9
print("="*80)
print("🔬 ANALISI DETTAGLIATA RIGA 9 (il problema principale)")
print("="*80)
riga9 = lyrics[8]
print(f"\nRiga 9 @ {riga9['time']}s: '{riga9['text']}'")
print(f"Parole: {len(riga9['words'])}\n")

for idx, w in enumerate(riga9['words'], 1):
    word = w['word']
    print(f"{idx}. '{word}':")
    
    if 'timings' in w:
        print(f"   🔄 Multi-timing ({len(w['timings'])} occorrenze):")
        for t_idx, t in enumerate(w['timings'], 1):
            delta = t['start'] - riga9['time']
            status = "✓ OK" if -5 <= delta <= 15 else "⚠ FUORI RANGE"
            print(f"      {t_idx}. {t['start']:.2f}s → {t['end']:.2f}s (Δ={delta:+.1f}s) {status}")
    elif 'start' in w:
        delta = w['start'] - riga9['time']
        status = "✓ OK" if -5 <= delta <= 15 else "❌ ANOMALIA"
        print(f"   📍 {w['start']:.2f}s → {w['end']:.2f}s (Δ={delta:+.1f}s) {status}")
    else:
        print(f"   ⚠ Nessun timing!")
    print()

print("="*80)
print("💡 SOLUZIONE PROPOSTA:")
print("="*80)
print("""
Il problema è nel PROCESSO DI CREAZIONE del KTW:
- Whisper non ha riconosciuto "piedi" e "nudi" nel contesto corretto (~55-58s)
- Il sistema ha cercato questi termini in TUTTO l'audio
- Ha trovato match lontanissimi (212s, 216s) invece di usare il contesto

FIX: Migliorare find_best_match() in utils.py per:
1. Penalizzare pesantemente match troppo lontani dal contesto
2. Se nessun match nel range ±20s, usare stima invece di cercare in tutto l'audio
3. Aumentare la tolleranza di similarità per evitare di perdere parole
""")
