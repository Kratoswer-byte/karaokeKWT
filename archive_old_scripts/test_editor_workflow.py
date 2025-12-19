"""
Test completo del workflow con editor integrato
Usa file audio esistente per velocizzare il test
"""

import os
import sys

def main():
    audio_file = "test_audio.mp3"
    lyrics_file = "e_tu_lyrics.txt"
    
    if not os.path.exists(audio_file):
        print(f"❌ File audio non trovato: {audio_file}")
        sys.exit(1)
    
    if not os.path.exists(lyrics_file):
        print(f"❌ File lyrics non trovato: {lyrics_file}")
        sys.exit(1)
    
    # Leggi testo utente
    with open(lyrics_file, 'r', encoding='utf-8') as f:
        user_text = f.read()
    
    print("="*80)
    print("🎵 TEST WORKFLOW COMPLETO CON EDITOR")
    print("="*80)
    print(f"🎧 Audio: {audio_file}")
    print(f"📝 Lyrics: {lyrics_file}")
    print("="*80)
    
    # FASE 1: Estrai con Whisper
    print("\n🎤 FASE 1: Estrazione Whisper (30-45 secondi)...")
    
    from karaoke_player.utils import sync_lyrics_with_audio
    
    whisper_result = sync_lyrics_with_audio(
        audio_path=audio_file,
        lyrics_text=None,  # Estrazione automatica
        method='whisper'
    )
    
    # Converti in testo semplice
    whisper_text = '\n'.join([line['text'] for line in whisper_result])
    
    print(f"\n✅ Whisper ha estratto {len(whisper_result)} righe")
    print(f"\n📊 CONFRONTO:")
    print(f"   TUO TESTO: {len(user_text.split(chr(10)))} righe")
    print(f"   WHISPER:   {len(whisper_result)} righe")
    
    # FASE 2: Editor grafico
    print("\n✏️ FASE 2: Apertura editor grafico...")
    print("  💡 Confronta e correggi eventuali errori")
    print("  ✓ Verde = OK, Rosso/Giallo = Errore")
    
    from lyrics_editor_integrated import open_lyrics_editor
    
    corrected_text = open_lyrics_editor(user_text, whisper_text)
    
    if not corrected_text:
        print("\n❌ Operazione annullata")
        sys.exit(0)
    
    # Mostra risultato
    print("\n✅ TESTO CORRETTO:")
    print("="*80)
    corrected_lines = corrected_text.split('\n')
    print(f"📊 Righe finali: {len(corrected_lines)}")
    print("\n🔍 Prime 5 righe corrette:")
    for i, line in enumerate(corrected_lines[:5], 1):
        print(f"   {i}. {line}")
    
    # Salva risultato
    output_file = "lyrics_corrected.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(corrected_text)
    
    print(f"\n💾 Testo corretto salvato in: {output_file}")
    print("\n✅ Test completato!")

if __name__ == '__main__':
    main()
