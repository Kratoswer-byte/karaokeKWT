# Guida Rapida - Karaoke Player

## Installazione Veloce

```powershell
# 1. Installa dipendenze
pip install -r requirements.txt

# 2. Installa FFmpeg (se non già installato)
winget install ffmpeg
```

## Uso Base

### Crea un file .ktw

```python
python -m karaoke_player.cli create \
  --audio canzone.mp3 \
  --lyrics "Prima riga\nSeconda riga\nTerza riga" \
  --title "Titolo Canzone" \
  --artist "Nome Artista" \
  --output mia_canzone.ktw
```

### Riproduci

```python
python -m karaoke_player.cli play mia_canzone.ktw
```

### Gestisci Libreria

```python
# Aggiungi alla libreria
python -m karaoke_player.cli library add --file mia_canzone.ktw

# Lista brani
python -m karaoke_player.cli library list

# Cerca
python -m karaoke_player.cli search --artist "Adele"
```

## Test Rapido

```powershell
# Esegui test automatico
python test.py
```

## Esempi Interattivi

```powershell
# Menu esempi
python examples.py
```

## Controlli Player

- **SPACE**: Play/Pausa
- **← →**: Avanti/Indietro 5 secondi
- **↑ ↓**: Volume su/giù
- **T**: Cambia tema
- **ESC**: Esci

## Temi Disponibili

- `default` - Classic blue
- `neon` - Neon nights (futuristico)
- `retro` - Retro 80s
- `elegant` - Elegant minimal
- `dark` - Dark mode
- `fire` - Fire theme
- `ocean` - Ocean blue
- `matrix` - Matrix green

## Formato Lyrics con Timestamp

```
[00:10.50] Prima riga al secondo 10.5
[00:15.20] Seconda riga al secondo 15.2
[00:18.80] Terza riga al secondo 18.8
```

## Struttura File .ktw

```
mia_canzone.ktw (ZIP archive)
├── audio.mp3        # Base musicale
├── lyrics.json      # Testo sincronizzato
└── meta.json        # Metadati (titolo, artista, tema)
```

## Troubleshooting

### Errore FFmpeg
```powershell
# Installa FFmpeg
winget install ffmpeg

# Oppure scarica da: https://ffmpeg.org/download.html
# Aggiungi al PATH di sistema
```

### Spleeter non funziona
```powershell
# Spleeter è opzionale, puoi creare .ktw senza separazione vocale:
python -m karaoke_player.cli create --audio song.mp3 --lyrics lyrics.txt --output song.ktw --no-separate
```

### Aeneas non si installa
```powershell
# Aeneas è opzionale, puoi usare distribuzione uniforme:
python -m karaoke_player.cli create --audio song.mp3 --lyrics lyrics.txt --output song.ktw --no-sync
```

## Link Utili

- Documentazione completa: `README.md`
- Esempi codice: `examples.py`
- Test automatico: `test.py`
- CLI help: `python -m karaoke_player.cli --help`
