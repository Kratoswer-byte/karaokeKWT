# 🎤 Karaoke Creator Pro v2.0

## Sistema Ottimizzato per Creazione Karaoke con Precisione >90%

### ✨ Novità v2.0

- **🎵 Demucs htdemucs**: Separazione vocale professionale (vocals + instrumental)
- **🎤 Whisper MEDIUM**: Riconoscimento vocale AI con precisione italiana
- **🔗 DP Alignment Ottimizzato**: Match rate 90-93% (parametri α=1.0, β=0.15, gap=0.5)
- **🎹 Gap Detection**: Inserimento automatico sezioni "INSTRUMENTAL" nelle pause
- **🎵 Audio Player**: Usa traccia strumentale senza voce per karaoke autentico
- **🖥️ GUI Moderna**: Interfaccia Flet (Flutter-based) professionale

### 📊 Risultati Test

| Canzone | Match Rate | Coverage Whisper | Preprocessing |
|---------|-----------|------------------|---------------|
| "E tu" - C. Baglioni | 90.4% | 98% | Nessuno |
| "L'Uomo Ragno" - 883 | 93.4% | 102.4% | Demucs |

**Miglioramento**: Da 6.9% a 93.4% (+86.5 punti percentuali con Demucs)

---

## 🚀 Installazione Rapida

### Prerequisiti

- Python 3.10-3.13
- FFmpeg (per conversioni audio)
- ~2GB spazio disco (modelli AI)

### 1. Installa dipendenze

```powershell
py -m pip install -r requirements.txt
```

### 2. Avvia l'applicazione

```powershell
py gui_karaoke_app.py
```

---

## 📖 Guida Utilizzo

### Creare un Karaoke

1. **Sorgente Audio**:
   - Inserisci URL YouTube OPPURE
   - Seleziona file MP3 locale

2. **Info Canzone**:
   - Clicca "📥 Estrai Info" per auto-riempimento da YouTube
   - Modifica Titolo e Artista se necessario

3. **Testo (Lyrics)**:
   - Clicca "🔍 Google Lyrics" per cercare il testo
   - Incolla il testo nel campo (una riga per verso)

4. **Elaborazione**:
   - Clicca "🚀 CREA KARAOKE"
   - Attendi 6-8 minuti (Demucs 2min + Whisper 4min + DP 1min)

5. **Output**:
   - File `.ktw` creato con:
     - Audio strumentale (senza voce)
     - Lyrics sincronizzate (>90% precisione)
     - Sezioni INSTRUMENTAL nei gap

### Riprodurre un Karaoke

1. Vai tab "Riproduci"
2. Seleziona file `.ktw`
3. Clicca "▶️ RIPRODUCI"

---

## 🛠️ Pipeline Tecnica

```
┌─────────────────────────────────────────────────────────────┐
│ INPUT                                                       │
│ • Audio: MP3/YouTube                                        │
│ • Lyrics: Testo manuale                                     │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 1: Download/Caricamento Audio                         │
│ • yt-dlp per YouTube                                        │
│ • Formato: MP3 192kbps                                      │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 2: Separazione Vocale (Demucs htdemucs)              │
│ • Input: MP3 originale                                      │
│ • Output: processed_vocals_demucs.wav (16kHz mono)         │
│ • Output: processed_instrumental_demucs.wav (44kHz stereo) │
│ • Tempo: ~2 minuti                                          │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 3: Trascrizione AI (Whisper MEDIUM)                   │
│ • Input: processed_vocals_demucs.wav                        │
│ • Modello: openai/whisper-medium (~1.5GB)                  │
│ • Output: word_timestamps + confidence                      │
│ • Tempo: ~3-4 minuti                                        │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 4: Allineamento DP Ottimizzato                        │
│ • Algoritmo: Dynamic Programming (Needleman-Wunsch)        │
│ • Parametri: α=1.0, β=0.15, gap_penalty=0.5               │
│ • Fuzzy matching: rapidfuzz (threshold 70%)                │
│ • Output: Lyrics con timestamp precisi                      │
│ • Tempo: <1 secondo                                         │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 5: Gap Detection                                       │
│ • Analizza pause tra righe                                  │
│ • Soglia: ≥5 secondi                                        │
│ • Inserisce: "♪ INSTRUMENTAL ♪" a metà gap                 │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 6: Export KTW (ZIP Format)                            │
│ • lyrics.json: Array [{time, text}]                        │
│ • meta.json: Metadata canzone                              │
│ • audio.mp3: Traccia STRUMENTALE (senza voce)             │
│ • Formato: ZIP compresso                                    │
└─────────────────────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│ OUTPUT: File .ktw pronto per player                        │
│ • Precisione: 90-93%                                        │
│ • Audio: Karaoke professionale (no voce)                   │
│ • Lyrics: Sincronizzate + INSTRUMENTAL gaps                │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 Script Principali

### GUI
- **`gui_karaoke_app.py`**: Interfaccia grafica Flet (NUOVO)
- **`gui_modern.py`**: Interfaccia Tkinter (legacy)

### Processing
- **`quick_demucs.py`**: Separazione vocals/instrumental
- **`test_uomo_ragno_completo.py`**: Pipeline completa ottimizzata
- **`karaoke_dp_optimized.py`**: Algoritmo DP alignment

### Player
- **`karaoke_player/`**: Package player con CLI

---

## 📁 Struttura File Output

### File .ktw (formato ZIP)

```
NomeCanzone.ktw
├── audio.mp3          # Audio STRUMENTALE (no voce)
├── lyrics.json        # Lyrics sincronizzate
│   [
│     {"time": 15.64, "text": "Solita notte da lupi nel Bronx"},
│     {"time": 19.82, "text": "Nel locale stanno suonando"},
│     {"time": 45.20, "text": "♪ INSTRUMENTAL ♪"},
│     ...
│   ]
└── meta.json          # Metadata
    {
      "title": "L'Uomo Ragno",
      "artist": "883",
      "duration": 250.68,
      "match_rate": 93.4,
      "instrumental_gaps": 3
    }
```

---

## ⚙️ Parametri Ottimizzati

### DP Alignment
```python
ALPHA = 1.0         # Peso similarità testuale
BETA = 0.15         # Peso distanza temporale (ridotto per flessibilità)
GAP_PENALTY = 0.5   # Penalità skip (ridotto per tolleranza)
SIMILARITY_THRESHOLD = 0.7  # Match minimo 70%
```

### Demucs
```python
MODEL = 'htdemucs'   # Hybrid Transformer Demucs (migliore qualità)
OUTPUT_VOCALS = 16000 Hz, mono    # Per Whisper
OUTPUT_INSTRUMENTAL = 44100 Hz, stereo  # Per player
```

### Whisper
```python
MODEL = 'medium'     # 1.5GB, ottimo italiano
LANGUAGE = 'it'      # Forza italiano
WORD_TIMESTAMPS = True  # Timestamp per parola
```

### Gap Detection
```python
MIN_GAP_SECONDS = 5.0  # Soglia minima per INSTRUMENTAL
```

---

## 🐛 Troubleshooting

### Demucs: Errore torchcodec
**Soluzione**: `quick_demucs.py` usa `soundfile` + `scipy` invece di `torchaudio`

### Whisper: Coverage < 50%
**Causa**: Audio YouTube con credits/sottotitoli invece della canzone
**Soluzione**: Scarica diverso video YouTube

### DP: Match rate basso
**Causa**: Testo lyrics non corrispondente
**Soluzione**: Verifica che il testo sia corretto e completo

### Player: File non si apre
**Causa**: Formato KTW non ZIP
**Soluzione**: Usa `test_uomo_ragno_completo.py` che esporta ZIP correttamente

---

## 📊 Performance

| Fase | Tempo Medio | GPU | CPU |
|------|------------|-----|-----|
| Download YouTube | 30s | - | ✓ |
| Demucs Separation | 2 min | ✓ (10x faster) | ✓ |
| Whisper Transcription | 3-4 min | ✓ (5x faster) | ✓ |
| DP Alignment | <1s | - | ✓ |
| Gap Detection | <1s | - | ✓ |
| **TOTALE** | **6-8 min** | - | - |

---

## 📝 TODO Future

- [ ] GPU acceleration per Demucs (CUDA)
- [ ] Whisper LARGE per precisione 95%+
- [ ] Batch processing multipli file
- [ ] Export formati alternativi (LRC, ASS)
- [ ] Editor lyrics integrato nella GUI
- [ ] Libreria karaoke con ricerca/filtri

---

## 📄 Licenza

MIT License - Vedi file LICENSE

---

## 👥 Crediti

- **Demucs**: Meta AI (facebook/demucs)
- **Whisper**: OpenAI (openai/whisper)
- **Flet**: Flet.dev (GUI framework)
- **DP Algorithm**: Needleman-Wunsch adaptation

---

## 💡 Tips & Best Practices

### Qualità Audio
- ✅ YouTube 1080p video (audio migliore)
- ✅ MP3 320kbps o lossless
- ❌ Evitare live/acoustic (troppi rumori)

### Testo Lyrics
- ✅ Una riga per verso
- ✅ Punteggiatura originale
- ✅ Verifica con ascolto audio
- ❌ Non aggiungere [Chorus], [Verse] etc.

### Output Ottimale
- ✅ Canzoni 3-5 minuti (ideale)
- ✅ Voce chiara e separata
- ✅ Italiano standard (no dialetti forti)
- ❌ Evitare rap velocissimo (Whisper struggle)

---

**Buon Karaoke! 🎤**
