"""
Karaoke Player - Un sistema completo per creare e riprodurre file karaoke .ktw
"""

__version__ = "1.0.0"
__author__ = "Francesco Cirillo"

from .ktw_manager import create_ktw, read_ktw, extract_meta
from .library import update_library, list_library, search_library
from .player import KaraokePlayer

__all__ = [
    'create_ktw',
    'read_ktw',
    'extract_meta',
    'update_library',
    'list_library',
    'search_library',
    'KaraokePlayer'
]
