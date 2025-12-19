# Karaoke Player

Un karaoke player completo in Python con supporto per file `.ktw` personalizzati.

## Caratteristiche

- **Formato `.ktw`**: Archivio ZIP contenente audio MP3, lyrics sincronizzati e metadati
- **Pipeline di creazione**: Supporto per YouTube, file audio (MP3/WAV), file MIDI karaoke (.kar)
- **Separazione vocale**: Usa Spleeter per separare voce e base musicale
- **Sincronizzazione automatica**: Usa Aeneas per sincronizzare testo con audio
- **Player grafico**: Visualizzazione real-time con temi personalizzabili
- **Libreria JSON**: Gestione brani senza database

## Installazione

### Prerequisiti

1. **Python 3.8+**
2. **FFmpeg** (richiesto per audio processing):
   - Windows: Scarica da https://ffmpeg.org/download.html e aggiungi al PATH
   - Oppure usa: `winget install ffmpeg`

### Dipendenze Python

```powershell
pip install -r requirements.txt
```

**Nota su Aeneas**: Se l'installazione di aeneas fallisce, puoi usare alternative o installare manualmente:
```powershell
pip install aeneas --no-deps
pip install beautifulsoup4 lxml numpy
```

## Struttura del Progetto

```
karaoke_player/
├── ktw_manager.py      # Gestione file .ktw
├── pipeline.py         # Pipeline creazione .ktw
├── player.py          # Player con UI grafica
├── library.py         # Gestione libreria brani
├── themes.py          # Temi grafici
└── utils.py           # Utility functions

library.json           # Database libreria (generato automaticamente)
songs/                 # Cartella brani .ktw (opzionale)
```

## Utilizzo

### 1. Creare un file .ktw

#### Da file audio + testo

```python
from karaoke_player.pipeline import create_ktw_from_audio

create_ktw_from_audio(
    audio_path="song.mp3",
    lyrics_text="Prima riga\nSeconda riga\nTerza riga",
    output_path="output.ktw",
    title="Titolo Canzone",
    artist="Nome Artista",
    theme="default"
)
```

#### Da YouTube

```python
from karaoke_player.pipeline import create_ktw_from_youtube

create_ktw_from_youtube(
    youtube_url="https://www.youtube.com/watch?v=...",
    lyrics_text="Testo della canzone...",
    output_path="output.ktw",
    title="Titolo",
    artist="Artista"
)
```

#### Da file MIDI karaoke (.kar)

```python
from karaoke_player.pipeline import create_ktw_from_midi

create_ktw_from_midi(
    midi_path="song.kar",
    audio_path="song.mp3",  # opzionale
    output_path="output.ktw"
)
```

### 2. Leggere un file .ktw

```python
from karaoke_player.ktw_manager import read_ktw, extract_meta

# Leggi tutti i contenuti
audio_data, lyrics, meta = read_ktw("song.ktw")

# Leggi solo metadati (più veloce)
meta = extract_meta("song.ktw")
print(f"{meta['title']} - {meta['artist']}")
```

### 3. Riprodurre un brano

```python
from karaoke_player.player import KaraokePlayer

player = KaraokePlayer()
player.play("song.ktw", theme="neon")  # temi: default, neon, retro, elegant
```

### 4. Gestire la libreria

```python
from karaoke_player.library import update_library, list_library, search_library

# Aggiungi brano alla libreria
update_library("songs/my_song.ktw")

# Elenca tutti i brani
songs = list_library()
for song in songs:
    print(f"{song['title']} - {song['artist']}")

# Cerca per titolo
results = search_library(title="Hello")

# Filtra per artista
results = search_library(artist="Adele")

# Filtra per tema
results = search_library(theme="neon")
```

## Interfaccia CLI

```powershell
# Crea .ktw da audio
python -m karaoke_player.cli create --audio song.mp3 --lyrics lyrics.txt --title "Titolo" --artist "Artista" --output song.ktw

# Crea .ktw da YouTube
python -m karaoke_player.cli create --youtube "URL" --lyrics lyrics.txt --output song.ktw

# Riproduci brano
python -m karaoke_player.cli play song.ktw --theme neon

# Lista libreria
python -m karaoke_player.cli list

# Cerca brani
python -m karaoke_player.cli search --artist "Adele"
```

## Formato File .ktw

Il file `.ktw` è un archivio ZIP con:

### audio.mp3
File audio della base karaoke (senza voce se processato con Spleeter)

### lyrics.json
```json
[
  {"time": 0.5, "text": "prima"},
  {"time": 1.2, "text": "parola"},
  {"time": 2.0, "text": "seconda"}
]
```

### meta.json
```json
{
  "title": "Titolo Canzone",
  "artist": "Nome Artista",
  "theme": "default",
  "duration": 180.5,
  "created_at": "2025-12-17T10:30:00"
}
```

## Temi Disponibili

- **default**: Tema classico con sfondo blu
- **neon**: Tema futuristico con colori neon
- **retro**: Tema vintage anni '80
- **elegant**: Tema elegante minimalista

## Controlli Player

- **SPACE**: Play/Pausa
- **ESC**: Esci
- **LEFT/RIGHT**: Avanti/indietro 5 secondi
- **UP/DOWN**: Volume su/giù
- **T**: Cambia tema

## Troubleshooting

### Errore FFmpeg
Assicurati che FFmpeg sia installato e nel PATH di sistema.

### Errore Spleeter
La prima volta Spleeter scaricherà modelli pre-addestrati (~100MB). Richiede connessione internet.

### Errore Aeneas
Se aeneas non si installa, puoi commentare le funzioni che lo usano e sincronizzare manualmente i lyrics.

## Licenza

MIT License
