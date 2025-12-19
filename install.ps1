# Script di installazione completa per Windows
# Esegui come: .\install.ps1

Write-Host "╔══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║                                                          ║" -ForegroundColor Cyan
Write-Host "║         🎤 KARAOKE PLAYER - INSTALLAZIONE 🎤            ║" -ForegroundColor Cyan
Write-Host "║                                                          ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# 1. Verifica Python
Write-Host "📋 Verifica Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python trovato: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python non trovato!" -ForegroundColor Red
    Write-Host "  Installa Python 3.8+ da: https://www.python.org/downloads/" -ForegroundColor Red
    exit 1
}

# 2. Verifica FFmpeg
Write-Host "`n📋 Verifica FFmpeg..." -ForegroundColor Yellow
try {
    $ffmpegVersion = ffmpeg -version 2>&1 | Select-Object -First 1
    Write-Host "✓ FFmpeg trovato: $ffmpegVersion" -ForegroundColor Green
} catch {
    Write-Host "⚠ FFmpeg non trovato!" -ForegroundColor Yellow
    Write-Host "  FFmpeg è richiesto per l'audio processing." -ForegroundColor Yellow
    Write-Host "  Installare ora con winget? (s/n): " -NoNewline -ForegroundColor Yellow
    
    $risposta = Read-Host
    if ($risposta -eq 's' -or $risposta -eq 'S') {
        Write-Host "  Installazione FFmpeg in corso..." -ForegroundColor Yellow
        try {
            winget install ffmpeg
            Write-Host "✓ FFmpeg installato!" -ForegroundColor Green
        } catch {
            Write-Host "✗ Errore installazione FFmpeg" -ForegroundColor Red
            Write-Host "  Installa manualmente da: https://ffmpeg.org/download.html" -ForegroundColor Red
        }
    } else {
        Write-Host "  ⚠ Continuo senza FFmpeg (alcune funzioni non saranno disponibili)" -ForegroundColor Yellow
    }
}

# 3. Crea ambiente virtuale
Write-Host "`n📦 Creazione ambiente virtuale..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "  ⚠ Ambiente virtuale già esistente, lo rimuovo..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force "venv"
}

python -m venv venv
Write-Host "✓ Ambiente virtuale creato" -ForegroundColor Green

# 4. Attiva ambiente virtuale
Write-Host "`n🔧 Attivazione ambiente virtuale..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"
Write-Host "✓ Ambiente virtuale attivato" -ForegroundColor Green

# 5. Aggiorna pip
Write-Host "`n📦 Aggiornamento pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip | Out-Null
Write-Host "✓ pip aggiornato" -ForegroundColor Green

# 6. Installa dipendenze
Write-Host "`n📦 Installazione dipendenze..." -ForegroundColor Yellow
Write-Host "  (Questo potrebbe richiedere alcuni minuti...)" -ForegroundColor Gray

# Installa dipendenze base
pip install pygame mido pydub requests yt-dlp | Out-Null

# Prova a installare Spleeter
Write-Host "`n📦 Installazione Spleeter (opzionale)..." -ForegroundColor Yellow
try {
    pip install spleeter 2>$null | Out-Null
    Write-Host "✓ Spleeter installato" -ForegroundColor Green
} catch {
    Write-Host "⚠ Spleeter non installato (opzionale)" -ForegroundColor Yellow
}

# Prova a installare Aeneas
Write-Host "`n📦 Installazione Aeneas (opzionale)..." -ForegroundColor Yellow
try {
    pip install aeneas 2>$null | Out-Null
    Write-Host "✓ Aeneas installato" -ForegroundColor Green
} catch {
    Write-Host "⚠ Aeneas non installato (opzionale)" -ForegroundColor Yellow
}

Write-Host "✓ Dipendenze installate" -ForegroundColor Green

# 7. Test veloce
Write-Host "`n🧪 Test installazione..." -ForegroundColor Yellow
try {
    python -c "import pygame; import mido; import pydub; print('OK')" | Out-Null
    Write-Host "✓ Test superato!" -ForegroundColor Green
} catch {
    Write-Host "✗ Test fallito" -ForegroundColor Red
    Write-Host "  Verifica manualmente l'installazione" -ForegroundColor Red
}

# 8. Completa
Write-Host "`n╔══════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║                                                          ║" -ForegroundColor Green
Write-Host "║              ✓ INSTALLAZIONE COMPLETATA! ✓              ║" -ForegroundColor Green
Write-Host "║                                                          ║" -ForegroundColor Green
Write-Host "╚══════════════════════════════════════════════════════════╝" -ForegroundColor Green

Write-Host "`n📚 Prossimi passi:" -ForegroundColor Cyan
Write-Host "  1. Attiva ambiente virtuale:" -ForegroundColor White
Write-Host "     .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host ""
Write-Host "  2. Esegui test veloce:" -ForegroundColor White
Write-Host "     python test.py" -ForegroundColor Gray
Write-Host ""
Write-Host "  3. Oppure esplora gli esempi:" -ForegroundColor White
Write-Host "     python examples.py" -ForegroundColor Gray
Write-Host ""
Write-Host "  4. Leggi la guida rapida:" -ForegroundColor White
Write-Host "     type QUICKSTART.md" -ForegroundColor Gray
Write-Host ""
Write-Host "🎤 Buon divertimento con Karaoke Player!" -ForegroundColor Magenta
Write-Host ""
