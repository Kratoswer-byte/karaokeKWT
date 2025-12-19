"""
Editor Interattivo Lyrics con Google Search
Confronta e corregge il testo estratto da Whisper
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox
import webbrowser
import urllib.parse
from difflib import SequenceMatcher


class LyricsEditor:
    """Finestra editor per correggere testo estratto da Whisper"""
    
    def __init__(self, parent, whisper_lyrics, title="", artist="", callback=None):
        """
        Args:
            parent: Finestra genitore
            whisper_lyrics: Lista di dict [{'time': float, 'text': str}, ...]
            title: Titolo canzone
            artist: Artista
            callback: Funzione chiamata con testo corretto (lista righe)
        """
        self.parent = parent
        self.whisper_lyrics = whisper_lyrics
        self.title = title
        self.artist = artist
        self.callback = callback
        self.result = None
        
        # Crea finestra modale
        self.window = tk.Toplevel(parent)
        self.window.title(f"✏️ Correggi Testo - {title}")
        self.window.geometry("900x700")
        self.window.configure(bg='#36393f')
        self.window.transient(parent)
        self.window.grab_set()
        
        # Colori Discord-style
        self.colors = {
            'bg': '#36393f',
            'card': '#40444b',
            'input': '#202225',
            'text': '#dcddde',
            'highlight': '#5865F2',
            'green': '#43b581',
            'yellow': '#faa61a',
            'red': '#ed4245'
        }
        
        self.create_ui()
        
        # Centra finestra
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (900 // 2)
        y = (self.window.winfo_screenheight() // 2) - (700 // 2)
        self.window.geometry(f"900x700+{x}+{y}")
    
    def create_ui(self):
        """Crea interfaccia"""
        
        # Header
        header = tk.Frame(self.window, bg=self.colors['highlight'], height=80)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(header, text="✏️ Verifica e Correggi il Testo", 
                font=('Segoe UI', 18, 'bold'), bg=self.colors['highlight'], 
                fg='white').pack(pady=(15, 5))
        
        subtitle = f"🎵 {self.title}" + (f" - {self.artist}" if self.artist else "")
        tk.Label(header, text=subtitle, font=('Segoe UI', 11), 
                bg=self.colors['highlight'], fg='#e0e0e0').pack()
        
        # Container principale
        main_container = tk.Frame(self.window, bg=self.colors['bg'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Info box
        info_frame = tk.Frame(main_container, bg=self.colors['card'])
        info_frame.pack(fill='x', pady=(0, 15))
        
        info_text = ("💡 Whisper ha estratto il testo automaticamente (~90% accurato)\n"
                    "📝 Puoi correggere errori o cercare il testo ufficiale su Google\n"
                    "✅ Premi 'Conferma' per procedere con la creazione del karaoke")
        
        tk.Label(info_frame, text=info_text, font=('Segoe UI', 9), 
                bg=self.colors['card'], fg=self.colors['text'], 
                justify='left').pack(padx=15, pady=12, anchor='w')
        
        # Pulsante Google Search - PROMINENTE
        search_btn_frame = tk.Frame(main_container, bg=self.colors['bg'])
        search_btn_frame.pack(fill='x', pady=(0, 15))
        
        self.search_btn = tk.Button(search_btn_frame, 
                                     text="🔍 Cerca Testo Ufficiale su Google",
                                     command=self.open_google_search,
                                     font=('Segoe UI', 12, 'bold'),
                                     bg=self.colors['green'],
                                     fg='white',
                                     activebackground='#3aa76d',
                                     activeforeground='white',
                                     relief='flat',
                                     cursor='hand2',
                                     height=2)
        self.search_btn.pack(fill='x', ipady=8)
        
        # Frame per due colonne (prima/dopo)
        compare_frame = tk.Frame(main_container, bg=self.colors['bg'])
        compare_frame.pack(fill='both', expand=True)
        
        # Colonna sinistra - Testo Whisper (riferimento)
        left_frame = tk.Frame(compare_frame, bg=self.colors['bg'])
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        tk.Label(left_frame, text="🤖 Testo Estratto da Whisper (riferimento)", 
                font=('Segoe UI', 10, 'bold'), bg=self.colors['bg'], 
                fg=self.colors['yellow']).pack(anchor='w', pady=(0, 5))
        
        self.whisper_text = scrolledtext.ScrolledText(
            left_frame, wrap='word', font=('Segoe UI', 10),
            bg=self.colors['input'], fg='#888888',  # Grigio = read-only
            relief='flat', bd=0, state='disabled'
        )
        self.whisper_text.pack(fill='both', expand=True)
        
        # Popola testo Whisper
        whisper_content = "\n".join([line['text'] for line in self.whisper_lyrics])
        self.whisper_text.config(state='normal')
        self.whisper_text.insert('1.0', whisper_content)
        self.whisper_text.config(state='disabled')
        
        # Colonna destra - Testo Corretto (editabile)
        right_frame = tk.Frame(compare_frame, bg=self.colors['bg'])
        right_frame.pack(side='right', fill='both', expand=True)
        
        tk.Label(right_frame, text="✏️ Testo Finale (modifica qui se necessario)", 
                font=('Segoe UI', 10, 'bold'), bg=self.colors['bg'], 
                fg=self.colors['green']).pack(anchor='w', pady=(0, 5))
        
        self.edited_text = scrolledtext.ScrolledText(
            right_frame, wrap='word', font=('Segoe UI', 10),
            bg=self.colors['input'], fg=self.colors['text'],
            relief='flat', bd=0, insertbackground=self.colors['text']
        )
        self.edited_text.pack(fill='both', expand=True)
        
        # Popola con stesso testo (editabile)
        self.edited_text.insert('1.0', whisper_content)
        
        # Stats frame
        stats_frame = tk.Frame(main_container, bg=self.colors['card'])
        stats_frame.pack(fill='x', pady=(15, 0))
        
        self.stats_label = tk.Label(stats_frame, text="", 
                                     font=('Segoe UI', 9), 
                                     bg=self.colors['card'], 
                                     fg=self.colors['text'])
        self.stats_label.pack(pady=8)
        
        self.update_stats()
        
        # Bind per aggiornamento automatico stats
        self.edited_text.bind('<KeyRelease>', lambda e: self.update_stats())
        
        # Bottoni footer
        footer = tk.Frame(main_container, bg=self.colors['bg'])
        footer.pack(fill='x', pady=(15, 0))
        
        btn_frame = tk.Frame(footer, bg=self.colors['bg'])
        btn_frame.pack()
        
        # Bottone Annulla
        cancel_btn = tk.Button(btn_frame, text="❌ Annulla",
                               command=self.cancel,
                               font=('Segoe UI', 11),
                               bg=self.colors['red'],
                               fg='white',
                               activebackground='#c93d40',
                               activeforeground='white',
                               relief='flat',
                               cursor='hand2',
                               width=15,
                               height=2)
        cancel_btn.pack(side='left', padx=5)
        
        # Bottone Conferma
        confirm_btn = tk.Button(btn_frame, text="✅ Conferma e Continua",
                                command=self.confirm,
                                font=('Segoe UI', 11, 'bold'),
                                bg=self.colors['green'],
                                fg='white',
                                activebackground='#3aa76d',
                                activeforeground='white',
                                relief='flat',
                                cursor='hand2',
                                width=25,
                                height=2)
        confirm_btn.pack(side='left', padx=5)
        
        # Shortcut
        self.window.bind('<Control-Return>', lambda e: self.confirm())
        self.window.bind('<Escape>', lambda e: self.cancel())
    
    def open_google_search(self):
        """Apre Google con ricerca testo canzone"""
        query = f"{self.title} {self.artist} lyrics testo".strip()
        encoded_query = urllib.parse.quote(query)
        url = f"https://www.google.com/search?q={encoded_query}"
        
        try:
            webbrowser.open(url)
            self.search_btn.config(bg='#3aa76d', text="✅ Browser aperto - Copia e incolla qui")
        except Exception as e:
            messagebox.showerror("Errore", f"Impossibile aprire browser:\n{e}")
    
    def update_stats(self):
        """Aggiorna statistiche confronto"""
        whisper_lines = [l['text'].strip() for l in self.whisper_lyrics if l['text'].strip()]
        edited_lines = [l.strip() for l in self.edited_text.get('1.0', 'end').split('\n') if l.strip()]
        
        # Conta righe
        whisper_count = len(whisper_lines)
        edited_count = len(edited_lines)
        
        # Calcola similarità
        whisper_full = " ".join(whisper_lines)
        edited_full = " ".join(edited_lines)
        similarity = SequenceMatcher(None, whisper_full, edited_full).ratio() * 100
        
        # Determina status
        if similarity >= 95:
            status = f"📊 {edited_count} righe | Similarità: {similarity:.0f}% (quasi identico)"
            color = self.colors['green']
        elif similarity >= 80:
            status = f"📊 {edited_count} righe | Similarità: {similarity:.0f}% (piccole modifiche)"
            color = self.colors['yellow']
        else:
            status = f"📊 {edited_count} righe | Similarità: {similarity:.0f}% (modifiche significative)"
            color = self.colors['highlight']
        
        self.stats_label.config(text=status, fg=color)
    
    def confirm(self):
        """Conferma e chiudi"""
        edited_content = self.edited_text.get('1.0', 'end').strip()
        
        if not edited_content:
            messagebox.showwarning("Attenzione", "Il testo non può essere vuoto!")
            return
        
        # Converti in lista righe
        lines = [line.strip() for line in edited_content.split('\n') if line.strip()]
        
        if len(lines) < 3:
            response = messagebox.askyesno("Conferma", 
                f"Il testo ha solo {len(lines)} righe.\nVuoi procedere comunque?")
            if not response:
                return
        
        self.result = lines
        
        if self.callback:
            self.callback(lines)
        
        self.window.destroy()
    
    def cancel(self):
        """Annulla"""
        response = messagebox.askyesno("Conferma", 
            "Vuoi annullare la creazione del karaoke?")
        
        if response:
            self.result = None
            self.window.destroy()
    
    def show(self):
        """Mostra finestra e attendi risultato"""
        self.window.wait_window()
        return self.result


def test_editor():
    """Test standalone"""
    root = tk.Tk()
    root.withdraw()
    
    # Dati di test
    test_lyrics = [
        {'time': 0.5, 'text': 'Nel blu dipinto di blu'},
        {'time': 4.2, 'text': 'Felice di stare lassù'},
        {'time': 8.7, 'text': 'E volavo volavo felice più in alto del sole'},
        {'time': 15.1, 'text': 'Ed ancora più su'},
    ]
    
    def on_confirm(lines):
        print("\n✅ Testo confermato:")
        for i, line in enumerate(lines, 1):
            print(f"{i}. {line}")
    
    editor = LyricsEditor(root, test_lyrics, 
                         title="Nel Blu Dipinto Di Blu",
                         artist="Domenico Modugno",
                         callback=on_confirm)
    
    result = editor.show()
    
    if result:
        print("\n📋 Risultato finale:", result)
    else:
        print("\n❌ Operazione annullata")
    
    root.destroy()


if __name__ == '__main__':
    test_editor()
