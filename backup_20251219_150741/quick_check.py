"""
Quick check dello stato attuale della riga 9
"""
import zipfile
import json

ktw_file = 'E tu... (Testo).ktw'

with zipfile.ZipFile(ktw_file, 'r') as ktw:
    lyrics = json.loads(ktw.read('lyrics.json'))

print(f"\n{'='*60}")
print(f"ANALISI RIGA 9 - File attuale")
print(f"{'='*60}\n")

riga_9 = lyrics[9]
print(f"Testo: '{riga_9['text']}'")
print(f"Time riga: {riga_9['time']}s\n")

if 'words' in riga_9 and riga_9['words']:
    print("Parole con timing:")
    for i, w in enumerate(riga_9['words']):
        durata = w['end'] - w['start']
        print(f"  {i+1}. '{w['word']}' → {w['start']}s - {w['end']}s (durata: {durata:.2f}s)")
    
    durata_totale = riga_9['words'][-1]['end'] - riga_9['words'][0]['start']
    print(f"\n📊 Durata totale riga: {durata_totale:.2f}s")
    print(f"   Da {riga_9['words'][0]['start']}s a {riga_9['words'][-1]['end']}s")
    
    # Controllo anomalie
    print("\n🔍 Controllo anomalie temporali:")
    for i in range(1, len(riga_9['words'])):
        gap = riga_9['words'][i]['start'] - riga_9['words'][i-1]['end']
        if gap > 5:
            print(f"  ⚠️ ANOMALIA: Gap di {gap:.2f}s tra '{riga_9['words'][i-1]['word']}' e '{riga_9['words'][i]['word']}'")
        elif gap > 1:
            print(f"  ⚠️ Gap grande: {gap:.2f}s tra '{riga_9['words'][i-1]['word']}' e '{riga_9['words'][i]['word']}'")
    
    if durata_totale > 10:
        print(f"\n  ❌ PROBLEMA: Durata riga ({durata_totale:.2f}s) troppo lunga!")
    else:
        print(f"\n  ✅ OK: Durata riga normale")
else:
    print("⚠️ Nessun timing word-by-word")

# Confronta con riga successiva
print(f"\n{'='*60}")
riga_10 = lyrics[10]
print(f"RIGA 10: '{riga_10['text']}'")
print(f"Time: {riga_10['time']}s")

gap_tra_righe = riga_10['time'] - riga_9['time']
print(f"\n📊 Gap tra riga 9 e 10: {gap_tra_righe:.2f}s")
