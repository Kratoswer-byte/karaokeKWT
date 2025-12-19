# 🔧 GUIDA INSTALLAZIONE DIPENDENZE

## yt-dlp (Download YouTube)

### Problema
```
FileNotFoundError: [WinError 2] Impossibile trovare il file specificato
```

### Soluzione
```powershell
py -m pip install yt-dlp
```

### Verifica Installazione
```powershell
py -m yt_dlp --version
```

Output atteso: `2024.x.x` (versione corrente)

---

## FFmpeg (Conversioni Audio)

### Verifica se Installato
```powershell
ffmpeg -version
```

### Se NON Installato

#### Opzione 1: Chocolatey (Consigliato)
```powershell
# Installa Chocolatey se non presente
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# Installa FFmpeg
choco install ffmpeg
```

#### Opzione 2: Download Manuale
1. Vai su: https://www.gyan.dev/ffmpeg/builds/
2. Scarica: `ffmpeg-release-full.7z`
3. Estrai in: `C:\ffmpeg\`
4. Aggiungi a PATH:
   - Sistema → Proprietà avanzate → Variabili d'ambiente
   - PATH → Modifica → Nuovo → `C:\ffmpeg\bin`

### Verifica Post-Installazione
```powershell
ffmpeg -version
```

---

## Python 3.10-3.13

### Verifica Versione
```powershell
py --version
```

Output atteso: `Python 3.10.x` o superiore (fino a 3.13.x)

### Se Versione Sbagliata
Scarica da: https://www.python.org/downloads/

**Importante**: Durante installazione, seleziona:
- ✅ Add Python to PATH
- ✅ Install pip

---

## Librerie Python

### Installazione Completa
```powershell
cd "C:\Users\Francesco Cirillo\Desktop\karaoke new"
py -m pip install -r requirements.txt
```

### Installazione Singole (se errori)

#### Essenziali
```powershell
py -m pip install flet yt-dlp whisper demucs torch soundfile scipy rapidfuzz numpy
```

#### Player
```powershell
py -m pip install pygame mido pydub
```

#### GUI Legacy (opzionale)
```powershell
py -m pip install kivy kivymd
```

---

## Verifica Installazione Completa

### Script Test
Crea file `test_dependencies.py`:

```python
import sys
print(f"Python: {sys.version}")

try:
    import flet
    print("✅ Flet OK")
except ImportError:
    print("❌ Flet MANCANTE: py -m pip install flet")

try:
    import whisper
    print("✅ Whisper OK")
except ImportError:
    print("❌ Whisper MANCANTE: py -m pip install openai-whisper")

try:
    import demucs
    print("✅ Demucs OK")
except ImportError:
    print("❌ Demucs MANCANTE: py -m pip install demucs")

try:
    import torch
    print(f"✅ PyTorch OK ({torch.__version__})")
except ImportError:
    print("❌ PyTorch MANCANTE: py -m pip install torch")

try:
    import soundfile
    print("✅ SoundFile OK")
except ImportError:
    print("❌ SoundFile MANCANTE: py -m pip install soundfile")

try:
    import scipy
    print("✅ SciPy OK")
except ImportError:
    print("❌ SciPy MANCANTE: py -m pip install scipy")

try:
    import rapidfuzz
    print("✅ RapidFuzz OK")
except ImportError:
    print("❌ RapidFuzz MANCANTE: py -m pip install rapidfuzz")

import subprocess
try:
    result = subprocess.run(['ffmpeg', '-version'], capture_output=True)
    print("✅ FFmpeg OK")
except FileNotFoundError:
    print("❌ FFmpeg MANCANTE: Installa da https://ffmpeg.org/")

try:
    result = subprocess.run(['py', '-m', 'yt_dlp', '--version'], capture_output=True)
    print("✅ yt-dlp OK")
except:
    print("❌ yt-dlp MANCANTE: py -m pip install yt-dlp")

print("\nTEST COMPLETATO!")
```

### Esegui Test
```powershell
py test_dependencies.py
```

---

## Problemi Comuni

### 1. "torch has no attribute 'cuda'"
**Causa**: Versione CPU di PyTorch
**Soluzione**: Normale, GPU opzionale

### 2. "ImportError: DLL load failed"
**Causa**: Microsoft Visual C++ Redistributable mancante
**Soluzione**: 
```powershell
# Scarica e installa da:
https://aka.ms/vs/17/release/vc_redist.x64.exe
```

### 3. "PermissionError: [WinError 5]"
**Causa**: Antivirus blocca
**Soluzione**: Esegui PowerShell come Amministratore

### 4. "SSL: CERTIFICATE_VERIFY_FAILED"
**Causa**: Proxy/Firewall aziendale
**Soluzione**:
```powershell
py -m pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org <package>
```

### 5. "No module named 'tkinter'"
**Causa**: Python installato senza tk
**Soluzione**: Reinstalla Python con opzione "tcl/tk"

---

## Spazio Disco Richiesto

| Component | Dimensione |
|-----------|-----------|
| Python 3.13 | ~100 MB |
| pip packages (base) | ~500 MB |
| PyTorch CPU | ~800 MB |
| Whisper MEDIUM model | ~1.5 GB |
| Demucs htdemucs model | ~700 MB |
| FFmpeg | ~100 MB |
| **TOTALE** | **~3.7 GB** |

**Consigliato**: 10 GB liberi (per file temporanei durante processing)

---

## Performance

### CPU vs GPU

#### CPU (Standard)
- ✅ Funziona ovunque
- ✅ Nessuna configurazione extra
- ⚠️ Demucs: 2 minuti
- ⚠️ Whisper: 4 minuti

#### GPU (NVIDIA CUDA)
- ✅ 5-10x più veloce
- ✅ Demucs: 15 secondi
- ✅ Whisper: 40 secondi
- ❌ Richiede GPU NVIDIA
- ❌ CUDA toolkit (2-3 GB)

### Installare GPU Support (Opzionale)

```powershell
# Verifica GPU NVIDIA
nvidia-smi

# Installa PyTorch con CUDA
py -m pip uninstall torch torchaudio
py -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
```

---

## Aggiornamento Dipendenze

### Update All
```powershell
py -m pip install --upgrade -r requirements.txt
```

### Update Singole
```powershell
py -m pip install --upgrade flet
py -m pip install --upgrade yt-dlp
py -m pip install --upgrade openai-whisper
```

---

## Disinstallazione

### Rimuovi Packages
```powershell
py -m pip uninstall flet yt-dlp whisper demucs torch soundfile scipy rapidfuzz -y
```

### Rimuovi Modelli (recupera ~2GB)
```powershell
# Windows
Remove-Item -Recurse "$env:USERPROFILE\.cache\whisper"
Remove-Item -Recurse "$env:USERPROFILE\.cache\torch"
```

---

## Support

### Log Completo Installazione
```powershell
py -m pip install -r requirements.txt > install_log.txt 2>&1
```

Invia `install_log.txt` se riscontri problemi.

---

**Ultimo aggiornamento**: 19 Dicembre 2025
