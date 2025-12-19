"""
Test veloce del Karaoke Player
Crea un file .ktw di esempio e lo riproduce
"""

import os
import sys
from pydub import AudioSegment
from pydub.generators import Sine

# Aggiungi path per import
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from karaoke_player.pipeline import create_ktw_from_audio
from karaoke_player import KaraokePlayer


def crea_audio_test(output_path: str = "test_audio.mp3", durata_sec: int = 30):
    """
    Crea un file audio di test (tono sinusoidale)
    
    Args:
        output_path: Percorso output
        durata_sec: Durata in secondi
    """
    print(f"🎵 Creazione audio di test ({durata_sec}s)...")
    
    # Genera tono a 440Hz (La)
    tone = Sine(440).to_audio_segment(duration=durata_sec * 1000)
    
    # Aggiungi fade in/out
    tone = tone.fade_in(1000).fade_out(1000)
    
    # Esporta
    tone.export(output_path, format='mp3', bitrate='192k')
    
    print(f"✓ Audio creato: {output_path}")
    return output_path


def test_completo():
    """
    Test completo: crea audio, crea .ktw, riproduci
    """
    print("\n" + "="*60)
    print("🧪 TEST KARAOKE PLAYER")
    print("="*60 + "\n")
    
    # Step 1: Crea audio di test
    audio_path = "test_audio.mp3"
    if not os.path.exists(audio_path):
        crea_audio_test(audio_path, durata_sec=30)
    else:
        print(f"✓ Audio esistente: {audio_path}")
    
    # Step 2: Prepara lyrics
    lyrics = """
    Questa è la prima riga del test
    Seconda riga del karaoke
    Terza riga con testo
    Quarta riga di esempio
    Quinta ed ultima riga
    """
    
    # Step 3: Crea file .ktw
    ktw_path = "test_song.ktw"
    print(f"\n📦 Creazione file .ktw...")
    
    try:
        create_ktw_from_audio(
            audio_path=audio_path,
            lyrics_text=lyrics,
            output_path=ktw_path,
            title="Canzone di Test",
            artist="Test Artist",
            theme="neon",
            separate_vocals=False,  # Più veloce per test
            auto_sync=False  # Usa distribuzione uniforme
        )
        
        print(f"✓ File .ktw creato: {ktw_path}")
        
    except Exception as e:
        print(f"✗ Errore creazione .ktw: {e}")
        return False
    
    # Step 4: Verifica file
    from karaoke_player.ktw_manager import validate_ktw, get_ktw_info
    
    print(f"\n🔍 Validazione file...")
    if validate_ktw(ktw_path):
        print("✓ File .ktw valido")
        
        info = get_ktw_info(ktw_path)
        print(f"\nInfo:")
        print(f"  Titolo: {info['title']}")
        print(f"  Artista: {info['artist']}")
        print(f"  Durata: {info['duration']:.1f}s")
        print(f"  Dimensione: {info['file_size_mb']} MB")
    else:
        print("✗ File .ktw non valido")
        return False
    
    # Step 5: Riproduci
    print(f"\n▶️  Riproduzione file .ktw...")
    print("\nControlli:")
    print("  SPACE: Play/Pausa")
    print("  ← →: Avanti/Indietro")
    print("  ↑ ↓: Volume")
    print("  T: Cambia tema")
    print("  ESC: Esci")
    print("\nPremi ENTER per avviare la riproduzione...", end="")
    
    try:
        input()
        
        player = KaraokePlayer()
        player.play(ktw_path, theme="neon")
        
        print("\n✓ Test completato!")
        return True
        
    except KeyboardInterrupt:
        print("\n\n⚠ Test interrotto")
        return False
    except Exception as e:
        print(f"\n✗ Errore riproduzione: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_veloce():
    """
    Test veloce senza riproduzione
    """
    print("\n" + "="*60)
    print("🧪 TEST VELOCE - Solo creazione .ktw")
    print("="*60 + "\n")
    
    # Crea audio
    audio_path = "test_audio.mp3"
    if not os.path.exists(audio_path):
        crea_audio_test(audio_path, durata_sec=20)
    
    # Lyrics con timestamp
    lyrics = """
    [00:02.00] Prima riga
    [00:06.00] Seconda riga
    [00:10.00] Terza riga
    [00:14.00] Quarta riga
    """
    
    # Crea .ktw
    ktw_path = "test_quick.ktw"
    
    try:
        create_ktw_from_audio(
            audio_path=audio_path,
            lyrics_text=lyrics,
            output_path=ktw_path,
            title="Test Veloce",
            artist="Test",
            theme="default",
            separate_vocals=False,
            auto_sync=False
        )
        
        print(f"\n✓ Test completato: {ktw_path}")
        
        # Info
        from karaoke_player.ktw_manager import get_ktw_info
        info = get_ktw_info(ktw_path)
        print(f"\n  {info['title']} - {info['artist']}")
        print(f"  Durata: {info['duration']:.1f}s | Tema: {info['theme']}")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Errore: {e}")
        import traceback
        traceback.print_exc()
        return False


def cleanup():
    """
    Rimuove file di test
    """
    files_to_remove = ["test_audio.mp3", "test_song.ktw", "test_quick.ktw"]
    
    print("\n🧹 Pulizia file di test...")
    for f in files_to_remove:
        if os.path.exists(f):
            os.remove(f)
            print(f"  ✓ Rimosso: {f}")
    
    print("✓ Pulizia completata")


if __name__ == '__main__':
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║              🎤 KARAOKE PLAYER - TEST 🎤                ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    print("\nScegli un test:")
    print("  1. Test completo (crea + riproduci)")
    print("  2. Test veloce (solo creazione)")
    print("  3. Cleanup (rimuovi file di test)")
    print("  0. Esci")
    print("\nScelta (0-3): ", end="")
    
    try:
        scelta = input()
        
        if scelta == '1':
            test_completo()
        elif scelta == '2':
            test_veloce()
        elif scelta == '3':
            cleanup()
        elif scelta == '0':
            print("\n👋 Ciao!")
        else:
            print("\n❌ Scelta non valida")
            
    except KeyboardInterrupt:
        print("\n\n👋 Ciao!")
    except Exception as e:
        print(f"\n✗ Errore: {e}")
        import traceback
        traceback.print_exc()
