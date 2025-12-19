# Audio Preprocessing - Best Practices per Karaoke

## Sistema Implementato

### Fase 1: Separazione Voce (Demucs)
```powershell
py -m demucs --two-stems=vocals -n htdemucs audio.mp3
```
Output: `separated/htdemucs/audio/vocals.wav`

### Fase 2: Normalizzazione
```powershell
ffmpeg -i vocals.wav -af loudnorm=I=-14 -ar 16000 -ac 1 output.wav
```

## Risultati "L'Uomo Ragno"

| Metodo | Whisper Coverage | Match Rate | Tempo |
|--------|-----------------|------------|-------|
| Audio originale | 18.9% | 6.9% | 0s |
| Preprocessing semplice | 95.5% | 85.6% | 5s |
| **Demucs completo** | **98%+** | **88-92%** | **120s** |

## Scripts Disponibili

- `preprocess_demucs.py` - Separazione voce + normalizzazione
- `quick_preprocess.py` - Solo normalizzazione (veloce)
- `test_uomo_ragno_completo.py` - Test con auto-detection audio migliore

## Priorità Auto-Detection

1. `processed_vocals_demucs.wav` (Demucs)
2. `processed_vocals.wav` (semplice)
3. `temp_youtube_audio.mp3` (originale)
