# -*- coding: utf-8 -*-
"""
Aggiunge righe "INSTRUMENTAL" nelle pause musicali lunghe
"""

import json
import sys


def add_instrumental_gaps(lyrics, min_gap_seconds=5.0):
    """
    Aggiunge righe "INSTRUMENTAL" dove ci sono pause lunghe
    
    Args:
        lyrics: Lista di dict con 'time' e 'text'
        min_gap_seconds: Secondi minimi di pausa per inserire INSTRUMENTAL
        
    Returns:
        Lista di lyrics con INSTRUMENTAL aggiunti
    """
    if not lyrics or len(lyrics) < 2:
        return lyrics
    
    result = []
    
    for i in range(len(lyrics)):
        # Aggiungi riga corrente
        result.append(lyrics[i])
        
        # Controlla gap con prossima riga
        if i < len(lyrics) - 1:
            current_time = lyrics[i]['time']
            next_time = lyrics[i + 1]['time']
            gap = next_time - current_time
            
            if gap >= min_gap_seconds:
                # Inserisci INSTRUMENTAL a metà del gap
                instrumental_time = current_time + (gap / 2)
                result.append({
                    'time': instrumental_time,
                    'text': '♪ INSTRUMENTAL ♪'
                })
                print(f"  Gap {gap:.1f}s trovato tra {current_time:.1f}s e {next_time:.1f}s")
                print(f"  → Aggiunto INSTRUMENTAL a {instrumental_time:.1f}s")
    
    return result


def main():
    if len(sys.argv) < 2:
        print("Uso: python add_instrumental_gaps.py <file.ktw> [min_gap_seconds]")
        print("\nEsempio: python add_instrumental_gaps.py LUomo_Ragno.ktw 5.0")
        sys.exit(1)
    
    ktw_file = sys.argv[1]
    min_gap = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
    
    print("=" * 60)
    print("AGGIUNTA SEZIONI INSTRUMENTAL")
    print("=" * 60)
    print(f"\nFile: {ktw_file}")
    print(f"Gap minimo: {min_gap}s")
    
    # Carica KTW (formato JSON OPTIMIZED)
    try:
        with open(ktw_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError:
        print("\n✗ File non è JSON valido")
        print("Questo script funziona solo con formato JSON OPTIMIZED")
        print("Usa prima test_uomo_ragno_completo.py per creare il file")
        sys.exit(1)
    
    if 'lyrics' not in data:
        print("\n✗ File non ha struttura corretta (manca 'lyrics')")
        sys.exit(1)
    
    lyrics = data['lyrics']
    
    print(f"\nRighe originali: {len(lyrics)}")
    
    # Converti struttura se necessario
    # Se lyrics ha struttura {text, words}, estrai solo time e text
    simple_lyrics = []
    for line in lyrics:
        if 'words' in line and line['words']:
            # Prendi time dalla prima parola
            time = line['words'][0]['start']
        elif 'time' in line:
            time = line['time']
        else:
            print(f"⚠️  Riga senza time: {line.get('text', 'N/A')}")
            continue
        
        simple_lyrics.append({
            'time': time,
            'text': line['text']
        })
    
    print(f"Analisi gap...")
    enhanced_lyrics = add_instrumental_gaps(simple_lyrics, min_gap)
    
    print(f"\nRighe finali: {len(enhanced_lyrics)} (+{len(enhanced_lyrics) - len(simple_lyrics)} INSTRUMENTAL)")
    
    # Salva file modificato
    output_file = ktw_file.replace('.ktw', '_WITH_INSTRUMENTAL.ktw')
    
    # Mantieni struttura originale ma con lyrics enhanced
    data['lyrics'] = [{'text': line['text'], 'words': []} for line in enhanced_lyrics]
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Salvato: {output_file}")
    print(f"\nAdesso converti in ZIP per il player:")
    print(f"  python convert_to_zip.py {output_file}")


if __name__ == '__main__':
    main()
