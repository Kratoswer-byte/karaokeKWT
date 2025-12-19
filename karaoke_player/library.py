"""
Gestione libreria brani karaoke (JSON-based, no database)
"""

import json
import os
import uuid
from typing import List, Dict, Optional
from .ktw_manager import extract_meta


# Percorso file libreria
LIBRARY_FILE = 'library.json'


def load_library() -> List[Dict]:
    """
    Carica la libreria dal file JSON
    
    Returns:
        List[Dict]: Lista di brani nella libreria
    """
    if not os.path.exists(LIBRARY_FILE):
        return []
    
    try:
        with open(LIBRARY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"⚠ File libreria corrotto, creazione nuovo")
        return []
    except Exception as e:
        print(f"⚠ Errore caricamento libreria: {e}")
        return []


def save_library(library: List[Dict]) -> None:
    """
    Salva la libreria nel file JSON
    
    Args:
        library: Lista di brani da salvare
    """
    try:
        with open(LIBRARY_FILE, 'w', encoding='utf-8') as f:
            json.dump(library, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"✗ Errore salvataggio libreria: {e}")


def update_library(ktw_path: str, force: bool = False) -> Dict:
    """
    Aggiunge o aggiorna un brano nella libreria
    
    Args:
        ktw_path: Percorso al file .ktw
        force: Se True, aggiorna anche se già presente
        
    Returns:
        Dict: Entry del brano aggiunto/aggiornato
    """
    if not os.path.exists(ktw_path):
        raise FileNotFoundError(f"File .ktw non trovato: {ktw_path}")
    
    # Carica libreria
    library = load_library()
    
    # Verifica se già presente
    abs_path = os.path.abspath(ktw_path)
    existing = next((item for item in library if item.get('file') == abs_path), None)
    
    if existing and not force:
        print(f"ℹ Brano già in libreria: {existing.get('title')}")
        return existing
    
    # Estrai metadati
    try:
        meta = extract_meta(ktw_path)
    except Exception as e:
        raise ValueError(f"Impossibile leggere metadati da {ktw_path}: {e}")
    
    # Crea entry
    entry = {
        'id': existing.get('id') if existing else str(uuid.uuid4()),
        'title': meta.get('title', 'Unknown'),
        'artist': meta.get('artist', 'Unknown'),
        'theme': meta.get('theme', 'default'),
        'duration': meta.get('duration', 0),
        'file': abs_path,
        'added_at': existing.get('added_at') if existing else meta.get('created_at', ''),
        'updated_at': meta.get('created_at', '')
    }
    
    # Aggiorna o aggiungi
    if existing:
        library = [entry if item.get('id') == entry['id'] else item for item in library]
        print(f"✓ Aggiornato in libreria: {entry['title']}")
    else:
        library.append(entry)
        print(f"✓ Aggiunto alla libreria: {entry['title']}")
    
    # Salva
    save_library(library)
    
    return entry


def remove_from_library(song_id: str = None, ktw_path: str = None) -> bool:
    """
    Rimuove un brano dalla libreria
    
    Args:
        song_id: ID del brano (opzionale)
        ktw_path: Percorso file (opzionale)
        
    Returns:
        bool: True se rimosso, False altrimenti
    """
    library = load_library()
    
    if song_id:
        filtered = [item for item in library if item.get('id') != song_id]
    elif ktw_path:
        abs_path = os.path.abspath(ktw_path)
        filtered = [item for item in library if item.get('file') != abs_path]
    else:
        print("✗ Specifica song_id o ktw_path")
        return False
    
    if len(filtered) < len(library):
        save_library(filtered)
        print(f"✓ Rimosso dalla libreria")
        return True
    else:
        print(f"ℹ Brano non trovato in libreria")
        return False


def list_library(filter_by: Optional[Dict] = None) -> List[Dict]:
    """
    Elenca brani nella libreria con filtri opzionali
    
    Args:
        filter_by: Dict con criteri di filtro (title, artist, theme)
        
    Returns:
        List[Dict]: Lista brani filtrati
    """
    library = load_library()
    
    if not filter_by:
        return library
    
    filtered = library
    
    if 'title' in filter_by:
        title_query = filter_by['title'].lower()
        filtered = [item for item in filtered 
                   if title_query in item.get('title', '').lower()]
    
    if 'artist' in filter_by:
        artist_query = filter_by['artist'].lower()
        filtered = [item for item in filtered 
                   if artist_query in item.get('artist', '').lower()]
    
    if 'theme' in filter_by:
        theme_query = filter_by['theme'].lower()
        filtered = [item for item in filtered 
                   if theme_query in item.get('theme', '').lower()]
    
    return filtered


def search_library(
    query: str = None,
    title: str = None,
    artist: str = None,
    theme: str = None
) -> List[Dict]:
    """
    Cerca brani nella libreria
    
    Args:
        query: Query generica (cerca in title e artist)
        title: Cerca per titolo
        artist: Cerca per artista
        theme: Filtra per tema
        
    Returns:
        List[Dict]: Risultati ricerca
    """
    library = load_library()
    
    if not any([query, title, artist, theme]):
        return library
    
    results = library
    
    # Query generica
    if query:
        query_lower = query.lower()
        results = [item for item in results 
                  if query_lower in item.get('title', '').lower() 
                  or query_lower in item.get('artist', '').lower()]
    
    # Filtri specifici
    filter_dict = {}
    if title:
        filter_dict['title'] = title
    if artist:
        filter_dict['artist'] = artist
    if theme:
        filter_dict['theme'] = theme
    
    if filter_dict:
        results = list_library(filter_by=filter_dict)
    
    return results


def get_library_stats() -> Dict:
    """
    Ottiene statistiche sulla libreria
    
    Returns:
        Dict: Statistiche (totale brani, artisti, temi, etc.)
    """
    library = load_library()
    
    if not library:
        return {
            'total_songs': 0,
            'total_artists': 0,
            'total_themes': 0,
            'total_duration': 0
        }
    
    artists = set(item.get('artist', 'Unknown') for item in library)
    themes = set(item.get('theme', 'default') for item in library)
    total_duration = sum(item.get('duration', 0) for item in library)
    
    return {
        'total_songs': len(library),
        'total_artists': len(artists),
        'total_themes': len(themes),
        'total_duration': total_duration,
        'total_duration_formatted': f"{int(total_duration // 60)} min"
    }


def print_library(library: List[Dict] = None) -> None:
    """
    Stampa la libreria in formato leggibile
    
    Args:
        library: Lista brani (se None, carica da file)
    """
    if library is None:
        library = load_library()
    
    if not library:
        print("\n📚 Libreria vuota")
        return
    
    print(f"\n{'='*80}")
    print(f"📚 LIBRERIA KARAOKE ({len(library)} brani)")
    print(f"{'='*80}\n")
    
    for i, item in enumerate(library, 1):
        from .utils import format_time
        duration_str = format_time(item.get('duration', 0))
        
        print(f"{i}. {item.get('title', 'Unknown')}")
        print(f"   Artista: {item.get('artist', 'Unknown')}")
        print(f"   Durata: {duration_str} | Tema: {item.get('theme', 'default')}")
        print(f"   File: {item.get('file', 'N/A')}")
        print()
    
    # Statistiche
    stats = get_library_stats()
    print(f"{'='*80}")
    print(f"Totale: {stats['total_songs']} brani | "
          f"{stats['total_artists']} artisti | "
          f"{stats['total_duration_formatted']} totali")
    print(f"{'='*80}\n")


def cleanup_library(remove_missing: bool = False) -> int:
    """
    Pulisce la libreria da entry non valide
    
    Args:
        remove_missing: Se True, rimuove brani con file mancanti
        
    Returns:
        int: Numero di entry rimosse
    """
    library = load_library()
    original_count = len(library)
    
    if remove_missing:
        library = [item for item in library 
                  if os.path.exists(item.get('file', ''))]
    
    removed = original_count - len(library)
    
    if removed > 0:
        save_library(library)
        print(f"✓ Rimossi {removed} brani non validi dalla libreria")
    else:
        print(f"✓ Libreria OK, nessun brano rimosso")
    
    return removed


def export_library(output_path: str = 'library_export.json') -> str:
    """
    Esporta la libreria in un file JSON
    
    Args:
        output_path: Percorso file export
        
    Returns:
        str: Percorso file esportato
    """
    library = load_library()
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(library, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Libreria esportata in: {output_path}")
    return output_path


def import_library(import_path: str, merge: bool = True) -> int:
    """
    Importa libreria da file JSON
    
    Args:
        import_path: Percorso file da importare
        merge: Se True, unisce con libreria esistente
        
    Returns:
        int: Numero di brani importati
    """
    if not os.path.exists(import_path):
        raise FileNotFoundError(f"File non trovato: {import_path}")
    
    with open(import_path, 'r', encoding='utf-8') as f:
        imported = json.load(f)
    
    if not isinstance(imported, list):
        raise ValueError("File non valido: deve contenere array JSON")
    
    if merge:
        current = load_library()
        current_ids = set(item.get('id') for item in current)
        
        # Aggiungi solo nuovi
        new_items = [item for item in imported if item.get('id') not in current_ids]
        merged = current + new_items
        save_library(merged)
        
        print(f"✓ Importati {len(new_items)} nuovi brani (totale: {len(merged)})")
        return len(new_items)
    else:
        save_library(imported)
        print(f"✓ Libreria sostituita: {len(imported)} brani")
        return len(imported)
