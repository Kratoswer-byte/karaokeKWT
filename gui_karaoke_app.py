# -*- coding: utf-8 -*-
"""
KARAOKE CREATOR PRO - Interfaccia Grafica Moderna
Sistema ottimizzato con Demucs + Whisper + DP Alignment (>90% accuracy)
"""

import flet as ft
import os
import sys
import threading
import subprocess
import json
import shutil
from pathlib import Path
import time


class KaraokeCreatorApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.page.title = "🎤 Karaoke Creator Pro"
        self.page.window_width = 1230
        self.page.window_height = 744
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.padding = 0
        
        # Colori tema scuro moderno
        self.colors = {
            'primary': '#5865F2',      # Discord blu
            'secondary': '#4752C4',    # Blu scuro
            'success': '#57F287',      # Verde
            'warning': '#FEE75C',      # Giallo
            'danger': '#ED4245',       # Rosso
            'bg': '#36393F',           # Sfondo principale
            'card': '#2F3136',         # Card sfondo
            'sidebar': '#202225',      # Sidebar
            'input': '#40444B',        # Input background
            'text': '#DCDDDE',         # Testo principale
            'text_muted': '#96989D',   # Testo secondario
        }
        
        # Variabili stato
        self.youtube_url = ""
        self.audio_file = ""
        self.lyrics_text = ""
        self.title = ""
        self.artist = ""
        self.output_path = ""
        self.current_step = 0
        self.total_steps = 6
        self.processing = False
        self.history_file = "karaoke_history.json"
        
        # Build UI
        self.build_ui()
    
    def build_ui(self):
        """Costruisce l'interfaccia"""
        
        # Container principale
        main_container = ft.Container(
            content=ft.Row([
                self.build_sidebar(),
                self.build_main_content()
            ], spacing=0),
            bgcolor=self.colors['bg'],
            expand=True
        )
        
        self.page.add(main_container)
    
    def build_sidebar(self):
        """Sidebar con logo e info"""
        return ft.Container(
            width=280,
            bgcolor=self.colors['sidebar'],
            padding=20,
            content=ft.Column([
                # Logo
                ft.Container(
                    content=ft.Column([
                        ft.Icon(name=ft.Icons.MIC_ROUNDED, size=60, color=self.colors['primary']),
                        ft.Text("Karaoke Creator", size=24, weight=ft.FontWeight.BOLD, color=self.colors['text']),
                        ft.Text("PRO Edition", size=14, color=self.colors['text_muted']),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
                    padding=20,
                ),
                
                ft.Divider(color=self.colors['bg'], height=20),
                
                # Info sistema
                ft.Container(
                    content=ft.Column([
                        ft.Text("🚀 Sistema Ottimizzato", size=16, weight=ft.FontWeight.BOLD, color=self.colors['text']),
                        ft.Text("", size=1),
                        self.info_row("✅ Demucs", "Separazione vocale"),
                        self.info_row("✅ Whisper", "Riconoscimento AI"),
                        self.info_row("✅ DP Align", "Match >90%"),
                        self.info_row("✅ Skip Intro", "Rileva intro auto"),
                        self.info_row("✅ Gap Detection", "Sezioni instrumental"),
                        ft.Text("", size=1),
                        ft.Container(
                            content=ft.Text("Precisione: 90-93%", size=12, color=self.colors['success'], weight=ft.FontWeight.BOLD),
                            bgcolor=self.colors['card'],
                            padding=8,
                            border_radius=8,
                        )
                    ], spacing=8),
                    padding=15,
                    bgcolor=self.colors['card'],
                    border_radius=12,
                ),
                
                ft.Container(expand=True),  # Spacer
                
                # Footer
                ft.Text("v2.0 - Ottimizzato", size=11, color=self.colors['text_muted'], text_align=ft.TextAlign.CENTER),
            ], spacing=15, expand=True)
        )
    
    def info_row(self, icon_text, description):
        """Riga info"""
        return ft.Row([
            ft.Text(icon_text, size=12, color=self.colors['primary'], weight=ft.FontWeight.BOLD, width=80),
            ft.Text(description, size=11, color=self.colors['text_muted'], expand=True),
        ], spacing=5)
    
    def build_main_content(self):
        """Area principale"""
        
        # Tabs
        self.tabs = ft.Tabs(
            selected_index=0,
            animation_duration=300,
            tabs=[
                ft.Tab(
                    text="Crea Karaoke",
                    icon=ft.Icons.ADD_CIRCLE_OUTLINE,
                    content=self.build_create_tab()
                ),
                ft.Tab(
                    text="Riproduci",
                    icon=ft.Icons.PLAY_CIRCLE_OUTLINE,
                    content=self.build_play_tab()
                ),
                ft.Tab(
                    text="Storico",
                    icon=ft.Icons.HISTORY,
                    content=self.build_history_tab()
                ),
            ],
            expand=True,
        )
        
        return ft.Container(
            content=self.tabs,
            expand=True,
            bgcolor=self.colors['bg'],
        )
    
    def build_create_tab(self):
        """Tab creazione karaoke"""
        
        # Input URL YouTube
        self.youtube_input = ft.TextField(
            label="🔗 Link YouTube",
            hint_text="https://youtube.com/...",
            bgcolor=self.colors['input'],
            border_radius=6,
            color=self.colors['text'],
            text_size=12,
            height=36,
            expand=True,
        )
        
        # Bottone estrai info (mini icon)
        extract_btn = ft.IconButton(
            icon=ft.Icons.DOWNLOAD,
            icon_color="white",
            bgcolor=self.colors['primary'],
            tooltip="Estrai Info",
            on_click=self.extract_youtube_info,
        )
        
        # Bottone Google ricerca (mini icon)
        google_btn = ft.IconButton(
            icon=ft.Icons.SEARCH,
            icon_color="white",
            bgcolor=self.colors['success'],
            tooltip="Cerca Lyrics",
            on_click=self.open_google_lyrics,
        )
        
        # File audio locale (compatto)
        self.audio_file_input = ft.TextField(
            hint_text="📁 Oppure file MP3 locale...",
            bgcolor=self.colors['input'],
            border_radius=6,
            color=self.colors['text'],
            text_size=12,
            height=36,
            read_only=True,
            expand=True,
        )
        
        browse_btn = ft.IconButton(
            icon=ft.Icons.FOLDER_OPEN,
            icon_color="white",
            bgcolor=self.colors['sidebar'],
            tooltip="Sfoglia",
            on_click=self.browse_audio_file,
        )
        
        # Info canzone (compatti, senza label)
        self.title_input = ft.TextField(
            hint_text="🎵 Titolo canzone",
            bgcolor=self.colors['input'],
            border_radius=6,
            color=self.colors['text'],
            text_size=13,
            height=40,
        )
        
        self.artist_input = ft.TextField(
            hint_text="🎤 Artista",
            bgcolor=self.colors['input'],
            border_radius=6,
            color=self.colors['text'],
            text_size=13,
            height=40,
        )
        
        # Lyrics (molto compatto)
        self.lyrics_input = ft.TextField(
            hint_text="📝 Incolla lyrics qui...",
            multiline=True,
            min_lines=4,
            max_lines=4,
            bgcolor=self.colors['input'],
            border_radius=6,
            color=self.colors['text'],
            text_size=11,
        )
        
        # Progress (mini)
        self.progress_bar = ft.ProgressBar(
            value=0,
            height=4,
            color=self.colors['primary'],
            bgcolor=self.colors['input'],
        )
        
        self.progress_text = ft.Text(
            "Pronto",
            size=11,
            color=self.colors['text_muted'],
            text_align=ft.TextAlign.CENTER,
        )
        
        # Log area (GRANDE - tutta larghezza)
        self.log_expanded = False
        self.log_area = ft.TextField(
            hint_text="Log processo...",
            multiline=True,
            min_lines=6,
            max_lines=6,
            bgcolor=self.colors['card'],
            border_radius=6,
            color=self.colors['text'],
            read_only=True,
            value="Pronto\n",
            text_size=11,
        )
        
        # Pulsanti log (mini)
        expand_log_btn = ft.IconButton(
            icon=ft.Icons.EXPAND_MORE,
            icon_color="white",
            bgcolor=self.colors['secondary'],
            tooltip="Espandi log",
            on_click=self.toggle_log_size,
        )
        
        copy_log_btn = ft.IconButton(
            icon=ft.Icons.COPY,
            icon_color="white",
            bgcolor=self.colors['primary'],
            tooltip="Copia log",
            on_click=self.copy_log_to_clipboard,
        )
        
        self.expand_log_btn = expand_log_btn  # Salva riferimento
        
        # Bottone crea (compatto)
        self.create_btn = ft.ElevatedButton(
            "🚀 CREA",
            bgcolor=self.colors['success'],
            color="white",
            height=38,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=10),
            ),
            on_click=self.start_creation,
        )
        
        # Layout (super compatto - riorganizzato)
        return ft.Container(
            content=ft.Column([
                # Riga 1: Audio + Info affiancati
                ft.Row([
                    # Colonna 1: Audio
                    ft.Container(
                        content=ft.Column([
                            ft.Text("📁 Audio", size=13, weight=ft.FontWeight.BOLD, color=self.colors['text']),
                            ft.Row([self.youtube_input, extract_btn, google_btn], spacing=4),
                            ft.Row([self.audio_file_input, browse_btn], spacing=4),
                        ], spacing=4),
                        bgcolor=self.colors['card'],
                        border_radius=8,
                        padding=8,
                        expand=1,
                    ),
                    # Colonna 2: Info
                    ft.Container(
                        content=ft.Column([
                            ft.Text("🎵 Info", size=13, weight=ft.FontWeight.BOLD, color=self.colors['text']),
                            self.title_input,
                            self.artist_input,
                        ], spacing=4),
                        bgcolor=self.colors['card'],
                        border_radius=8,
                        padding=8,
                        expand=1,
                    ),
                ], spacing=6),
                
                # Riga 2: Lyrics (tutta larghezza)
                ft.Container(
                    content=ft.Column([
                        ft.Text("📝 Lyrics", size=13, weight=ft.FontWeight.BOLD, color=self.colors['text']),
                        self.lyrics_input,
                    ], spacing=4),
                    bgcolor=self.colors['card'],
                    border_radius=8,
                    padding=8,
                ),
                
                # Riga 3: Processo (tutta larghezza, GRANDE)
                ft.Container(
                    content=ft.Column([
                        ft.Text("⏳ Processo", size=13, weight=ft.FontWeight.BOLD, color=self.colors['text']),
                        self.progress_text,
                        self.progress_bar,
                    ], spacing=4),
                    bgcolor=self.colors['card'],
                    border_radius=8,
                    padding=8,
                ),
                
                # Riga 4: Log (tutta larghezza, GRANDE)
                ft.Container(
                    content=ft.Column([
                        ft.Row([
                            ft.Text("📋 Log", size=13, weight=ft.FontWeight.BOLD, color=self.colors['text']),
                            expand_log_btn,
                            copy_log_btn,
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        self.log_area,
                    ], spacing=4),
                    bgcolor=self.colors['card'],
                    border_radius=8,
                    padding=8,
                ),
                
                # Riga 5: Bottone CREA centrato
                ft.Container(
                    content=self.create_btn,
                    alignment=ft.alignment.center,
                    padding=ft.padding.only(top=4),
                ),
                
            ], scroll=ft.ScrollMode.AUTO, spacing=6),
            padding=8,
            expand=True,
        )
    
    def create_card(self, title, controls):
        """Crea una card con titolo"""
        return ft.Container(
            content=ft.Column([
                ft.Text(title, size=18, weight=ft.FontWeight.BOLD, color=self.colors['text']),
                ft.Container(height=10),
                *controls
            ], spacing=10),
            bgcolor=self.colors['card'],
            border_radius=12,
            padding=20,
        )
    
    def build_history_tab(self):
        """Tab storico conversioni"""
        self.history_list = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=10,
        )
        
        # Pulsante ricarica
        reload_btn = ft.ElevatedButton(
            "🔄 Ricarica Storico",
            icon=ft.Icons.REFRESH,
            on_click=lambda e: self.load_history(),
            bgcolor=self.colors['primary'],
            color="white",
        )
        
        # Carica storico all'avvio
        self.load_history()
        
        return ft.Container(
            content=ft.Column([
                ft.Text("📚 Storico Conversioni", size=20, weight=ft.FontWeight.BOLD),
                reload_btn,
                ft.Divider(),
                self.history_list,
            ]),
            padding=20,
        )
    
    def load_history(self):
        """Carica e mostra lo storico"""
        self.history_list.controls.clear()
        
        if not os.path.exists(self.history_file):
            self.history_list.controls.append(
                ft.Text("Nessuna conversione nello storico", color="grey")
            )
            if hasattr(self, 'page'):
                self.page.update()
            return
        
        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
            
            for entry in history:
                card = ft.Card(
                    content=ft.Container(
                        content=ft.Column([
                            ft.Row([
                                ft.Icon(ft.Icons.MUSIC_NOTE, color=self.colors['primary']),
                                ft.Column([
                                    ft.Text(f"{entry.get('title', 'N/A')}", weight=ft.FontWeight.BOLD),
                                    ft.Text(f"🎤 {entry.get('artist', 'N/A')}", size=12, color="grey"),
                                ], spacing=2),
                            ]),
                            ft.Text(f"📅 {entry.get('timestamp', 'N/A')}", size=11, color="grey"),
                            ft.Row([
                                ft.ElevatedButton(
                                    "▶️ Riproduci",
                                    on_click=lambda e, path=entry.get('output_file'): self.play_from_history(path),
                                    bgcolor=self.colors['primary'],
                                    color="white",
                                ),
                                ft.TextButton(
                                    "🔗 YouTube",
                                    on_click=lambda e, url=entry.get('youtube_url'): self.open_youtube(url),
                                    disabled=not entry.get('youtube_url'),
                                ),
                            ]),
                        ], spacing=10),
                        padding=15,
                    )
                )
                self.history_list.controls.append(card)
            
            if hasattr(self, 'page'):
                self.page.update()
        except Exception as e:
            self.history_list.controls.append(
                ft.Text(f"Errore caricamento storico: {e}", color="red")
            )
            if hasattr(self, 'page'):
                self.page.update()
    
    def play_from_history(self, ktw_path):
        """Riproduci karaoke dallo storico"""
        if ktw_path and os.path.exists(ktw_path):
            self.ktw_file_path.value = ktw_path
            self.page.update()
            self.tabs.selected_index = 1  # Vai al tab Riproduci
            self.page.update()
            self.play_karaoke(None)
        else:
            self.show_error(f"File non trovato: {ktw_path}")
    
    def open_youtube(self, url):
        """Apri link YouTube"""
        if url:
            import webbrowser
            webbrowser.open(url)
    
    def build_play_tab(self):
        """Tab riproduzione"""
        
        self.ktw_file_input = ft.TextField(
            label="📄 File Karaoke (.ktw)",
            hint_text="Seleziona un file .ktw da riprodurre",
            bgcolor=self.colors['input'],
            border_radius=8,
            color=self.colors['text'],
            read_only=True,
            expand=True,
        )
        
        browse_ktw_btn = ft.ElevatedButton(
            "📂 Sfoglia",
            bgcolor=self.colors['sidebar'],
            color="white",
            on_click=self.browse_ktw_file,
        )
        
        play_btn = ft.ElevatedButton(
            "▶️ RIPRODUCI",
            bgcolor=self.colors['primary'],
            color="white",
            height=50,
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=10),
            ),
            on_click=self.play_karaoke,
        )
        
        return ft.Container(
            content=ft.Column([
                self.create_card("🎬 Seleziona File Karaoke", [
                    ft.Row([self.ktw_file_input, browse_ktw_btn], spacing=10),
                ]),
                
                ft.Container(
                    content=play_btn,
                    alignment=ft.alignment.center,
                    padding=ft.padding.only(top=20),
                ),
                
                ft.Container(expand=True),
                
                ft.Container(
                    content=ft.Column([
                        ft.Text("ℹ️ Info Player", size=16, weight=ft.FontWeight.BOLD),
                        ft.Text("• Audio: Strumentale senza voce (Demucs)", size=12),
                        ft.Text("• Lyrics: Sincronizzate con precisione >90%", size=12),
                        ft.Text("• Gap Detection: Mostra INSTRUMENTAL nelle pause", size=12),
                    ], spacing=5),
                    bgcolor=self.colors['card'],
                    border_radius=12,
                    padding=20,
                )
            ], spacing=20),
            padding=20,
            expand=True,
        )
    
    # ============================================================================
    # EVENT HANDLERS
    # ============================================================================
    
    def extract_youtube_info(self, e):
        """Estrae info da YouTube"""
        url = self.youtube_input.value.strip() if self.youtube_input.value else ""
        
        if not url:
            self.show_error("Inserisci un URL YouTube!")
            return
        
        if not ('youtube.com' in url or 'youtu.be' in url):
            self.show_error("URL non valido! Deve essere un link YouTube.")
            return
        
        self.log("📥 Estrazione info da YouTube...")
        self.log(f"URL: {url}")
        self.log(f"Lunghezza URL: {len(url)} caratteri")
        
        def extract_thread():
            try:
                # Usa yt-dlp come modulo Python - estrae artist e title dai metadati
                self.log("Tentativo 1: py -m yt_dlp...")
                
                result = subprocess.run([
                    'py', '-m', 'yt_dlp',
                    '--no-warnings',
                    '--skip-download',
                    '-O', '%(artist)s',
                    '-O', '%(track)s',
                    url
                ], capture_output=True, text=True, encoding='utf-8', timeout=30)
                
                self.log(f"Return code: {result.returncode}")
                
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')
                    self.log(f"Output righe: {len(lines)}")
                    
                    # Prova a usare artist/track dai metadati
                    if len(lines) >= 2 and lines[0] != 'NA' and lines[1] != 'NA':
                        self.artist_input.value = lines[0]
                        self.title_input.value = lines[1]
                        self.page.update()
                        self.log(f"✅ Artista: {lines[0]}")
                        self.log(f"✅ Titolo: {lines[1]}")
                    else:
                        # Fallback: prova a parsare il titolo del video
                        self.log("⚠️ Metadati non disponibili, uso titolo video...")
                        result2 = subprocess.run([
                            'py', '-m', 'yt_dlp',
                            '--no-warnings',
                            '--skip-download',
                            '-O', '%(title)s',
                            url
                        ], capture_output=True, text=True, encoding='utf-8', timeout=30)
                        
                        if result2.returncode == 0:
                            video_title = result2.stdout.strip()
                            # Cerca pattern "Artista - Titolo"
                            if ' - ' in video_title:
                                parts = video_title.split(' - ', 1)
                                self.artist_input.value = parts[0].strip()
                                self.title_input.value = parts[1].strip()
                            else:
                                self.title_input.value = video_title
                            self.page.update()
                            self.log(f"✅ Titolo: {self.title_input.value}")
                            self.log(f"✅ Artista: {self.artist_input.value}")
                else:
                    self.log(f"⚠️ Errore stderr: {result.stderr}")
                    # Prova comando diretto
                    try:
                        self.log("Tentativo 2: yt-dlp diretto...")
                        result = subprocess.run([
                            'yt-dlp',
                            '--no-warnings',
                            '--skip-download',
                            '-O', '%(title)s',
                            '-O', '%(uploader)s',
                            url
                        ], capture_output=True, text=True, encoding='utf-8', timeout=30)
                        
                        if result.returncode == 0:
                            lines = result.stdout.strip().split('\n')
                            if len(lines) >= 2:
                                self.title_input.value = lines[0]
                                self.artist_input.value = lines[1].split(' - ')[0] if ' - ' in lines[1] else lines[1]
                                self.page.update()
                                self.log(f"✅ Titolo: {lines[0]}")
                                self.log(f"✅ Artista: {self.artist_input.value}")
                        else:
                            self.log(f"⚠️ Impossibile estrarre info: {result.stderr}")
                    except FileNotFoundError:
                        self.log("❌ yt-dlp non trovato! Installa con: py -m pip install yt-dlp")
                    except Exception as e2:
                        self.log(f"❌ Errore tentativo 2: {e2}")
            except subprocess.TimeoutExpired:
                self.log("❌ Timeout: yt-dlp non risponde dopo 30s")
            except Exception as ex:
                self.log(f"❌ Errore estrazione: {ex}")
                import traceback
                self.log(traceback.format_exc())
        
        threading.Thread(target=extract_thread, daemon=True).start()
    
    def open_google_lyrics(self, e):
        """Apre Google per cercare lyrics"""
        title = self.title_input.value
        artist = self.artist_input.value
        
        if not title:
            self.show_error("Inserisci prima il titolo!")
            return
        
        query = f"{title} {artist} lyrics".replace(' ', '+')
        url = f"https://www.google.com/search?q={query}"
        
        import webbrowser
        webbrowser.open(url)
        self.log(f"🔍 Aperto browser per cercare lyrics: {title}")
    
    def copy_log_to_clipboard(self, e):
        """Copia il contenuto del log negli appunti"""
        try:
            log_text = self.log_area.value
            if not log_text or log_text == "In attesa di avvio...\n":
                self.show_error("Log vuoto!")
                return
            
            # Copia negli appunti
            self.page.set_clipboard(log_text)
            
            # Feedback visivo
            original_text = e.control.text
            original_bgcolor = e.control.bgcolor
            e.control.text = "✅ Copiato!"
            e.control.bgcolor = self.colors['success']
            self.page.update()
            
            # Ripristina dopo 1.5s
            import time
            def reset():
                time.sleep(1.5)
                e.control.text = original_text
                e.control.bgcolor = original_bgcolor
                self.page.update()
            
            threading.Thread(target=reset, daemon=True).start()
            
        except Exception as ex:
            self.show_error(f"Errore copia: {ex}")
    
    def toggle_log_size(self, e):
        """Espande/Comprimi area log"""
        try:
            if self.log_expanded:
                # Comprimi
                self.log_area.min_lines = 6
                self.log_area.max_lines = 6
                self.expand_log_btn.icon = ft.Icons.EXPAND_MORE
                self.expand_log_btn.tooltip = "Espandi log"
                self.log_expanded = False
            else:
                # Espandi
                self.log_area.min_lines = 12
                self.log_area.max_lines = 12
                self.expand_log_btn.icon = ft.Icons.EXPAND_LESS
                self.expand_log_btn.tooltip = "Comprimi log"
                self.log_expanded = True
            
            self.page.update()
            
        except Exception as ex:
            self.show_error(f"Errore toggle: {ex}")
    
    def browse_audio_file(self, e):
        """Sfoglia file audio"""
        def on_result(e: ft.FilePickerResultEvent):
            if e.files:
                self.audio_file_input.value = e.files[0].path
                self.audio_file = e.files[0].path
                self.log(f"📁 File selezionato: {Path(e.files[0].path).name}")
                self.page.update()
        
        file_picker = ft.FilePicker(on_result=on_result)
        self.page.overlay.append(file_picker)
        self.page.update()
        file_picker.pick_files(
            allowed_extensions=['mp3', 'wav', 'm4a'],
            dialog_title="Seleziona file audio"
        )
    
    def browse_ktw_file(self, e):
        """Sfoglia file KTW"""
        def on_result(e: ft.FilePickerResultEvent):
            if e.files:
                self.ktw_file_input.value = e.files[0].path
                self.page.update()
        
        file_picker = ft.FilePicker(on_result=on_result)
        self.page.overlay.append(file_picker)
        self.page.update()
        file_picker.pick_files(
            allowed_extensions=['ktw'],
            dialog_title="Seleziona file karaoke"
        )
    
    def start_creation(self, e):
        """Avvia creazione karaoke"""
        
        # Validazione
        if not self.youtube_input.value and not self.audio_file:
            self.show_error("Specifica un URL YouTube o un file audio!")
            return
        
        if not self.title_input.value:
            self.show_error("Inserisci il titolo!")
            return
        
        if not self.lyrics_input.value.strip():
            self.show_error("Inserisci il testo della canzone!")
            return
        
        # Disabilita bottone
        self.create_btn.disabled = True
        self.create_btn.text = "⏳ Elaborazione..."
        self.page.update()
        
        # Avvia processo in thread
        threading.Thread(target=self.process_karaoke, daemon=True).start()
    
    def process_karaoke(self):
        """Processo completo di creazione karaoke"""
        
        import time
        from datetime import datetime
        
        start_time = time.time()
        
        try:
            self.processing = True
            self.current_step = 0
            
            self.log("="*70)
            self.log("🚀 AVVIO CREAZIONE KARAOKE")
            self.log("="*70)
            self.log(f"⏰ Inizio: {datetime.now().strftime('%H:%M:%S')}")
            self.log(f"📝 Titolo: {self.title_input.value}")
            self.log(f"🎤 Artista: {self.artist_input.value}")
            
            # Prepara output
            safe_title = "".join(c for c in self.title_input.value if c.isalnum() or c in (' ', '-', '_')).strip()
            self.output_path = f"{safe_title}.ktw"
            self.log(f"💾 Output: {self.output_path}")
            self.log("")
            
            # Step 1: Download/Copia audio
            step1_start = time.time()
            self.log("─" * 70)
            self.log("📥 STEP 1/6: ACQUISIZIONE AUDIO")
            self.log("─" * 70)
            
            if self.youtube_input.value:
                self.update_progress(1, "📥 Download da YouTube...")
                self.log(f"🌐 URL: {self.youtube_input.value}")
                self.download_youtube()
                audio_path = "temp_youtube_audio.mp3"
            else:
                audio_path = self.audio_file
                self.update_progress(1, "📁 File audio caricato")
                self.log(f"📁 File locale: {audio_path}")
            
            # Verifica audio esiste
            if not os.path.exists(audio_path):
                raise Exception(f"File audio non trovato: {audio_path}")
            
            audio_size_mb = os.path.getsize(audio_path) / 1024 / 1024
            step1_duration = time.time() - step1_start
            self.log(f"✅ Audio pronto: {audio_size_mb:.2f} MB")
            self.log(f"⏱️  Durata step: {step1_duration:.1f}s")
            self.log("")
            
            # Step 2: Salva lyrics
            step2_start = time.time()
            self.log("─" * 70)
            self.log("📝 STEP 2/6: PREPARAZIONE TESTO")
            self.log("─" * 70)
            self.update_progress(2, "📝 Preparazione testo...")
            
            lyrics_path = "temp_lyrics.txt"
            
            # PULIZIA LYRICS: Rimuovi righe vuote e normalizza
            raw_lyrics = self.lyrics_input.value.strip()
            lyrics_lines_raw = raw_lyrics.split('\n')
            
            # Filtra righe vuote e rimuovi spazi extra
            lyrics_lines = [line.strip() for line in lyrics_lines_raw if line.strip()]
            cleaned_lyrics = '\n'.join(lyrics_lines)
            
            lyrics_words = len(cleaned_lyrics.split())
            
            self.log(f"📄 Righe originali: {len(lyrics_lines_raw)}")
            self.log(f"📄 Righe dopo pulizia: {len(lyrics_lines)} (rimosse {len(lyrics_lines_raw) - len(lyrics_lines)} righe vuote)")
            
            with open(lyrics_path, 'w', encoding='utf-8') as f:
                f.write(cleaned_lyrics)
            
            step2_duration = time.time() - step2_start
            self.log(f"📝 Parole totali: {lyrics_words}")
            self.log(f"💾 File: {lyrics_path}")
            self.log(f"✅ Testo pulito e salvato")
            self.log(f"⏱️  Durata step: {step2_duration:.1f}s")
            self.log("")
            
            # Step 3: Demucs separazione vocale
            step3_start = time.time()
            self.log("─" * 70)
            self.log("🎵 STEP 3/6: SEPARAZIONE VOCALE (Demucs)")
            self.log("─" * 70)
            self.update_progress(3, "🎵 Separazione vocale Demucs (2 min)...")
            self.log("🔧 Modello: htdemucs (Hybrid Transformer)")
            self.log("⚙️  Separazione: vocals + instrumental")
            self.log("⏳ Questo può richiedere 1-2 minuti...")
            
            self.run_demucs(audio_path)
            
            # Verifica output Demucs
            if not os.path.exists('processed_vocals_demucs.wav'):
                raise Exception("Demucs non ha prodotto processed_vocals_demucs.wav")
            
            vocals_size = os.path.getsize('processed_vocals_demucs.wav') / 1024 / 1024
            step3_duration = time.time() - step3_start
            
            self.log(f"✅ Vocals estratti: {vocals_size:.2f} MB (16kHz mono)")
            
            if os.path.exists('processed_instrumental_demucs.wav'):
                inst_size = os.path.getsize('processed_instrumental_demucs.wav') / 1024 / 1024
                self.log(f"✅ Instrumental estratto: {inst_size:.2f} MB (44kHz stereo)")
            
            self.log(f"⏱️  Durata step: {step3_duration:.1f}s ({step3_duration/60:.1f} min)")
            self.log("")
            
            # Step 4: Whisper trascrizione
            step4_start = time.time()
            self.log("─" * 70)
            self.log("🎤 STEP 4/6: TRASCRIZIONE AUDIO (Whisper)")
            self.log("─" * 70)
            self.update_progress(4, "🎤 Trascrizione Whisper (3-4 min)...")
            self.log("🔧 Modello: MEDIUM (1.5GB)")
            self.log("🌍 Lingua: Italiano")
            self.log("⚙️  Features: word_timestamps=True")
            self.log("⏳ Questo può richiedere 3-4 minuti...")
            
            self.run_whisper()
            
            # Verifica output Whisper
            if not os.path.exists('whisper_result_temp.json'):
                raise Exception("Whisper non ha prodotto whisper_result_temp.json")
            
            # Leggi risultati Whisper per statistiche
            import json
            with open('whisper_result_temp.json', 'r', encoding='utf-8') as f:
                whisper_data = json.load(f)
            
            total_words = sum(len(seg.get('words', [])) for seg in whisper_data.get('segments', []))
            step4_duration = time.time() - step4_start
            
            self.log(f"✅ Trascrizione completata")
            self.log(f"📊 Parole riconosciute: {total_words}")
            self.log(f"📊 Segmenti: {len(whisper_data.get('segments', []))}")
            self.log(f"⏱️  Durata step: {step4_duration:.1f}s ({step4_duration/60:.1f} min)")
            self.log("")
            
            # Step 5: DP Alignment + Gap Detection
            step5_start = time.time()
            self.log("─" * 70)
            self.log("🔗 STEP 5/6: ALLINEAMENTO TESTO-AUDIO")
            self.log("─" * 70)
            self.update_progress(5, "🔗 Allineamento DP + Gap Detection...")
            self.log("🔧 Algoritmo: Dynamic Programming Optimized")
            self.log("⚙️  Parametri: α=1.0, β=0.15, gap_penalty=0.5")
            self.log("🔍 Fuzzy matching: 70% threshold")
            self.log("🎵 Skip intro: Rilevamento automatico")
            self.log("♪  Gap detection: ≥5s → INSTRUMENTAL marker")
            
            self.run_dp_alignment(lyrics_path)
            
            # Verifica output finale
            if not os.path.exists(self.output_path):
                raise Exception(f"File KTW non creato: {self.output_path}")
            
            step5_duration = time.time() - step5_start
            self.log(f"⏱️  Durata step: {step5_duration:.1f}s")
            self.log("")
            
            # Step 6: Finalizzazione
            self.update_progress(6, "✅ Completato!")
            
            total_duration = time.time() - start_time
            output_size = os.path.getsize(self.output_path) / 1024 / 1024
            
            self.log("─" * 70)
            self.log("✅ STEP 6/6: FINALIZZAZIONE")
            self.log("─" * 70)
            self.log(f"📦 Creazione file KTW ZIP...")
            self.log(f"💾 File: {self.output_path}")
            self.log(f"📊 Dimensione: {output_size:.2f} MB")
            self.log("")
            
            self.log("="*70)
            self.log("🎉 KARAOKE CREATO CON SUCCESSO!")
            self.log("="*70)
            self.log(f"⏰ Inizio: {datetime.fromtimestamp(start_time).strftime('%H:%M:%S')}")
            self.log(f"⏰ Fine: {datetime.now().strftime('%H:%M:%S')}")
            self.log(f"⏱️  Tempo totale: {total_duration:.1f}s ({total_duration/60:.1f} min)")
            self.log("")
            self.log("📊 STATISTICHE:")
            self.log(f"  • Righe lyrics: {len(lyrics_lines)}")
            self.log(f"  • Parole lyrics: {lyrics_words}")
            self.log(f"  • Parole Whisper: {total_words}")
            self.log(f"  • Audio originale: {audio_size_mb:.2f} MB")
            self.log(f"  • Vocals: {vocals_size:.2f} MB")
            if os.path.exists('processed_instrumental_demucs.wav'):
                self.log(f"  • Instrumental: {inst_size:.2f} MB")
            self.log(f"  • Output finale: {output_size:.2f} MB")
            self.log("")
            self.log("🎵 PER RIPRODURRE:")
            self.log("  1. Vai al tab 'Riproduci'")
            self.log("  2. Clicca 'Seleziona KTW'")
            self.log(f"  3. Scegli: {self.output_path}")
            self.log("  4. Premi ▶️ Play")
            self.log("")
            
            # Salva nello storico
            self.save_to_history(
                title=self.title_input.value,
                artist=self.artist_input.value,
                youtube_url=self.youtube_input.value,
                lyrics=self.lyrics_input.value
            )
            
            self.show_success(f"Karaoke creato!\n\n{self.output_path}\n\n⏱️ Tempo: {total_duration/60:.1f} min")
            
        except Exception as ex:
            error_duration = time.time() - start_time
            
            self.log("")
            self.log("="*70)
            self.log("❌ ERRORE DURANTE ELABORAZIONE")
            self.log("="*70)
            self.log(f"⏰ Timestamp: {datetime.now().strftime('%H:%M:%S')}")
            self.log(f"⏱️  Tempo trascorso: {error_duration:.1f}s ({error_duration/60:.1f} min)")
            self.log(f"📍 Step corrente: {self.current_step}/6")
            self.log(f"❌ Errore: {ex}")
            self.log("")
            self.log("📋 TRACEBACK COMPLETO:")
            self.log("─" * 70)
            import traceback
            self.log(traceback.format_exc())
            self.log("─" * 70)
            self.log("")
            self.log("💡 SUGGERIMENTI:")
            self.log("  • Verifica che tutte le dipendenze siano installate")
            self.log("  • Controlla che l'URL YouTube sia valido")
            self.log("  • Assicurati che il testo sia corretto")
            self.log("  • Consulta: INSTALLAZIONE_DIPENDENZE.md")
            self.log("")
            
            self.show_error(f"Errore durante elaborazione:\n\n{ex}\n\nControlla il log per dettagli.")
        
        finally:
            self.processing = False
            self.create_btn.disabled = False
            self.create_btn.text = "🚀 CREA KARAOKE"
            self.page.update()
    
    def download_youtube(self):
        """Download audio da YouTube con progress"""
        try:
            import yt_dlp
            import time
            
            # Variabili per tracking progress
            last_update = [0]  # Lista per permettere modifica in nested function
            last_percent = [0]
            
            # Progress hook per mostrare percentuale download
            def progress_hook(d):
                current_time = time.time()
                
                if d['status'] == 'downloading':
                    # Aggiorna solo ogni 0.5 secondi per non sovraccaricare
                    if current_time - last_update[0] >= 0.5:
                        if 'total_bytes' in d:
                            downloaded = d.get('downloaded_bytes', 0)
                            total = d['total_bytes']
                            percent = (downloaded / total) * 100
                            speed = d.get('speed', 0)
                            speed_mb = speed / 1024 / 1024 if speed else 0
                            eta = d.get('eta', 0)
                            
                            # Mostra solo se percentuale cambiata di almeno 1%
                            if abs(percent - last_percent[0]) >= 1.0:
                                self.log(f"  📥 {percent:.0f}% | {downloaded/1024/1024:.1f}/{total/1024/1024:.1f} MB | {speed_mb:.1f} MB/s | ETA: {eta}s")
                                last_percent[0] = percent
                                last_update[0] = current_time
                        elif '_percent_str' in d:
                            percent_str = d['_percent_str'].strip()
                            self.log(f"  📥 Progress: {percent_str}")
                            last_update[0] = current_time
                            
                elif d['status'] == 'finished':
                    filename = d.get('filename', 'file')
                    filesize = d.get('total_bytes', 0) / 1024 / 1024
                    self.log(f"  ✅ Download completato ({filesize:.1f} MB)")
                    
                elif d['status'] == 'error':
                    self.log(f"  ❌ Errore durante download")
            
            # Opzioni yt-dlp
            ydl_opts = {
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'outtmpl': 'temp_youtube_audio.%(ext)s',
                'quiet': True,
                'no_warnings': True,
                'progress_hooks': [progress_hook],
                'ffmpeg_location': 'C:\\ffmpeg\\bin',
            }
            
            self.log("  🚀 Avvio download con yt-dlp...")
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([self.youtube_input.value])
            
            self.log("  ✅ Download e conversione completati")
            
        except ImportError:
            # Fallback a subprocess se import fallisce
            self.log("  ⚠️ Fallback a subprocess (no progress)")
            cmd = [
                'py', '-m', 'yt_dlp',
                '-x',
                '--audio-format', 'mp3',
                '--audio-quality', '0',
                '-o', 'temp_youtube_audio.%(ext)s',
                self.youtube_input.value
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
            
            if result.returncode != 0:
                raise Exception(f"Errore download: {result.stderr}")
            
            self.log("  ✅ Download completato")
            
        except Exception as e:
            self.log(f"  ❌ Errore: {e}")
            raise Exception(f"yt-dlp error: {e}")
    
    def run_demucs(self, audio_path):
        """Esegue Demucs per separare vocals/instrumental"""
        
        import time
        demucs_start = time.time()
        
        # Copia audio a temp se necessario
        if audio_path != "temp_youtube_audio.mp3":
            self.log(f"  📋 Copia {audio_path} → temp_youtube_audio.mp3")
            shutil.copy2(audio_path, "temp_youtube_audio.mp3")
        
        self.log("  🚀 Avvio Demucs htdemucs...")
        self.log("  💿 Prima esecuzione? Scarica modello ~700MB (può richiedere 5-10 min)")
        self.log("  📊 Il download NON mostra progressione, ma sta funzionando!")
        self.log("  ⏳ Attendi pazientemente...")
        self.log("")
        
        # Avvia processo con output in tempo reale
        process = subprocess.Popen(
            ['py', 'quick_demucs.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            bufsize=1
        )
        
        # Leggi output in tempo reale
        output_lines = []
        step_keywords = ['Step 1:', 'Step 2:', 'Step 3:', 'Step 4a:', 'Step 4b:', 'SUCCESSO']
        
        for line in process.stdout:
            line = line.strip()
            if line:
                output_lines.append(line)
                # Mostra TUTTI i log in tempo reale per debug
                self.log(f"  [Demucs] {line}")
        
        # Attendi completamento
        stderr_output = process.stderr.read()
        if stderr_output:
            self.log(f"  ⚠️ Demucs stderr: {stderr_output[:500]}")
        
        process.wait()
        
        demucs_duration = time.time() - demucs_start
        
        if process.returncode != 0:
            self.log(f"  ❌ Errore Demucs:")
            for line in stderr_output.split('\n'):
                if line.strip():
                    self.log(f"    {line}")
            raise Exception(f"Errore Demucs: {stderr_output}")
        
        self.log(f"  ✅ Separazione completata in {demucs_duration:.1f}s ({demucs_duration/60:.1f} min)")
    
    def run_whisper(self):
        """Esegue Whisper su vocals"""
        import time
        whisper_start = time.time()
        
        self.log("  🚀 Caricamento modello Whisper MEDIUM...")
        self.log("  💿 Prima esecuzione? Download automatico ~1.5GB")
        
        # Script Whisper con progress e UTF-8 fix
        whisper_code = """
import whisper
import json
import sys
import time
import io

# Fix encoding per Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

print("▶️  Caricamento modello...", flush=True)
start = time.time()
model = whisper.load_model('medium')
print(f"✓ Modello caricato in {time.time()-start:.1f}s", flush=True)

print("▶️  Analisi audio...", flush=True)
result = model.transcribe('processed_vocals_demucs.wav', word_timestamps=True, language='it', verbose=False)

print("▶️  Salvataggio risultati...", flush=True)
with open('whisper_result_temp.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False)

total_words = sum(len(seg.get('words', [])) for seg in result['segments'])
print(f"✓ Parole riconosciute: {total_words}", flush=True)
print(f"✓ Segmenti: {len(result['segments'])}", flush=True)
"""
        
        with open('temp_whisper_run.py', 'w', encoding='utf-8') as f:
            f.write(whisper_code)
        
        # Avvia processo con output in tempo reale
        self.log("  ⏳ Trascrizione in corso...")
        
        process = subprocess.Popen(
            ['py', 'temp_whisper_run.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            bufsize=1
        )
        
        # Leggi output in tempo reale
        for line in process.stdout:
            line = line.strip()
            if line:
                # Mostra TUTTI i log di Whisper
                self.log(f"    [Whisper] {line}")
        
        # Attendi completamento
        stderr_output = process.stderr.read()
        if stderr_output:
            # Mostra anche stderr (può contenere progress bar)
            for line in stderr_output.split('\n')[:10]:  # Prime 10 righe
                if line.strip():
                    self.log(f"    [Whisper stderr] {line.strip()}")
        
        process.wait()
        
        whisper_duration = time.time() - whisper_start
        
        if process.returncode != 0:
            self.log(f"  ❌ Errore Whisper:")
            for line in stderr_output.split('\n'):
                if line.strip():
                    self.log(f"    {line}")
            raise Exception(f"Errore Whisper: {stderr_output}")
        
        self.log(f"  ✅ Trascrizione completata in {whisper_duration:.1f}s ({whisper_duration/60:.1f} min)")
    
    def run_dp_alignment(self, lyrics_path):
        """Esegue DP alignment con gap detection integrato"""
        import time
        dp_start = time.time()
        
        self.log("  🚀 Avvio DP alignment ottimizzato...")
        self.log("  🔍 Matching lyrics con trascrizione Whisper...")
        
        # Avvia processo con output in tempo reale
        process = subprocess.Popen(
            ['py', 'karaoke_dp_optimized.py', 
             lyrics_path, 
             'processed_vocals_demucs.wav',
             'temp_output.ktw'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            bufsize=1
        )
        
        # Leggi output in tempo reale
        progress_keywords = ['FASE', 'Caricamento', 'DP alignment', 'Matched', 'Gap detection', 
                           'Scrittura', 'COMPLETATO', 'parole', 'confidence']
        
        for line in process.stdout:
            line = line.strip()
            if line:
                # Filtra solo linee importanti
                if any(keyword in line for keyword in progress_keywords):
                    # Rimuovi bordi decorativi
                    if '=' not in line or 'FASE' in line or 'COMPLETATO' in line:
                        self.log(f"    {line}")
                elif line.startswith('🚀') or line.startswith('✅') or line.startswith('📊'):
                    self.log(f"    {line}")
        
        # Attendi completamento
        stderr_output = process.stderr.read()
        result_code = process.wait()
        
        dp_duration = time.time() - dp_start
        
        if result_code != 0:
            self.log(f"  ❌ Errore DP Alignment:")
            for line in stderr_output.split('\n'):
                if line.strip():
                    self.log(f"    {line}")
            raise Exception(f"Errore DP Alignment: {stderr_output}")
        
        # Carica il risultato DP e aggiungi gap detection + export con instrumental
        self.log("  ♪  Gap detection + export finale...")
        self.finalize_ktw('temp_output.ktw', lyrics_path)
        
        self.log(f"  ✅ Allineamento completato in {dp_duration:.1f}s")
    
    def finalize_ktw(self, temp_ktw, lyrics_path):
        """Finalizza KTW: gap detection + export ZIP con instrumental"""
        import zipfile
        
        # Carica risultato DP
        with open(temp_ktw, 'r', encoding='utf-8') as f:
            ktw_data = json.load(f)
        
        # Gap detection
        MIN_GAP_SECONDS = 5.0
        lyrics = ktw_data['lyrics']
        enhanced_lyrics = []
        added_gaps = 0
        
        for i in range(len(lyrics)):
            enhanced_lyrics.append(lyrics[i])
            
            if i < len(lyrics) - 1:
                # Calcola gap CORRETTO: usa ultimo word della riga corrente
                current_line = lyrics[i]
                next_line = lyrics[i + 1]
                
                # Prendi l'ULTIMO word della riga corrente
                if current_line.get('words') and len(current_line['words']) > 0:
                    current_end = current_line['words'][-1]['end']  # Ultimo word
                else:
                    current_end = 0
                
                # Prendi il PRIMO word della riga successiva
                if next_line.get('words') and len(next_line['words']) > 0:
                    next_start = next_line['words'][0]['start']
                else:
                    next_start = 0
                
                # Calcola il gap REALE tra fine riga corrente e inizio prossima
                gap = next_start - current_end
                
                # Solo se gap è significativo (≥5s) → INSTRUMENTAL
                if gap >= MIN_GAP_SECONDS and gap > 0:
                    instrumental_time = current_end + (gap / 2)  # Metà del gap reale
                    enhanced_lyrics.append({
                        'text': '♪ INSTRUMENTAL ♪',
                        'words': [{
                            'word': '♪ INSTRUMENTAL ♪',
                            'start': instrumental_time,
                            'end': instrumental_time + 1.0,
                            'confidence': 1.0
                        }]
                    })
                    added_gaps += 1
                    self.log(f"  + Gap {gap:.1f}s ({current_end:.1f}s → {next_start:.1f}s) → INSTRUMENTAL @ {instrumental_time:.1f}s")
        
        self.log(f"✅ {added_gaps} sezioni INSTRUMENTAL aggiunte")
        
        # Prepara per player - FORMATO COMPLETO con timing word-by-word
        player_lyrics = []
        for lyric_line in enhanced_lyrics:
            # Estrai il tempo dal primo word
            if lyric_line.get('words') and len(lyric_line['words']) > 0:
                time_val = lyric_line['words'][0]['start']
            else:
                time_val = 0
            
            # Estrai il testo dalla chiave 'line' O 'text' (supporta entrambi)
            text_val = lyric_line.get('line', lyric_line.get('text', ''))
            
            # Se il testo è vuoto ma abbiamo words, ricostruiscilo
            if not text_val and lyric_line.get('words'):
                text_val = ' '.join(w.get('word', '') for w in lyric_line['words'])
            
            # IMPORTANTE: Include WORDS per sincronizzazione precisa!
            player_lyric = {
                'time': time_val,
                'text': text_val
            }
            
            # Aggiungi timing word-by-word se disponibili
            if lyric_line.get('words'):
                player_lyric['words'] = lyric_line['words']
            
            player_lyrics.append(player_lyric)
        
        self.log(f"  📝 {len(player_lyrics)} righe lyrics per player")

        
        # Metadata
        meta = {
            'title': self.title_input.value,
            'artist': self.artist_input.value,
            'duration': ktw_data.get('metadata', {}).get('duration', 0),
            'match_rate': ktw_data.get('diagnostics', {}).get('match_rate', 0),
            'instrumental_gaps': added_gaps,
            'preprocessing': 'Demucs'
        }
        
        # Export ZIP con audio instrumental
        z = zipfile.ZipFile(self.output_path, 'w', zipfile.ZIP_DEFLATED)
        z.writestr('lyrics.json', json.dumps(player_lyrics, ensure_ascii=False))
        z.writestr('meta.json', json.dumps(meta, ensure_ascii=False))
        
        # Audio instrumental per player
        if os.path.exists('processed_instrumental_demucs.wav'):
            # Converti a MP3
            self.log("Conversione instrumental a MP3...")
            subprocess.run([
                'ffmpeg', '-i', 'processed_instrumental_demucs.wav',
                '-codec:a', 'libmp3lame', '-b:a', '192k',
                '-y', 'temp_instrumental.mp3'
            ], capture_output=True)
            z.write('temp_instrumental.mp3', 'audio.mp3')
            os.remove('temp_instrumental.mp3')
        else:
            # Fallback: usa audio originale
            self.log("⚠️ Instrumental non trovato, uso audio originale")
            if os.path.exists('temp_youtube_audio.mp3'):
                z.write('temp_youtube_audio.mp3', 'audio.mp3')
        
        z.close()
        
        size_mb = os.path.getsize(self.output_path) / (1024 * 1024)
        self.log(f"✅ KTW ZIP creato: {size_mb:.1f} MB")
    
    def play_karaoke(self, e):
        """Riproduci karaoke"""
        if not self.ktw_file_input.value:
            self.show_error("Seleziona un file .ktw!")
            return
        
        self.log(f"▶️ Avvio player: {self.ktw_file_input.value}")
        
        subprocess.Popen([
            'py', '-m', 'karaoke_player.cli',
            'play', self.ktw_file_input.value
        ])
    
    # ============================================================================
    # UTILITY
    # ============================================================================
    
    def update_progress(self, step, message):
        """Aggiorna progress bar"""
        self.current_step = step
        progress = (step / self.total_steps)
        self.progress_bar.value = progress
        self.progress_text.value = f"Step {step}/{self.total_steps}: {message}"
        self.page.update()
        self.log(f"[{step}/{self.total_steps}] {message}")
    
    def log(self, message):
        """Aggiunge messaggio al log"""
        # Stampa anche nel terminale
        print(message)
        current = self.log_area.value or ""
        self.log_area.value = current + message + "\n"
        self.page.update()
    
    def save_to_history(self, title, artist, youtube_url, lyrics):
        """Salva la conversione nello storico"""
        from datetime import datetime
        
        # Carica storico esistente
        history = []
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            except:
                history = []
        
        # Aggiungi nuova entry
        entry = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'title': title,
            'artist': artist,
            'youtube_url': youtube_url if youtube_url else '',
            'lyrics': lyrics,
            'output_file': self.output_path
        }
        
        history.insert(0, entry)  # Aggiungi all'inizio
        
        # Salva (max 50 entry)
        history = history[:50]
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
        
        self.log(f"💾 Salvato nello storico: {self.history_file}")
    
    def show_error(self, message):
        """Mostra errore"""
        dlg = ft.AlertDialog(
            title=ft.Text("❌ Errore"),
            content=ft.Text(message),
            actions=[ft.TextButton("OK", on_click=lambda e: self.close_dialog())],
        )
        self.page.dialog = dlg
        dlg.open = True
        self.page.update()
    
    def show_success(self, message):
        """Mostra successo"""
        dlg = ft.AlertDialog(
            title=ft.Text("✅ Successo"),
            content=ft.Text(message),
            actions=[ft.TextButton("OK", on_click=lambda e: self.close_dialog())],
        )
        self.page.dialog = dlg
        dlg.open = True
        self.page.update()
    
    def close_dialog(self):
        """Chiude dialog"""
        self.page.dialog.open = False
        self.page.update()


def main(page: ft.Page):
    KaraokeCreatorApp(page)


if __name__ == '__main__':
    ft.app(target=main)
