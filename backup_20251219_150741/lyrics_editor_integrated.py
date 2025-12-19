"""
Editor Lyrics Integrato - Confronto e Editing Post-Whisper
NUOVO DESIGN: Semplice, chiaro, editabile, con confronto word-by-word
"""

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.card import MDCard
from kivymd.uix.button import MDButton, MDButtonText, MDButtonIcon, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivy.uix.scrollview import ScrollView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.metrics import dp
from kivy.properties import StringProperty, NumericProperty, ListProperty
from kivy.graphics import Color, Rectangle
from difflib import SequenceMatcher
import re


class LyricsLineCard(MDCard):
    """Card per ogni riga - Design CHIARO e PULITO con editing semplice"""
    
    def __init__(self, line_num, original_line, whisper_line, on_text_change=None, **kwargs):
        super().__init__(**kwargs)
        
        self.line_num = line_num
        self.original_line = original_line
        self.whisper_line = whisper_line
        self.on_text_change = on_text_change
        
        # Calcola similarità
        self.similarity = SequenceMatcher(None, original_line.lower(), whisper_line.lower()).ratio()
        
        # Card styling - PIÙ GRANDE E CHIARO
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = dp(120)  # Più alto per leggibilità
        self.padding = dp(15)
        self.spacing = dp(10)
        self.md_bg_color = self.get_bg_color()
        self.elevation = 2
        self.radius = [dp(8)]
        
        self.build_ui()
    
    def get_bg_color(self):
        """Colore sfondo basato su similarità"""
        if self.similarity >= 0.95:
            return (0.9, 1.0, 0.9, 1)  # Verde chiaro
        elif self.similarity >= 0.7:
            return (1.0, 0.95, 0.85, 1)  # Giallo chiaro
        else:
            return (1.0, 0.9, 0.9, 1)  # Rosso chiaro
    
    def build_ui(self):
        # Header: numero riga + % similarità
        header = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(25))
        
        header.add_widget(MDLabel(
            text=f"Riga {self.line_num}",
            font_style="Title",
            role="small",
            size_hint_x=0.7
        ))
        
        # Icona similarità
        if self.similarity >= 0.95:
            icon = "check-circle"
            color = (0.2, 0.8, 0.2, 1)
        elif self.similarity >= 0.7:
            icon = "alert-circle"
            color = (1.0, 0.6, 0.0, 1)
        else:
            icon = "close-circle"
            color = (1.0, 0.2, 0.2, 1)
        
        similarity_label = MDLabel(
            text=f"{int(self.similarity * 100)}%",
            font_style="Label",
            role="small",
            theme_text_color="Custom",
            text_color=color,
            halign="right",
            size_hint_x=0.3
        )
        header.add_widget(similarity_label)
        
        self.add_widget(header)
        
        # TUO TESTO (readonly, sfondo grigio chiaro)
        self.add_widget(MDLabel(
            text="📝 Il tuo testo:",
            font_style="Label",
            role="small",
            theme_text_color="Secondary",
            size_hint_y=None,
            height=dp(20)
        ))
        
        original_field = MDTextField(
            text=self.original_line,
            mode="outlined",
            readonly=True,
            font_size=dp(13),
            size_hint_y=None,
            height=dp(40)
        )
        original_field.md_bg_color = (0.95, 0.95, 0.95, 1)
        self.add_widget(original_field)
        
        # WHISPER TESTO (EDITABILE, sfondo bianco)
        self.add_widget(MDLabel(
            text="🎤 Whisper (EDITABILE - correggi qui):",
            font_style="Label",
            role="small",
            theme_text_color="Primary",
            size_hint_y=None,
            height=dp(20)
        ))
        
        self.whisper_field = MDTextField(
            text=self.whisper_line,
            mode="outlined",
            readonly=False,  # EDITABILE!
            font_size=dp(13),
            size_hint_y=None,
            height=dp(40)
        )
        self.whisper_field.md_bg_color = (1, 1, 1, 1)
        self.whisper_field.bind(text=self.on_whisper_text_changed)
        self.add_widget(self.whisper_field)
    
    def on_whisper_text_changed(self, instance, value):
        """Callback quando il testo viene modificato"""
        if self.on_text_change:
            self.on_text_change(self.line_num, value)





class LyricsEditorScreen(MDScreen):
    """Schermata principale editor lyrics - Design CHIARO con card grandi"""
    
    def __init__(self, original_lines, whisper_lines, **kwargs):
        super().__init__(**kwargs)
        
        self.original_lines = original_lines
        self.whisper_lines = whisper_lines
        self.line_cards = []
        self.result = None
        
        self.build_ui()
    
    def build_ui(self):
        # Layout principale
        main_layout = BoxLayout(orientation='vertical', padding=dp(15), spacing=dp(10))
        
        # Header con istruzioni CHIARE
        header_card = MDCard(
            orientation='vertical',
            size_hint_y=None,
            height=dp(100),
            padding=dp(15),
            md_bg_color=(0.15, 0.15, 0.2, 1),
            elevation=4,
            radius=[dp(10)]
        )
        
        header_card.add_widget(MDLabel(
            text="🎤 Editor Lyrics - Confronto Post-Whisper",
            font_style="Display",
            role="small",
            halign="center"
        ))
        
        # Calcola statistiche
        matched = sum(1 for o, w in zip(self.original_lines, self.whisper_lines) 
                     if SequenceMatcher(None, o.lower(), w.lower()).ratio() >= 0.95)
        total = len(self.original_lines)
        
        header_card.add_widget(MDLabel(
            text=f"✅ {matched} righe corrette | ⚠️ {total-matched} da verificare",
            font_style="Title",
            role="small",
            halign="center",
            theme_text_color="Secondary"
        ))
        
        header_card.add_widget(MDLabel(
            text="📝 Colore VERDE = OK | GIALLO = Da controllare | ROSSO = Errore",
            font_style="Label",
            role="small",
            halign="center",
            theme_text_color="Secondary"
        ))
        
        main_layout.add_widget(header_card)
        
        # ScrollView con card grandi e chiare
        scroll = ScrollView(
            size_hint=(1, 1),
            do_scroll_x=False,
            bar_width=dp(12)
        )
        
        cards_layout = BoxLayout(
            orientation='vertical',
            spacing=dp(10),
            size_hint_y=None,
            padding=[0, 0, 0, dp(10)]
        )
        cards_layout.bind(minimum_height=cards_layout.setter('height'))
        
        # Crea card per ogni riga
        for i, (orig, whisp) in enumerate(zip(self.original_lines, self.whisper_lines)):
            card = LyricsLineCard(
                line_num=i + 1,
                original_line=orig,
                whisper_line=whisp,
                on_text_change=self.on_line_changed
            )
            self.line_cards.append(card)
            cards_layout.add_widget(card)
        
        scroll.add_widget(cards_layout)
        main_layout.add_widget(scroll)
        
        # Bottoni finali
        buttons = BoxLayout(
            orientation='horizontal',
            spacing=dp(10),
            size_hint_y=None,
            height=dp(60)
        )
        
        cancel_btn = MDButton(
            MDButtonText(text="❌ Annulla"),
            style="outlined",
            size_hint=(0.3, 1),
            on_release=self.cancel
        )
        buttons.add_widget(cancel_btn)
        
        save_btn = MDButton(
            MDButtonText(text="✅ Salva & Continua"),
            style="filled",
            size_hint=(0.7, 1),
            on_release=self.save_and_continue
        )
        buttons.add_widget(save_btn)
        
        main_layout.add_widget(buttons)
        
        self.add_widget(main_layout)
    
    def on_line_changed(self, line_num, new_text):
        """Callback quando una riga viene modificata"""
        print(f"✏️ Riga {line_num} modificata: {new_text[:50]}...")
    
    def cancel(self, *args):
        """Annulla e chiudi"""
        self.result = None
        MDApp.get_running_app().stop()
    
    def save_and_continue(self, *args):
        """Salva modifiche e continua"""
        corrected_lines = []
        for card in self.line_cards:
            corrected_lines.append(card.whisper_field.text)
        
        self.result = '\n'.join(corrected_lines)
        MDApp.get_running_app().stop()
        
        # Bottoni finali
        buttons = BoxLayout(
            orientation='horizontal',
            spacing=dp(10),
            size_hint_y=None,
            height=dp(56)
        )
        
        cancel_btn = MDButton(
            MDButtonText(text="❌ Annulla"),
            style="outlined",
            size_hint=(0.3, 1),
            on_release=self.cancel
        )
        buttons.add_widget(cancel_btn)
        
        auto_fix_btn = MDButton(
            MDButtonText(text="🤖 Auto-Fix"),
            style="tonal",
            size_hint=(0.4, 1),
            on_release=self.auto_fix
        )
        buttons.add_widget(auto_fix_btn)
        
        save_btn = MDButton(
            MDButtonText(text="✅ Salva & Continua"),
            style="filled",
            size_hint=(0.3, 1),
            on_release=self.save_and_continue
        )
        buttons.add_widget(save_btn)
        
        main_layout.add_widget(buttons)
        
        self.add_widget(main_layout)
    
    def update_stats(self):
        """Aggiorna statistiche in tempo reale"""
        pass  # Può essere implementato per aggiornamento dinamico
    
    def auto_fix(self, *args):
        """Copia testo originale in tutte le righe con errori"""
        fixed_count = 0
        for row in self.line_rows:
            if row.similarity < 0.95:
                # Copia dall'originale
                row.use_original()
                fixed_count += 1
        
        print(f"✓ Auto-fix: copiato testo originale in {fixed_count} righe")
    
    def cancel(self, *args):
        """Annulla e chiudi"""
        self.result = None
        MDApp.get_running_app().stop()
    
    def save_and_continue(self, *args):
        """Salva modifiche e continua"""
        corrected_lines = []
        for row in self.line_rows:
            corrected_lines.append(row.get_corrected_line())
        
        self.result = '\n'.join(corrected_lines)
        MDApp.get_running_app().stop()


class LyricsEditorApp(MDApp):
    """App principale editor"""
    
    def __init__(self, original_lines, whisper_lines, **kwargs):
        super().__init__(**kwargs)
        self.original_lines = original_lines
        self.whisper_lines = whisper_lines
        self.screen = None
    
    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Pink"
        
        self.screen = LyricsEditorScreen(
            original_lines=self.original_lines,
            whisper_lines=self.whisper_lines
        )
        return self.screen
    
    def get_result(self):
        """Ottieni testo corretto dopo chiusura"""
        if self.screen:
            return self.screen.result
        return None


def open_lyrics_editor(original_text, whisper_text):
    """
    Apre editor grafico per confronto e correzione lyrics
    NUOVO: Mostra ENTRAMBE le versioni senza allineamento forzato
    
    Args:
        original_text: Testo fornito dall'utente
        whisper_text: Testo riconosciuto da Whisper
    
    Returns:
        str: Testo corretto dall'utente, o None se annullato
    """
    # Splitta in righe
    original_lines = [line.strip() for line in original_text.split('\n') if line.strip()]
    whisper_lines = [line.strip() for line in whisper_text.split('\n') if line.strip()]
    
    print(f"\n📊 CONFRONTO TESTI:")
    print(f"   📝 Il tuo testo: {len(original_lines)} righe")
    print(f"   🎤 Whisper:      {len(whisper_lines)} righe")
    
    # NESSUN ALLINEAMENTO - mostra entrambe le versioni
    # L'utente usa Whisper come RIFERIMENTO per timing, ma il testo è il suo
    print(f"\n💡 STRATEGIA:")
    print(f"   → Whisper fornisce il TIMING (word-by-word)")
    print(f"   → Il TUO testo è quello che verrà usato nel KTW")
    print(f"   → Usa Whisper solo per vedere cosa ha riconosciuto")
    
    # Per ora SALTIAMO l'editor e usiamo direttamente il tuo testo
    # Il timing verrà da Whisper nella fase successiva
    print(f"\n⚠️ Editor saltato - usando direttamente il tuo testo")
    return original_text


# TEST STANDALONE
if __name__ == '__main__':
    # Dati di test
    original = """E tu come stai
E tu fatta di sguardi tu
Di sguardi rivolti a me
Di carezze ed accarezzava"""
    
    whisper = """E tu come stai
E tu fatata di sgardi tu
Di sgardi rivolti ame
Di carezza accarezzava"""
    
    print("🎵 Test Editor Lyrics Integrato")
    print("="*60)
    result = open_lyrics_editor(original, whisper)
    
    if result:
        print("\n✅ TESTO CORRETTO:")
        print("="*60)
        print(result)
    else:
        print("\n❌ Operazione annullata")
