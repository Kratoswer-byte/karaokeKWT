"""
Editor Lyrics Post-Whisper con KivyMD
Confronto visuale rapido tra testo originale e trascrizione Whisper
"""

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.card import MDCard
from kivymd.uix.button import MDButton, MDButtonText, MDIconButton
from kivymd.uix.label import MDLabel
from kivy.uix.scrollview import ScrollView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.metrics import dp
from kivy.clock import Clock
from kivy.properties import StringProperty, ListProperty
from difflib import SequenceMatcher
import sys


class LyricsComparisonRow(MDCard):
    """Singola riga di confronto tra testi"""
    
    original_text = StringProperty("")
    whisper_text = StringProperty("")
    similarity_score = StringProperty("100%")
    
    def __init__(self, original="", whisper="", **kwargs):
        super().__init__(**kwargs)
        self.original_text = original
        self.whisper_text = whisper
        
        # Calcola similarità
        similarity = SequenceMatcher(None, original.lower(), whisper.lower()).ratio()
        self.similarity_score = f"{similarity*100:.0f}%"
        
        # Determina colore basato su similarità
        if similarity >= 0.95:
            bg_color = (0.2, 0.7, 0.3, 0.1)  # Verde chiaro
            icon = "check-circle"
            icon_color = (0.2, 0.7, 0.3, 1)
        elif similarity >= 0.7:
            bg_color = (1, 0.8, 0, 0.1)  # Giallo chiaro
            icon = "alert-circle"
            icon_color = (1, 0.8, 0, 1)
        else:
            bg_color = (0.91, 0.27, 0.38, 0.1)  # Rosso chiaro
            icon = "close-circle"
            icon_color = (0.91, 0.27, 0.38, 1)
        
        self.md_bg_color = bg_color
        self.padding = dp(15)
        self.spacing = dp(10)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = dp(120)
        self.radius = [dp(15)]
        self.elevation = 2
        
        # Riga superiore con icona e similarità
        top_row = BoxLayout(size_hint_y=None, height=dp(30), spacing=dp(10))
        
        status_icon = MDIconButton(
            icon=icon,
            theme_text_color="Custom",
            text_color=icon_color,
            pos_hint={'center_y': 0.5}
        )
        top_row.add_widget(status_icon)
        
        similarity_label = MDLabel(
            text=f"Similarità: {self.similarity_score}",
            font_size=dp(12),
            theme_text_color="Custom",
            text_color=(0.5, 0.5, 0.5, 1),
            size_hint_x=1,
            pos_hint={'center_y': 0.5}
        )
        top_row.add_widget(similarity_label)
        
        self.add_widget(top_row)
        
        # Riga di confronto testi
        text_row = GridLayout(cols=2, spacing=dp(15), size_hint_y=None, height=dp(50))
        
        # Colonna sinistra: Testo originale
        original_col = BoxLayout(orientation='vertical', spacing=dp(5))
        original_label_header = MDLabel(
            text="TUO TESTO:",
            font_size=dp(11),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(15)
        )
        original_col.add_widget(original_label_header)
        
        original_label = MDLabel(
            text=self.original_text,
            font_size=dp(14),
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(30)
        )
        original_col.add_widget(original_label)
        text_row.add_widget(original_col)
        
        # Colonna destra: Testo Whisper
        whisper_col = BoxLayout(orientation='vertical', spacing=dp(5))
        whisper_label_header = MDLabel(
            text="WHISPER:",
            font_size=dp(11),
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(15)
        )
        whisper_col.add_widget(whisper_label_header)
        
        whisper_label = MDLabel(
            text=self.whisper_text,
            font_size=dp(14),
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(30)
        )
        whisper_col.add_widget(whisper_label)
        text_row.add_widget(whisper_col)
        
        self.add_widget(text_row)
        
        # Pulsanti azione (solo se diversi)
        if similarity < 0.95:
            buttons_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
            
            use_original_btn = MDButton(
                MDButtonText(text="← Usa mio"),
                style="outlined",
                on_release=lambda x: self.use_original()
            )
            buttons_row.add_widget(use_original_btn)
            
            use_whisper_btn = MDButton(
                MDButtonText(text="Usa Whisper →"),
                style="filled",
                on_release=lambda x: self.use_whisper()
            )
            buttons_row.add_widget(use_whisper_btn)
            
            self.add_widget(buttons_row)
            
            self.selected_text = None  # Nessuna selezione iniziale
        else:
            # Auto-accetta se similarità alta
            self.selected_text = self.whisper_text
    
    def use_original(self):
        """Usa il testo originale"""
        self.selected_text = self.original_text
        self.md_bg_color = (0.2, 0.7, 0.3, 0.2)  # Verde più intenso
        
    def use_whisper(self):
        """Usa il testo di Whisper"""
        self.selected_text = self.whisper_text
        self.md_bg_color = (0.2, 0.7, 0.3, 0.2)  # Verde più intenso


class LyricsEditorScreen(MDScreen):
    """Schermata principale dell'editor"""
    
    result_text = StringProperty("")
    
    def __init__(self, original_lines, whisper_lines, **kwargs):
        super().__init__(**kwargs)
        self.name = 'editor'
        self.original_lines = original_lines
        self.whisper_lines = whisper_lines
        self.comparison_rows = []
        self.build_ui()
    
    def build_ui(self):
        # Layout principale
        main_layout = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))
        
        # Header
        header = MDLabel(
            text="🎵 EDITOR LYRICS - Confronto Whisper",
            font_size=dp(24),
            halign="center",
            theme_text_color="Custom",
            text_color=(0.91, 0.27, 0.38, 1),
            size_hint_y=None,
            height=dp(50)
        )
        main_layout.add_widget(header)
        
        # Statistiche
        matched = sum(1 for o, w in zip(self.original_lines, self.whisper_lines) 
                     if SequenceMatcher(None, o.lower(), w.lower()).ratio() >= 0.95)
        total = len(self.original_lines)
        
        stats = MDLabel(
            text=f"📊 {matched}/{total} righe perfette | {total-matched} da verificare",
            font_size=dp(14),
            halign="center",
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(30)
        )
        main_layout.add_widget(stats)
        
        # ScrollView con righe di confronto
        scroll = ScrollView()
        content = BoxLayout(
            orientation='vertical',
            spacing=dp(10),
            size_hint_y=None,
            padding=[0, 0, 0, dp(100)]  # Spazio per pulsanti bottom
        )
        content.bind(minimum_height=content.setter('height'))
        
        # Aggiungi righe di confronto
        for i, (orig, whisp) in enumerate(zip(self.original_lines, self.whisper_lines)):
            row = LyricsComparisonRow(original=orig, whisper=whisp)
            self.comparison_rows.append(row)
            content.add_widget(row)
        
        scroll.add_widget(content)
        main_layout.add_widget(scroll)
        
        # Pulsanti bottom
        bottom_buttons = BoxLayout(
            size_hint_y=None,
            height=dp(60),
            spacing=dp(15),
            padding=[0, dp(10), 0, 0]
        )
        
        cancel_btn = MDButton(
            MDButtonText(text="✖ Annulla"),
            style="outlined",
            on_release=self.cancel
        )
        bottom_buttons.add_widget(cancel_btn)
        
        auto_btn = MDButton(
            MDButtonText(text="⚡ Auto-merge (migliori)"),
            style="tonal",
            on_release=self.auto_merge
        )
        bottom_buttons.add_widget(auto_btn)
        
        save_btn = MDButton(
            MDButtonText(text="✓ Salva & Continua"),
            style="filled",
            on_release=self.save_and_continue
        )
        bottom_buttons.add_widget(save_btn)
        
        main_layout.add_widget(bottom_buttons)
        
        self.add_widget(main_layout)
    
    def auto_merge(self, *args):
        """Auto-seleziona la versione migliore per ogni riga"""
        for row in self.comparison_rows:
            similarity = SequenceMatcher(None, 
                row.original_text.lower(), 
                row.whisper_text.lower()
            ).ratio()
            
            if similarity >= 0.9:
                # Usa Whisper se molto simile (probabilmente corretto)
                row.use_whisper()
            elif similarity < 0.5:
                # Usa originale se molto diverso (Whisper ha sbagliato)
                row.use_original()
            else:
                # Lascia decidere all'utente
                pass
        
        # Mostra messaggio
        print("✓ Auto-merge completato! Verifica le righe gialle.")
    
    def save_and_continue(self, *args):
        """Salva il testo corretto e chiude"""
        result_lines = []
        for row in self.comparison_rows:
            if hasattr(row, 'selected_text') and row.selected_text:
                result_lines.append(row.selected_text)
            else:
                # Se non selezionato, usa Whisper (default)
                result_lines.append(row.whisper_text)
        
        self.result_text = '\n'.join(result_lines)
        MDApp.get_running_app().stop()
    
    def cancel(self, *args):
        """Annulla e usa testo originale"""
        self.result_text = '\n'.join(self.original_lines)
        MDApp.get_running_app().stop()


class LyricsEditorApp(MDApp):
    """App principale dell'editor"""
    
    def __init__(self, original_lines, whisper_lines, **kwargs):
        super().__init__(**kwargs)
        self.original_lines = original_lines
        self.whisper_lines = whisper_lines
        self.screen = None
    
    def build(self):
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Red"
        self.theme_cls.primary_hue = "400"
        
        self.screen = LyricsEditorScreen(
            original_lines=self.original_lines,
            whisper_lines=self.whisper_lines
        )
        return self.screen
    
    def get_result(self):
        """Ottieni il testo risultante"""
        if self.screen:
            return self.screen.result_text
        return '\n'.join(self.original_lines)


def open_lyrics_editor(original_text, whisper_text):
    """
    Apre l'editor per confrontare e correggere lyrics
    
    Args:
        original_text: Testo originale fornito dall'utente
        whisper_text: Testo estratto da Whisper
        
    Returns:
        str: Testo corretto dopo editing
    """
    # Dividi in righe
    original_lines = [line.strip() for line in original_text.split('\n') if line.strip()]
    whisper_lines = [line.strip() for line in whisper_text.split('\n') if line.strip()]
    
    # Allinea lunghezze (se diverse)
    max_len = max(len(original_lines), len(whisper_lines))
    original_lines += [''] * (max_len - len(original_lines))
    whisper_lines += [''] * (max_len - len(whisper_lines))
    
    # Crea e avvia app
    app = LyricsEditorApp(original_lines, whisper_lines)
    app.run()
    
    return app.get_result()


if __name__ == '__main__':
    # Test standalone
    original = """E tu fatta di sguardi tu
e di sorrisi ingenui tu
ed io a piedi nudi io
sfioravo i tuoi capelli io"""
    
    whisper = """E tu fatata di sgardi tu
e di sorrisi ingenui tu
ed io a piedi nudi io
sfioravo i tuoi capelli io"""
    
    result = open_lyrics_editor(original, whisper)
    print("=" * 60)
    print("TESTO RISULTANTE:")
    print("=" * 60)
    print(result)
