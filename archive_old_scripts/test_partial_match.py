"""
Test per verificare match parziale
"""
from difflib import SequenceMatcher

def similarity(a, b):
    """Calcola similarità tra due parole (0-1)"""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

# Test caso reale da debug
target_word = "accarezzava"
whisper_word = "carezza,"  # Con virgola come Whisper

score = similarity(target_word, whisper_word)
print(f"Similarity '{target_word}' vs '{whisper_word}': {score:.3f}")

# Prova rimozione punteggiatura
whisper_clean = whisper_word.strip('.,!?;:"\' ').lower()
target_clean = target_word.strip('.,!?;:"\' ').lower()

print(f"\nDopo pulizia:")
print(f"  Whisper: '{whisper_word}' → '{whisper_clean}'")
print(f"  Target: '{target_word}' → '{target_clean}'")

# Verifica contenimento
if whisper_clean in target_clean:
    print(f"  ✓ '{whisper_clean}' è contenuto in '{target_clean}'!")
elif target_clean in whisper_clean:
    print(f"  ✓ '{target_clean}' è contenuto in '{whisper_clean}'!")
else:
    print(f"  ✗ Nessun contenimento")

# Verifica prefissi/suffissi
if len(whisper_clean) >= 4:
    if target_clean.startswith(whisper_clean[:4]):
        print(f"  ✓ Stesso prefisso: '{whisper_clean[:4]}'")
    if target_clean.endswith(whisper_clean[-4:]):
        print(f"  ✓ Stesso suffisso: '{whisper_clean[-4:]}'")
