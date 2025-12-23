"""
Player grafico per file .ktw con supporto temi
"""

try:
    import pygame
except ImportError:
    import pygame_ce as pygame
import os
import tempfile
import time
import numpy as np
import librosa
import soundfile as sf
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
        self.original_audio_file = None  # Audio originale senza pitch
        
        self.playing = False
        self.paused = False
        self.start_time = 0
        self.pause_time = 0
        self.current_position = 0
        self.volume = 0.7
        
        # NUOVO: Pitch shifter e key detection
        self.pitch_shift = 0  # Semitoni (-12 a +12)
        self.detected_key = None  # Tonalità rilevata
        
        # NUOVO: UI laterale
        self.sidebar_visible = False
        self.sidebar_width = 300
        self.buttons = []
        self.sliders = []
        self.hovered_button = None
        self.dragging_slider = None
        
        # NUOVO: Opzioni testo
        self.text_uppercase = True  # Testo maiuscolo
        self.text_shadow = True  # Ombra testo
        self.text_outline = True  # Bordo testo
        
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
        self.original_audio_file = self.temp_audio_file  # Salva riferimento audio originale
        
        # Rileva tonalità automaticamente
        self.detect_key()
        
        # Calcola durata totale dal meta o dall'ultima riga
        if self.lyrics:
            last_lyric_time = self.lyrics[-1]['time']
            meta_duration = self.meta.get('duration', 0)
            # Usa il massimo tra meta e ultima riga + 10s
            self.duration = max(meta_duration, last_lyric_time + 10)
        else:
            self.duration = self.meta.get('duration', 180)
        
        # Se durata è ancora 0 o troppo piccola, usa fallback
        if self.duration < 10:
            self.duration = 180  # 3 minuti di default
        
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
        
        # Crea UI elements
        self.create_ui_elements()
        
        while running and self.playing:
            # Gestione eventi
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    running = self.handle_keypress(event.key)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_mouse_click(event.pos)
                elif event.type == pygame.MOUSEBUTTONUP:
                    self.handle_mouse_release()
                elif event.type == pygame.MOUSEMOTION:
                    self.handle_mouse_motion(event.pos)
            
            # Calcola posizione corrente con precisione mixer
            if not self.paused:
                # Usa get_pos() per millisecondi dall'inizio della musica
                mixer_pos = pygame.mixer.music.get_pos() / 1000.0  # converti ms -> secondi
                
                # Se mixer_pos è valido (non -1), usalo per maggiore precisione
                if mixer_pos >= 0:
                    # Combina con start_time per gestire seek e pause
                    elapsed_time = time.time() - self.start_time
                    # Usa mixer_pos se disponibile, altrimenti elapsed_time
                    self.current_position = elapsed_time
                else:
                    # Fallback se mixer non disponibile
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
        
        elif key == pygame.K_PLUS or key == pygame.K_EQUALS or key == pygame.K_KP_PLUS:
            # Pitch su (+1 semitono)
            self.change_pitch(self.pitch_shift + 1)
        
        elif key == pygame.K_MINUS or key == pygame.K_KP_MINUS:
            # Pitch giù (-1 semitono)
            self.change_pitch(self.pitch_shift - 1)
        
        elif key == pygame.K_0 or key == pygame.K_KP0:
            # Reset pitch (0 semitoni)
            self.change_pitch(0)
        
        elif key == pygame.K_k:
            # Mostra tonalità
            if not self.detected_key:
                self.detect_key()
            print(f"🎼 Tonalità: {self.detected_key}")
        
        elif key == pygame.K_m:
            # Toggle menu laterale
            self.sidebar_visible = not self.sidebar_visible
        
        return True
    
    def create_ui_elements(self) -> None:
        """Crea elementi UI (bottoni e slider)"""
        btn_y = 80
        btn_spacing = 55
        
        # Pulsanti
        uppercase_label = 'AA Maiuscolo: ON' if self.text_uppercase else 'aa Maiuscolo: OFF'
        
        self.buttons = [
            {'label': '⏯ Play/Pausa', 'rect': pygame.Rect(self.width - self.sidebar_width + 20, btn_y, 260, 45), 'action': 'playpause'},
            {'label': '⏮ -5s', 'rect': pygame.Rect(self.width - self.sidebar_width + 20, btn_y + btn_spacing, 120, 45), 'action': 'back'},
            {'label': '⏭ +5s', 'rect': pygame.Rect(self.width - self.sidebar_width + 160, btn_y + btn_spacing, 120, 45), 'action': 'forward'},
            {'label': '🎹 Pitch +', 'rect': pygame.Rect(self.width - self.sidebar_width + 20, btn_y + btn_spacing*2, 120, 45), 'action': 'pitch_up'},
            {'label': '🎹 Pitch -', 'rect': pygame.Rect(self.width - self.sidebar_width + 160, btn_y + btn_spacing*2, 120, 45), 'action': 'pitch_down'},
            {'label': '🔄 Reset Pitch', 'rect': pygame.Rect(self.width - self.sidebar_width + 20, btn_y + btn_spacing*3, 260, 45), 'action': 'pitch_reset'},
            {'label': uppercase_label, 'rect': pygame.Rect(self.width - self.sidebar_width + 20, btn_y + btn_spacing*4, 260, 45), 'action': 'toggle_uppercase'},
            {'label': '🎼 Rileva Tonalità', 'rect': pygame.Rect(self.width - self.sidebar_width + 20, btn_y + btn_spacing*5, 260, 45), 'action': 'detect_key'},
            {'label': '🎨 Tema', 'rect': pygame.Rect(self.width - self.sidebar_width + 20, btn_y + btn_spacing*6, 260, 45), 'action': 'theme'},
        ]
        
        # Slider volume
        slider_y = btn_y + btn_spacing*7
        self.sliders = [
            {'label': '🔊 Volume', 'rect': pygame.Rect(self.width - self.sidebar_width + 20, slider_y, 260, 30), 'value': self.volume, 'type': 'volume'},
        ]
    
    def handle_mouse_click(self, pos) -> None:
        """Gestisce click del mouse"""
        x, y = pos
        
        # Toggle sidebar se click sul bordo
        if self.width - 50 < x < self.width:
            self.sidebar_visible = not self.sidebar_visible
            return
        
        if not self.sidebar_visible:
            return
        
        # Check bottoni
        for btn in self.buttons:
            if btn['rect'].collidepoint(pos):
                self.execute_button_action(btn['action'])
                return
        
        # Check slider
        for slider in self.sliders:
            if slider['rect'].collidepoint(pos):
                self.dragging_slider = slider
                self.update_slider_value(slider, x)
                return
    
    def handle_mouse_release(self) -> None:
        """Rilascio mouse"""
        self.dragging_slider = None
    
    def handle_mouse_motion(self, pos) -> None:
        """Movimento mouse"""
        x, y = pos
        
        # Aggiorna slider se trascinato
        if self.dragging_slider:
            self.update_slider_value(self.dragging_slider, x)
            return
        
        # Hover sui bottoni
        self.hovered_button = None
        if self.sidebar_visible:
            for btn in self.buttons:
                if btn['rect'].collidepoint(pos):
                    self.hovered_button = btn
                    break
    
    def update_slider_value(self, slider, mouse_x) -> None:
        """Aggiorna valore slider"""
        rect = slider['rect']
        relative_x = max(0, min(rect.width, mouse_x - rect.x))
        slider['value'] = relative_x / rect.width
        
        if slider['type'] == 'volume':
            self.volume = slider['value']
            pygame.mixer.music.set_volume(self.volume)
    
    def execute_button_action(self, action) -> None:
        """Esegue azione bottone"""
        if action == 'playpause':
            if self.paused:
                pygame.mixer.music.unpause()
                self.start_time += time.time() - self.pause_time
                self.paused = False
            else:
                pygame.mixer.music.pause()
                self.pause_time = time.time()
                self.paused = True
        
        elif action == 'back':
            self.seek_relative(-5)
        
        elif action == 'forward':
            self.seek_relative(5)
        
        elif action == 'pitch_up':
            self.change_pitch(self.pitch_shift + 1)
        
        elif action == 'pitch_down':
            self.change_pitch(self.pitch_shift - 1)
        
        elif action == 'pitch_reset':
            self.change_pitch(0)
        
        elif action == 'toggle_uppercase':
            self.text_uppercase = not self.text_uppercase
            self.create_ui_elements()  # Ricrea UI per aggiornare label
        
        elif action == 'detect_key':
            if not self.detected_key:
                self.detect_key()
        
        elif action == 'theme':
            from .themes import list_themes
            themes = list_themes()
            current_idx = next((i for i, (tid, _) in enumerate(themes) 
                              if tid == self.meta.get('theme', 'default')), 0)
            next_idx = (current_idx + 1) % len(themes)
            next_theme = themes[next_idx][0]
            self.setup_theme(next_theme)
            self.meta['theme'] = next_theme
            self.create_ui_elements()  # Ricrea UI con nuove posizioni
    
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
        Renderizza un frame del player - Material Design pulito
        """
        # Sfondo solido come Flet (no gradient eccessivo)
        bg_color = self.theme['background']
        self.screen.fill(bg_color)
        
        # Header con info brano
        self.render_header()
        
        # Lyrics
        self.render_lyrics()
        
        # Progress bar
        self.render_progress_bar()
        
        # Controls hint
        self.render_controls()
        
        # Menu laterale
        self.render_sidebar()
        
        # Update display
        pygame.display.flip()
    
    def render_header(self) -> None:
        """
        Renderizza header con titolo e artista - Material Design pulito
        """
        title = self.meta.get('title', 'Unknown')
        artist = self.meta.get('artist', 'Unknown')
        
        # Titolo - font system pulito
        title_text = self.title_font.render(title, True, self.theme['text_color'])
        title_rect = title_text.get_rect(center=(self.width // 2, 50))
        self.screen.blit(title_text, title_rect)
        
        # Artista - colore primary come Flet
        artist_font = pygame.font.Font(None, int(self.theme['title_font_size'] * 0.75))
        artist_text = artist_font.render(artist, True, self.theme['highlight_color'])
        artist_rect = artist_text.get_rect(center=(self.width // 2, 90))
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
            
            # Riga precedente SEMPRE minuscolo (originale)
            prev_text = self.lyrics[prev_idx]['text']
            
            self.render_past_lyric(prev_text, y_previous, alpha)
        
        # 2) RIGA CORRENTE (evidenziata word-by-word)
        if 0 <= current_idx < len(self.lyrics):
            self.render_highlighted_lyric(self.lyrics[current_idx], y_current)
        
        # 3) RIGA SUCCESSIVA (sempre visibile sotto, dimensione fissa 85%)
        next_idx = current_idx + 1
        if next_idx < len(self.lyrics):
            # Font size FISSO 85%: stessa dimensione sempre, senza scatti
            next_font_size = int(self.theme['font_size'] * 0.85)
            next_font = pygame.font.Font(None, next_font_size)
            
            # Riga successiva SEMPRE minuscolo (originale)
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
        
        # Opzione maiuscolo
        if self.text_uppercase:
            text = text.upper()
        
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
                
                # Applica uppercase se attivo (IMPORTANTE per consistenza con text)
                if self.text_uppercase:
                    word_text = word_text.upper()
                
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
                    
                    # DEBUG: Mostra sync
                    if word_idx == 0 or abs(self.current_position - timing['start']) < 0.05:
                        print(f"🎤 '{word_text}' @ {self.current_position:.2f}s (timing: {timing['start']:.2f}-{timing['end']:.2f}, prog: {progress*100:.0f}%)")
                    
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
                    
                    # Aggiungi tutte le parole successive (con maiuscolo se attivo)
                    for future_word in words_timing[word_idx + 1:]:
                        future_word_text = future_word['word']
                        if self.text_uppercase:
                            future_word_text = future_word_text.upper()
                        remaining_text.append(future_word_text)
                        if future_word != words_timing[-1]:
                            remaining_text.append(' ')
                    break
                
                # Parola non ancora iniziata: aggiungi tutto al testo rimanente (con maiuscolo se attivo)
                else:
                    for future_word in words_timing[word_idx:]:
                        future_word_text = future_word['word']
                        if self.text_uppercase:
                            future_word_text = future_word_text.upper()
                        remaining_text.append(future_word_text)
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
        
        # Render outline discreto per leggibilità
        if self.text_outline:
            outline_color = self.theme['shadow_color']
            # Bordo minimal
            for dx, dy in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                outline_surf = big_font.render(text, True, outline_color)
                outline_rect = outline_surf.get_rect(topleft=(start_x + dx, y_baseline + dy))
                self.screen.blit(outline_surf, outline_rect)
        
        # Render ombra delicata per profondità
        if self.text_shadow:
            shadow_offset = self.theme['shadow_offset']
            shadow_surf = big_font.render(text, True, self.theme['shadow_color'])
            shadow_surf.set_alpha(180)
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
        Renderizza barra di progresso NEON ANIMATA
        """
        import math
        time_factor = pygame.time.get_ticks() / 1000.0
        
        bar_height = 20  # Era 10, ora doppia altezza
        bar_y = self.height - 100
        bar_margin = 100
        bar_width = self.width - 2 * bar_margin
        
        # Background con bordo NEON
        bg_rect = pygame.Rect(bar_margin, bar_y, bar_width, bar_height)
        # Bordo esterno luminoso
        pygame.draw.rect(self.screen, self.theme['highlight_color'], bg_rect.inflate(6, 6), 3, border_radius=10)
        # Background interno
        pygame.draw.rect(self.screen, self.theme['progress_bar_bg'], bg_rect, border_radius=8)
        
        # Progress con GRADIENTE ANIMATO
        duration = self.meta.get('duration', 180)
        progress = min(1.0, self.current_position / duration if duration > 0 else 0)
        progress_width = int(bar_width * progress)
        
        if progress_width > 0:
            fg_rect = pygame.Rect(bar_margin, bar_y, progress_width, bar_height)
            # Gradiente orizzontale animato
            for x in range(progress_width):
                ratio = x / max(1, progress_width)
                wave = abs(math.sin(time_factor * 2 + ratio * 3.14)) * 0.5 + 0.5
                color_r = int(self.theme['progress_bar_fg'][0] + wave * 50)
                color_g = int(self.theme['progress_bar_fg'][1] + wave * 30)
                color_b = int(self.theme['progress_bar_fg'][2] + wave * 50)
                pygame.draw.line(self.screen, (min(255, color_r), min(255, color_g), min(255, color_b)), 
                               (bar_margin + x, bar_y), (bar_margin + x, bar_y + bar_height))
        
        # Time labels MOLTO PI\u00d9 GRANDI
        from .utils import format_time
        current_time = format_time(self.current_position)
        total_time = format_time(duration)
        
        time_font = pygame.font.Font(None, 32)
        time_text = time_font.render(f"{current_time} / {total_time}", True, 
                                      self.theme['text_color'])
        time_rect = time_text.get_rect(center=(self.width // 2, bar_y + 35))
        self.screen.blit(time_text, time_rect)
    
    def render_controls(self) -> None:
        """
        Renderizza hint controlli - Material Design
        """
        small_font = pygame.font.Font(None, 16)
        
        # Mostra solo se sidebar nascosta
        if not self.sidebar_visible:
            controls = "SPACE: Pausa | ← →: Skip | +/-: Pitch | M: Menu | ESC: Esci"
            controls_surf = small_font.render(controls, True, (150, 153, 157))  # text_muted Flet
            controls_surf.set_alpha(200)
            controls_rect = controls_surf.get_rect(center=(self.width // 2, self.height - 20))
            self.screen.blit(controls_surf, controls_rect)
        
        # Icona menu - Material Design
        menu_icon_rect = pygame.Rect(self.width - 50, 15, 40, 40)
        # Background card
        pygame.draw.rect(self.screen, (47, 49, 54), menu_icon_rect, border_radius=8)
        # Icona
        menu_font = pygame.font.Font(None, 28)
        menu_text = menu_font.render("☰", True, self.theme['highlight_color'])
        menu_text_rect = menu_text.get_rect(center=menu_icon_rect.center)
        self.screen.blit(menu_text, menu_text_rect)
        
        # Pausa indicator - Material Design con card
        if self.paused:
            # Card background
            pause_card = pygame.Rect(self.width // 2 - 120, self.height // 2 - 180, 240, 80)
            pygame.draw.rect(self.screen, (47, 49, 54), pause_card, border_radius=12)
            pygame.draw.rect(self.screen, (254, 231, 92), pause_card, 3, border_radius=12)  # warning color
            
            # Testo
            pause_font = pygame.font.Font(None, 54)
            pause_surf = pause_font.render("⏸ PAUSA", True, (254, 231, 92))
            pause_rect = pause_surf.get_rect(center=pause_card.center)
            self.screen.blit(pause_surf, pause_rect)
        
        # Volume indicator
        volume_text = f"🔊 {int(self.volume * 100)}%"
        volume_surf = small_font.render(volume_text, True, self.theme['text_color'])
        volume_rect = volume_surf.get_rect(topright=(self.width - 20, 20))
        self.screen.blit(volume_surf, volume_rect)
        
        # Pitch shift indicator (NUOVO)
        if self.pitch_shift != 0:
            pitch_sign = "+" if self.pitch_shift > 0 else ""
            pitch_text = f"🎹 Pitch: {pitch_sign}{self.pitch_shift} semitoni"
            pitch_surf = small_font.render(pitch_text, True, self.theme['text_color'])
            pitch_rect = pitch_surf.get_rect(topright=(self.width - 20, 50))
            self.screen.blit(pitch_surf, pitch_rect)
        
        # Key indicator (NUOVO)
        if self.detected_key:
            key_text = f"🎼 Tonalità: {self.detected_key}"
            key_surf = small_font.render(key_text, True, self.theme['text_color'])
            key_rect = key_surf.get_rect(topright=(self.width - 20, 80))
            self.screen.blit(key_surf, key_rect)
    
    def render_sidebar(self) -> None:
        """Renderizza menu laterale - Material Design come Flet"""
        if not self.sidebar_visible:
            return
        
        # Sfondo sidebar - stesso colore di Flet sidebar (#202225)
        sidebar_color = (32, 34, 37)
        pygame.draw.rect(self.screen, sidebar_color, 
                        (self.width - self.sidebar_width, 0, self.sidebar_width, self.height))
        
        # Bordo sottile primary color
        pygame.draw.line(self.screen, self.theme['highlight_color'], 
                        (self.width - self.sidebar_width, 0), 
                        (self.width - self.sidebar_width, self.height), 2)
        
        # Titolo menu - stile Flet
        title_font = pygame.font.Font(None, 32)
        title_text = title_font.render("⚙️ Controlli", True, self.theme['text_color'])
        self.screen.blit(title_text, (self.width - self.sidebar_width + 20, 20))
        
        # Pulsanti con effetto Material Design
        btn_font = pygame.font.Font(None, 20)
        for btn in self.buttons:
            is_hovered = btn == self.hovered_button
            
            # Card color come Flet (#2F3136)
            card_color = (47, 49, 54)
            
            # Colore pulsante - primary quando hover
            if is_hovered:
                btn_color = self.theme['highlight_color']  # #5865F2
            else:
                btn_color = card_color
            
            # Rettangolo arrotondato
            pygame.draw.rect(self.screen, btn_color, btn['rect'], border_radius=8)
            
            # Bordo sottile
            border_color = self.theme['highlight_color'] if is_hovered else (64, 68, 75)
            pygame.draw.rect(self.screen, border_color, btn['rect'], 2, border_radius=8)
            
            # Testo pulsante
            text_color = (255, 255, 255) if is_hovered else self.theme['text_color']
            btn_text = btn_font.render(btn['label'], True, text_color)
            btn_text_rect = btn_text.get_rect(center=btn['rect'].center)
            self.screen.blit(btn_text, btn_text_rect)
        
        # Slider - stile Material Design
        slider_font = pygame.font.Font(None, 18)
        for slider in self.sliders:
            # Label
            label_text = slider_font.render(slider['label'], True, self.theme['text_color'])
            self.screen.blit(label_text, (slider['rect'].x, slider['rect'].y - 25))
            
            # Sfondo slider - input color come Flet (#40444B)
            input_bg = (64, 68, 75)
            pygame.draw.rect(self.screen, input_bg, slider['rect'], border_radius=4)
            
            # Barra riempimento - primary color
            fill_width = int(slider['rect'].width * slider['value'])
            fill_rect = pygame.Rect(slider['rect'].x, slider['rect'].y, fill_width, slider['rect'].height)
            pygame.draw.rect(self.screen, self.theme['highlight_color'], fill_rect, border_radius=4)
            
            # Valore percentuale
            value_text = slider_font.render(f"{int(slider['value']*100)}%", True, (255, 255, 255))
            value_rect = value_text.get_rect(center=(slider['rect'].centerx, slider['rect'].centery))
            self.screen.blit(value_text, value_rect)
        
        # Info stato - stile Material Design
        info_y = self.height - 180
        info_font = pygame.font.Font(None, 20)
        
        # Card info con background
        info_card = pygame.Rect(self.width - self.sidebar_width + 10, info_y - 10, 
                                self.sidebar_width - 20, 130)
        pygame.draw.rect(self.screen, (47, 49, 54), info_card, border_radius=8)  # Card color Flet
        
        # Pitch info
        pitch_sign = "+" if self.pitch_shift > 0 else ""
        pitch_info = f"🎹 Pitch: {pitch_sign}{self.pitch_shift} semitoni"
        pitch_text = info_font.render(pitch_info, True, self.theme['text_color'])
        self.screen.blit(pitch_text, (self.width - self.sidebar_width + 20, info_y))
        
        # Key info
        if self.detected_key:
            key_info = f"🎼 Tonalità: {self.detected_key}"
            key_text = info_font.render(key_info, True, self.theme['text_color'])
            self.screen.blit(key_text, (self.width - self.sidebar_width + 20, info_y + 35))
        
        # Status
        status = "⏸ PAUSA" if self.paused else "▶️ PLAYING"
        status_color = (254, 231, 92) if self.paused else (87, 242, 135)  # warning/success Flet
        status_text = info_font.render(status, True, status_color)
        self.screen.blit(status_text, (self.width - self.sidebar_width + 20, info_y + 70))
    
    def detect_key(self) -> str:
        """
        Rileva la tonalità della canzone usando analisi armonica
        
        Returns:
            str: Tonalità rilevata (es. "C", "Am", "F#", ecc.)
        """
        print("🎼 Rilevamento tonalità in corso...")
        
        if not self.original_audio_file or not os.path.exists(self.original_audio_file):
            print("⚠️ File audio non disponibile")
            return "Unknown"
        
        try:
            # Carica audio con librosa
            y, sr = librosa.load(self.original_audio_file, sr=22050, duration=60)  # Primi 60s
            
            # Estrai chroma (profilo armonico)
            chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
            
            # Calcola media di ogni nota
            chroma_mean = np.mean(chroma, axis=1)
            
            # Trova la nota dominante
            note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
            dominant_note_idx = np.argmax(chroma_mean)
            dominant_note = note_names[dominant_note_idx]
            
            # Determina se è maggiore o minore (analisi semplificata)
            # Confronta profilo con template maggiore/minore
            major_template = np.array([1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1])  # C major
            minor_template = np.array([1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0])  # A minor
            
            # Ruota template per matchare la nota dominante
            major_rotated = np.roll(major_template, dominant_note_idx)
            minor_rotated = np.roll(minor_template, dominant_note_idx)
            
            # Calcola correlazione
            major_corr = np.corrcoef(chroma_mean, major_rotated)[0, 1]
            minor_corr = np.corrcoef(chroma_mean, minor_rotated)[0, 1]
            
            # Scegli maggiore o minore
            if major_corr > minor_corr:
                key = f"{dominant_note}"
            else:
                key = f"{dominant_note}m"
            
            print(f"✓ Tonalità rilevata: {key}")
            self.detected_key = key
            return key
            
        except Exception as e:
            print(f"⚠️ Errore rilevamento tonalità: {e}")
            return "Unknown"
    
    def change_pitch(self, semitones: int) -> None:
        """
        Cambia il pitch (tonalità) della canzone
        
        Args:
            semitones: Numero di semitoni da spostare (-12 a +12)
        """
        self.pitch_shift = max(-12, min(12, semitones))
        
        if self.pitch_shift == 0:
            # Ripristina audio originale
            if self.original_audio_file and os.path.exists(self.original_audio_file):
                # Ricarica mixer con audio originale
                was_playing = self.playing
                position = self.current_position
                
                pygame.mixer.music.stop()
                pygame.mixer.music.load(self.original_audio_file)
                pygame.mixer.music.set_volume(self.volume)
                
                if was_playing:
                    pygame.mixer.music.play(start=position)
                    self.start_time = time.time() - position
                    self.paused = False
                
                print(f"✓ Pitch ripristinato (0 semitoni)")
            return
        
        print(f"🎹 Applicazione pitch shift: {self.pitch_shift:+d} semitoni...")
        print(f"⏳ Elaborazione in corso... (può richiedere qualche secondo)")
        
        try:
            # Carica audio originale (solo primi 30s per velocizzare il test)
            y, sr = librosa.load(self.original_audio_file, sr=22050, duration=None)
            
            # Applica pitch shift con librosa
            y_shifted = librosa.effects.pitch_shift(y, sr=sr, n_steps=self.pitch_shift)
            
            # Salva in file temporaneo
            temp_pitched = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
            sf.write(temp_pitched.name, y_shifted, sr)
            temp_pitched.close()
            
            # Salva stato corrente
            was_playing = self.playing
            was_paused = self.paused
            position = self.current_position
            
            # Ricarica mixer con nuovo audio
            pygame.mixer.music.stop()
            pygame.mixer.music.load(temp_pitched.name)
            pygame.mixer.music.set_volume(self.volume)
            
            if was_playing and not was_paused:
                pygame.mixer.music.play(start=position)
                self.start_time = time.time() - position
                self.paused = False
            elif was_paused:
                pygame.mixer.music.play(start=position)
                pygame.mixer.music.pause()
                self.pause_time = time.time()
                self.paused = True
            
            # Pulisci file vecchio
            if self.temp_audio_file and self.temp_audio_file != self.original_audio_file and self.temp_audio_file != temp_pitched.name:
                try:
                    os.remove(self.temp_audio_file)
                except:
                    pass
            
            self.temp_audio_file = temp_pitched.name
            
            print(f"✓ Pitch modificato: {self.pitch_shift:+d} semitoni")
            
        except Exception as e:
            print(f"❌ Errore pitch shift: {e}")
    
    def cleanup(self) -> None:
        """
        Pulizia risorse
        """
        if self.temp_audio_file and os.path.exists(self.temp_audio_file):
            try:
                os.remove(self.temp_audio_file)
            except:
                pass
        
        if self.original_audio_file and os.path.exists(self.original_audio_file):
            try:
                os.remove(self.original_audio_file)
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
