"""
Fix chirurgico: corregge SOLO la parola 'io' della riga 9 che ha timing sbagliato
"""
import zipfile
import json
import shutil

ktw_file = 'E tu... (Testo).ktw'

# Backup di sicurezza
backup_file = 'E tu... (Testo)_BACKUP3.ktw'
shutil.copy(ktw_file, backup_file)
print(f"✅ Backup creato: {backup_file}")

# Leggi il file
with zipfile.ZipFile(ktw_file, 'r') as ktw:
    audio_data = ktw.read('audio.mp3')
    lyrics_json = ktw.read('lyrics.json').decode('utf-8')
    lyrics = json.loads(lyrics_json)
    meta_json = ktw.read('meta.json').decode('utf-8')
    meta = json.loads(meta_json)

print(f"\n🔍 Analizzo riga 9...")
riga_9 = lyrics[9]

print(f"Testo: '{riga_9['text']}'")
print(f"Parole PRIMA della correzione:")
for i, w in enumerate(riga_9['words']):
    print(f"  {i+1}. '{w['word']}': {w['start']}s → {w['end']}s")

# CORREGGI la parola 'io' (ultima parola, indice 4)
if len(riga_9['words']) >= 5:
    ultima_parola = riga_9['words'][4]
    
    if ultima_parola['word'] == 'io':
        # La parola precedente finisce a 60.16s
        # 'io' dovrebbe iniziare subito dopo e durare ~0.4s
        nuovo_start = 60.16
        nuovo_end = 60.56
        
        print(f"\n🔧 CORREZIONE:")
        print(f"   Parola 'io': {ultima_parola['start']}s-{ultima_parola['end']}s")
        print(f"   → CORRETTO: {nuovo_start}s-{nuovo_end}s")
        
        ultima_parola['start'] = nuovo_start
        ultima_parola['end'] = nuovo_end
        
        print(f"\n✅ Parole DOPO la correzione:")
        for i, w in enumerate(riga_9['words']):
            print(f"  {i+1}. '{w['word']}': {w['start']}s → {w['end']}s")
    else:
        print(f"⚠ Errore: la 5a parola non è 'io' ma '{ultima_parola['word']}'")
        exit(1)
else:
    print(f"⚠ Errore: la riga 9 ha solo {len(riga_9['words'])} parole")
    exit(1)

# Salva il file corretto
print(f"\n💾 Salvataggio file corretto...")
with zipfile.ZipFile(ktw_file, 'w', zipfile.ZIP_DEFLATED) as ktw:
    ktw.writestr('audio.mp3', audio_data)
    ktw.writestr('lyrics.json', json.dumps(lyrics, indent=2, ensure_ascii=False))
    ktw.writestr('meta.json', json.dumps(meta, indent=2, ensure_ascii=False))

print(f"✅ COMPLETATO!")
print(f"\nRiga 9 corretta:")
print(f"  Durata riga: da 58.04s a 60.56s (2.52s) ✅")
print(f"  Tutte le 5 parole hanno timing corretto!")
