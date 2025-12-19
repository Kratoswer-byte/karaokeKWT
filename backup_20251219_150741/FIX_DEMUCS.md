# 🔧 Fix Separazione Vocale (Demucs)

## Problema Attuale
Demucs non funziona a causa di errori con `torchcodec` e librerie FFmpeg mancanti.

**Errore:** `Could not load libtorchcodec_core[4-8].dll`

## 💡 Soluzioni Alternative (scegli una)

### **Opzione 1: Usa Spleeter (più leggero)**
```powershell
pip install spleeter
```

Modifica `karaoke_player/utils.py` per usare Spleeter invece di Demucs:
```python
from spleeter.separator import Separator

def split_vocals_spleeter(audio_path, output_path):
    separator = Separator('spleeter:2stems')
    separator.separate_to_file(audio_path, output_path)
```

### **Opzione 2: Usa servizio online (più semplice)**
1. Vai su https://vocalremover.org/
2. Carica l'audio
3. Scarica la versione instrumental
4. Usa quella nel karaoke player

### **Opzione 3: Fix torchcodec (avanzato)**
1. Disinstalla torchcodec:
   ```powershell
   pip uninstall torchcodec
   ```

2. Installa FFmpeg 7 "full-shared" da:
   https://github.com/BtbN/FFmpeg-Builds/releases
   
3. Aggiungi FFmpeg/bin al PATH di sistema

4. Reinstalla torchcodec:
   ```powershell
   pip install torchcodec
   ```

### **Opzione 4: Accetta audio con voce (più veloce)**
L'audio con la voce originale va bene per il karaoke! Funziona come "guida" per chi canta.

## 🎯 Soluzione Consigliata: Opzione 4
Per ora, usa l'audio con voce. È perfetto per:
- Imparare la melodia
- Seguire il tempo
- Cantare insieme
- Karaoke in famiglia

Se vuoi solo base strumentale, usa l'Opzione 2 (servizio online).

## 📝 Note Tecniche
- Demucs richiede librerie C++ specifiche
- torchcodec ha compatibilità limitata su Windows
- Spleeter è più affidabile ma meno preciso
- Separazione vocale richiede molta CPU/GPU
