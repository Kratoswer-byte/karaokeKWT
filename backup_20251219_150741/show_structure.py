"""
Visualizza la struttura del progetto Karaoke Player
"""

import os
from pathlib import Path


def print_tree(directory, prefix="", max_depth=3, current_depth=0, ignore_dirs=None):
    """
    Stampa struttura directory ad albero
    """
    if ignore_dirs is None:
        ignore_dirs = {'.git', '__pycache__', 'venv', 'env', '.vscode', '.idea', 
                      'pretrained_models', 'node_modules'}
    
    if current_depth >= max_depth:
        return
    
    try:
        entries = sorted(Path(directory).iterdir(), key=lambda x: (not x.is_dir(), x.name))
    except PermissionError:
        return
    
    dirs = [e for e in entries if e.is_dir() and e.name not in ignore_dirs]
    files = [e for e in entries if e.is_file()]
    
    # Files
    for i, file in enumerate(files):
        is_last = (i == len(files) - 1) and len(dirs) == 0
        connector = "└── " if is_last else "├── "
        
        # Icon per tipo file
        icon = get_file_icon(file.suffix)
        
        print(f"{prefix}{connector}{icon} {file.name}")
    
    # Directories
    for i, dir_path in enumerate(dirs):
        is_last = (i == len(dirs) - 1)
        connector = "└── " if is_last else "├── "
        extension = "    " if is_last else "│   "
        
        print(f"{prefix}{connector}📁 {dir_path.name}/")
        
        print_tree(dir_path, prefix + extension, max_depth, current_depth + 1, ignore_dirs)


def get_file_icon(suffix):
    """
    Restituisce icona per tipo file
    """
    icons = {
        '.py': '🐍',
        '.md': '📝',
        '.txt': '📄',
        '.json': '📋',
        '.ktw': '🎤',
        '.mp3': '🎵',
        '.wav': '🎵',
        '.kar': '🎼',
        '.midi': '🎼',
        '.ps1': '💻',
        '.sh': '💻',
        '.git': '📦',
    }
    return icons.get(suffix.lower(), '📄')


def print_project_info():
    """
    Stampa informazioni progetto
    """
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║                   🎤 KARAOKE PLAYER - STRUTTURA 🎤                  ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
""")
    
    print("📦 STRUTTURA PROGETTO\n")
    print_tree(".", max_depth=3)
    
    print("\n" + "="*70)
    print("📚 MODULI PRINCIPALI")
    print("="*70 + "\n")
    
    modules = [
        ("ktw_manager.py", "Gestione file .ktw (create, read, extract)"),
        ("pipeline.py", "Pipeline creazione .ktw da varie sorgenti"),
        ("player.py", "Player grafico con Pygame"),
        ("library.py", "Gestione libreria brani (JSON-based)"),
        ("themes.py", "Temi grafici per il player"),
        ("utils.py", "Utility functions (audio, lyrics, sync)"),
        ("cli.py", "Interfaccia command-line"),
    ]
    
    for module, desc in modules:
        print(f"  🐍 {module:20} - {desc}")
    
    print("\n" + "="*70)
    print("📄 FILE PRINCIPALI")
    print("="*70 + "\n")
    
    files = [
        ("README.md", "Documentazione completa del progetto"),
        ("QUICKSTART.md", "Guida rapida per iniziare"),
        ("requirements.txt", "Dipendenze Python"),
        ("setup.py", "Script installazione pacchetto"),
        ("test.py", "Script test automatico"),
        ("examples.py", "Esempi interattivi"),
        ("install.ps1", "Script installazione Windows"),
        ("lyrics_example.md", "Esempi formato lyrics"),
    ]
    
    for file, desc in files:
        print(f"  📄 {file:20} - {desc}")
    
    print("\n" + "="*70)
    print("🎯 COMANDI RAPIDI")
    print("="*70 + "\n")
    
    commands = [
        ("Installazione", "powershell -ExecutionPolicy Bypass -File install.ps1"),
        ("Test veloce", "python test.py"),
        ("Esempi", "python examples.py"),
        ("Crea .ktw", "python -m karaoke_player.cli create --help"),
        ("Riproduci", "python -m karaoke_player.cli play song.ktw"),
        ("Libreria", "python -m karaoke_player.cli library list"),
        ("Cerca", "python -m karaoke_player.cli search --artist Adele"),
    ]
    
    for cmd, example in commands:
        print(f"  • {cmd:15} → {example}")
    
    print("\n" + "="*70)
    print("📊 STATISTICHE PROGETTO")
    print("="*70 + "\n")
    
    # Conta file Python
    py_files = list(Path(".").rglob("*.py"))
    py_files = [f for f in py_files if "venv" not in str(f) and "__pycache__" not in str(f)]
    
    # Conta righe
    total_lines = 0
    for py_file in py_files:
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                total_lines += len(f.readlines())
        except:
            pass
    
    print(f"  📊 File Python: {len(py_files)}")
    print(f"  📏 Righe di codice: ~{total_lines:,}")
    print(f"  🎨 Temi disponibili: 8")
    print(f"  🛠️  Funzionalità: Create, Read, Play, Library, Themes")
    
    print("\n" + "="*70 + "\n")


if __name__ == '__main__':
    print_project_info()
