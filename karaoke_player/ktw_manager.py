"""
Gestione file .ktw (karaoke archive)
Un file .ktw è un archivio ZIP contenente audio, lyrics e metadati
"""

import zipfile
import json
import os
from typing import Dict, List, Tuple, Optional
from datetime import datetime


def create_ktw(
    audio_path: str,
    lyrics: List[Dict],
    meta: Dict,
    output_path: str
) -> None:
    """
    Crea un file .ktw da file audio, lyrics e metadati
    
    Args:
        audio_path: Percorso al file audio (MP3)
        lyrics: Lista di dict con 'time' e 'text'
        meta: Dict con metadati (title, artist, theme, etc.)
        output_path: Percorso output per il file .ktw
    """
    # Assicurati che l'estensione sia .ktw
    if not output_path.endswith('.ktw'):
        output_path += '.ktw'
    
    # Crea la directory di output se non esiste
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
    
    # Aggiungi timestamp di creazione se non presente
    if 'created_at' not in meta:
        meta['created_at'] = datetime.now().isoformat()
    
    # Crea l'archivio ZIP
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as ktw:
        # Aggiungi audio
        ktw.write(audio_path, 'audio.mp3')
        
        # Aggiungi lyrics
        ktw.writestr('lyrics.json', json.dumps(lyrics, indent=2, ensure_ascii=False))
        
        # Aggiungi metadati
        ktw.writestr('meta.json', json.dumps(meta, indent=2, ensure_ascii=False))
    
    print(f"✓ File .ktw creato: {output_path}")


def read_ktw(ktw_path: str) -> Tuple[bytes, List[Dict], Dict]:
    """
    Legge un file .ktw e restituisce audio, lyrics e metadati
    Supporta sia formato ZIP (vecchio) che JSON (nuovo OPTIMIZED)
    
    Args:
        ktw_path: Percorso al file .ktw
        
    Returns:
        Tuple[bytes, List[Dict], Dict]: (audio_data, lyrics, meta)
    """
    if not os.path.exists(ktw_path):
        raise FileNotFoundError(f"File .ktw non trovato: {ktw_path}")
    
    # Prova prima come ZIP (più comune)
    try:
        with zipfile.ZipFile(ktw_path, 'r') as ktw:
            # Leggi audio
            audio_data = ktw.read('audio.mp3')
            
            # Leggi lyrics
            lyrics_json = ktw.read('lyrics.json').decode('utf-8')
            lyrics = json.loads(lyrics_json)
            
            # Leggi metadati (può essere meta.json o metadata.json)
            try:
                meta_json = ktw.read('meta.json').decode('utf-8')
            except KeyError:
                meta_json = ktw.read('metadata.json').decode('utf-8')
            meta = json.loads(meta_json)
        
        print(f"✓ Formato ZIP rilevato")
        return audio_data, lyrics, meta
    
    except zipfile.BadZipFile:
        # Non è ZIP, prova come JSON
        pass
    
    # Prova a leggere come JSON puro (nuovo formato OPTIMIZED)
    try:
        with open(ktw_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Verifica struttura nuovo formato: {metadata, lyrics, diagnostics}
        if 'lyrics' in data and 'metadata' in data:
            lyrics = data['lyrics']
            meta = data['metadata']
            
            # Converti campo 'line' in 'text' per compatibilità con player
            for lyric in lyrics:
                if 'line' in lyric and 'text' not in lyric:
                    lyric['text'] = lyric['line']
            
            # Audio non incluso nel nuovo formato, cerca file MP3 separato
            audio_path = ktw_path.replace('.ktw', '.mp3')
            if not os.path.exists(audio_path):
                # Prova con temp_youtube_audio.mp3 (default)
                audio_path = os.path.join(os.path.dirname(ktw_path), 'temp_youtube_audio.mp3')
            
            if os.path.exists(audio_path):
                with open(audio_path, 'rb') as audio_file:
                    audio_data = audio_file.read()
            else:
                raise FileNotFoundError(f"Audio non trovato: cercato {audio_path}")
            
            print(f"✓ Formato OPTIMIZED rilevato (JSON + MP3 separato)")
            return audio_data, lyrics, meta
    
    except (json.JSONDecodeError, KeyError, UnicodeDecodeError):
        # Non è JSON valido
        raise ValueError(f"File {ktw_path} non è né ZIP né JSON valido")


def extract_meta(ktw_path: str) -> Dict:
    """
    Estrae solo i metadati da un file .ktw senza leggere audio e lyrics
    Più veloce di read_ktw quando servono solo le informazioni
    
    Args:
        ktw_path: Percorso al file .ktw
        
    Returns:
        Dict: Metadati del brano
    """
    if not os.path.exists(ktw_path):
        raise FileNotFoundError(f"File .ktw non trovato: {ktw_path}")
    
    with zipfile.ZipFile(ktw_path, 'r') as ktw:
        meta_json = ktw.read('meta.json').decode('utf-8')
        meta = json.loads(meta_json)
    
    return meta


def extract_audio_to_temp(ktw_path: str, temp_dir: str = None) -> str:
    """
    Estrae l'audio da un file .ktw in una directory temporanea
    Supporta sia formato ZIP che JSON (nuovo OPTIMIZED)
    
    Args:
        ktw_path: Percorso al file .ktw
        temp_dir: Directory temporanea (opzionale)
        
    Returns:
        str: Percorso al file audio estratto
    """
    import tempfile
    
    if temp_dir is None:
        temp_dir = tempfile.gettempdir()
    
    # Crea nome file temporaneo unico
    temp_audio = os.path.join(temp_dir, f"ktw_audio_{os.getpid()}.mp3")
    
    # Prova prima formato ZIP (più comune)
    try:
        with zipfile.ZipFile(ktw_path, 'r') as ktw:
            audio_data = ktw.read('audio.mp3')
            with open(temp_audio, 'wb') as f:
                f.write(audio_data)
        return temp_audio
    
    except zipfile.BadZipFile:
        # Non è ZIP, prova formato JSON
        pass
    
    # Prova formato JSON (nuovo OPTIMIZED) - audio separato
    try:
        with open(ktw_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Se è JSON valido, cerca audio separato
        if 'lyrics' in data:
            audio_path = ktw_path.replace('.ktw', '.mp3')
            if not os.path.exists(audio_path):
                audio_path = os.path.join(os.path.dirname(ktw_path), 'temp_youtube_audio.mp3')
            
            if os.path.exists(audio_path):
                # Copia audio in temp
                import shutil
                shutil.copy2(audio_path, temp_audio)
                return temp_audio
            else:
                raise FileNotFoundError(f"Audio non trovato: {audio_path}")
    
    except (json.JSONDecodeError, KeyError, UnicodeDecodeError):
        raise ValueError(f"File {ktw_path} non è né ZIP né JSON valido")
    
    raise ValueError(f"Impossibile estrarre audio da {ktw_path}")


def validate_ktw(ktw_path: str) -> bool:
    """
    Valida che un file .ktw contenga tutti i componenti necessari
    
    Args:
        ktw_path: Percorso al file .ktw
        
    Returns:
        bool: True se valido, False altrimenti
    """
    try:
        with zipfile.ZipFile(ktw_path, 'r') as ktw:
            files = ktw.namelist()
            
            # Verifica presenza file obbligatori
            if 'audio.mp3' not in files:
                print(f"✗ Manca audio.mp3 in {ktw_path}")
                return False
            
            if 'lyrics.json' not in files:
                print(f"✗ Manca lyrics.json in {ktw_path}")
                return False
            
            if 'meta.json' not in files:
                print(f"✗ Manca meta.json in {ktw_path}")
                return False
            
            # Verifica che i JSON siano validi
            try:
                json.loads(ktw.read('lyrics.json'))
                json.loads(ktw.read('meta.json'))
            except json.JSONDecodeError as e:
                print(f"✗ JSON non valido in {ktw_path}: {e}")
                return False
        
        return True
        
    except zipfile.BadZipFile:
        print(f"✗ File ZIP corrotto: {ktw_path}")
        return False
    except Exception as e:
        print(f"✗ Errore validazione {ktw_path}: {e}")
        return False


def get_ktw_info(ktw_path: str) -> Dict:
    """
    Ottiene informazioni complete su un file .ktw
    
    Args:
        ktw_path: Percorso al file .ktw
        
    Returns:
        Dict: Informazioni complete (meta + file size, etc.)
    """
    if not os.path.exists(ktw_path):
        raise FileNotFoundError(f"File .ktw non trovato: {ktw_path}")
    
    meta = extract_meta(ktw_path)
    file_size = os.path.getsize(ktw_path)
    
    return {
        **meta,
        'file_path': ktw_path,
        'file_size': file_size,
        'file_size_mb': round(file_size / (1024 * 1024), 2)
    }
