# 🔧 Fix yt-dlp - Opzioni Corrette

## ❌ Problema Riscontrato

### Errore
```
Return code: 2
⚠️ Errore stderr: Usage: __main__.py [OPTIONS] URL [URL...]
__main__.py: error: no such option: --get-uploader
```

### Causa
Le opzioni `--get-title` e `--get-uploader` **non esistono** in yt-dlp moderno.

---

## ✅ Soluzione Applicata

### Opzioni Obsolete (❌ NON usare)
```bash
# VECCHIO - NON FUNZIONA
yt-dlp --get-title --get-uploader URL
```

### Opzioni Corrette (✅ Usare)
```bash
# NUOVO - FUNZIONA
yt-dlp --no-warnings --skip-download -O "%(title)s" -O "%(uploader)s" URL
```

---

## 📚 Spiegazione Opzioni

| Opzione | Descrizione |
|---------|-------------|
| `--no-warnings` | Nasconde warning non critici |
| `--skip-download` | Non scarica il video (solo metadati) |
| `-O "%(title)s"` | Stampa il titolo del video |
| `-O "%(uploader)s"` | Stampa l'uploader/canale |

---

## 🧪 Test Funzionante

```powershell
# Estrai titolo e uploader
py -m yt_dlp --no-warnings --skip-download -O "%(title)s" -O "%(uploader)s" "https://www.youtube.com/watch?v=jNQXAC9IVRw"
```

**Output:**
```
Me at the zoo 
jawed
```

✅ Funziona correttamente!

---

## 🔄 Modifiche Applicate

### File: `gui_karaoke_app.py`

#### 1. Funzione `extract_youtube_info` - Tentativo 1 (Modulo Python)
```python
result = subprocess.run([
    'py', '-m', 'yt_dlp',
    '--no-warnings',
    '--skip-download',
    '-O', '%(title)s',
    '-O', '%(uploader)s',
    url
], capture_output=True, text=True, encoding='utf-8', timeout=30)
```

#### 2. Funzione `extract_youtube_info` - Tentativo 2 (Comando Diretto)
```python
result = subprocess.run([
    'yt-dlp',
    '--no-warnings',
    '--skip-download',
    '-O', '%(title)s',
    '-O', '%(uploader)s',
    url
], capture_output=True, text=True, encoding='utf-8', timeout=30)
```

#### 3. Validazione URL Migliorata
```python
def extract_youtube_info(self, e):
    url = self.youtube_input.value.strip() if self.youtube_input.value else ""
    
    if not url:
        self.show_error("Inserisci un URL YouTube!")
        return
    
    if not ('youtube.com' in url or 'youtu.be' in url):
        self.show_error("URL non valido! Deve essere un link YouTube.")
        return
```

---

## 📖 Altre Opzioni Utili yt-dlp

### Informazioni Video
```bash
# Tutte le info in JSON
py -m yt_dlp --dump-json --skip-download URL

# Solo durata
py -m yt_dlp --no-warnings --skip-download -O "%(duration)s" URL

# Titolo, uploader, durata
py -m yt_dlp --no-warnings --skip-download -O "%(title)s" -O "%(uploader)s" -O "%(duration)s" URL
```

### Download Audio
```bash
# Download MP3 migliore qualità
py -m yt_dlp -x --audio-format mp3 --audio-quality 0 -o "output.%(ext)s" URL

# Con template nome file
py -m yt_dlp -x --audio-format mp3 -o "%(title)s-%(uploader)s.%(ext)s" URL
```

---

## 🎯 Template Output Disponibili

Valori comuni per `-O "%(campo)s"`:

| Template | Descrizione | Esempio |
|----------|-------------|---------|
| `%(title)s` | Titolo video | "Me at the zoo" |
| `%(uploader)s` | Nome canale | "jawed" |
| `%(duration)s` | Durata (secondi) | "19" |
| `%(upload_date)s` | Data upload | "20050423" |
| `%(view_count)s` | Visualizzazioni | "298754321" |
| `%(like_count)s` | Like | "5432109" |
| `%(description)s` | Descrizione completa | "The first video..." |
| `%(channel)s` | Nome canale | "jawed" |
| `%(channel_id)s` | ID canale | "UC4QobU6STFB0P71PMvOGN5A" |

**Lista completa:** `py -m yt_dlp --help | Select-String "OUTPUT TEMPLATE"`

---

## ✅ Verifica Funzionamento

### 1. Test Estrazione Info
```powershell
py -m yt_dlp --no-warnings --skip-download -O "%(title)s" -O "%(uploader)s" "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

**Aspettato:**
```
Rick Astley - Never Gonna Give You Up (Official Video)
Rick Astley
```

### 2. Test Download Audio
```powershell
py -m yt_dlp -x --audio-format mp3 --audio-quality 0 -o "test.%(ext)s" "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

**Aspettato:**
```
[youtube] dQw4w9WgXcQ: Downloading...
[download] Destination: test.webm
[download] 100% of 3.28MiB in 00:01
[ExtractAudio] Destination: test.mp3
Deleting original file test.webm
```

---

## 🐛 Troubleshooting

### Problema: "error: no such option"
**Causa:** Stai usando opzioni vecchie  
**Soluzione:** Usa `-O "%(campo)s"` invece di `--get-campo`

### Problema: "URL required"
**Causa:** URL vuoto o non passato  
**Soluzione:** Verifica che l'URL sia valido e contenga youtube.com/youtu.be

### Problema: Timeout
**Causa:** Video privato, regione bloccata, o rete lenta  
**Soluzione:** Prova altro video, verifica connessione, aumenta timeout

### Problema: "module not found"
**Causa:** yt-dlp non installato  
**Soluzione:** `py -m pip install yt-dlp`

---

## 📅 Versione

- **yt-dlp:** 2025.12.08
- **Fix applicato:** 19 Dicembre 2025
- **Status:** ✅ Testato e funzionante

---

## 🔗 Riferimenti

- Documentazione: https://github.com/yt-dlp/yt-dlp#output-template
- Repository: https://github.com/yt-dlp/yt-dlp
- Changelog: https://github.com/yt-dlp/yt-dlp/releases
