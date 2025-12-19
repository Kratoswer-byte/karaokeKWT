import json

# Carica il file KTW ottimizzato
with open('E_tu_DP_OPTIMIZED.ktw', encoding='utf-8') as f:
    data = json.load(f)

# Estrai parole low-confidence
low_conf_words = []
for line in data['lyrics']:
    for word in line.get('words', []):
        conf = word.get('confidence', 1.0)
        if 0 < conf < 0.5:
            low_conf_words.append({
                'line_text': line['line'][:50],
                'word': word['word'],
                'start': word['start'],
                'end': word['end'],
                'confidence': conf,
                'matched_word': word.get('matched_word', 'N/A')
            })

# Ordina per confidence
low_conf_words.sort(key=lambda x: x['confidence'])

print(f"\n🔍 ANALISI DETTAGLIATA {len(low_conf_words)} PAROLE LOW-CONFIDENCE:\n")
print("=" * 80)

for i, item in enumerate(low_conf_words, 1):
    print(f"\n{i}. PAROLA: '{item['word']}'")
    print(f"   Confidence: {item['confidence']:.3f}")
    print(f"   Timing: {item['start']:.2f}s → {item['end']:.2f}s (durata: {item['end']-item['start']:.2f}s)")
    print(f"   Riga: ...{item['line_text']}")
    print(f"   Whisper matchato: '{item['matched_word']}'")
    
    # Categorizzazione
    if item['word'].lower() != item['matched_word'].lower():
        if len(item['word']) <= 3:
            categoria = "⚠️ PAROLA BREVE (probabile ambiguità)"
        else:
            categoria = "❌ MISMATCH SIGNIFICATIVO"
    else:
        categoria = "✅ Match OK (probabilmente timing impreciso)"
    
    print(f"   Categoria: {categoria}")

print("\n" + "=" * 80)
print(f"\n📊 STATISTICHE:")
print(f"Totale parole low-confidence: {len(low_conf_words)}")
print(f"Confidence media: {sum(w['confidence'] for w in low_conf_words)/len(low_conf_words):.3f}")
print(f"Durata media: {sum(w['end']-w['start'] for w in low_conf_words)/len(low_conf_words):.3f}s")

# Conta categorie
parole_brevi = sum(1 for w in low_conf_words if len(w['word']) <= 3)
mismatch = sum(1 for w in low_conf_words if w['word'].lower() != w['matched_word'].lower())

print(f"\nCategorizzazione:")
print(f"- Parole brevi (≤3 char): {parole_brevi} ({parole_brevi/len(low_conf_words)*100:.1f}%)")
print(f"- Mismatch testo-Whisper: {mismatch} ({mismatch/len(low_conf_words)*100:.1f}%)")
print(f"- Timing impreciso: {len(low_conf_words)-mismatch} ({(len(low_conf_words)-mismatch)/len(low_conf_words)*100:.1f}%)")
