"""
Interfaccia Grafica Moderna - Stile Discord
Design arrotondato, colori moderni, animazioni fluide
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
from pathlib import Path
from karaoke_player.pipeline import create_ktw_from_audio, create_ktw_from_youtube
from karaoke_player import KaraokePlayer, update_library, list_library
from karaoke_player.themes import list_themes
from karaoke_player.ktw_manager import extract_meta


class ModernButton(tk.Canvas):
    """Bottone moderno arrotondato stile Discord"""
    
    def __init__(self, parent, text, command=None, bg_color='#5865F2', fg_color='white', 
                 width=200, height=45, font_size=12, **kwargs):
        super().__init__(parent, width=width, height=height, bg=parent['bg'], 
                        highlightthickness=0, **kwargs)
        
        self.command = command
        self.bg_color = bg_color
        self.hover_color = self._adjust_color(bg_color, 1.2)
        self.fg_color = fg_color
        self.text = text
        self.font_size = font_size
        
        self.draw()
        self.bind('<Button-1>', self.on_click)
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        
    def draw(self, hover=False):
        self.delete('all')
        color = self.hover_color if hover else self.bg_color
        
        # Rettangolo arrotondato
        radius = 10
        self.create_arc(0, 0, radius*2, radius*2, start=90, extent=90, fill=color, outline='')
        self.create_arc(self.winfo_reqwidth()-radius*2, 0, self.winfo_reqwidth(), radius*2, 
                       start=0, extent=90, fill=color, outline='')
        self.create_arc(0, self.winfo_reqheight()-radius*2, radius*2, self.winfo_reqheight(), 
                       start=180, extent=90, fill=color, outline='')
        self.create_arc(self.winfo_reqwidth()-radius*2, self.winfo_reqheight()-radius*2, 
                       self.winfo_reqwidth(), self.winfo_reqheight(), start=270, extent=90, 
                       fill=color, outline='')
        
        self.create_rectangle(radius, 0, self.winfo_reqwidth()-radius, self.winfo_reqheight(), 
                             fill=color, outline='')
        self.create_rectangle(0, radius, self.winfo_reqwidth(), self.winfo_reqheight()-radius, 
                             fill=color, outline='')
        
        # Testo
        self.create_text(self.winfo_reqwidth()//2, self.winfo_reqheight()//2, 
                        text=self.text, fill=self.fg_color, 
                        font=('Segoe UI', self.font_size, 'bold'))
    
    def on_click(self, event):
        if self.command:
            self.command()
    
    def on_enter(self, event):
        self.draw(hover=True)
        self.config(cursor='hand2')
    
    def on_leave(self, event):
        self.draw(hover=False)
        self.config(cursor='')
    
    def set_text(self, new_text):
        """Cambia il testo del bottone"""
        self.text = new_text
        self.draw()
    
    def _adjust_color(self, hex_color, factor):
        """Schiarisci colore"""
        hex_color = hex_color.lstrip('#')
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        r = min(255, int(r * factor))
        g = min(255, int(g * factor))
        b = min(255, int(b * factor))
        return f'#{r:02x}{g:02x}{b:02x}'


class RoundedFrame(tk.Canvas):
    """Frame arrotondato stile Discord"""
    
    def __init__(self, parent, bg_color='#2f3136', radius=15, **kwargs):
        super().__init__(parent, bg=parent['bg'], highlightthickness=0, **kwargs)
        self.bg_color = bg_color
        self.radius = radius
        
    def draw(self):
        self.delete('all')
        w = self.winfo_width()
        h = self.winfo_height()
        r = self.radius
        
        if w < 2 or h < 2:
            return
        
        # Angoli arrotondati
        self.create_arc(0, 0, r*2, r*2, start=90, extent=90, fill=self.bg_color, outline='')
        self.create_arc(w-r*2, 0, w, r*2, start=0, extent=90, fill=self.bg_color, outline='')
        self.create_arc(0, h-r*2, r*2, h, start=180, extent=90, fill=self.bg_color, outline='')
        self.create_arc(w-r*2, h-r*2, w, h, start=270, extent=90, fill=self.bg_color, outline='')
        
        # Rettangoli
        self.create_rectangle(r, 0, w-r, h, fill=self.bg_color, outline='')
        self.create_rectangle(0, r, w, h-r, fill=self.bg_color, outline='')


class DiscordGUI:
    """GUI principale stile Discord"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎤 Karaoke Player")
        self.root.geometry("900x850")  # Ingrandita per vedere testo e log completi
        
        # Colori Discord-style
        self.colors = {
            'bg': '#36393f',           # Sfondo principale
            'sidebar': '#2f3136',      # Sidebar
            'card': '#40444b',         # Card/messaggi
            'input': '#202225',        # Input fields
            'text': '#dcddde',         # Testo
            'text_muted': '#72767d',   # Testo secondario
            'blurple': '#5865F2',      # Blu Discord
            'green': '#3ba55d',        # Verde successo
            'red': '#ed4245',          # Rosso pericolo
            'accent': '#00aff4'        # Azzurro accent
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        # Font arrotondato
        self.font_main = ('Bahnschrift', 10)
        self.font_title = ('Bahnschrift', 11, 'bold')
        self.font_big = ('Bahnschrift', 12, 'bold')
        
        # Variabili
        self.youtube_url = tk.StringVar()
        self.audio_path = tk.StringVar()
        self.title_var = tk.StringVar()
        self.artist_var = tk.StringVar()
        self.theme_var = tk.StringVar(value="neon")
        self.separate_vocals = tk.BooleanVar(value=True)
        self.auto_sync = tk.BooleanVar(value=True)
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup interfaccia"""
        
        # Container principale
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(fill='both', expand=True, padx=15, pady=15)
        
        # Header con logo compatto
        header = tk.Frame(main_container, bg=self.colors['bg'], height=50)
        header.pack(fill='x', pady=(0, 10))
        
        logo_label = tk.Label(header, text="🎤", font=('Segoe UI Emoji', 28), 
                             bg=self.colors['bg'], fg=self.colors['blurple'])
        logo_label.pack(side='left', padx=(0, 10))
        
        title_frame = tk.Frame(header, bg=self.colors['bg'])
        title_frame.pack(side='left', fill='y')
        
        tk.Label(title_frame, text="Karaoke Player", 
                font=self.font_big, bg=self.colors['bg'], 
                fg=self.colors['text']).pack(anchor='w')
        tk.Label(title_frame, text="Crea e riproduci karaoke", 
                font=('Bahnschrift', 9), bg=self.colors['bg'], 
                fg=self.colors['text_muted']).pack(anchor='w')
        
        # Tabs con pulsanti compatti
        tabs_frame = tk.Frame(main_container, bg=self.colors['bg'])
        tabs_frame.pack(fill='x', pady=(0, 10))
        
        self.current_tab = 'create'
        self.tab_buttons = {}
        
        for tab_id, tab_name, emoji in [('create', 'Crea', '✨'), 
                                        ('play', 'Play', '▶️'), 
                                        ('library', 'Libreria', '📚')]:
            btn_frame = tk.Frame(tabs_frame, bg=self.colors['sidebar'] if tab_id == 'create' else self.colors['bg'])
            btn_frame.pack(side='left', padx=3)
            
            btn = tk.Label(btn_frame, text=f"{emoji} {tab_name}", 
                          font=(self.font_title if tab_id == 'create' else self.font_main),
                          bg=self.colors['sidebar'] if tab_id == 'create' else self.colors['bg'],
                          fg=self.colors['text'], padx=15, pady=6, cursor='hand2')
            btn.pack()
            btn.bind('<Button-1>', lambda e, t=tab_id: self.switch_tab(t))
            self.tab_buttons[tab_id] = btn_frame
        
        # Content area
        self.content_frame = tk.Frame(main_container, bg=self.colors['bg'])
        self.content_frame.pack(fill='both', expand=True)
        
        # Mostra tab iniziale
        self.show_create_tab()
    
    def switch_tab(self, tab_id):
        """Cambia tab"""
        self.current_tab = tab_id
        
        # Aggiorna colori bottoni
        for tid, frame in self.tab_buttons.items():
            if tid == tab_id:
                frame.configure(bg=self.colors['sidebar'])
                for child in frame.winfo_children():
                    child.configure(bg=self.colors['sidebar'], font=('Segoe UI', 11, 'bold'))
            else:
                frame.configure(bg=self.colors['bg'])
                for child in frame.winfo_children():
                    child.configure(bg=self.colors['bg'], font=('Segoe UI', 11, 'normal'))
        
        # Pulisci content
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Mostra contenuto
        if tab_id == 'create':
            self.show_create_tab()
        elif tab_id == 'play':
            self.show_play_tab()
        else:
            self.show_library_tab()
    
    def show_create_tab(self):
        """Tab creazione karaoke"""
        
        # Scroll container
        canvas = tk.Canvas(self.content_frame, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(self.content_frame, orient='vertical', command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scroll_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=scroll_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # ==================== SEZIONE 1: SORGENTE AUDIO ====================
        card1_container = self.create_card(scroll_frame, "📁 1. Sorgente Audio")
        card1_container.pack(fill='x', pady=5, padx=20)
        card1 = card1_container.winfo_children()[1].winfo_children()[0]  # inner frame
        
        tk.Label(card1, text="Link YouTube", font=self.font_main, 
                bg=self.colors['card'], fg=self.colors['text_muted']).pack(anchor='w', pady=(0, 3))
        
        yt_frame = tk.Frame(card1, bg=self.colors['card'])
        yt_frame.pack(fill='x', pady=(0, 8))
        
        yt_entry = tk.Entry(yt_frame, textvariable=self.youtube_url, font=self.font_main,
                           bg=self.colors['input'], fg=self.colors['text'], 
                           insertbackground=self.colors['text'], relief='flat', bd=0)
        yt_entry.pack(side='left', fill='x', expand=True, ipady=8)
        
        extract_btn = ModernButton(yt_frame, text="📥 Estrai Info", 
                                   command=self.extract_youtube_info, 
                                   bg_color=self.colors['accent'],
                                   width=100, height=34, font_size=9)
        extract_btn.pack(side='left', padx=(5, 0))
        
        google_btn = ModernButton(yt_frame, text="🔍 Google", 
                                 command=self.open_google_lyrics, 
                                 bg_color=self.colors['green'],
                                 width=90, height=34, font_size=9)
        google_btn.pack(side='left', padx=(5, 0))
        
        tk.Label(card1, text="━━━ OPPURE ━━━", font=('Bahnschrift', 8), 
                bg=self.colors['card'], fg=self.colors['text_muted']).pack(pady=6)
        
        file_frame = tk.Frame(card1, bg=self.colors['card'])
        file_frame.pack(fill='x')
        
        tk.Label(file_frame, text="File MP3 Locale", font=self.font_main, 
                bg=self.colors['card'], fg=self.colors['text_muted']).pack(anchor='w', pady=(0, 3))
        
        file_input_frame = tk.Frame(file_frame, bg=self.colors['card'])
        file_input_frame.pack(fill='x')
        
        file_entry = tk.Entry(file_input_frame, textvariable=self.audio_path, 
                             font=self.font_main, bg=self.colors['input'], 
                             fg=self.colors['text'], insertbackground=self.colors['text'],
                             relief='flat', bd=0, state='readonly')
        file_entry.pack(side='left', fill='x', expand=True, ipady=8)
        
        browse_btn = ModernButton(file_input_frame, text="📁 Sfoglia", 
                                 command=self.browse_audio, bg_color=self.colors['sidebar'],
                                 width=90, height=34, font_size=9)
        browse_btn.pack(side='left', padx=(8, 0))
        
        # ==================== SEZIONE 2: TESTO (ESPANDIBILE) ====================
        card2_container = self.create_card(scroll_frame, "📝 2. Testo (Opzionale)")
        card2_container.pack(fill='x', pady=5, padx=20)
        card2 = card2_container.winfo_children()[1].winfo_children()[0]
        
        # Bottone per espandere/comprimere
        self.lyrics_expanded = False
        expand_frame = tk.Frame(card2, bg=self.colors['card'])
        expand_frame.pack(fill='x', pady=(0, 4))
        
        tk.Label(expand_frame, text="Lascia vuoto = auto | Incolla testo = solo timing", 
                font=('Bahnschrift', 8), bg=self.colors['card'], 
                fg=self.colors['text_muted']).pack(side='left')
        
        self.expand_btn = ModernButton(expand_frame, text="⬇️ Espandi", 
                                      command=self.toggle_lyrics_size, 
                                      bg_color=self.colors['sidebar'],
                                      width=80, height=25, font_size=8)
        self.expand_btn.pack(side='right')
        
        lyrics_frame = tk.Frame(card2, bg=self.colors['input'])
        lyrics_frame.pack(fill='both', expand=True)
        
        self.lyrics_text = scrolledtext.ScrolledText(lyrics_frame, height=3, 
                                                     font=('Consolas', 10),
                                                     bg=self.colors['input'], 
                                                     fg=self.colors['text'],
                                                     insertbackground=self.colors['text'],
                                                     relief='flat', bd=0, padx=8, pady=6, wrap='word')
        self.lyrics_text.pack(fill='both', expand=True)
        
        # ==================== SEZIONE 3: INFO + TEMA (COMPATTO IN GRIGLIA) ====================
        card3_container = self.create_card(scroll_frame, "ℹ️ 3. Info Brano")
        card3_container.pack(fill='x', pady=5, padx=20)
        card3 = card3_container.winfo_children()[1].winfo_children()[0]
        
        info_grid = tk.Frame(card3, bg=self.colors['card'])
        info_grid.pack(fill='x')
        info_grid.columnconfigure(0, weight=1)
        info_grid.columnconfigure(1, weight=1)
        
        # Titolo (sinistra)
        tk.Label(info_grid, text="Titolo", font=('Bahnschrift', 9), 
                bg=self.colors['card'], fg=self.colors['text_muted']).grid(row=0, column=0, sticky='w', padx=(0,5))
        tk.Entry(info_grid, textvariable=self.title_var, font=('Bahnschrift', 10),
                bg=self.colors['input'], fg=self.colors['text'],
                insertbackground=self.colors['text'], relief='flat', bd=0).grid(row=1, column=0, sticky='ew', ipady=6, padx=(0,5))
        
        # Artista (destra)
        tk.Label(info_grid, text="Artista", font=('Bahnschrift', 9), 
                bg=self.colors['card'], fg=self.colors['text_muted']).grid(row=0, column=1, sticky='w', padx=(5,0))
        tk.Entry(info_grid, textvariable=self.artist_var, font=('Bahnschrift', 10),
                bg=self.colors['input'], fg=self.colors['text'],
                insertbackground=self.colors['text'], relief='flat', bd=0).grid(row=1, column=1, sticky='ew', ipady=6, padx=(5,0))
        
        # Tema (sotto, stretto)
        tk.Label(info_grid, text="Tema", font=('Bahnschrift', 9), 
                bg=self.colors['card'], fg=self.colors['text_muted']).grid(row=2, column=0, columnspan=2, sticky='w', pady=(8,2))
        
        theme_frame = tk.Frame(info_grid, bg=self.colors['input'])
        theme_frame.grid(row=3, column=0, columnspan=2, sticky='ew')
        
        self.theme_combo = ttk.Combobox(theme_frame, textvariable=self.theme_var, 
                                       font=('Bahnschrift', 9), state='readonly')
        self.theme_combo.pack(fill='x', padx=3, pady=3)
        self.load_themes()
        
        # ==================== SEZIONE 4: AI INFO (ULTRA COMPATTO) ====================
        card4_container = self.create_card(scroll_frame, "🤖 4. AI")
        card4_container.pack(fill='x', pady=5, padx=20)
        card4 = card4_container.winfo_children()[1].winfo_children()[0]
        
        tk.Label(card4, text="⚡ Whisper Turbo: 90-92% precisione, 30-60 sec, timing word-by-word", 
                font=('Bahnschrift', 9, 'bold'), bg=self.colors['card'], 
                fg='#43b581').pack(anchor='w', pady=(0, 3))
        
        tk.Label(card4, text="⚠️ Audio con voce (Demucs disabilitato)", 
                font=('Bahnschrift', 8), bg=self.colors['card'], 
                fg='#faa61a').pack(anchor='w', pady=(0, 0))
        
        # ==================== PULSANTE CREA (COMPATTO) ====================
        btn_container = tk.Frame(scroll_frame, bg=self.colors['bg'])
        btn_container.pack(pady=15)
        
        create_btn = ModernButton(btn_container, text="🚀 CREA KARAOKE", 
                                 command=self.create_karaoke,
                                 bg_color=self.colors['blurple'], width=300, 
                                 height=45, font_size=12)
        create_btn.pack()
        
        # Progress con percentuale
        progress_container = tk.Frame(scroll_frame, bg=self.colors['bg'])
        progress_container.pack(fill='x', padx=20, pady=(5, 8))
        
        progress_label_frame = tk.Frame(progress_container, bg=self.colors['bg'])
        progress_label_frame.pack(fill='x', pady=(0, 3))
        
        self.progress_label = tk.Label(progress_label_frame, text="Pronto", 
                                       font=('Bahnschrift', 9), bg=self.colors['bg'], 
                                       fg=self.colors['text'])
        self.progress_label.pack(side='left')
        
        self.progress_percent = tk.Label(progress_label_frame, text="", 
                                        font=('Bahnschrift', 9, 'bold'), bg=self.colors['bg'], 
                                        fg=self.colors['green'])
        self.progress_percent.pack(side='right')
        
        self.progress_create = ttk.Progressbar(progress_container, mode='determinate', maximum=100)
        self.progress_create.pack(fill='x')
        
        # Log GRANDE e VISIBILE (12 righe, font 9, colore verde terminal)
        log_card_container = self.create_card(scroll_frame, "📋 Console Output")
        log_card_container.pack(fill='both', expand=True, padx=20, pady=(5, 10))
        log_card = log_card_container.winfo_children()[1].winfo_children()[0]
        
        self.log_text = scrolledtext.ScrolledText(log_card, height=12, wrap='word', 
                                                  state='disabled', bg='#0d1117',
                                                  fg='#58a6ff', font=('Consolas', 9),
                                                  relief='flat', bd=0, padx=10, pady=8)
        self.log_text.pack(fill='both', expand=True)
    
    def show_play_tab(self):
        """Tab riproduzione"""
        
        scroll_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        scroll_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Card selezione
        card1_container = self.create_card(scroll_frame, "🎵 Seleziona File Karaoke")
        card1_container.pack(fill='x', pady=5)
        card1 = card1_container.winfo_children()[1].winfo_children()[0]
        
        file_frame = tk.Frame(card1, bg=self.colors['card'])
        file_frame.pack(fill='x')
        
        self.play_file_path = tk.StringVar()
        file_entry = tk.Entry(file_frame, textvariable=self.play_file_path,
                             font=('Segoe UI', 12), bg=self.colors['input'],
                             fg=self.colors['text'], insertbackground=self.colors['text'],
                             relief='flat', bd=0, state='readonly')
        file_entry.pack(side='left', fill='x', expand=True, ipady=12)
        
        browse_btn = ModernButton(file_frame, text="📁 Sfoglia",
                                 command=self.browse_ktw, bg_color=self.colors['sidebar'],
                                 width=100, height=40, font_size=10)
        browse_btn.pack(side='left', padx=(10, 0))
        
        # Card info
        card2_container = self.create_card(scroll_frame, "ℹ️ Informazioni Brano")
        card2_container.pack(fill='x', pady=5)
        card2 = card2_container.winfo_children()[1].winfo_children()[0]
        
        self.info_text = scrolledtext.ScrolledText(card2, height=6, wrap='word',
                                                   state='disabled', bg=self.colors['input'],
                                                   fg=self.colors['text'], font=('Segoe UI', 10),
                                                   relief='flat', bd=0)
        self.info_text.pack(fill='both', expand=True)
        
        # Bottone PLAY
        btn_frame = tk.Frame(scroll_frame, bg=self.colors['bg'])
        btn_frame.pack(fill='x', pady=12)
        
        play_btn = ModernButton(btn_frame, text="▶️ RIPRODUCI KARAOKE",
                               command=self.play_karaoke, bg_color=self.colors['green'],
                               width=320, height=45, font_size=12)
        play_btn.pack()
        
        # Card controlli
        card3_container = self.create_card(scroll_frame, "⌨️ Controlli Player")
        card3_container.pack(fill='x', pady=5)
        card3 = card3_container.winfo_children()[1].winfo_children()[0]
        
        controls = [
            ("⎵ SPACE", "Play / Pausa"),
            ("← →", "Indietro / Avanti (5 sec)"),
            ("↑ ↓", "Volume +/-"),
            ("T", "Cambia tema grafico"),
            ("ESC", "Esci dal player")
        ]
        
        for key, desc in controls:
            ctrl_frame = tk.Frame(card3, bg=self.colors['input'])
            ctrl_frame.pack(fill='x', pady=2)
            
            tk.Label(ctrl_frame, text=key, font=('Consolas', 9, 'bold'),
                    bg=self.colors['sidebar'], fg='#faa61a', width=10,
                    anchor='center').pack(side='left', padx=8, pady=6)
            tk.Label(ctrl_frame, text=desc, font=('Bahnschrift', 9),
                    bg=self.colors['input'], fg=self.colors['text']).pack(side='left', padx=10)
    
    def show_library_tab(self):
        """Tab libreria"""
        
        scroll_frame = tk.Frame(self.content_frame, bg=self.colors['bg'])
        scroll_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Toolbar
        toolbar = tk.Frame(scroll_frame, bg=self.colors['bg'])
        toolbar.pack(fill='x', pady=(0, 10))
        
        ModernButton(toolbar, text="🔄 Aggiorna", command=self.refresh_library,
                    bg_color=self.colors['sidebar'], width=110, height=35, 
                    font_size=9).pack(side='left', padx=5)
        
        ModernButton(toolbar, text="➕ Aggiungi", command=self.add_to_library,
                    bg_color=self.colors['sidebar'], width=110, height=35,
                    font_size=9).pack(side='left', padx=5)
        
        # Card lista
        card_container = self.create_card(scroll_frame, "📚 I Tuoi Karaoke")
        card_container.pack(fill='both', expand=True, pady=5)
        card = card_container.winfo_children()[1].winfo_children()[0]
        
        # Treeview con stile
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Library.Treeview",
                       background=self.colors['input'],
                       foreground=self.colors['text'],
                       fieldbackground=self.colors['input'],
                       font=('Bahnschrift', 9),
                       rowheight=30)
        style.configure("Library.Treeview.Heading",
                       background=self.colors['sidebar'],
                       foreground=self.colors['text'],
                       font=('Bahnschrift', 9, 'bold'))
        style.map("Library.Treeview",
                 background=[('selected', self.colors['blurple'])],
                 foreground=[('selected', 'white')])
        
        tree_frame = tk.Frame(card, bg=self.colors['card'])
        tree_frame.pack(fill='both', expand=True)
        
        scrollbar = tk.Scrollbar(tree_frame, bg=self.colors['sidebar'])
        scrollbar.pack(side='right', fill='y')
        
        columns = ('Titolo', 'Artista', 'Tema', 'Durata')
        self.library_tree = ttk.Treeview(tree_frame, columns=columns, show='headings',
                                        style="Library.Treeview",
                                        yscrollcommand=scrollbar.set)
        
        for col in columns:
            self.library_tree.heading(col, text=col)
            self.library_tree.column(col, width=200)
        
        self.library_tree.pack(fill='both', expand=True)
        scrollbar.config(command=self.library_tree.yview)
        
        self.library_tree.bind('<Double-1>', lambda e: self.play_selected())
        
        # Stats
        self.stats_label = tk.Label(scroll_frame, text="Caricamento...",
                                    font=('Bahnschrift', 9), bg=self.colors['bg'],
                                    fg=self.colors['text_muted'])
        self.stats_label.pack(pady=8)
        
        # Carica libreria
        self.root.after(100, self.refresh_library)
    
    def create_card(self, parent, title):
        """Crea card arrotondata ULTRA compatta"""
        card_container = tk.Frame(parent, bg=self.colors['bg'])
        # Non pack qui, lascia al chiamante
        
        # Titolo piccolo
        tk.Label(card_container, text=title, font=('Bahnschrift', 10, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text']).pack(anchor='w', pady=(0, 3))
        
        # Card
        card = tk.Frame(card_container, bg=self.colors['card'])
        card.pack(fill='both', expand=True, padx=2, pady=2)
        
        # Padding interno MINIMO
        inner = tk.Frame(card, bg=self.colors['card'])
        inner.pack(fill='both', expand=True, padx=10, pady=8)
        
        return card_container
    
    def load_themes(self):
        """Carica temi"""
        themes = list_themes()
        self.theme_combo['values'] = [f"{tid} - {name}" for tid, name in themes]
    
    def browse_audio(self):
        """Sfoglia audio"""
        filename = filedialog.askopenfilename(
            title="Seleziona File Audio",
            filetypes=[("Audio Files", "*.mp3 *.wav *.m4a"), ("All Files", "*.*")]
        )
        if filename:
            self.audio_path.set(filename)
    
    def toggle_lyrics_section(self):
        """Mostra/nascondi sezione lyrics"""
        if self.lyrics_visible:
            # Nascondi
            self.lyrics_section.pack_forget()
            self.lyrics_toggle_btn.config(text="📝 Inserisci Testo Manualmente (Opzionale)")
            self.lyrics_visible = False
        else:
            # Mostra
            self.lyrics_section.pack(fill='both', expand=True, pady=(6, 0))
            self.lyrics_toggle_btn.config(text="🔽 Nascondi Testo")
            self.lyrics_visible = True
    
    def toggle_lyrics_size(self):
        """Espande/comprime l'area testo"""
        if self.lyrics_expanded:
            # Comprimi a 3 righe
            self.lyrics_text.config(height=3)
            self.expand_btn.set_text("⬇️ Espandi")
            self.lyrics_expanded = False
        else:
            # Espandi a 15 righe
            self.lyrics_text.config(height=15)
            self.expand_btn.set_text("⬆️ Comprimi")
            self.lyrics_expanded = True
    
    def open_google_lyrics(self):
        """Apre Google per cercare il testo della canzone"""
        import webbrowser
        import urllib.parse
        
        title = self.title_var.get().strip()
        artist = self.artist_var.get().strip()
        
        if not title and not artist:
            messagebox.showwarning("Attenzione", 
                                  "Compila Titolo e/o Artista per cercare il testo su Google!")
            return
        
        # Costruisci query
        query = f"{title} {artist} lyrics testo".strip()
        encoded_query = urllib.parse.quote_plus(query)
        url = f"https://www.google.com/search?q={encoded_query}"
        
        webbrowser.open(url)
        self.log(f"🔍 Ricerca Google: {query}")
    
    def extract_youtube_info(self):
        """Estrae titolo e artista dal video YouTube"""
        youtube_url = self.youtube_url.get().strip()
        if not youtube_url:
            messagebox.showwarning("Attenzione", "Inserisci prima un URL YouTube!")
            return
        
        def extract_thread():
            try:
                self.log("📥 Estrazione info da YouTube...")
                
                import yt_dlp
                
                ydl_opts = {
                    'quiet': True,
                    'no_warnings': True,
                    'skip_download': True
                }
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(youtube_url, download=False)
                    
                    # Estrai titolo
                    title = info.get('title', '')
                    
                    # Prova a estrarre artista dal titolo (formato: "Artista - Titolo")
                    if ' - ' in title:
                        parts = title.split(' - ', 1)
                        artist = parts[0].strip()
                        title = parts[1].strip()
                    else:
                        artist = info.get('uploader', 'Unknown')
                    
                    # Aggiorna GUI (nel main thread)
                    self.root.after(0, lambda: self.title_var.set(title))
                    self.root.after(0, lambda: self.artist_var.set(artist))
                    self.log(f"✅ Info estratte:\n   Titolo: {title}\n   Artista: {artist}\n")
                    
            except Exception as e:
                error_msg = str(e)
                self.log(f"❌ Errore estrazione: {error_msg}\n")
                self.root.after(0, lambda msg=error_msg: messagebox.showerror("Errore", 
                    f"Impossibile estrarre info:\n{msg}"))
        
        threading.Thread(target=extract_thread, daemon=True).start()
    
    def browse_ktw(self):
        """Sfoglia ktw"""
        filename = filedialog.askopenfilename(
            title="Seleziona File Karaoke",
            filetypes=[("Karaoke Files", "*.ktw"), ("All Files", "*.*")]
        )
        if filename:
            self.play_file_path.set(filename)
            self.load_ktw_info(filename)
    
    def load_ktw_info(self, ktw_path):
        """Carica info ktw"""
        try:
            meta = extract_meta(ktw_path)
            info = f"""📄 File: {Path(ktw_path).name}
🎵 Titolo: {meta.get('title', 'Unknown')}
🎤 Artista: {meta.get('artist', 'Unknown')}
🎨 Tema: {meta.get('theme', 'default')}
⏱️ Durata: {int(meta.get('duration', 0))} secondi
📊 Righe lyrics: {meta.get('lyrics_count', 0)}
📅 Creato: {meta.get('created_at', 'N/A')[:10]}"""
            
            self.info_text.config(state='normal')
            self.info_text.delete('1.0', 'end')
            self.info_text.insert('1.0', info)
            self.info_text.config(state='disabled')
        except Exception as e:
            messagebox.showerror("Errore", f"Impossibile leggere file:\n{e}")
    
    def log(self, message):
        """Aggiungi al log"""
        self.log_text.config(state='normal')
        self.log_text.insert('end', message + '\n')
        self.log_text.see('end')
        self.log_text.config(state='disabled')
        self.root.update()
    
    def update_progress(self, percent, status=""):
        """Aggiorna barra di progressione con percentuale"""
        self.progress_create['value'] = percent
        self.progress_percent.config(text=f"{int(percent)}%")
        if status:
            self.progress_label.config(text=status)
        self.root.update()
    
    def open_lyrics_editor(self, whisper_lyrics, title, artist):
        """
        Apre editor per correggere testo Whisper
        Chiamato dalla pipeline prima di finalizzare .ktw
        
        Args:
            whisper_lyrics: Lista [{'time': float, 'text': str}, ...]
            title: Titolo canzone
            artist: Artista
        
        Returns:
            Lista righe corrette o None se annullato
        """
        from lyrics_editor import LyricsEditor
        
        self.log("\n✏️ Apertura editor testo...")
        self.log("💡 Verifica e correggi il testo estratto da Whisper\n")
        
        # Ferma progress bar temporaneamente
        self.progress_create.stop()
        
        # Apri editor (modale - blocca fino a conferma/annulla)
        editor = LyricsEditor(
            parent=self.root,
            whisper_lyrics=whisper_lyrics,
            title=title,
            artist=artist
        )
        
        result = editor.show()
        
        # Riprendi progress bar
        self.progress_create.start()
        
        if result is None:
            self.log("❌ Creazione annullata dall'utente\n")
            return None
        
        self.log(f"✅ Testo confermato ({len(result)} righe)\n")
        return result
    
    def create_karaoke(self):
        """Crea karaoke"""
        if not self.youtube_url.get() and not self.audio_path.get():
            messagebox.showerror("Errore", "Specifica un file audio o URL YouTube!")
            return
        
        if not self.title_var.get().strip():
            messagebox.showerror("Errore", "Inserisci il titolo del brano!")
            return
        
        # Lyrics OPZIONALI - se vuote, Whisper le estrae automaticamente
        lyrics = self.lyrics_text.get('1.0', 'end').strip()
        if not lyrics:
            lyrics = None  # Whisper estrarrà automaticamente il testo
        
        self.progress_create['value'] = 0
        self.progress_percent.config(text="0%")
        self.progress_label.config(text="Inizializzazione...")
        self.log_text.config(state='normal')
        self.log_text.delete('1.0', 'end')
        self.log_text.config(state='disabled')
        
        def create_thread():
            try:
                self.update_progress(0, "🚀 Avvio...")
                self.log("🚀 Avvio creazione karaoke...\n")
                
                theme = self.theme_var.get().split(' - ')[0] if ' - ' in self.theme_var.get() else self.theme_var.get()
                output_path = f"{self.title_var.get()}.ktw"
                
                if lyrics is None:
                    self.log("🤖 Estrazione automatica testo con Whisper AI...")
                    self.log("⏳ Questo può richiedere alcuni minuti...\n")
                
                # Parametri comuni
                params = {
                    'lyrics_text': lyrics,
                    'output_path': output_path,
                    'title': self.title_var.get(),
                    'artist': self.artist_var.get() or "Unknown",
                    'theme': theme,
                    'separate_vocals': self.separate_vocals.get(),
                    'auto_sync': True,
                    'gui_callback': self.open_lyrics_editor if lyrics is None else None,  # Editor solo se auto-extract
                    'progress_callback': self.update_progress  # Callback per aggiornamento progressione
                }
                
                if self.youtube_url.get():
                    self.update_progress(5, "📥 Download da YouTube...")
                    self.log("📥 Download da YouTube...")
                    params['youtube_url'] = self.youtube_url.get()
                    create_ktw_from_youtube(**params)
                else:
                    self.update_progress(10, "🎵 Elaborazione audio...")
                    self.log("🎵 Elaborazione file audio...")
                    params['audio_path'] = self.audio_path.get()
                    create_ktw_from_audio(**params)
                
                self.log("\n✅ KARAOKE CREATO CON SUCCESSO!")
                self.log(f"📄 File: {output_path}")
                
                try:
                    update_library(output_path)
                    self.log("📚 Aggiunto alla libreria")
                except:
                    pass
                
                self.update_progress(100, "✅ Completato!")
                self.root.after(0, lambda: messagebox.showinfo("Successo", 
                    f"Karaoke creato!\n\n{Path(output_path).name}"))
                
            except Exception as e:
                error_msg = str(e)
                self.log(f"\n❌ ERRORE: {error_msg}")
                self.update_progress(0, "❌ Errore")
                self.root.after(0, lambda msg=error_msg: messagebox.showerror("Errore", f"Errore:\n{msg}"))
            finally:
                pass  # Non serve stop() perché usa mode='determinate'
        
        threading.Thread(target=create_thread, daemon=True).start()
    
    def play_karaoke(self):
        """Riproduci karaoke"""
        if not self.play_file_path.get():
            messagebox.showerror("Errore", "Seleziona un file .ktw!")
            return
        
        def play_thread():
            try:
                player = KaraokePlayer()
                player.play(self.play_file_path.get())
            except Exception as e:
                error_msg = str(e)
                self.root.after(0, lambda msg=error_msg: messagebox.showerror("Errore", f"Errore:\n{msg}"))
        
        threading.Thread(target=play_thread, daemon=True).start()
    
    def refresh_library(self):
        """Aggiorna libreria"""
        for item in self.library_tree.get_children():
            self.library_tree.delete(item)
        
        try:
            library = list_library()
            for song in library:
                self.library_tree.insert('', 'end', values=(
                    song['title'], song['artist'], song['theme'], 
                    f"{int(song.get('duration', 0))}s"
                ))
            self.stats_label.config(text=f"📊 {len(library)} brani in libreria")
        except Exception as e:
            self.stats_label.config(text=f"Errore: {e}")
    
    def add_to_library(self):
        """Aggiungi a libreria"""
        filename = filedialog.askopenfilename(
            title="Aggiungi File Karaoke",
            filetypes=[("Karaoke Files", "*.ktw")]
        )
        if filename:
            try:
                update_library(filename)
                self.refresh_library()
                messagebox.showinfo("Successo", "File aggiunto alla libreria!")
            except Exception as e:
                messagebox.showerror("Errore", f"Errore:\n{e}")
    
    def play_selected(self):
        """Riproduci selezionato"""
        selection = self.library_tree.selection()
        if not selection:
            return
        
        # TODO: Recupera path del file
        messagebox.showinfo("Info", "Funzione in sviluppo")


if __name__ == '__main__':
    root = tk.Tk()
    app = DiscordGUI(root)
    root.mainloop()
