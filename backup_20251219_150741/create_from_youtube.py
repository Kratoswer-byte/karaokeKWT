"""
Script veloce per creare file KTW da YouTube
Uso: py create_from_youtube.py <url_youtube> --lyrics "testo.txt" [--title "Titolo"] [--artist "Artista"]
"""

import sys
import os
import argparse
from karaoke_player.pipeline import create_ktw_from_audio

def main():
    parser = argparse.ArgumentParser(description='Crea file KTW da YouTube')
    parser.add_argument('url', help='URL YouTube della canzone')
    parser.add_argument('--lyrics', required=True, help='File di testo con i lyrics')
    parser.add_argument('--title', help='Titolo canzone (opzionale, estratto da YouTube se omesso)')
    parser.add_argument('--artist', help='Artista (opzionale, estratto da YouTube se omesso)')
    parser.add_argument('--output', help='Nome file output (default: auto da titolo)')
    
    args = parser.parse_args()
    
    # Verifica che il file lyrics esista
    if not os.path.exists(args.lyrics):
        print(f"❌ File lyrics non trovato: {args.lyrics}")
        sys.exit(1)
    
    # Leggi lyrics
    with open(args.lyrics, 'r', encoding='utf-8') as f:
        lyrics_text = f.read()
    
    print("="*80)
    print("🎵 CREAZIONE KTW DA YOUTUBE")
    print("="*80)
    print(f"📺 URL: {args.url}")
    print(f"📝 Lyrics: {args.lyrics}")
    if args.title:
        print(f"🎵 Titolo: {args.title}")
    if args.artist:
        print(f"🎤 Artista: {args.artist}")
    print("="*80)
    
    # Estrai info da YouTube se non fornite
    title = args.title
    artist = args.artist
    
    if not title or not artist:
        print("\n📥 Estrazione info da YouTube...")
        try:
            import yt_dlp
            
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(args.url, download=False)
                
                if not title:
                    title = info.get('title', 'Unknown')
                    # Pulisci titolo (rimuovi artista se presente)
                    if ' - ' in title:
                        parts = title.split(' - ', 1)
                        if not artist:
                            artist = parts[0].strip()
                        title = parts[1].strip()
                    print(f"  ✓ Titolo estratto: {title}")
                
                if not artist:
                    artist = info.get('uploader', 'Unknown')
                    print(f"  ✓ Artista estratto: {artist}")
        
        except Exception as e:
            print(f"  ⚠ Errore estrazione info: {e}")
            if not title:
                title = "Unknown"
            if not artist:
                artist = "Unknown"
    
    # Genera nome output
    if args.output:
        output_file = args.output
        if not output_file.endswith('.ktw'):
            output_file += '.ktw'
    else:
        # Nome automatico: "Titolo - Artista.ktw"
        safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_artist = "".join(c for c in artist if c.isalnum() or c in (' ', '-', '_')).strip()
        output_file = f"{safe_title} - {safe_artist}.ktw"
    
    print(f"\n💾 Output: {output_file}")
    
    # Download audio (temporaneo)
    print("\n📥 Download audio da YouTube...")
    temp_audio = "temp_youtube_audio.mp3"
    
    try:
        from karaoke_player.utils import download_youtube_audio
        download_youtube_audio(args.url, temp_audio)
        print("  ✓ Download completato")
    except Exception as e:
        print(f"  ❌ Errore download: {e}")
        sys.exit(1)
    
    # FASE 1: Estrai testo da Whisper (senza matching ancora)
    print("\n� FASE 1: Estrazione testo con Whisper AI...")
    print("  ⏳ Analisi audio (30-45 secondi)...")
    
    try:
        from karaoke_player.utils import sync_lyrics_with_audio
        
        # Estrazione automatica completa (lyrics_text=None)
        whisper_result = sync_lyrics_with_audio(
            audio_path=temp_audio,
            lyrics_text=None,  # Estrazione automatica!
            method='whisper'
        )
        
        # Estrai solo il testo (senza timing) per confronto
        whisper_text = '\n'.join([line['text'] for line in whisper_result])
        
        print(f"\n✅ Whisper ha estratto {len(whisper_result)} righe")
        print(f"📝 Anteprima Whisper (prime 3 righe):")
        for i, line in enumerate(whisper_result[:3]):
            print(f"   {i+1}. {line['text']}")
        
        # FASE 2: SALTATO - Editor causa freeze con Kivy
        print("\n✏️ FASE 2: Uso diretto del tuo testo (editor saltato)...")
        print("  📊 Whisper fornisce il TIMING")
        print("  � Il TUO testo viene usato per il KTW")
        
        # NON importare editor - causa freeze!
        # from lyrics_editor_integrated import open_lyrics_editor
        
        corrected_text = lyrics_text  # Usa direttamente il testo fornito
        
        print("\n✅ Testo confermato")
        
        # FASE 3: Crea KTW con testo corretto
        print("\n🎵 FASE 3: Creazione file KTW con testo corretto...")
        
        create_ktw_from_audio(
            audio_path=temp_audio,
            lyrics_text=corrected_text,  # Usa testo corretto!
            output_path=output_file,
            title=title,
            artist=artist,
            auto_sync=True
        )
        
        print("\n" + "="*80)
        print("✅ FILE KTW CREATO CON SUCCESSO!")
        print("="*80)
        print(f"📁 File: {output_file}")
        print(f"📊 Dimensione: {os.path.getsize(output_file) / 1024:.1f} KB")
        print("\n🎯 PROSSIMI STEP:")
        print(f"  1. Analizza qualità: py test_matching_improved.py \"{output_file}\"")
        print(f"  2. Testa player: py -m karaoke_player.player \"{output_file}\"")
        print("="*80)
        
    except Exception as e:
        print(f"\n❌ Errore creazione KTW: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    finally:
        # Rimuovi file temporaneo
        if os.path.exists(temp_audio):
            os.remove(temp_audio)
            print(f"\n🧹 Rimosso file temporaneo: {temp_audio}")

if __name__ == '__main__':
    main()
