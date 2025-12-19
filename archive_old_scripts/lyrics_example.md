# Esempio Lyrics - Nel Blu Dipinto Di Blu (Volare)

## Formato Base (una riga per frase)
```
Nel blu dipinto di blu
Felice di stare lassù
E volavo volavo felice più in alto del sole
Ed ancora più su
Mentre il mondo pian piano spariva lontano laggiù
Una musica dolce suonava soltanto per me
```

## Formato con Timestamp [mm:ss.ms]
```
[00:05.50] Nel blu dipinto di blu
[00:09.20] Felice di stare lassù
[00:13.80] E volavo volavo felice più in alto del sole
[00:20.10] Ed ancora più su
[00:23.50] Mentre il mondo pian piano spariva lontano laggiù
[00:30.20] Una musica dolce suonava soltanto per me
```

## Come Creare il File .ktw

### Metodo 1: CLI
```powershell
python -m karaoke_player.cli create `
  --audio volare.mp3 `
  --lyrics lyrics_volare.txt `
  --title "Nel Blu Dipinto Di Blu" `
  --artist "Domenico Modugno" `
  --theme "retro" `
  --output volare.ktw
```

### Metodo 2: Python Script
```python
from karaoke_player.pipeline import create_ktw_from_audio

lyrics = """
Nel blu dipinto di blu
Felice di stare lassù
E volavo volavo felice più in alto del sole
Ed ancora più su
Mentre il mondo pian piano spariva lontano laggiù
Una musica dolce suonava soltanto per me
"""

create_ktw_from_audio(
    audio_path="volare.mp3",
    lyrics_text=lyrics,
    output_path="volare.ktw",
    title="Nel Blu Dipinto Di Blu",
    artist="Domenico Modugno",
    theme="retro",
    separate_vocals=True,
    auto_sync=True
)
```

## Formati Supportati

### Lyrics Semplici
- Una riga per frase
- Sincronizzazione automatica con Aeneas
- Oppure distribuzione uniforme

### Lyrics con Timestamp
- Formato: [mm:ss.ms] Testo
- Sincronizzazione manuale precisa
- Non richiede Aeneas

### Da File MIDI Karaoke (.kar)
```powershell
python -m karaoke_player.cli create `
  --midi canzone.kar `
  --audio canzone.mp3 `
  --output canzone.ktw
```

## Consigli per Lyrics di Qualità

1. **Una frase per riga**: Spezza il testo in frasi logiche
2. **Timestamp precisi**: Usa editor come Audacity per trovare i tempi esatti
3. **Testo pulito**: Rimuovi caratteri speciali non necessari
4. **Sincronizzazione**: Se possibile, usa timestamp manuali per maggior precisione
5. **Test**: Riproduci e aggiusta i timing se necessario

## Risorse

- Testi canzoni: https://www.lyrics.com
- Timestamp automatici: Usa Aeneas (integrato)
- File MIDI karaoke: Cerca file .kar online
- Editor audio: Audacity (gratuito)
