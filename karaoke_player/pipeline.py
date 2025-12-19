"""
Pipeline per creare file .ktw da diverse sorgenti
"""

import os
import tempfile
from typing import List, Dict, Optional
from .ktw_manager import create_ktw
from .utils import (
    split_vocals,
    sync_lyrics_with_audio,
    parse_lyrics_with_timestamps,
    download_youtube_audio,
    read_midi_lyrics,
    get_audio_duration
)


def create_ktw_from_audio(
    audio_path: str,
    lyrics_text: Optional[str],
    output_path: str,
    title: str,
    artist: str = "Unknown",
    theme: str = "default",
    separate_vocals: bool = False,
    auto_sync: bool = True,
    gui_callback: Optional[callable] = None,
    progress_callback: Optional[callable] = None
) -> str:
    """
    Crea un file .ktw da un file audio e testo
    
    Args:
        audio_path: Percorso al file audio (MP3, WAV, etc.)
        lyrics_text: Testo del brano (None per estrazione automatica, una riga per frase, o con timestamp [mm:ss.ms])
        output_path: Percorso output per il file .ktw
        title: Titolo del brano
        artist: Nome artista
        theme: Tema grafico di default
        separate_vocals: Se True, usa Demucs per separare la voce
        auto_sync: Se True, sincronizza automaticamente con Whisper
        gui_callback: Funzione callback per editor GUI (riceve whisper_lyrics, title, artist)
        progress_callback: Funzione callback per progresso (riceve percent, status)
        
    Returns:
        str: Percorso al file .ktw creato
    """
    print(f"\n{'='*60}")
    print(f"Creazione file .ktw: {title} - {artist}")
    print(f"{'='*60}\n")
    
    # Verifica che il file audio esista
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"File audio non trovato: {audio_path}")
    
    # Crea directory temporanea
    with tempfile.TemporaryDirectory() as temp_dir:
        # Step 1: Processa audio (separa vocale se richiesto)
        if progress_callback:
            progress_callback(15, "🎵 Elaborazione audio...")
        
        processed_audio = os.path.join(temp_dir, 'processed_audio.mp3')
        
        if separate_vocals:
            print("🎵 Step 1/3: Separazione vocale con Demucs AI...")
            split_vocals(audio_path, processed_audio, use_demucs=True)
        else:
            print("🎵 Step 1/3: Copia audio...")
            import shutil
            shutil.copy(audio_path, processed_audio)
        
        # Step 2: Processa lyrics
        if progress_callback:
            progress_callback(25, "📝 Estrazione testo...")
        print("📝 Step 2/3: Processamento lyrics...")
        
        # Se lyrics_text è None, estrai automaticamente con Whisper
        if lyrics_text is None:
            if progress_callback:
                progress_callback(30, "🤖 Whisper AI in elaborazione...")
            print("  → Estrazione e sincronizzazione automatica con Whisper AI...")
            lyrics = sync_lyrics_with_audio(processed_audio, None, method='whisper', progress_callback=progress_callback)
            
            # Se Whisper fallisce, crea lyrics placeholder
            if not lyrics:
                print("  ⚠️ Estrazione automatica fallita, creo lyrics placeholder...")
                duration = get_audio_duration(processed_audio)
                num_lines = max(10, int(duration / 10))  # ~1 riga ogni 10 secondi
                lyrics = []
                for i in range(num_lines):
                    lyrics.append({
                        'time': round(i * (duration / num_lines), 2),
                        'text': f"♪ Parte {i+1} ♪"
                    })
            elif gui_callback:
                # Apri editor GUI per correggere testo Whisper
                print("  → Apertura editor per verifica/correzione testo...")
                corrected_lines = gui_callback(lyrics, title, artist)
                
                # Se utente annulla, interrompi
                if corrected_lines is None:
                    raise ValueError("Creazione annullata dall'utente")
                
                # Se utente ha modificato il testo, RI-SINCRONIZZA con Whisper
                if corrected_lines:
                    # Crea testo corretto come stringa (una riga per frase)
                    corrected_text = "\n".join(corrected_lines)
                    
                    # PREPROCESSA il testo corretto (rimuove tag, unisce righe corte)
                    from .utils import preprocess_lyrics_text
                    corrected_text = preprocess_lyrics_text(corrected_text)
                    
                    # Controlla se il testo è cambiato significativamente
                    original_text = " ".join([l['text'] for l in lyrics])
                    new_text = " ".join([line for line in corrected_text.split('\n') if line.strip()])
                    
                    from difflib import SequenceMatcher
                    similarity = SequenceMatcher(None, original_text, new_text).ratio()
                    
                    if similarity < 0.95:  # Se differenza > 5%
                        print(f"  → Testo modificato (similarità: {similarity*100:.0f}%)")
                        print("  → RI-SINCRONIZZAZIONE con Whisper per timing preciso...")
                        
                        # RI-SINCRONIZZA il testo corretto usando Whisper
                        lyrics = sync_lyrics_with_audio(processed_audio, corrected_text, method='whisper')
                        
                        if not lyrics:
                            print("  ⚠️ Ri-sincronizzazione fallita, uso distribuzione uniforme...")
                            # Fallback: distribuzione uniforme
                            duration = get_audio_duration(processed_audio)
                            time_per_line = duration / len(corrected_lines)
                            lyrics = []
                            for i, line in enumerate(corrected_lines):
                                lyrics.append({
                                    'time': round(i * time_per_line, 2),
                                    'text': line
                                })
                        
                        print(f"  ✓ Testo corretto ri-sincronizzato ({len(lyrics)} righe)")
                    else:
                        print("  → Testo quasi identico, mantengo timing originale")
                        # Solo piccole correzioni ortografiche, mantieni timing Whisper
                        for i, line in enumerate(corrected_lines):
                            if i < len(lyrics):
                                lyrics[i]['text'] = line
        # Controlla se il testo ha già timestamp
        elif '[' in lyrics_text and ']' in lyrics_text:
            print("  → Rilevati timestamp nel testo")
            lyrics = parse_lyrics_with_timestamps(lyrics_text)
        elif auto_sync:
            print("  → Sincronizzazione automatica con Whisper AI...")
            lyrics = sync_lyrics_with_audio(processed_audio, lyrics_text, method='whisper')
        else:
            print("  → Distribuzione uniforme...")
            lines = [line.strip() for line in lyrics_text.split('\n') if line.strip()]
            lyrics = sync_lyrics_with_audio(processed_audio, lyrics_text, method='uniform')
        
        if not lyrics or len(lyrics) == 0:
            raise ValueError("Nessun lyrics processato. Verifica il formato del testo.")
        
        print(f"  ✓ {len(lyrics)} righe processate")
        
        # Step 3: Crea metadati
        if progress_callback:
            progress_callback(85, "📋 Creazione file .ktw...")
        print("📋 Step 3/3: Creazione .ktw...")
        
        duration = get_audio_duration(processed_audio)
        
        meta = {
            'title': title,
            'artist': artist,
            'theme': theme,
            'duration': duration,
            'lyrics_count': len(lyrics)
        }
        
        # Crea file .ktw
        create_ktw(processed_audio, lyrics, meta, output_path)
        
        if progress_callback:
            progress_callback(95, "✅ Finalizzazione...")
    
    print(f"\n✓ File .ktw creato con successo!")
    print(f"  Percorso: {output_path}")
    print(f"  Dimensione: {os.path.getsize(output_path) / 1024 / 1024:.2f} MB")
    print(f"{'='*60}\n")
    
    return output_path


def create_ktw_from_youtube(
    youtube_url: str,
    lyrics_text: Optional[str],
    output_path: str,
    title: Optional[str] = None,
    artist: Optional[str] = None,
    theme: str = "default",
    separate_vocals: bool = True,
    auto_sync: bool = True,
    gui_callback: Optional[callable] = None,
    progress_callback: Optional[callable] = None
) -> str:
    """
    Crea un file .ktw scaricando audio da YouTube
    
    Args:
        youtube_url: URL del video YouTube
        lyrics_text: Testo del brano (None per estrazione automatica con Whisper)
        output_path: Percorso output per il file .ktw
        title: Titolo (opzionale, estratto da YouTube se None)
        artist: Artista (opzionale)
        theme: Tema grafico
        separate_vocals: Se True, rimuove la voce con Demucs
        auto_sync: Se True, sincronizza automaticamente con Whisper
        gui_callback: Funzione callback per editor GUI
        
    Returns:
        str: Percorso al file .ktw creato
    """
    print(f"\n{'='*60}")
    print(f"Creazione file .ktw da YouTube")
    print(f"{'='*60}\n")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # Download audio da YouTube
        if progress_callback:
            progress_callback(10, "📥 Download da YouTube...")
        audio_path = os.path.join(temp_dir, 'youtube_audio.mp3')
        download_youtube_audio(youtube_url, audio_path)
        
        # Se title non specificato, prova a estrarlo
        if title is None:
            try:
                import yt_dlp
                with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                    info = ydl.extract_info(youtube_url, download=False)
                    title = info.get('title', 'Unknown')
                    if artist is None:
                        artist = info.get('uploader', 'Unknown')
            except:
                title = 'Unknown'
                artist = artist or 'Unknown'
        
        # Crea .ktw dal file audio scaricato
        return create_ktw_from_audio(
            audio_path=audio_path,
            lyrics_text=lyrics_text,
            output_path=output_path,
            title=title,
            artist=artist or 'Unknown',
            theme=theme,
            separate_vocals=separate_vocals,
            auto_sync=auto_sync,
            gui_callback=gui_callback,
            progress_callback=progress_callback
        )


def create_ktw_from_midi(
    midi_path: str,
    output_path: str,
    audio_path: Optional[str] = None,
    title: Optional[str] = None,
    artist: Optional[str] = None,
    theme: str = "default"
) -> str:
    """
    Crea un file .ktw da un file MIDI karaoke (.kar)
    
    Args:
        midi_path: Percorso al file MIDI karaoke
        output_path: Percorso output per il file .ktw
        audio_path: Percorso audio (opzionale, se None usa MIDI come audio)
        title: Titolo (estratto da nome file se None)
        artist: Artista
        theme: Tema grafico
        
    Returns:
        str: Percorso al file .ktw creato
    """
    print(f"\n{'='*60}")
    print(f"Creazione file .ktw da MIDI karaoke")
    print(f"{'='*60}\n")
    
    # Verifica che il file MIDI esista
    if not os.path.exists(midi_path):
        raise FileNotFoundError(f"File MIDI non trovato: {midi_path}")
    
    # Estrai lyrics dal MIDI
    print("🎼 Estrazione lyrics da MIDI...")
    lyrics_lines = read_midi_lyrics(midi_path)
    
    if not lyrics_lines:
        raise ValueError("Nessun lyrics trovato nel file MIDI")
    
    print(f"  ✓ {len(lyrics_lines)} righe estratte")
    
    # Se non c'è audio, converti MIDI in audio
    if audio_path is None:
        print("🎵 Conversione MIDI in audio...")
        with tempfile.TemporaryDirectory() as temp_dir:
            audio_path = os.path.join(temp_dir, 'midi_audio.mp3')
            try:
                # Prova a convertire MIDI in audio (richiede FluidSynth o simili)
                from pydub import AudioSegment
                from pydub.generators import Sine
                
                # Fallback: crea audio silenzioso stimato
                # In un sistema reale, useresti FluidSynth per sintetizzare MIDI
                print("  ⚠ Conversione MIDI non implementata, creo placeholder")
                duration_seconds = len(lyrics_lines) * 5  # Stima 5 sec per riga
                silent = AudioSegment.silent(duration=duration_seconds * 1000)
                silent.export(audio_path, format='mp3')
            except:
                raise ValueError("Impossibile convertire MIDI in audio. Fornisci audio_path manualmente.")
            
            # Crea .ktw
            return create_ktw_from_audio(
                audio_path=audio_path,
                lyrics_text='\n'.join(lyrics_lines),
                output_path=output_path,
                title=title or os.path.splitext(os.path.basename(midi_path))[0],
                artist=artist or 'Unknown',
                theme=theme,
                separate_vocals=False,
                auto_sync=True
            )
    else:
        # Usa audio fornito
        return create_ktw_from_audio(
            audio_path=audio_path,
            lyrics_text='\n'.join(lyrics_lines),
            output_path=output_path,
            title=title or os.path.splitext(os.path.basename(midi_path))[0],
            artist=artist or 'Unknown',
            theme=theme,
            separate_vocals=False,
            auto_sync=False  # MIDI ha già timing
        )


def batch_create_ktw(
    input_files: List[Dict],
    output_dir: str,
    **kwargs
) -> List[str]:
    """
    Crea multipli file .ktw in batch
    
    Args:
        input_files: Lista di dict con info per ogni file
            [
                {
                    'audio': 'path/to/audio.mp3',
                    'lyrics': 'testo...',
                    'title': 'Titolo',
                    'artist': 'Artista'
                },
                ...
            ]
        output_dir: Directory output
        **kwargs: Parametri aggiuntivi per create_ktw_from_audio
        
    Returns:
        List[str]: Lista percorsi file .ktw creati
    """
    os.makedirs(output_dir, exist_ok=True)
    
    created_files = []
    total = len(input_files)
    
    print(f"\n{'='*60}")
    print(f"Creazione batch: {total} file")
    print(f"{'='*60}\n")
    
    for i, file_info in enumerate(input_files, 1):
        print(f"\n[{i}/{total}] Processamento: {file_info.get('title', 'Unknown')}")
        
        try:
            output_name = f"{file_info['title'].replace(' ', '_')}.ktw"
            output_path = os.path.join(output_dir, output_name)
            
            created = create_ktw_from_audio(
                audio_path=file_info['audio'],
                lyrics_text=file_info['lyrics'],
                output_path=output_path,
                title=file_info['title'],
                artist=file_info.get('artist', 'Unknown'),
                theme=file_info.get('theme', 'default'),
                **kwargs
            )
            
            created_files.append(created)
            print(f"  ✓ Creato: {output_name}")
            
        except Exception as e:
            print(f"  ✗ Errore: {e}")
    
    print(f"\n{'='*60}")
    print(f"Batch completato: {len(created_files)}/{total} file creati")
    print(f"{'='*60}\n")
    
    return created_files
