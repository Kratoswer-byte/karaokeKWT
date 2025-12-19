"""
Player grafico per file .ktw con supporto temi
"""

import pygame
import os
import tempfile
import time
from typing import Dict, List, Optional
from .ktw_manager import read_ktw, extract_audio_to_temp
from .themes import get_theme, get_gradient_color, apply_animation_effect


class KaraokePlayer:
    """
    Player karaoke con interfaccia grafica Pygame
    """
    
    def __init__(self, width: int = 1280, height: int = 720):
        """
        Inizializza il player
        
        Args:
            width: Larghezza finestra
            height: Altezza finestra
        """
        pygame.init()
        pygame.mixer.init()
        
        self.width = width
        self.height = height
        self.screen = None
        self.clock = pygame.time.Clock()
        self.font = None
        self.title_font = None
        
        self.audio_data = None
        self.lyrics = []
        self.meta = {}
        self.theme = {}
        self.temp_audio_file = None
        
        self.playing = False
        self.paused = False
        self.start_time = 0
        self.pause_time = 0
        self.current_position = 0
        self.volume = 0.7
        
        # NUOVO: Sistema a 3 righe con animazione FLUIDA e CONTINUA
        self.last_lyric_index = -1  # Traccia cambio riga
        
    def load_ktw(self, ktw_path: str) -> None:
        """
        Carica un file .ktw
        
        Args:
            ktw_path: Percorso al file .ktw
        """
        print(f"📂 Caricamento {ktw_path}...")
        
        # Leggi contenuti .ktw
        self.audio_data, self.lyrics, self.meta = read_ktw(ktw_path)
        
        # VALIDA E CORREGGI timing word-by-word (Whisper a volte sbaglia)
        self._validate_and_fix_word_timings()
        
        # Estrai audio in file temporaneo
        self.temp_audio_file = extract_audio_to_temp(ktw_path)
        
        # Calcola durata totale dal meta o dall'ultima riga
        if self.lyrics:
            last_lyric_time = self.lyrics[-1]['time']
            self.duration = self.meta.get('duration', last_lyric_time + 10)
        else:
            self.duration = self.meta.get('duration', 180)
        
        print(f"✓ Caricato: {self.meta.get('title', 'Unknown')}")
        print(f"  Artista: {self.meta.get('artist', 'Unknown')}")
        print(f"  Righe lyrics: {len(self.lyrics)}")
        print(f"  Durata: {self.duration:.1f}s")
    
    def _validate_and_fix_word_timings(self) -> None:
        """
        Valida e corregge timing word-by-word errati di Whisper.
        
        Whisper a volte assegna timing completamente sbagliati alle parole
        (es. ultima parola a 214s invece di 60s). Questa funzione:
        1. Rileva righe con durata > 10 secondi (anomalia)
        2. Corregge i timing delle parole usando la riga successiva come riferimento
        3. Limita la durata massima di una parola a valori ragionevoli
        """
        if not self.lyrics:
            return
        
        MAX_LINE_DURATION = 10.0  # Massimo 10 secondi per riga
        MAX_WORD_DURATION = 3.0   # Massimo 3 secondi per parola
        
        corrections = 0
        
        for i, lyric in enumerate(self.lyrics):
            if 'words' not in lyric or not lyric['words']:
                continue
            
            # Calcola durata della riga (dal primo al last word)
            # Gestisci entrambi i formati (start/end o timings[])
            first_word = lyric['words'][0]
            last_word = lyric['words'][-1]
            
            if 'start' in first_word:
                first_word_start = first_word['start']
            elif 'timings' in first_word and first_word['timings']:
                first_word_start = first_word['timings'][0]['start']
            else:
                continue  # Salta se non ha timing
            
            if 'end' in last_word:
                last_word_end = last_word['end']
            elif 'timings' in last_word and last_word['timings']:
                last_word_end = last_word['timings'][-1]['end']
            else:
                continue  # Salta se non ha timing
            
            line_duration = last_word_end - first_word_start
            
            # Se la riga dura più di MAX_LINE_DURATION, correggi
            if line_duration > MAX_LINE_DURATION:
                corrections += 1
                print(f"  ⚠ Riga {i} ha durata anomala: {line_duration:.1f}s")
                print(f"    '{lyric['text'][:50]}'")
                
                # Determina il tempo di fine corretto
                # Usa una stima ragionevole: 0.5s per parola + 1s di pausa
                num_words = len(lyric['words'])
                estimated_duration = (num_words * 0.5) + 1.0
                
                # Se c'è una riga successiva vicina (entro 8s), usa quella come riferimento
                if i + 1 < len(self.lyrics):
                    next_line_time = self.lyrics[i + 1]['time']
                    time_to_next = next_line_time - first_word_start
                    
                    if time_to_next <= 8.0:
                        # Usa la riga successiva meno 0.5s
                        correct_end = next_line_time - 0.5
                        correct_duration = correct_end - first_word_start
                    else:
                        # La riga successiva è troppo lontana, usa la stima
                        correct_duration = estimated_duration
                        correct_end = first_word_start + correct_duration
                else:
                    # Ultima riga, usa stima
                    correct_duration = estimated_duration
                    correct_end = first_word_start + correct_duration
                
                # Ridistribuisci le parole uniformemente nel tempo corretto
                time_per_word = correct_duration / num_words
                
                print(f"    Correzione: {line_duration:.1f}s → {correct_duration:.1f}s")
                
                for j, word in enumerate(lyric['words']):
                    new_start = first_word_start + (j * time_per_word)
                    new_end = new_start + min(time_per_word, MAX_WORD_DURATION)
                    
                    # Gestisci entrambi i formati (start/end o timings[])
                    if 'timings' in word:
                        # Formato multi-timing: non correggere, mantieni originale
                        if j == 0 or j == num_words - 1:
                            print(f"      '{word['word']}': multi-timing (mantieni originale)")
                    else:
                        # Formato classico: applica correzione
                        if j == 0:
                            print(f"      '{word['word']}': {word['start']:.2f}s-{word['end']:.2f}s → {new_start:.2f}s-{new_end:.2f}s")
                        elif j == num_words - 1:
                            print(f"      '{word['word']}': {word['start']:.2f}s-{word['end']:.2f}s → {new_start:.2f}s-{new_end:.2f}s")
                        
                        word['start'] = round(new_start, 2)
                        word['end'] = round(new_end, 2)
        
        if corrections > 0:
            print(f"✓ Corrette {corrections} righe con timing anomali")
        else:
            print(f"✓ Tutti i timing sono validi")

    def setup_theme(self, theme_name: Optional[str] = None) -> None:
        """
        Configura tema grafico
        
        Args:
            theme_name: Nome del tema (usa quello dal meta se None)
        """
        if theme_name is None:
            theme_name = self.meta.get('theme', 'default')
        
        self.theme = get_theme(theme_name)
        
        # Carica font
        try:
            self.font = pygame.font.Font(None, self.theme['font_size'])
            self.title_font = pygame.font.Font(None, self.theme['title_font_size'])
        except:
            self.font = pygame.font.SysFont('arial', self.theme['font_size'], bold=True)
            self.title_font = pygame.font.SysFont('arial', self.theme['title_font_size'])
    
    def play(self, ktw_path: str, theme: Optional[str] = None) -> None:
        """
        Riproduci un file .ktw
        
        Args:
            ktw_path: Percorso al file .ktw
            theme: Tema da usare (opzionale)
        """
        try:
            # Carica file
            self.load_ktw(ktw_path)
            
            # Setup tema
            self.setup_theme(theme)
            
            # Inizializza schermo
            self.screen = pygame.display.set_mode((self.width, self.height))
            pygame.display.set_caption(f"Karaoke: {self.meta.get('title', 'Unknown')}")
            
            # Carica e avvia audio
            pygame.mixer.music.load(self.temp_audio_file)
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play()
            
            self.playing = True
            self.paused = False
            self.start_time = time.time()
            
            # Loop principale
            self.run_player_loop()
            
        except Exception as e:
            import traceback
            print(f"✗ Errore durante riproduzione: {e}")
            print("Stack trace completo:")
            traceback.print_exc()
            raise
        finally:
            self.cleanup()
    
    def run_player_loop(self) -> None:
        """
        Loop principale del player
        """
        running = True
        
        while running and self.playing:
            # Gestione eventi
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    running = self.handle_keypress(event.key)
            
            # Calcola posizione corrente
            if not self.paused:
                self.current_position = time.time() - self.start_time
            
            # Verifica se audio è finito
            if not pygame.mixer.music.get_busy() and not self.paused:
                running = False
            
            # Render frame
            self.render_frame()
            
            # Limite FPS
            self.clock.tick(60)
        
        # Fine riproduzione
        pygame.mixer.music.stop()
    
    def handle_keypress(self, key: int) -> bool:
        """
        Gestisce input da tastiera
        
        Args:
            key: Codice tasto premuto
            
        Returns:
            bool: False per uscire, True per continuare
        """
        if key == pygame.K_ESCAPE:
            return False
        
        elif key == pygame.K_SPACE:
            # Play/Pausa
            if self.paused:
                pygame.mixer.music.unpause()
                self.start_time += time.time() - self.pause_time
                self.paused = False
            else:
                pygame.mixer.music.pause()
                self.pause_time = time.time()
                self.paused = True
        
        elif key == pygame.K_LEFT:
            # Indietro 5 secondi
            self.seek_relative(-5)
        
        elif key == pygame.K_RIGHT:
            # Avanti 5 secondi
            self.seek_relative(5)
        
        elif key == pygame.K_UP:
            # Volume su
            self.volume = min(1.0, self.volume + 0.1)
            pygame.mixer.music.set_volume(self.volume)
        
        elif key == pygame.K_DOWN:
            # Volume giù
            self.volume = max(0.0, self.volume - 0.1)
            pygame.mixer.music.set_volume(self.volume)
        
        elif key == pygame.K_t:
            # Cambia tema
            from .themes import list_themes
            themes = list_themes()
            current_idx = next((i for i, (tid, _) in enumerate(themes) 
                              if tid == self.meta.get('theme', 'default')), 0)
            next_idx = (current_idx + 1) % len(themes)
            next_theme = themes[next_idx][0]
            self.setup_theme(next_theme)
            self.meta['theme'] = next_theme
        
        return True
    
    def seek_relative(self, seconds: float) -> None:
        """
        Salta avanti/indietro nell'audio
        
        Args:
            seconds: Secondi da saltare (negativo per indietro)
        """
        new_position = max(0, self.current_position + seconds)
        
        # Pygame non supporta seek diretto, riavvia da posizione
        try:
            pygame.mixer.music.play(start=new_position)
            self.start_time = time.time() - new_position
            if self.paused:
                pygame.mixer.music.pause()
        except:
            pass  # Seek non supportato
    
    def render_frame(self) -> None:
        """
        Renderizza un frame del player
        """
        # Sfondo
        self.screen.fill(self.theme['background'])
        
        # Header con info brano
        self.render_header()
        
        # Lyrics
        self.render_lyrics()
        
        # Progress bar
        self.render_progress_bar()
        
        # Controls hint
        self.render_controls()
        
        # Update display
        pygame.display.flip()
    
    def render_header(self) -> None:
        """
        Renderizza header con titolo e artista
        """
        title = self.meta.get('title', 'Unknown')
        artist = self.meta.get('artist', 'Unknown')
        
        # Titolo
        title_text = self.title_font.render(title, True, self.theme['text_color'])
        title_rect = title_text.get_rect(center=(self.width // 2, 40))
        self.screen.blit(title_text, title_rect)
        
        # Artista
        artist_text = self.title_font.render(artist, True, self.theme['text_color'])
        artist_rect = artist_text.get_rect(center=(self.width // 2, 75))
        self.screen.blit(artist_text, artist_rect)
    
    def render_lyrics(self) -> None:
        """
        Renderizza lyrics sincronizzati - SISTEMA A 3 RIGHE CON ANIMAZIONE FLUIDA CONTINUA
        """
        if not self.lyrics:
            return
        
        # Trova riga corrente PRECISA (senza anticipo)
        current_idx = self.get_current_lyric_index()
        
        # Calcola PROGRESSO CONTINUO della riga (0.0 → 1.0)
        progress = 0.0
        if current_idx >= 0 and current_idx < len(self.lyrics):
            lyric = self.lyrics[current_idx]
            # Calcola quando finisce questa riga
            if current_idx + 1 < len(self.lyrics):
                lyric_end_time = self.lyrics[current_idx + 1]['time']
            else:
                # Ultima riga: usa la durata totale dell'audio
                lyric_end_time = self.duration if hasattr(self, 'duration') else (lyric['time'] + 10)
            
            lyric_duration = lyric_end_time - lyric['time']
            if lyric_duration > 0:
                elapsed = self.current_position - lyric['time']
                progress = min(1.0, max(0.0, elapsed / lyric_duration))
        
        # ANIMAZIONE CONTINUA FLUIDA: inizia quando progresso > 50%
        animation_offset = 0
        
        if progress > 0.5:  # Ultimi 50% della riga per animazione più lunga e visibile
            # Mappa 0.5→1.0 a 0.0→1.0 per transizione
            transition_progress = (progress - 0.5) / 0.5
            
            # EASING ELASTICO: cubic ease-in-out per movimento organico
            if transition_progress < 0.5:
                eased = 4 * transition_progress ** 3
            else:
                eased = 1 - pow(-2 * transition_progress + 2, 3) / 2
            
            animation_offset = -eased * 150  # Slide up fluido
        
        # POSIZIONI 3 RIGHE con offset fluido continuo
        line_spacing = 150
        center_y = self.height // 2
        
        y_previous = center_y - line_spacing + animation_offset
        y_current = center_y + animation_offset
        y_next = center_y + line_spacing + animation_offset
        
        # 1) RIGA PRECEDENTE (SEMPRE VISIBILE in alto, piccola e sbiadita)
        prev_idx = current_idx - 1
        if prev_idx >= 0:
            # Calcola alpha: durante transizione sfuma, poi rimane visibile al 30%
            if animation_offset < 0:
                # Durante transizione: sfuma gradualmente
                alpha = int(255 * (1 - abs(animation_offset) / 150))
            else:
                # Fuori transizione: visibile al 30% (in alto, come preview passata)
                alpha = int(255 * 0.3)
            self.render_past_lyric(self.lyrics[prev_idx]['text'], y_previous, alpha)
        
        # 2) RIGA CORRENTE (evidenziata word-by-word)
        if 0 <= current_idx < len(self.lyrics):
            self.render_highlighted_lyric(self.lyrics[current_idx], y_current)
        
        # 3) RIGA SUCCESSIVA (sempre visibile sotto, dimensione fissa 85%)
        next_idx = current_idx + 1
        if next_idx < len(self.lyrics):
            # Font size FISSO 85%: stessa dimensione sempre, senza scatti
            next_font_size = int(self.theme['font_size'] * 0.85)
            next_font = pygame.font.Font(None, next_font_size)
            next_text = self.lyrics[next_idx]['text']
            next_surf = next_font.render(next_text, True, self.theme['text_color'])
            next_rect = next_surf.get_rect(center=(self.width // 2, y_next))
            self.screen.blit(next_surf, next_rect)
    
    def resolve_word_timing(self, word_info: Dict, lyric_start_time: float) -> Dict:
        """
        GESTISCE TRE FORMATI:
        1. NUOVO OPTIMIZED: {'word': 'ciao', 'start': 1.5, 'end': 2.0, 'confidence': 0.95}
        2. VECCHIO MULTI: {'word': 'tu', 'timings': [{start, end, similarity}, ...]}
        3. VECCHIO SEMPLICE: {'word': 'io', 'start': 54, 'end': 55}
        
        Args:
            word_info: Dict con informazioni parola
            lyric_start_time: Tempo di inizio della riga corrente
            
        Returns:
            Dict con 'start' e 'end' - il timing corretto per questa posizione
        """
        # PROTEZIONE BASE
        if not word_info or 'word' not in word_info:
            return {'start': lyric_start_time, 'end': lyric_start_time + 0.5}
        
        # FORMATO NUOVO OPTIMIZED: start/end diretti (con confidence opzionale)
        if 'start' in word_info and 'end' in word_info and 'timings' not in word_info:
            return {'start': word_info['start'], 'end': word_info['end']}
        
        # FORMATO VECCHIO CON TIMINGS ARRAY
        if 'timings' in word_info:
            timings = word_info['timings']
            
            # Se nessun timing, usa stima
            if not timings or len(timings) == 0:
                return {'start': lyric_start_time, 'end': lyric_start_time + 0.5}
            
            # Se solo un timing, usalo direttamente
            if len(timings) == 1:
                t = timings[0]
                if 'start' in t and 'end' in t:
                    return {'start': t['start'], 'end': t['end']}
                return {'start': lyric_start_time, 'end': lyric_start_time + 0.5}
            
            # MULTIPLI TIMING: Trova il più vicino al tempo della riga
            best_timing = timings[0]  # Default: primo
            best_distance = abs(timings[0].get('start', lyric_start_time) - lyric_start_time)
            
            for t in timings:
                if 'start' not in t or 'end' not in t:
                    continue
                
                distance = abs(t['start'] - lyric_start_time)
                
                # Preferenza forte per timing DOPO l'inizio riga (entro 15s)
                if 0 <= (t['start'] - lyric_start_time) <= 15:
                    distance = distance * 0.3  # Forte bonus
                
                if distance < best_distance:
                    best_distance = distance
                    best_timing = t
            
            return {'start': best_timing['start'], 'end': best_timing['end']}
        
        # FALLBACK: Se arriva qui, formato sconosciuto
        return {'start': lyric_start_time, 'end': lyric_start_time + 0.5}
    
    def calculate_word_progress(self, words_timing: List[Dict]) -> float:
        """
        Calcola progresso basato su timing PAROLA-PER-PAROLA
        
        Args:
            words_timing: Lista [{'word': 'ciao', 'start': 1.5, 'end': 1.8}, ...]
                         oppure [{'word': 'io', 'timings': [{'start': 54, 'end': 55}, ...]}]
        
        Returns:
            float: Progresso 0.0-1.0 (percentuale parole evidenziate)
        """
        if not words_timing:
            return 0.0
        
        # Ottieni tempo inizio riga per risolvere timing multipli
        lyric_idx = self.get_current_lyric_index()
        lyric_start = self.lyrics[lyric_idx]['time'] if 0 <= lyric_idx < len(self.lyrics) else 0
        
        # Conta quante parole sono state già pronunciate
        words_passed = 0
        for word_info in words_timing:
            # Risolvi timing (gestisce sia formato classico che multiplo)
            timing = self.resolve_word_timing(word_info, lyric_start)
            
            if self.current_position >= timing['end']:
                words_passed += 1
            elif self.current_position >= timing['start']:
                # Parola corrente: calcola progresso parziale
                duration = timing['end'] - timing['start']
                elapsed = self.current_position - timing['start']
                partial = elapsed / duration if duration > 0 else 1.0
                return (words_passed + partial) / len(words_timing)
        
        return words_passed / len(words_timing)
    
    def get_current_lyric_index(self) -> int:
        """
        Trova l'indice della riga corrente basato sul timing preciso di Whisper.
        Gestisce anche gap lunghi tra righe (es. pause strumentali).
        
        Returns:
            int: Indice riga corrente (-1 se nessuna riga attiva)
        """
        if not self.lyrics:
            return -1
        
        # Cerca la riga corrente: quella con time <= current_position
        current_idx = -1
        for i, lyric in enumerate(self.lyrics):
            if lyric['time'] <= self.current_position:
                current_idx = i
            else:
                # Abbiamo superato la posizione corrente
                break
        
        # GESTIONE GAP LUNGHI: Se la riga corrente è finita da più di 8 secondi,
        # ma la prossima non è ancora iniziata, mostra comunque la riga corrente
        # (evita che il testo scompaia durante pause strumentali lunghe)
        if current_idx >= 0 and current_idx < len(self.lyrics):
            current_lyric = self.lyrics[current_idx]
            
            # Calcola quando finisce la riga corrente USANDO LA STESSA LOGICA DEL RENDER
            if 'words' in current_lyric and current_lyric['words']:
                last_word = current_lyric['words'][-1]
                
                # IMPORTANTE: Usa resolve_word_timing() per coerenza con il rendering!
                # Questo garantisce che usiamo lo stesso timing che vede l'utente
                resolved = self.resolve_word_timing(last_word, current_lyric['time'])
                last_word_end = resolved['end']
            else:
                # Stima: 5 secondi dopo l'inizio
                last_word_end = current_lyric['time'] + 5.0
            
            # Se siamo oltre 8 secondi dalla fine della riga, ma la prossima
            # non è ancora iniziata, rimaniamo sulla riga corrente
            # (questo gestisce gap lunghi/pause strumentali)
            if self.current_position > last_word_end + 8.0:
                # Verifica se c'è una prossima riga
                if current_idx + 1 < len(self.lyrics):
                    next_time = self.lyrics[current_idx + 1]['time']
                    if self.current_position < next_time:
                        # Siamo in un gap lungo, tieni la riga corrente visibile
                        pass  # current_idx rimane invariato
        
        return current_idx
    
    def render_highlighted_lyric(self, lyric: Dict, y_pos: int) -> None:
        """
        Renderizza riga evidenziata (corrente) con effetto karaoke PAROLA-PER-PAROLA
        
        Args:
            lyric: Dict con 'time', 'text', e opzionale 'words' (timing word-by-word)
            y_pos: Posizione Y
        """
        text = lyric['text']
        words_timing = lyric.get('words', [])  # Lista [{'word': 'ciao', 'start': 1.5, 'end': 1.8}, ...]
        
        # Se abbiamo timing word-by-word, usalo!
        if words_timing:
            progress = self.calculate_word_progress(words_timing)
        else:
            # Fallback: progresso lineare sulla riga intera
            next_idx = self.get_current_lyric_index() + 1
            if next_idx < len(self.lyrics):
                next_time = self.lyrics[next_idx]['time']
                duration = next_time - lyric['time']
                elapsed = self.current_position - lyric['time']
                progress = min(1.0, max(0.0, elapsed / duration if duration > 0 else 1.0))
            else:
                progress = 1.0
        
        # Dimensione aumentata
        size_mult = self.theme.get('highlight_grow', 1.2)
        font_size = int(self.theme['font_size'] * size_mult)
        
        try:
            big_font = pygame.font.Font(None, font_size)
        except:
            big_font = pygame.font.SysFont('arial', font_size, bold=True)
        
        # Render completo per misurare dimensioni
        full_surf = big_font.render(text, True, self.theme['text_color'])
        full_width = full_surf.get_width()
        
        # WORD WRAP: Se troppo largo, riduci font size
        max_width = self.width - 100  # Margine 50px per lato
        if full_width > max_width:
            # Riduci font progressivamente
            while full_width > max_width and font_size > 24:
                font_size -= 2
                try:
                    big_font = pygame.font.Font(None, font_size)
                except:
                    big_font = pygame.font.SysFont('arial', font_size, bold=True)
                full_surf = big_font.render(text, True, self.theme['text_color'])
                full_width = full_surf.get_width()
        
        # Se abbiamo timing word-by-word, evidenzia con PROGRESSIONE SMOOTH carattere-per-carattere
        if words_timing:
            # Costruisci il testo evidenziato progressivamente
            sung_parts = []
            remaining_text = []
            text_position = 0  # Posizione nel testo completo
            
            for word_idx, word_info in enumerate(words_timing):
                word_text = word_info.get('word', '')
                
                # PROTEZIONE: Se word_text è vuoto, salta
                if not word_text:
                    continue
                
                # Risolvi timing (gestisce parole ripetute)
                timing = self.resolve_word_timing(word_info, lyric['time'])
                
                # DEBUG: Log per capire cosa succede
                if 'timings' in word_info and len(word_info.get('timings', [])) > 1:
                    timings_count = len(word_info['timings'])
                    chosen_start = timing.get('start', 0)
                    # Solo primo frame della parola
                    if self.current_position >= timing.get('start', 0) - 0.1 and self.current_position <= timing.get('start', 0) + 0.1:
                        print(f"🔄 '{word_text}' ({timings_count} timing) → scelto {chosen_start:.1f}s @ riga {lyric['time']:.1f}s")
                
                # PROTEZIONE: Verifica che timing sia valido
                if not timing or 'start' not in timing or 'end' not in timing:
                    print(f"⚠️ Timing invalido per '{word_text}'")
                    continue
                
                # Parola già completamente pronunciata
                if self.current_position >= timing['end']:
                    sung_parts.append(word_text)
                    text_position += len(word_text)
                    # Aggiungi spazio se non è l'ultima parola
                    if word_idx < len(words_timing) - 1:
                        sung_parts.append(' ')
                        text_position += 1
                
                # Parola in corso: evidenzia PROGRESSIVAMENTE carattere per carattere
                elif self.current_position >= timing['start']:
                    duration = timing['end'] - timing['start']
                    elapsed = self.current_position - timing['start']
                    progress = min(1.0, elapsed / duration) if duration > 0 else 1.0
                    
                    # Calcola quanti caratteri evidenziare (smooth)
                    chars_to_show = int(len(word_text) * progress)
                    
                    # NUOVO: Evidenzia carattere per carattere
                    if chars_to_show > 0:
                        sung_parts.append(word_text[:chars_to_show])
                    
                    # Parte rimanente della parola corrente
                    if chars_to_show < len(word_text):
                        remaining_text.append(word_text[chars_to_show:])
                    
                    # Aggiungi spazio e resto delle parole
                    if word_idx < len(words_timing) - 1:
                        remaining_text.append(' ')
                    
                    # Aggiungi tutte le parole successive
                    for future_word in words_timing[word_idx + 1:]:
                        remaining_text.append(future_word['word'])
                        if future_word != words_timing[-1]:
                            remaining_text.append(' ')
                    break
                
                # Parola non ancora iniziata: aggiungi tutto al testo rimanente
                else:
                    for future_word in words_timing[word_idx:]:
                        remaining_text.append(future_word['word'])
                        if future_word != words_timing[-1]:
                            remaining_text.append(' ')
                    break
            
            sung_text = ''.join(sung_parts)
            unsung_text = ''.join(remaining_text)
        else:
            # Fallback: progresso lineare carattere-per-carattere
            chars_to_highlight = int(len(text) * progress)
            sung_text = text[:chars_to_highlight]
            unsung_text = text[chars_to_highlight:]
        
        # Centro della riga
        center_x = self.width // 2
        start_x = center_x - full_width // 2
        y_baseline = y_pos - full_surf.get_height() // 2
        
        # Render ombra completa
        shadow_offset = self.theme['shadow_offset']
        shadow_surf = big_font.render(text, True, self.theme['shadow_color'])
        shadow_rect = shadow_surf.get_rect(topleft=(start_x + shadow_offset, y_baseline + shadow_offset))
        self.screen.blit(shadow_surf, shadow_rect)
        
        # Render SOLO testo cantato (evidenziato) - GRASSETTO
        if sung_text:
            sung_surf = big_font.render(sung_text, True, self.theme['highlight_color'])
            sung_rect = sung_surf.get_rect(topleft=(start_x, y_baseline))
            self.screen.blit(sung_surf, sung_rect)
        
        # Render SOLO testo da cantare (grigio) - posizionato DOPO il testo cantato
        if unsung_text:
            # Calcola larghezza del testo già cantato
            if sung_text:
                sung_width = big_font.render(sung_text, True, self.theme['text_color']).get_width()
            else:
                sung_width = 0
            
            unsung_surf = big_font.render(unsung_text, True, self.theme['text_color'])
            unsung_surf.set_alpha(160)
            unsung_rect = unsung_surf.get_rect(topleft=(start_x + sung_width, y_baseline))
            self.screen.blit(unsung_surf, unsung_rect)
    
    def render_past_lyric(self, text: str, y_pos: int, alpha: int = 255) -> None:
        """
        Renderizza riga precedente (già cantata, sfuma verso l'alto)
        
        Args:
            text: Testo da renderizzare
            y_pos: Posizione Y
            alpha: Trasparenza (0-255)
        """
        # Font piccolo per riga passata
        past_font_size = int(self.theme['font_size'] * 0.6)
        try:
            past_font = pygame.font.Font(None, past_font_size)
        except:
            past_font = pygame.font.SysFont('arial', past_font_size)
        
        # Controlla dimensioni
        text_surf = past_font.render(text, True, self.theme['highlight_color'])
        max_width = self.width - 100
        
        while text_surf.get_width() > max_width and past_font_size > 16:
            past_font_size -= 2
            try:
                past_font = pygame.font.Font(None, past_font_size)
            except:
                past_font = pygame.font.SysFont('arial', past_font_size)
            text_surf = past_font.render(text, True, self.theme['highlight_color'])
        
        # Applica fade-out
        text_surf.set_alpha(max(0, min(255, alpha)))
        text_rect = text_surf.get_rect(center=(self.width // 2, y_pos))
        self.screen.blit(text_surf, text_rect)
    
    def render_normal_lyric(self, text: str, y_pos: int, is_preview: bool = False) -> None:
        """
        Renderizza riga normale (prossima riga in anteprima)
        
        Args:
            text: Testo da renderizzare
            y_pos: Posizione Y
            is_preview: True se è la prossima riga
        """
        # Font più piccolo per anteprima
        preview_font_size = int(self.theme['font_size'] * 0.7)
        try:
            preview_font = pygame.font.Font(None, preview_font_size)
        except:
            preview_font = pygame.font.SysFont('arial', preview_font_size)
        
        # Controlla se troppo largo e riduci ulteriormente
        text_surf = preview_font.render(text, True, self.theme['text_color'])
        max_width = self.width - 100
        
        while text_surf.get_width() > max_width and preview_font_size > 18:
            preview_font_size -= 2
            try:
                preview_font = pygame.font.Font(None, preview_font_size)
            except:
                preview_font = pygame.font.SysFont('arial', preview_font_size)
            text_surf = preview_font.render(text, True, self.theme['text_color'])
        
        # Trasparenza per anteprima
        text_surf.set_alpha(120)
        text_rect = text_surf.get_rect(center=(self.width // 2, y_pos))
        self.screen.blit(text_surf, text_rect)
    
    def render_progress_bar(self) -> None:
        """
        Renderizza barra di progresso
        """
        bar_height = 10
        bar_y = self.height - 100
        bar_margin = 100
        bar_width = self.width - 2 * bar_margin
        
        # Background
        bg_rect = pygame.Rect(bar_margin, bar_y, bar_width, bar_height)
        pygame.draw.rect(self.screen, self.theme['progress_bar_bg'], bg_rect)
        
        # Progress
        duration = self.meta.get('duration', 180)
        progress = min(1.0, self.current_position / duration if duration > 0 else 0)
        progress_width = int(bar_width * progress)
        
        if progress_width > 0:
            fg_rect = pygame.Rect(bar_margin, bar_y, progress_width, bar_height)
            pygame.draw.rect(self.screen, self.theme['progress_bar_fg'], fg_rect)
        
        # Time labels
        from .utils import format_time
        current_time = format_time(self.current_position)
        total_time = format_time(duration)
        
        small_font = pygame.font.Font(None, 24)
        time_text = small_font.render(f"{current_time} / {total_time}", True, 
                                      self.theme['text_color'])
        time_rect = time_text.get_rect(center=(self.width // 2, bar_y + 30))
        self.screen.blit(time_text, time_rect)
    
    def render_controls(self) -> None:
        """
        Renderizza hint controlli
        """
        controls = "SPACE: Play/Pausa | ← →: Avanti/Indietro | ↑ ↓: Volume | T: Tema | ESC: Esci"
        
        small_font = pygame.font.Font(None, 20)
        controls_surf = small_font.render(controls, True, self.theme['text_color'])
        controls_surf.set_alpha(180)
        controls_rect = controls_surf.get_rect(center=(self.width // 2, self.height - 30))
        self.screen.blit(controls_surf, controls_rect)
        
        # Pausa indicator
        if self.paused:
            pause_font = pygame.font.Font(None, 72)
            pause_surf = pause_font.render("PAUSA", True, self.theme['highlight_color'])
            pause_surf.set_alpha(200)
            pause_rect = pause_surf.get_rect(center=(self.width // 2, self.height // 2 - 150))
            self.screen.blit(pause_surf, pause_rect)
        
        # Volume indicator
        volume_text = f"🔊 {int(self.volume * 100)}%"
        volume_surf = small_font.render(volume_text, True, self.theme['text_color'])
        volume_rect = volume_surf.get_rect(topright=(self.width - 20, 20))
        self.screen.blit(volume_surf, volume_rect)
    
    def cleanup(self) -> None:
        """
        Pulizia risorse
        """
        if self.temp_audio_file and os.path.exists(self.temp_audio_file):
            try:
                os.remove(self.temp_audio_file)
            except:
                pass
        
        pygame.quit()


def quick_play(ktw_path: str, theme: str = 'default') -> None:
    """
    Funzione helper per riprodurre velocemente un file .ktw
    
    Args:
        ktw_path: Percorso al file .ktw
        theme: Tema da usare
    """
    player = KaraokePlayer()
    player.play(ktw_path, theme=theme)
