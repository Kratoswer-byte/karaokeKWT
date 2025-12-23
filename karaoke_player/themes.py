"""
Temi grafici per il karaoke player
"""

from typing import Dict, Tuple

# Definizione dei temi disponibili
THEMES = {
    'default': {
        'name': 'Material Design',
        'background': (54, 57, 63),  # #36393F - stesso bg di Flet
        'text_color': (220, 221, 222),  # #DCDDDE - testo Flet
        'highlight_color': (88, 101, 242),  # #5865F2 - primary Flet
        'shadow_color': (32, 34, 37),  # Scuro discreto
        'progress_bar_bg': (64, 68, 75),  # #40444B
        'progress_bar_fg': (88, 101, 242),  # #5865F2 - primary
        'font_size': 48,  # Leggibile e pulito
        'title_font_size': 36,  # Proporzionato
        'shadow_offset': 2,  # Ombra delicata
        'highlight_grow': 1.2,  # Crescita moderata
        'animation': 'fade'
    },
    
    'neon': {
        'name': 'Neon Nights ULTRA',
        'background': (5, 0, 15),  # Nero quasi totale
        'text_color': (0, 255, 255),  # Ciano brillante
        'highlight_color': (255, 0, 255),  # Magenta elettrico
        'shadow_color': (255, 0, 255, 100),  # Magenta trasparente
        'progress_bar_bg': (50, 0, 100),
        'progress_bar_fg': (255, 0, 255),
        'font_size': 100,  # GIGANTE
        'title_font_size': 150,  # ENORME
        'shadow_offset': 10,  # Ombra molto marcata
        'highlight_grow': 1.6,  # Crescita drammatica
        'animation': 'glow'
    },
    
    'retro': {
        'name': 'Retro 80s',
        'background': (0, 0, 0),  # Nero
        'text_color': (255, 100, 200),  # Rosa
        'highlight_color': (0, 255, 255),  # Ciano
        'shadow_color': (100, 0, 150),  # Viola
        'progress_bar_bg': (50, 50, 50),
        'progress_bar_fg': (255, 100, 200),
        'font_size': 50,
        'title_font_size': 34,
        'shadow_offset': 4,
        'highlight_grow': 1.25,
        'animation': 'slide'
    },
    
    'elegant': {
        'name': 'Elegant',
        'background': (240, 235, 230),  # Beige chiaro
        'text_color': (40, 40, 40),  # Grigio scuro
        'highlight_color': (180, 140, 100),  # Marrone dorato
        'shadow_color': (200, 200, 200),  # Grigio chiaro
        'progress_bar_bg': (200, 200, 200),
        'progress_bar_fg': (180, 140, 100),
        'font_size': 46,
        'title_font_size': 30,
        'shadow_offset': 2,
        'highlight_grow': 1.15,
        'animation': 'smooth'
    },
    
    'dark': {
        'name': 'Dark Mode',
        'background': (18, 18, 18),  # Quasi nero
        'text_color': (220, 220, 220),  # Grigio chiaro
        'highlight_color': (100, 200, 255),  # Azzurro
        'shadow_color': (0, 0, 0),
        'progress_bar_bg': (50, 50, 50),
        'progress_bar_fg': (100, 200, 255),
        'font_size': 48,
        'title_font_size': 32,
        'shadow_offset': 2,
        'highlight_grow': 1.2,
        'animation': 'fade'
    },
    
    'fire': {
        'name': 'Fire',
        'background': (20, 0, 0),  # Rosso molto scuro
        'text_color': (255, 200, 100),  # Arancione chiaro
        'highlight_color': (255, 50, 0),  # Rosso-arancio
        'shadow_color': (150, 0, 0),  # Rosso scuro
        'progress_bar_bg': (80, 20, 0),
        'progress_bar_fg': (255, 100, 0),
        'font_size': 50,
        'title_font_size': 34,
        'shadow_offset': 4,
        'highlight_grow': 1.3,
        'animation': 'flicker'
    },
    
    'ocean': {
        'name': 'Ocean',
        'background': (0, 20, 40),  # Blu oceano scuro
        'text_color': (200, 240, 255),  # Azzurro chiarissimo
        'highlight_color': (0, 200, 255),  # Azzurro brillante
        'shadow_color': (0, 50, 100),  # Blu
        'progress_bar_bg': (0, 50, 100),
        'progress_bar_fg': (0, 200, 255),
        'font_size': 48,
        'title_font_size': 32,
        'shadow_offset': 3,
        'highlight_grow': 1.2,
        'animation': 'wave'
    },
    
    'matrix': {
        'name': 'Matrix',
        'background': (0, 0, 0),  # Nero
        'text_color': (0, 255, 0),  # Verde
        'highlight_color': (100, 255, 100),  # Verde chiaro
        'shadow_color': (0, 100, 0),  # Verde scuro
        'progress_bar_bg': (0, 50, 0),
        'progress_bar_fg': (0, 255, 0),
        'font_size': 44,
        'title_font_size': 30,
        'shadow_offset': 2,
        'highlight_grow': 1.15,
        'animation': 'glitch'
    }
}


def get_theme(theme_name: str) -> Dict:
    """
    Ottiene configurazione tema
    
    Args:
        theme_name: Nome del tema
        
    Returns:
        Dict: Configurazione tema
    """
    return THEMES.get(theme_name, THEMES['default']).copy()


def list_themes() -> list:
    """
    Elenca tutti i temi disponibili
    
    Returns:
        List[Tuple[str, str]]: Lista di (id, nome_display)
    """
    return [(theme_id, theme['name']) for theme_id, theme in THEMES.items()]


def get_gradient_color(
    color1: Tuple[int, int, int],
    color2: Tuple[int, int, int],
    progress: float
) -> Tuple[int, int, int]:
    """
    Calcola colore intermedio tra due colori
    
    Args:
        color1: Colore iniziale (R, G, B)
        color2: Colore finale (R, G, B)
        progress: Progresso 0.0-1.0
        
    Returns:
        Tuple[int, int, int]: Colore intermedio
    """
    r = int(color1[0] + (color2[0] - color1[0]) * progress)
    g = int(color1[1] + (color2[1] - color1[1]) * progress)
    b = int(color1[2] + (color2[2] - color1[2]) * progress)
    return (r, g, b)


def apply_animation_effect(
    animation_type: str,
    base_alpha: int,
    progress: float
) -> int:
    """
    Applica effetto animazione per calcolare alpha
    
    Args:
        animation_type: Tipo animazione
        base_alpha: Alpha base (0-255)
        progress: Progresso animazione 0.0-1.0
        
    Returns:
        int: Alpha modificato
    """
    import math
    
    if animation_type == 'fade':
        return int(base_alpha * progress)
    
    elif animation_type == 'glow':
        # Pulsazione
        pulse = (math.sin(progress * math.pi * 4) + 1) / 2
        return int(base_alpha * (0.7 + 0.3 * pulse))
    
    elif animation_type == 'flicker':
        # Tremolio
        flicker = math.sin(progress * math.pi * 8) * 0.2 + 0.8
        return int(base_alpha * flicker)
    
    elif animation_type == 'wave':
        # Onda
        wave = (math.sin(progress * math.pi * 2) + 1) / 2
        return int(base_alpha * (0.5 + 0.5 * wave))
    
    elif animation_type == 'glitch':
        # Effetto glitch casuale
        import random
        if random.random() < 0.95:
            return base_alpha
        else:
            return int(base_alpha * 0.5)
    
    else:  # smooth, slide, default
        return base_alpha
