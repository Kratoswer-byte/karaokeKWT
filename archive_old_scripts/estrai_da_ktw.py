"""
Estrae audio e testo dal file KTW esistente per poterlo ricreare
"""
import zipfile
import json
import shutil

ktw_file = 'E tu... (Testo).ktw'

print("🔓 Estrazione contenuto da file KTW...")
print(f"File: {ktw_file}")
print()

with zipfile.ZipFile(ktw_file, 'r') as ktw:
    # Estrai audio
    print("🎵 Estrazione audio...")
    with open('E_tu_audio_estratto.mp3', 'wb') as f:
        f.write(ktw.read('audio.mp3'))
    print("   ✅ Salvato: E_tu_audio_estratto.mp3")
    
    # Estrai testo
    print("📝 Estrazione testo...")
    lyrics = json.loads(ktw.read('lyrics.json'))
    
    # Prendi solo le prime 18 righe (quelle con audio reale, fino a 4:44)
    text_lines = []
    for i, line in enumerate(lyrics[:18]):
        text_lines.append(line['text'])
    
    lyrics_text = '\n'.join(text_lines)
    
    with open('E_tu_testo_estratto.txt', 'w', encoding='utf-8') as f:
        f.write(lyrics_text)
    print("   ✅ Salvato: E_tu_testo_estratto.txt")
    print(f"   📊 {len(text_lines)} righe estratte")

print()
print("✅ ESTRAZIONE COMPLETATA!")
print()
print("📋 File estratti:")
print("   • E_tu_audio_estratto.mp3 - Audio originale")
print("   • E_tu_testo_estratto.txt - Testo lyrics (18 righe)")
print()
print("🚀 Ora puoi ricreare il file con:")
print("   py AVVIA_GUI.py")
print("   → Carica: E_tu_audio_estratto.mp3")
print("   → Incolla testo da: E_tu_testo_estratto.txt")
print()
print("Il nuovo sistema riconoscerà parole ripetute come 'io' e salverà")
print("tutti i timing possibili, poi il player sceglierà quello corretto!")
