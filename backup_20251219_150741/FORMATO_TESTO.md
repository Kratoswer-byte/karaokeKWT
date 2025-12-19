# 📝 Guida al Formato Testo per Karaoke

## Come Inserire il Testo Manualmente

Quando crei un karaoke, puoi inserire il testo della canzone nell'area "Testo (Opzionale)".

### ✅ Cosa Fa il Sistema

1. **Rimuove automaticamente i tag strutturali** tra parentesi quadre `[...]`
2. **Unisce righe troppo corte** (< 10 caratteri) alla riga successiva
3. **Sincronizza** il tuo testo con l'audio usando Whisper AI

---

## 🏷️ Tag Strutturali Supportati

Il sistema **ignora automaticamente** questi tag (non vengono cantati):

```
[Ritornello]
[Coro]
[Chorus]
[Verse]
[Verse 1], [Verse 2], ecc.
[Strofa]
[Strofa 1], [Strofa 2], ecc.
[Bridge]
[Intro]
[Outro]
[Pre-Chorus] o [Pre Chorus]
[Interlude]
[Solo]
[x2], [x3] (indicazioni di ripetizione)
[ripeti], [repeat]
```

---

## 📏 Regole per le Righe

### ✅ GIUSTO - Una Frase per Riga

```
Accoccolati ad ascoltare il mare
Quanto tempo siamo stati senza fiatare
Seguire il tuo profilo con un dito
Mentre il vento accarezzava piano il tuo vestito
```

### ❌ SBAGLIATO - Righe Troppo Corte

```
Accoccolati
ad ascoltare
il mare
```

**Soluzione**: Il sistema unirà automaticamente "Accoccolati" con "ad ascoltare"

### ✅ GIUSTO - Con Tag Strutturali

```
[Verse 1]
Nel blu, dipinto di blu
Felice di stare lassù

[Chorus]
E volavo, volavo felice
Più in alto del sole
```

I tag `[Verse 1]` e `[Chorus]` verranno **rimossi automaticamente**.

---

## 🎯 Esempi Completi

### Esempio 1: Canzone Semplice

```
[Verse 1]
Accoccolati ad ascoltare il mare
Quanto tempo siamo stati senza fiatare

[Chorus]
E tu, quanti sguardi tu
E di sorrisi ingenui tu
Ed io, a piedi nudi io
Sfioro i tuoi capelli

[Verse 2]
E nascoste nell'ombra della sera poche stelle
Ed un brivido improvviso sulla tua pelle

[Chorus]
E tu, sospiro tu
In ogni mio pensiero tu
Ed io, stavo zitto io
Per non sciupare tutto io
```

### Esempio 2: Canzone con Ripetizioni

```
[Intro]
Ooh ooh ooh ooh

[Verse 1]
C'era una volta un ragazzo
Che come me
Amava i Beatles e i Rolling Stones

[Chorus - x2]
Quella strada che sembra non finire mai
Quel cielo troppo blu
```

---

## 💡 Consigli

1. **Usa tag strutturali** per organizzare il testo (vengono rimossi automaticamente)
2. **Una frase per riga** - il sistema è ottimizzato per sincronizzare frasi complete
3. **Evita righe troppo corte** - se < 10 caratteri, vengono unite automaticamente
4. **Non preoccuparti degli spazi** - il sistema pulisce automaticamente

---

## ⚙️ Come Funziona Tecnicamente

1. **Preprocessamento**:
   - Rimuove righe vuote
   - Rimuove tag `[Ritornello]`, `[Chorus]`, ecc.
   - Unisce righe < 10 caratteri alla successiva

2. **Sincronizzazione**:
   - Whisper AI ascolta l'audio
   - Trova quando ogni riga viene cantata
   - Crea timing **parola-per-parola** per evidenziazione precisa

3. **Risultato**:
   - File `.ktw` con testo sincronizzato
   - Evidenziazione word-by-word durante riproduzione

---

## 🚀 Velocità

- **Whisper Turbo**: 30-60 secondi per canzone
- **Prima esecuzione**: ~10 minuti (download modello 800MB)
- **Successive**: velocissimo!

---

## ❓ FAQ

**Q: Cosa succede se NON inserisco testo?**  
A: Whisper estrae automaticamente il testo dall'audio (ma potrebbero esserci errori).

**Q: Posso correggere il testo estratto da Whisper?**  
A: Sì! Si apre un editor dove puoi correggere il testo, poi viene ri-sincronizzato.

**Q: Le righe troppo corte vengono unite sempre?**  
A: Sì, se < 10 caratteri. Esempio: "Oh" + "yeah" → "Oh yeah"

**Q: I tag [Ritornello] vengono mostrati durante il karaoke?**  
A: No, vengono rimossi automaticamente prima della sincronizzazione.
