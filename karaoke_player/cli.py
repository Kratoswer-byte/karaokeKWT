"""
Interfaccia CLI per il Karaoke Player
"""

import argparse
import sys
import os
from karaoke_player import (
    KaraokePlayer,
    update_library,
    list_library,
    search_library
)
from karaoke_player.pipeline import (
    create_ktw_from_audio,
    create_ktw_from_youtube,
    create_ktw_from_midi
)
from karaoke_player.ktw_manager import extract_meta, validate_ktw, get_ktw_info
from karaoke_player.themes import list_themes


def cmd_create(args):
    """Comando: crea nuovo file .ktw"""
    
    # Leggi lyrics
    if args.lyrics:
        if os.path.exists(args.lyrics):
            with open(args.lyrics, 'r', encoding='utf-8') as f:
                lyrics_text = f.read()
        else:
            lyrics_text = args.lyrics
    else:
        print("✗ Specifica --lyrics")
        return 1
    
    try:
        # Da YouTube
        if args.youtube:
            create_ktw_from_youtube(
                youtube_url=args.youtube,
                lyrics_text=lyrics_text,
                output_path=args.output,
                title=args.title,
                artist=args.artist,
                theme=args.theme or 'default',
                separate_vocals=not args.no_separate,
                auto_sync=not args.no_sync
            )
        
        # Da MIDI
        elif args.midi:
            create_ktw_from_midi(
                midi_path=args.midi,
                output_path=args.output,
                audio_path=args.audio,
                title=args.title,
                artist=args.artist,
                theme=args.theme or 'default'
            )
        
        # Da audio
        elif args.audio:
            create_ktw_from_audio(
                audio_path=args.audio,
                lyrics_text=lyrics_text,
                output_path=args.output,
                title=args.title or 'Unknown',
                artist=args.artist or 'Unknown',
                theme=args.theme or 'default',
                separate_vocals=not args.no_separate,
                auto_sync=not args.no_sync
            )
        
        else:
            print("✗ Specifica --audio, --youtube o --midi")
            return 1
        
        # Aggiungi alla libreria se richiesto
        if args.add_to_library:
            update_library(args.output)
        
        return 0
        
    except Exception as e:
        print(f"✗ Errore: {e}")
        return 1


def cmd_play(args):
    """Comando: riproduci file .ktw"""
    
    if not os.path.exists(args.file):
        print(f"✗ File non trovato: {args.file}")
        return 1
    
    try:
        player = KaraokePlayer()
        player.play(args.file, theme=args.theme)
        return 0
    except Exception as e:
        print(f"✗ Errore riproduzione: {e}")
        return 1


def cmd_info(args):
    """Comando: mostra info file .ktw"""
    
    if not os.path.exists(args.file):
        print(f"✗ File non trovato: {args.file}")
        return 1
    
    try:
        info = get_ktw_info(args.file)
        
        print(f"\n{'='*60}")
        print(f"📂 Info File .ktw")
        print(f"{'='*60}\n")
        print(f"Titolo: {info.get('title', 'Unknown')}")
        print(f"Artista: {info.get('artist', 'Unknown')}")
        print(f"Tema: {info.get('theme', 'default')}")
        
        from karaoke_player.utils import format_time
        duration_str = format_time(info.get('duration', 0))
        print(f"Durata: {duration_str}")
        
        print(f"Righe lyrics: {info.get('lyrics_count', 0)}")
        print(f"Dimensione file: {info.get('file_size_mb', 0)} MB")
        print(f"Creato: {info.get('created_at', 'N/A')}")
        print(f"Percorso: {info.get('file_path', 'N/A')}")
        print(f"\n{'='*60}\n")
        
        # Valida
        if args.validate:
            is_valid = validate_ktw(args.file)
            if is_valid:
                print("✓ File .ktw valido")
            else:
                print("✗ File .ktw non valido")
                return 1
        
        return 0
        
    except Exception as e:
        print(f"✗ Errore: {e}")
        return 1


def cmd_library(args):
    """Comando: gestione libreria"""
    
    # Lista
    if args.action == 'list':
        library = list_library()
        for song in library:
            print(f"- {song['title']} - {song['artist']}")
    
    # Aggiungi
    elif args.action == 'add':
        if not args.file:
            print("✗ Specifica --file")
            return 1
        update_library(args.file, force=args.force)
    
    # Rimuovi
    elif args.action == 'remove':
        from karaoke_player.library import remove_from_library
        if args.id:
            remove_from_library(song_id=args.id)
        elif args.file:
            remove_from_library(ktw_path=args.file)
        else:
            print("✗ Specifica --id o --file")
            return 1
    
    # Statistiche
    elif args.action == 'stats':
        library = list_library()
        print(f"\n{'='*60}")
        print(f"📊 Statistiche Libreria")
        print(f"{'='*60}\n")
        print(f"Totale brani: {len(library)}")
        print(f"\n{'='*60}\n")
    
    # Pulizia
    elif args.action == 'cleanup':
        print("Cleanup non ancora implementato")
    
    # Export
    elif args.action == 'export':
        from karaoke_player.library import export_library
        output = args.output or 'library_export.json'
        export_library(output)
    
    # Import
    elif args.action == 'import':
        from karaoke_player.library import import_library
        if not args.file:
            print("✗ Specifica --file")
            return 1
        import_library(args.file, merge=not args.replace)
    
    return 0


def cmd_search(args):
    """Comando: cerca in libreria"""
    
    results = search_library(
        query=args.query,
        title=args.title,
        artist=args.artist,
        theme=args.theme
    )
    
    if not results:
        print("\n❌ Nessun risultato trovato")
        return 0
    
    print(f"\n✓ Trovati {len(results)} risultati:\n")
    for song in results:
        print(f"- {song['title']} - {song['artist']}")
    
    return 0


def cmd_themes(args):
    """Comando: lista temi disponibili"""
    
    themes = list_themes()
    
    print(f"\n{'='*60}")
    print(f"🎨 Temi Disponibili")
    print(f"{'='*60}\n")
    
    for theme_id, theme_name in themes:
        print(f"  • {theme_id:12} - {theme_name}")
    
    print(f"\n{'='*60}\n")
    
    return 0


def main():
    """Main CLI"""
    
    parser = argparse.ArgumentParser(
        description='Karaoke Player - Sistema completo per karaoke',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Comandi disponibili')
    
    # CREATE
    create_parser = subparsers.add_parser('create', help='Crea nuovo file .ktw')
    create_parser.add_argument('--audio', help='File audio (MP3/WAV)')
    create_parser.add_argument('--youtube', help='URL YouTube')
    create_parser.add_argument('--midi', help='File MIDI karaoke (.kar)')
    create_parser.add_argument('--lyrics', required=True, help='File o testo lyrics')
    create_parser.add_argument('--output', required=True, help='File .ktw output')
    create_parser.add_argument('--title', help='Titolo brano')
    create_parser.add_argument('--artist', help='Nome artista')
    create_parser.add_argument('--theme', help='Tema grafico')
    create_parser.add_argument('--no-separate', action='store_true', 
                             help='Non separare voce (più veloce)')
    create_parser.add_argument('--no-sync', action='store_true',
                             help='Non sincronizzare automaticamente')
    create_parser.add_argument('--add-to-library', action='store_true',
                             help='Aggiungi alla libreria')
    
    # PLAY
    play_parser = subparsers.add_parser('play', help='Riproduci file .ktw')
    play_parser.add_argument('file', help='File .ktw da riprodurre')
    play_parser.add_argument('--theme', help='Tema grafico da usare')
    
    # INFO
    info_parser = subparsers.add_parser('info', help='Info file .ktw')
    info_parser.add_argument('file', help='File .ktw')
    info_parser.add_argument('--validate', action='store_true', help='Valida file')
    
    # LIBRARY
    lib_parser = subparsers.add_parser('library', help='Gestione libreria')
    lib_parser.add_argument('action', choices=['list', 'add', 'remove', 'stats', 
                                                'cleanup', 'export', 'import'])
    lib_parser.add_argument('--file', help='File .ktw')
    lib_parser.add_argument('--id', help='ID brano')
    lib_parser.add_argument('--force', action='store_true', help='Forza aggiornamento')
    lib_parser.add_argument('--output', help='File output (per export)')
    lib_parser.add_argument('--replace', action='store_true', 
                          help='Sostituisci libreria (per import)')
    
    # SEARCH
    search_parser = subparsers.add_parser('search', help='Cerca in libreria')
    search_parser.add_argument('--query', help='Query generica')
    search_parser.add_argument('--title', help='Cerca per titolo')
    search_parser.add_argument('--artist', help='Cerca per artista')
    search_parser.add_argument('--theme', help='Filtra per tema')
    
    # THEMES
    subparsers.add_parser('themes', help='Lista temi disponibili')
    
    # Parse
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    # Esegui comando
    if args.command == 'create':
        return cmd_create(args)
    elif args.command == 'play':
        return cmd_play(args)
    elif args.command == 'info':
        return cmd_info(args)
    elif args.command == 'library':
        return cmd_library(args)
    elif args.command == 'search':
        return cmd_search(args)
    elif args.command == 'themes':
        return cmd_themes(args)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
