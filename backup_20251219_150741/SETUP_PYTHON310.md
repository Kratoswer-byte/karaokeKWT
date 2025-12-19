# Guida: Installazione con Python 3.10 per Spleeter

## Perché Python 3.10?
- Spleeter richiede Python 3.8-3.11
- Aeneas richiede Python < 3.11
- Con Python 3.10 hai TUTTE le funzionalità

## Passaggi:

### 1. Installa Python 3.10
Scarica da: https://www.python.org/downloads/release/python-31011/
- Installa in: C:\Python310
- ✅ Aggiungi al PATH durante installazione

### 2. Crea ambiente virtuale con Python 3.10
```powershell
# Dalla cartella del progetto
py -3.10 -m venv venv310
.\venv310\Scripts\Activate.ps1
```

### 3. Installa dipendenze complete
```powershell
pip install --upgrade pip
pip install pygame mido pydub requests yt-dlp
pip install spleeter
pip install aeneas
```

### 4. Testa l'installazione
```powershell
python -c "import spleeter; print('Spleeter OK')"
python -c "import aeneas; print('Aeneas OK')"
```

### 5. Workflow Completo

```powershell
# Da YouTube con separazione vocale
py -m karaoke_player.cli create `
  --youtube "https://youtube.com/watch?v=..." `
  --lyrics "Testo della canzone..." `
  --title "Titolo" `
  --artist "Artista" `
  --output canzone.ktw

# Da MP3 locale con separazione vocale  
py -m karaoke_player.cli create `
  --audio canzone.mp3 `
  --lyrics "Testo..." `
  --title "Titolo" `
  --artist "Artista" `
  --output canzone.ktw
```

## Cosa Fa Automaticamente:

1. ✅ Scarica audio da YouTube (se --youtube)
2. ✅ **Separa voce dalla base con Spleeter** (estrae solo strumentale)
3. ✅ Sincronizza testo con Aeneas (o usa timestamp manuali)
4. ✅ Crea file .ktw con:
   - audio.mp3 (SOLO BASE STRUMENTALE)
   - lyrics.json (testo sincronizzato)
   - meta.json (metadati)
5. ✅ Player riproduce base + testo sincronizzato con tema scelto

## Risultato:
File .ktw con base karaoke (senza voce) + testo sincronizzato!
