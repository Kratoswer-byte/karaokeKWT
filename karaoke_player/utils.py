"""
Utility functions per il karaoke player
"""

import os
import re
import shutil
from typing import List, Dict
from pydub import AudioSegment

# Configura percorso ffmpeg/ffprobe per pydub
ffmpeg_path = shutil.which('ffmpeg')
if ffmpeg_path:
    ffmpeg_dir = os.path.dirname(ffmpeg_path)
    AudioSegment.converter = os.path.join(ffmpeg_dir, 'ffmpeg.exe')
    AudioSegment.ffprobe = os.path.join(ffmpeg_dir, 'ffprobe.exe')
else:
    # Prova percorsi comuni
    possible_paths = [
        os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Links"),
        r"C:\ProgramData\chocolatey\bin",
        r"C:\ffmpeg\bin"
    ]
    for path in possible_paths:
        if os.path.exists(os.path.join(path, 'ffmpeg.exe')):
            AudioSegment.converter = os.path.join(path, 'ffmpeg.exe')
            AudioSegment.ffprobe = os.path.join(path, 'ffprobe.exe')
            break


def split_vocals(audio_path: str, output_path: str, use_demucs: bool = True) -> str:
    """
    Separa la voce dalla base musicale usando Demucs (moderno, Python 3.13 compatibile)
    
    Args:
        audio_path: Percorso audio originale
        output_path: Percorso output per base strumentale
        use_demucs: Se True usa Demucs, altrimenti copia originale
        
    Returns:
        str: Percorso al file output
    """
    if not use_demucs:
        print("⚠ Separazione vocale disabilitata, uso audio originale")
        if audio_path != output_path:
            import shutil
            shutil.copy(audio_path, output_path)
        return output_path
    
    try:
        import torch
        from demucs.pretrained import get_model
        from demucs.apply import apply_model
        import torchaudio
        
        print("🎵 Separazione vocale con Demucs (AI di Facebook Research)...")
        print("  (Prima esecuzione: download modello ~300MB, poi più veloce)")
        
        # Carica modello pre-addestrato (htdemucs è il migliore)
        model = get_model('htdemucs')
        model.eval()
        
        # Carica audio
        waveform, sample_rate = torchaudio.load(audio_path)
        
        # Applica separazione
        with torch.no_grad():
            sources = apply_model(model, waveform[None], device='cpu')[0]
        
        # sources: [drums, bass, other, vocals]
        # Prendiamo tutto tranne vocals (indice 3)
        instrumental = sources[0] + sources[1] + sources[2]  # drums + bass + other
        
        # Salva come file temporaneo WAV
        import tempfile
        temp_wav = tempfile.NamedTemporaryFile(suffix='.wav', delete=False).name
        torchaudio.save(temp_wav, instrumental.unsqueeze(0), sample_rate)
        
        # Converti in MP3
        audio = AudioSegment.from_wav(temp_wav)
        audio.export(output_path, format='mp3', bitrate='192k')
        
        # Rimuovi temp
        os.remove(temp_wav)
        
        print("✓ Separazione vocale completata con Demucs!")
        return output_path
            
    except ImportError as e:
        print(f"⚠ Demucs import error: {e}")
        print("  Installa con: pip install demucs torch torchaudio")
        print("  Uso audio originale senza separazione")
        import shutil
        shutil.copy(audio_path, output_path)
        return output_path
    except Exception as e:
        print(f"⚠ Errore separazione vocale: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        print("  Uso audio originale")
        import shutil
        shutil.copy(audio_path, output_path)
        return output_path


def sync_lyrics_with_audio(
    audio_path: str,
    lyrics_text: str,
    method: str = 'whisper',
    progress_callback = None
) -> List[Dict]:
    """
    Sincronizza testo con audio usando Whisper (AI di OpenAI) o metodi alternativi
    
    Args:
        audio_path: Percorso al file audio
        lyrics_text: Testo da sincronizzare (una riga per frase), oppure None per estrazione automatica
        method: Metodo di sincronizzazione ('whisper', 'uniform', 'manual')
        progress_callback: Funzione callback per progresso (riceve percent, status)
        
    Returns:
        List[Dict]: Lista di dict con 'time' e 'text'
    """
    # Se lyrics_text è None, estrazione automatica completa con Whisper
    if lyrics_text is None:
        lines = None
    else:
        # PREPROCESSA il testo: rimuove tag [Ritornello] e unisce righe corte
        print("  → Preprocessamento testo...")
        cleaned_text = preprocess_lyrics_text(lyrics_text)
        lines = [line.strip() for line in cleaned_text.split('\n') if line.strip()]
        print(f"  → {len(lines)} righe pronte per sincronizzazione")
    
    if method == 'whisper':
        try:
            import whisper
            
            print("🎵 Sincronizzazione con Whisper AI (riconoscimento vocale)...")
            print("  (Prima esecuzione: download modello, poi più veloce)")
            
            # Aggiungi FFmpeg al PATH del processo corrente per Whisper
            ffmpeg_exe = shutil.which('ffmpeg')
            if not ffmpeg_exe:
                # Prova percorsi comuni
                possible_paths = [
                    os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Links"),
                    r"C:\ProgramData\chocolatey\bin",
                    r"C:\ffmpeg\bin"
                ]
                for path in possible_paths:
                    if os.path.exists(os.path.join(path, 'ffmpeg.exe')):
                        ffmpeg_exe = os.path.join(path, 'ffmpeg.exe')
                        break
            
            if ffmpeg_exe:
                ffmpeg_dir = os.path.dirname(ffmpeg_exe)
                if ffmpeg_dir not in os.environ.get('PATH', ''):
                    os.environ['PATH'] = ffmpeg_dir + os.pathsep + os.environ.get('PATH', '')
                    print(f"  → FFmpeg aggiunto al PATH: {ffmpeg_dir}")
            
            # Verifica che il file esista
            if not os.path.exists(audio_path):
                raise FileNotFoundError(f"File audio non trovato: {audio_path}")
            
            # Converti path corto DOS in path lungo (evita problemi con FRANCE~1)
            audio_path = os.path.abspath(audio_path)
            if os.name == 'nt':  # Windows
                try:
                    import ctypes
                    buffer = ctypes.create_unicode_buffer(260)
                    get_long_path = ctypes.windll.kernel32.GetLongPathNameW
                    if get_long_path(audio_path, buffer, 260):
                        audio_path = buffer.value
                except:
                    pass  # Usa il path originale se fallisce
            
            print(f"  → File audio: {audio_path} ({os.path.getsize(audio_path)} bytes)")
            
            # Carica modello Whisper - SCEGLI TRA VELOCITÀ E PRECISIONE
            # Options: tiny (39M), base (74M), small (244M), medium (769M), large (1550M)
            # Consiglio: medium per italiano (buon compromesso)
            whisper_model = os.environ.get('WHISPER_MODEL', 'medium')  # Configura via env var
            
            if progress_callback:
                progress_callback(35, f"📦 Caricamento modello Whisper {whisper_model.upper()}...")
            print(f"  → Caricamento modello Whisper {whisper_model.upper()}...")
            print(f"  ⚡ Tempo stimato: {'30-45s' if whisper_model in ['tiny', 'base'] else '60-90s' if whisper_model in ['small', 'medium'] else '120-180s'}")
            model = whisper.load_model(whisper_model)
            print("  ✓ Modello caricato")
            
            # Trascrivi audio con timestamp per parola/segmento
            if progress_callback:
                progress_callback(45, "🎤 Trascrizione audio PRECISA (30-45 secondi)...")
            print("  → Trascrizione PRECISA in corso (riconosce TUTTE le parole)...")
            
            # Ottimizzazione CPU per PRECISIONE
            import torch
            # Usa TUTTI i core disponibili
            num_cores = os.cpu_count() or 8
            torch.set_num_threads(num_cores)
            print(f"  → Usando {num_cores} thread CPU")
            
            # Initial prompt per guidare Whisper (MIGLIORA precisione italiana)
            initial_prompt = "Canzone italiana con testo musicale. Parole comuni: amore, cuore, io, tu, te, mi, ti, ed, e, a, il, la, che, per, con, di, da, si, se, ma, su, in."
            
            result = model.transcribe(
                audio_path,
                word_timestamps=True,
                language='it',
                verbose=False,
                initial_prompt=initial_prompt,
                # Parametri BILANCIATI per PRECISIONE + VELOCITÀ ACCETTABILE
                fp16=False,  # FP32 su CPU (più stabile)
                beam_size=3,  # Beam search per più accuratezza (compromesso)
                best_of=3,    # 3 tentativi per migliore risultato
                temperature=0.0,  # Deterministico
                compression_ratio_threshold=2.4,
                logprob_threshold=-1.0,
                no_speech_threshold=0.5,  # Abbassato per catturare più parole
                condition_on_previous_text=True,  # Mantiene contesto
                patience=1.0
            )
            
            # Se lines è None, usa i segmenti di Whisper direttamente (estrazione automatica completa)
            if lines is None:
                if progress_callback:
                    progress_callback(70, "✅ Trascrizione completata!")
                print("  → Estrazione automatica con timing PAROLA-PER-PAROLA")
                lyrics = []
                for segment in result.get('segments', []):
                    # Estrai timing word-by-word per questa riga
                    words_timing = []
                    if 'words' in segment:
                        for word_info in segment.get('words', []):
                            words_timing.append({
                                'word': word_info['word'].strip(),
                                'start': round(word_info['start'], 2),
                                'end': round(word_info['end'], 2)
                            })
                    
                    lyrics.append({
                        'time': round(segment['start'], 2),
                        'text': segment['text'].strip(),
                        'words': words_timing  # ← NUOVO: timing parola-per-parola
                    })
                if progress_callback:
                    progress_callback(80, f"📝 {len(lyrics)} righe estratte")
                print(f"✓ Estratte {len(lyrics)} righe con timing word-by-word!")
                
                # Salva lyrics grezze per editor (se necessario)
                if not hasattr(sync_lyrics_with_audio, '_last_whisper_result'):
                    sync_lyrics_with_audio._last_whisper_result = lyrics
                
                return lyrics
            
            # Altrimenti, mappa le righe fornite alle parole riconosciute
            # Estrai parole con timestamp COMPLETI (start + end)
            words_with_time = []
            for segment in result.get('segments', []):
                for word_info in segment.get('words', []):
                    words_with_time.append({
                        'word': word_info['word'].strip().lower(),
                        'start': round(word_info['start'], 2),
                        'end': round(word_info['end'], 2)
                    })
            
            print(f"  → Whisper ha riconosciuto {len(words_with_time)} parole")
            print(f"  → Matching intelligente con il tuo testo...")
            
            # MATCHING INTELLIGENTE: cerca similarità tra parole
            from difflib import SequenceMatcher
            
            def similarity(a, b):
                """Calcola similarità tra due parole (0-1)"""
                return SequenceMatcher(None, a.lower(), b.lower()).ratio()
            
            def find_best_match(target_word, whisper_words, start_index, expected_time=None, max_lookahead=50):
                """
                MATCHING SEQUENZIALE STRETTO - Evita salti temporali eccessivi
                - Lookahead RIDOTTO: 50 parole (era 100)
                - Penalità FORTE per salti temporali > 3 secondi
                - Match SEQUENZIALE per mantenere continuità
                - Match parziale per parole simili
                """
                best_match = None
                best_score = 0.0
                best_index = start_index
                
                end = min(start_index + max_lookahead, len(whisper_words))
                candidates = []
                
                # Fase 1: Cerca nel range lookahead ESTESO (100 parole)
                for i in range(start_index, end):
                    # Match esatto o simile
                    score = similarity(target_word, whisper_words[i]['word'])
                    
                    # NUOVO: SEMPRE prova match parziale per parole lunghe (boost per substring)
                    # Es: "accarezzava" (target) vs "carezza," (whisper) → BOOST!
                    if len(target_word) > 5:
                        # Rimuovi punteggiatura da entrambe!
                        whisper_w = whisper_words[i]['word'].strip('.,!?;:"\' ').lower()
                        target_w = target_word.strip('.,!?;:"\' ').lower()
                        
                        # Se una contiene l'altra, BONUS!
                        if len(whisper_w) >= 4:
                            if whisper_w in target_w:
                                # whisper sottostringa di target: "carezza" in "accarezzava"
                                score = max(score, 0.9)  # BOOST!
                            elif target_w in whisper_w:
                                # target sottostringa di whisper: meno comune ma OK
                                score = max(score, 0.85)
                            elif target_w.startswith(whisper_w[:4]) or target_w.endswith(whisper_w[-4:]):
                                # Stesso prefisso/suffisso
                                score = max(score, 0.7)
                    
                    if score >= 0.4:  # ABBASSATO da 0.6 → più flessibile!
                        candidates.append({
                            'match': whisper_words[i],
                            'index': i,
                            'score': score,
                            'time': whisper_words[i]['start']
                        })
                
                # Fase 2: Se non trovato E abbiamo expected_time, cerca in range ESTESO ±30s
                if not candidates and end < len(whisper_words) and expected_time is not None:
                    # LIMITE ESTESO: ±30 secondi (prima era ±20s)
                    for i in range(end, len(whisper_words)):
                        whisper_time = whisper_words[i]['start']
                        time_distance = abs(whisper_time - expected_time)
                        
                        # STOP se siamo troppo oltre (>30s)
                        if whisper_time > expected_time + 30:
                            break
                        
                        # Cerca nel range ±30s con soglia BASSA
                        if time_distance <= 30:
                            score = similarity(target_word, whisper_words[i]['word'])
                            # ABBASSATO da 0.5 → 0.35 per catturare più match
                            if score >= 0.35:
                                candidates.append({
                                    'match': whisper_words[i],
                                    'index': i,
                                    'score': score,
                                    'time': whisper_time
                                })
                
                # Fase 3: ULTIMO TENTATIVO - cerca OVUNQUE con soglia minima
                if not candidates and start_index < len(whisper_words):
                    for i in range(start_index, len(whisper_words)):
                        score = similarity(target_word, whisper_words[i]['word'])
                        if score >= 0.3:  # SOGLIA MINIMA per match estremi
                            candidates.append({
                                'match': whisper_words[i],
                                'index': i,
                                'score': score,
                                'time': whisper_words[i]['start']
                            })
                            # Ferma alla prima parola che passa la soglia minima
                            if score >= 0.5:  # Se trovato match decente, fermati
                                break
                
                if candidates:
                    # Penalizza FORTEMENTE candidati lontani (SEQUENZIALITÀ STRETTA)
                    if expected_time is not None:
                        for c in candidates:
                            time_distance = abs(c['time'] - expected_time)
                            # PENALITÀ MOLTO PIÙ AGGRESSIVE per evitare salti
                            if time_distance > 10:
                                c['score'] = c['score'] * 0.01  # Praticamente elimina salti >10s
                            elif time_distance > 5:
                                c['score'] = c['score'] * 0.1   # Forte penalità >5s
                            elif time_distance > 3:
                                c['score'] = c['score'] * 0.3   # Penalità media >3s
                            elif time_distance > 1:
                                c['score'] = c['score'] * 0.7   # Penalità leggera >1s
                            else:
                                # BONUS FORTE per match VICINI (<=1s)
                                c['score'] = c['score'] * (1.5 + (1 - time_distance))
                    
                    best_candidate = max(candidates, key=lambda x: x['score'])
                    
                    # RIFIUTA candidati con score troppo basso dopo penalità
                    if best_candidate['score'] < 0.2:
                        return None, start_index
                    
                    return best_candidate['match'], best_candidate['index'] + 1
                else:
                    # Se proprio non troviamo NULLA, ritorna None
                    return None, start_index
            
            # Mappa le righe di testo alle parole riconosciute CON MATCHING INTELLIGENTE E CONTESTUALE
            lyrics = []
            whisper_index = 0
            total_lines = len(lines)
            
            for line_num, line in enumerate(lines):
                # Aggiorna progressione: da 70% a 95% durante il matching
                if progress_callback:
                    progress_percent = 70 + int((line_num / total_lines) * 25)
                    progress_callback(progress_percent, f"🔄 Mapping riga {line_num + 1}/{total_lines}...")
                
                line_words = line.split()
                words_timing = []
                
                print(f"  → Riga {line_num + 1}/{total_lines}: '{line}' ({len(line_words)} parole)")
                
                for word_idx, word in enumerate(line_words):
                    if whisper_index >= len(words_with_time):
                        print(f"    ⚠ Finite le parole di Whisper, uso stima per '{word}'")
                        # Stima basata sull'ultima parola conosciuta - FORMATO SEMPLIFICATO
                        if words_timing:
                            last_word = words_timing[-1]
                            last_end = last_word['end'] if 'end' in last_word else 0.0
                            word_data = {
                                'word': word,
                                'start': round(last_end + 0.2, 2),
                                'end': round(last_end + 0.7, 2),
                                'whisper_index': None
                            }
                            words_timing.append(word_data)
                        break
                    
                    # Calcola tempo previsto basato sul contesto - FORMATO SEMPLIFICATO
                    expected_time = None
                    if words_timing:
                        # Prendi l'end dell'ultima parola
                        last_word = words_timing[-1]
                        if 'end' in last_word:
                            expected_time = last_word['end'] + 0.5
                    elif lyrics:
                        expected_time = lyrics[-1]['time'] + 2.0
                    
                    # Trova il match migliore partendo dalla posizione corrente (sequenziale!)
                    match, new_index = find_best_match(word, words_with_time, whisper_index, expected_time)
                    
                    if match:
                        # NUOVO SISTEMA: UN match = UNA occorrenza specifica con ID univoco
                        # Questo mantiene la CONTINUITÀ SEQUENZIALE del testo con Whisper
                        word_data = {
                            'word': word,
                            'start': match['start'],
                            'end': match['end'],
                            'whisper_index': new_index - 1  # ID univoco = posizione in whisper_words
                        }
                        
                        print(f"    ✓ '{word}' @ {match['start']:.1f}s (whisper #{new_index - 1})")
                        
                        words_timing.append(word_data)
                        whisper_index = new_index
                    else:
                        # Nessun match trovato - usa stima MA NON incrementare whisper_index!
                        # La prossima parola del testo riproverà dalla stessa posizione Whisper
                        print(f"    ⚠ '{word}' non trovato, uso stima (NON salto parole Whisper)")
                        if words_timing and expected_time:
                            word_data = {
                                'word': word,
                                'start': expected_time,
                                'end': expected_time + 0.5,
                                'whisper_index': None  # Nessun match Whisper
                            }
                            words_timing.append(word_data)
                        # NON incrementare whisper_index → lascia Whisper alla stessa posizione!
                
                if words_timing:
                    # Estrai il timing di inizio della prima parola - FORMATO SEMPLIFICATO
                    first_word = words_timing[0]
                    line_start_time = first_word['start'] if 'start' in first_word else 0.0
                    
                    lyrics.append({
                        'time': line_start_time,
                        'text': line,
                        'words': words_timing
                    })
                    print(f"    → Riga mappata: {len(words_timing)} parole, inizio @ {line_start_time}s")
                else:
                    # Fallback: stima basata su riga precedente
                    if lyrics:
                        last_time = lyrics[-1]['time'] + 3.0
                    else:
                        last_time = 0.0
                    lyrics.append({
                        'time': round(last_time, 2),
                        'text': line,
                        'words': []
                    })
                    print(f"    ⚠ Nessuna parola mappata, stima @ {last_time}s")
            
            # Callback finale
            if progress_callback:
                progress_callback(95, "✅ Mapping completato, finalizzazione...")
            
            # LOG FINALE: Mostra tutte le righe con timing
            print("\n" + "="*80)
            print("📊 RIEPILOGO SINCRONIZZAZIONE SEQUENZIALE:")
            print("="*80)
            
            # Conta parole mappate vs stimate
            mapped_words = 0
            estimated_words = 0
            for lyric in lyrics:
                if 'words' in lyric and lyric['words']:
                    for w in lyric['words']:
                        if w.get('whisper_index') is not None:
                            mapped_words += 1
                        else:
                            estimated_words += 1
            
            print(f"📊 Statistiche:")
            print(f"   • Righe totali: {len(lyrics)}")
            print(f"   • Parole mappate (da Whisper): {mapped_words}")
            print(f"   • Parole stimate: {estimated_words}")
            print(f"   • Precisione: {(mapped_words/(mapped_words+estimated_words)*100) if mapped_words+estimated_words > 0 else 0:.1f}%")
            
            for i, lyric in enumerate(lyrics):
                print(f"\n🎵 Riga {i+1} @ {lyric['time']}s:")
                print(f"   Testo: '{lyric['text']}'")
                if 'words' in lyric and lyric['words']:
                    print(f"   Parole ({len(lyric['words'])}):")
                    for w in lyric['words']:
                        if 'start' in w and 'end' in w:
                            duration = round(w['end'] - w['start'], 2)
                            whisper_id = f" [W#{w['whisper_index']}]" if w.get('whisper_index') is not None else " [STIMA]"
                            print(f"     • '{w['word']}': {w['start']}s → {w['end']}s (durata: {duration}s){whisper_id}")
                        else:
                            print(f"     ⚠ '{w['word']}': formato non valido")
                else:
                    print(f"   ⚠ Nessuna parola con timing!")
            print("="*80 + "\n")
            
            if progress_callback:
                progress_callback(100, "✅ Completato!")
            
            print("✓ Sincronizzazione SEQUENZIALE completata!")
            print(f"   {mapped_words}/{mapped_words+estimated_words} parole mappate con continuità!")
            return lyrics
                    
        except ImportError:
            print("⚠ Whisper non installato. Installa con: pip install openai-whisper")
            print("  Uso distribuzione uniforme")
            return sync_lyrics_uniform(audio_path, lines)
        except Exception as e:
            print(f"⚠ Errore sincronizzazione Whisper: {e}")
            print("  Uso distribuzione uniforme")
            return sync_lyrics_uniform(audio_path, lines)
    
    elif method == 'uniform':
        return sync_lyrics_uniform(audio_path, lines)
    
    else:
        # Manual: ritorna con timestamp placeholder
        return [{'time': i * 5.0, 'text': line} for i, line in enumerate(lines)]


def get_audio_duration(audio_path: str) -> float:
    """Ottieni durata audio usando pydub"""
    try:
        audio = AudioSegment.from_file(audio_path)
        return len(audio) / 1000.0
    except Exception as e:
        print(f"⚠ Errore lettura durata: {e}")
        # Fallback: usa os.path.getsize per stimare
        try:
            file_size = os.path.getsize(audio_path)
            # Stima: ~1MB = ~60 secondi per MP3 a 128kbps
            return (file_size / (1024 * 1024)) * 60
        except:
            return 180.0  # Default 3 minuti

def sync_lyrics_uniform(audio_path: str, lines: List[str]) -> List[Dict]:
    """
    Distribuisce uniformemente le righe lungo la durata dell'audio
    
    Args:
        audio_path: Percorso al file audio
        lines: Lista di righe di testo
        
    Returns:
        List[Dict]: Lyrics con timestamp uniformi
    """
    if not lines or len(lines) == 0:
        return []
    
    duration = get_audio_duration(audio_path)
    
    interval = duration / len(lines)
    
    lyrics = []
    for i, line in enumerate(lines):
        lyrics.append({
            'time': round(i * interval, 2),
            'text': line
        })
    
    return lyrics


def parse_lyrics_with_timestamps(lyrics_text: str) -> List[Dict]:
    """
    Parsifica testo con timestamp in formato [mm:ss.ms] o [ss.ms]
    
    Esempio:
        [00:12.50] Prima riga
        [00:15.20] Seconda riga
    
    Args:
        lyrics_text: Testo con timestamp
        
    Returns:
        List[Dict]: Lyrics parsificati
    """
    lyrics = []
    
    # Pattern per timestamp [mm:ss.ms] o [ss.ms]
    pattern = r'\[(\d+):(\d+\.\d+)\](.+)|^\[(\d+\.\d+)\](.+)'
    
    for line in lyrics_text.split('\n'):
        line = line.strip()
        if not line:
            continue
        
        match = re.match(pattern, line)
        if match:
            if match.group(1):  # Formato [mm:ss.ms]
                minutes = int(match.group(1))
                seconds = float(match.group(2))
                text = match.group(3).strip()
                time = minutes * 60 + seconds
            else:  # Formato [ss.ms]
                time = float(match.group(4))
                text = match.group(5).strip()
            
            lyrics.append({
                'time': round(time, 2),
                'text': text
            })
    
    return lyrics


def download_youtube_audio(url: str, output_path: str) -> str:
    """
    Scarica audio da YouTube
    
    Args:
        url: URL YouTube
        output_path: Percorso output
        
    Returns:
        str: Percorso al file scaricato
    """
    try:
        import yt_dlp
        import shutil
        
        # Trova FFmpeg nel PATH o in percorsi comuni Windows
        ffmpeg_path = shutil.which('ffmpeg')
        ffmpeg_location = None
        
        if ffmpeg_path:
            # Estrai la directory
            ffmpeg_location = os.path.dirname(ffmpeg_path)
            print(f"✓ FFmpeg trovato: {ffmpeg_location}")
        else:
            # Cerca in percorsi comuni Windows
            possible_paths = [
                os.path.expanduser(r"~\AppData\Local\Microsoft\WinGet\Links"),
                r"C:\ProgramData\chocolatey\bin",
                r"C:\ffmpeg\bin",
                r"C:\Program Files\ffmpeg\bin"
            ]
            for path in possible_paths:
                if os.path.exists(os.path.join(path, 'ffmpeg.exe')):
                    ffmpeg_location = path
                    print(f"✓ FFmpeg trovato in: {path}")
                    break
            
            if not ffmpeg_location:
                print("⚠️ FFmpeg non trovato, yt-dlp cercherà automaticamente")
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'outtmpl': output_path.replace('.mp3', ''),
            'quiet': False,
        }
        
        # Aggiungi percorso FFmpeg se trovato
        if ffmpeg_location:
            ydl_opts['ffmpeg_location'] = ffmpeg_location
        
        print(f"📥 Download da YouTube: {url}")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        print("✓ Download completato")
        return output_path
        
    except ImportError:
        raise ImportError("yt-dlp non installato. Usa: pip install yt-dlp")
    except Exception as e:
        raise Exception(f"Errore download YouTube: {e}")


def read_midi_lyrics(midi_path: str) -> List[str]:
    """
    Legge lyrics da file MIDI karaoke (.kar)
    
    Args:
        midi_path: Percorso al file MIDI
        
    Returns:
        List[str]: Lista di righe di testo
    """
    try:
        import mido
        
        mid = mido.MidiFile(midi_path)
        lyrics = []
        current_line = []
        
        for track in mid.tracks:
            for msg in track:
                if msg.type == 'lyrics':
                    text = msg.text.strip()
                    if text.startswith('/') or text.startswith('\\'):
                        # Nuovo paragrafo o riga
                        if current_line:
                            lyrics.append(' '.join(current_line))
                            current_line = []
                        if len(text) > 1:
                            current_line.append(text[1:])
                    else:
                        current_line.append(text)
        
        # Aggiungi ultima riga
        if current_line:
            lyrics.append(' '.join(current_line))
        
        return lyrics
        
    except ImportError:
        raise ImportError("mido non installato. Usa: pip install mido")
    except Exception as e:
        raise Exception(f"Errore lettura MIDI: {e}")


def format_time(seconds: float) -> str:
    """
    Formatta secondi in mm:ss
    
    Args:
        seconds: Secondi
        
    Returns:
        str: Tempo formattato
    """
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins:02d}:{secs:02d}"


def preprocess_lyrics_text(text: str) -> str:
    """
    Preprocessa testo lyrics prima della sincronizzazione:
    1. Rimuove tag strutturali tra parentesi quadre [Ritornello], [Chorus], [Verse], ecc.
    2. Unisce righe troppo corte (< 10 caratteri) alla riga successiva
    
    Args:
        text: Testo grezzo inserito dall'utente
    
    Returns:
        str: Testo pulito pronto per sincronizzazione
    """
    if not text:
        return text
    
    # Split in righe
    lines = text.split('\n')
    processed_lines = []
    
    # Pattern per tag strutturali (case-insensitive)
    structure_pattern = re.compile(
        r'^\s*\[(Ritornello|Coro|Chorus|Verse|Strofa|Bridge|Intro|Outro|Pre-?Chorus|Interlude|Solo|'
        r'Verse \d+|Strofa \d+|x\d+|ripeti|repeat)\]\s*$',
        re.IGNORECASE
    )
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # Salta righe vuote
        if not line:
            i += 1
            continue
        
        # Salta tag strutturali
        if structure_pattern.match(line):
            print(f"  ⏩ Saltato tag strutturale: {line}")
            i += 1
            continue
        
        # Se riga è troppo corta (< 10 caratteri), unisci con la prossima
        if len(line) < 10 and i + 1 < len(lines):
            # Trova la prossima riga valida (non vuota, non tag)
            j = i + 1
            while j < len(lines):
                next_line = lines[j].strip()
                if next_line and not structure_pattern.match(next_line):
                    # Unisci le due righe
                    merged = f"{line} {next_line}"
                    print(f"  🔗 Unito righe corte: '{line}' + '{next_line}' → '{merged}'")
                    processed_lines.append(merged)
                    i = j + 1
                    break
                j += 1
            else:
                # Nessuna riga valida trovata dopo, aggiungi comunque
                processed_lines.append(line)
                i += 1
        else:
            # Riga normale, aggiungi
            processed_lines.append(line)
            i += 1
    
    result = '\n'.join(processed_lines)
    print(f"  ✓ Preprocessamento completato: {len(lines)} → {len(processed_lines)} righe")
    return result
