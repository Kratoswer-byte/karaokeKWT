#!/usr/bin/env python
"""
KTW Viewer - Visualizzatore file KTW con interfaccia grafica
Permette di esplorare il contenuto dei file .ktw in modo semplice
"""

import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import zipfile
import json
import os

class KTWViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("KTW Viewer - Ispeziona file Karaoke")
        self.root.geometry("1200x800")
        
        # Variabili
        self.current_file = None
        self.lyrics_data = None
        
        # Crea interfaccia
        self.create_widgets()
    
    def create_widgets(self):
        # Frame principale
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configura grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Frame superiore - Selezione file
        file_frame = ttk.LabelFrame(main_frame, text="File KTW", padding="10")
        file_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Button(file_frame, text="📂 Apri KTW", command=self.open_file).grid(row=0, column=0, padx=(0, 10))
        self.file_label = ttk.Label(file_frame, text="Nessun file caricato", foreground="gray")
        self.file_label.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Frame statistiche
        stats_frame = ttk.LabelFrame(main_frame, text="📊 Statistiche", padding="10")
        stats_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.stats_text = ttk.Label(stats_frame, text="Carica un file per vedere le statistiche", foreground="gray")
        self.stats_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Notebook con tabs
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Tab 1: Righe lyrics
        lines_frame = ttk.Frame(notebook, padding="10")
        notebook.add(lines_frame, text="📝 Righe")
        
        lines_frame.columnconfigure(0, weight=1)
        lines_frame.rowconfigure(0, weight=1)
        
        # Treeview per righe
        self.lines_tree = ttk.Treeview(lines_frame, columns=("time", "text", "words"), show="tree headings", height=20)
        self.lines_tree.heading("time", text="Tempo (s)")
        self.lines_tree.heading("text", text="Testo")
        self.lines_tree.heading("words", text="Parole")
        self.lines_tree.column("#0", width=50)
        self.lines_tree.column("time", width=100)
        self.lines_tree.column("text", width=600)
        self.lines_tree.column("words", width=100)
        
        # Scrollbar
        lines_scroll = ttk.Scrollbar(lines_frame, orient="vertical", command=self.lines_tree.yview)
        self.lines_tree.configure(yscrollcommand=lines_scroll.set)
        
        self.lines_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        lines_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Bind selezione
        self.lines_tree.bind("<<TreeviewSelect>>", self.on_line_select)
        
        # Tab 2: Dettaglio parole
        words_frame = ttk.Frame(notebook, padding="10")
        notebook.add(words_frame, text="🔤 Dettaglio Parole")
        
        words_frame.columnconfigure(0, weight=1)
        words_frame.rowconfigure(1, weight=1)
        
        # Label info riga selezionata
        self.selected_line_label = ttk.Label(words_frame, text="Seleziona una riga per vedere i dettagli", foreground="gray")
        self.selected_line_label.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Text area per dettaglio parole
        self.words_text = scrolledtext.ScrolledText(words_frame, wrap=tk.WORD, width=100, height=30, font=("Consolas", 10))
        self.words_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Tab 3: JSON Raw
        json_frame = ttk.Frame(notebook, padding="10")
        notebook.add(json_frame, text="📄 JSON Raw")
        
        json_frame.columnconfigure(0, weight=1)
        json_frame.rowconfigure(0, weight=1)
        
        self.json_text = scrolledtext.ScrolledText(json_frame, wrap=tk.WORD, width=100, height=30, font=("Consolas", 9))
        self.json_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Tab 4: Analisi Problemi
        analysis_frame = ttk.Frame(notebook, padding="10")
        notebook.add(analysis_frame, text="⚠️ Analisi Problemi")
        
        analysis_frame.columnconfigure(0, weight=1)
        analysis_frame.rowconfigure(0, weight=1)
        
        self.analysis_text = scrolledtext.ScrolledText(analysis_frame, wrap=tk.WORD, width=100, height=30, font=("Consolas", 10))
        self.analysis_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
    
    def open_file(self):
        """Apri file KTW"""
        file_path = filedialog.askopenfilename(
            title="Seleziona file KTW",
            filetypes=[("File KTW", "*.ktw"), ("JSON", "*.json"), ("Tutti i file", "*.*")]
        )
        
        if not file_path:
            return
        
        try:
            # Prova a leggere come JSON diretto (nuovo formato)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Verifica se è il nuovo formato con metadata/lyrics/diagnostics
                if 'lyrics' in data and isinstance(data['lyrics'], list):
                    self.lyrics_data = data
                    self.current_file = file_path
                    format_type = "JSON diretto (NUOVO)"
                else:
                    # Vecchio formato: array di righe
                    self.lyrics_data = data
                    self.current_file = file_path
                    format_type = "JSON array (VECCHIO)"
                
            except json.JSONDecodeError:
                # Se non è JSON, prova come ZIP (formato vecchissimo)
                with zipfile.ZipFile(file_path, 'r') as z:
                    self.lyrics_data = json.loads(z.read('lyrics.json'))
                    self.current_file = file_path
                    format_type = "ZIP (VECCHISSIMO)"
            
            # Aggiorna interfaccia
            lyrics_count = len(self.lyrics_data.get('lyrics', self.lyrics_data)) if isinstance(self.lyrics_data, dict) else len(self.lyrics_data)
            self.file_label.config(text=f"{os.path.basename(file_path)} [{format_type}]", foreground="black")
            self.update_statistics()
            self.populate_lines_tree()
            self.show_json()
            self.analyze_problems()
            
            messagebox.showinfo("Successo", f"File caricato ({format_type}):\n{lyrics_count} righe trovate!")
            
        except Exception as e:
            messagebox.showerror("Errore", f"Impossibile aprire il file:\n{e}")
    
    def update_statistics(self):
        """Aggiorna statistiche"""
        if not self.lyrics_data:
            return
        
        # Gestisci nuovo formato con metadata/lyrics/diagnostics
        lyrics_list = self.lyrics_data.get('lyrics', self.lyrics_data) if isinstance(self.lyrics_data, dict) else self.lyrics_data
        
        total_lines = len(lyrics_list)
        total_words = sum(len(lyric.get('words', [])) for lyric in lyrics_list)
        
        # Conta parole valide vs stimate
        valid_words = 0
        estimated_words = 0
        low_conf_words = 0
        repeated_words = 0
        mixed_format_words = 0
        
        for lyric in lyrics_list:
            for w in lyric.get('words', []):
                # Nuovo formato OTTIMIZZATO (con confidence)
                if 'confidence' in w:
                    if w['confidence'] == 0.0:
                        estimated_words += 1
                    elif w['confidence'] > 0.5:
                        valid_words += 1
                    else:
                        low_conf_words += 1
                # Formato con timings[]
                elif 'timings' in w:
                    if w['timings']:
                        if w['timings'][0].get('similarity', 1.0) == 0.0:
                            estimated_words += 1
                        else:
                            valid_words += 1
                        if len(w['timings']) > 1:
                            repeated_words += 1
                # Formato vecchio start/end
                elif 'start' in w and 'end' in w:
                    valid_words += 1
                    mixed_format_words += 1
        
        # Durata (prova da diagnostics prima, poi da ultimo timestamp)
        duration = 0
        if isinstance(self.lyrics_data, dict) and 'diagnostics' in self.lyrics_data:
            duration = self.lyrics_data['diagnostics'].get('audio_duration', 0)
        elif isinstance(self.lyrics_data, dict) and 'metadata' in self.lyrics_data:
            duration = self.lyrics_data['metadata'].get('audio_duration', 0)
        
        if duration == 0 and lyrics_list:
            last_lyric = lyrics_list[-1]
            if last_lyric.get('words'):
                last_word = last_lyric['words'][-1]
                if 'end' in last_word:
                    duration = last_word['end']
                elif 'timings' in last_word and last_word['timings']:
                    duration = last_word['timings'][-1].get('end', 0)
                else:
                    duration = last_lyric.get('time', 0)
            else:
                duration = last_lyric.get('time', 0)
        
        # Mostra diagnostics se disponibili
        diag_info = ""
        if isinstance(self.lyrics_data, dict) and 'diagnostics' in self.lyrics_data:
            diag = self.lyrics_data['diagnostics']
            diag_info = f"\n📊 Diagnostics: Match rate: {diag.get('match_rate', 'N/A')} | Matched: {diag.get('matched_words', 'N/A')} | Interpolated: {diag.get('interpolated_words', 'N/A')} | Low-conf: {diag.get('low_confidence_words', 'N/A')}"
        
        stats = f"""
Righe totali: {total_lines}  |  Parole totali: {total_words}  |  Durata: {duration:.1f}s ({duration/60:.1f} min)
✓ Valide (conf>0.5): {valid_words} ({100*valid_words/total_words if total_words else 0:.1f}%)  |  ⚠ Low-conf (0-0.5): {low_conf_words} ({100*low_conf_words/total_words if total_words else 0:.1f}%)  |  � Interpolate: {estimated_words} ({100*estimated_words/total_words if total_words else 0:.1f}%){diag_info}
        """
        
        self.stats_text.config(text=stats.strip(), foreground="black")
    
    def populate_lines_tree(self):
        """Popola tree con righe"""
        # Pulisci tree
        for item in self.lines_tree.get_children():
            self.lines_tree.delete(item)
        
        if not self.lyrics_data:
            return
        
        # Gestisci nuovo formato
        lyrics_list = self.lyrics_data.get('lyrics', self.lyrics_data) if isinstance(self.lyrics_data, dict) else self.lyrics_data
        
        # Aggiungi righe
        for i, lyric in enumerate(lyrics_list):
            time_str = f"{lyric['time']:.2f}"
            text = lyric.get('line', lyric.get('text', ''))[:80]
            if len(lyric.get('line', lyric.get('text', ''))) > 80:
                text += "..."
            words_count = len(lyric.get('words', []))
            
            # Tag per colorazione
            tags = []
            if words_count == 0:
                tags.append("no_words")
            else:
                # Controlla confidence (nuovo formato)
                has_interpolated = any(w.get('confidence', 1.0) == 0.0 for w in lyric.get('words', []))
                has_low_conf = any(0 < w.get('confidence', 1.0) <= 0.5 for w in lyric.get('words', []))
                
                # Controlla timings (vecchio formato)
                if not has_interpolated:
                    has_interpolated = any(w.get('timings', [{}])[0].get('similarity', 1.0) == 0.0 for w in lyric.get('words', []))
                
                if has_interpolated:
                    tags.append("has_estimated")
                elif has_low_conf:
                    tags.append("has_low_conf")
            
            self.lines_tree.insert("", "end", iid=str(i), text=f"{i+1}", 
                                   values=(time_str, text, words_count), tags=tags)
        
        # Configura colori
        self.lines_tree.tag_configure("no_words", background="#ffcccc")
        self.lines_tree.tag_configure("has_estimated", background="#ffffcc")
        self.lines_tree.tag_configure("has_low_conf", background="#ffe0cc")
    
    def on_line_select(self, event):
        """Quando una riga viene selezionata"""
        selection = self.lines_tree.selection()
        if not selection:
            return
        
        line_idx = int(selection[0])
        lyrics_list = self.lyrics_data.get('lyrics', self.lyrics_data) if isinstance(self.lyrics_data, dict) else self.lyrics_data
        lyric = lyrics_list[line_idx]
        
        # Aggiorna label
        line_text = lyric.get('line', lyric.get('text', ''))
        self.selected_line_label.config(
            text=f"Riga {line_idx+1} @ {lyric['time']:.2f}s: \"{line_text}\"",
            foreground="black"
        )
        
        # Mostra dettaglio parole
        self.words_text.delete(1.0, tk.END)
        
        if not lyric.get('words'):
            self.words_text.insert(tk.END, "⚠️ NESSUNA PAROLA MAPPATA!\n")
            return
        
        self.words_text.insert(tk.END, f"{'='*80}\n")
        self.words_text.insert(tk.END, f"DETTAGLIO PAROLE - Riga {line_idx+1}\n")
        self.words_text.insert(tk.END, f"{'='*80}\n\n")
        
        for word_idx, word_info in enumerate(lyric['words']):
            word_text = word_info.get('word', '???')
            self.words_text.insert(tk.END, f"{word_idx+1}. '{word_text}'\n")
            
            # NUOVO FORMATO OTTIMIZZATO (con confidence)
            if 'confidence' in word_info:
                conf = word_info['confidence']
                matched = word_info.get('matched_word', '---')
                
                if conf == 0.0:
                    self.words_text.insert(tk.END, f"   🔧 INTERPOLATO: {word_info['start']:.2f}s → {word_info['end']:.2f}s\n")
                elif conf <= 0.5:
                    self.words_text.insert(tk.END, f"   ⚠️ LOW-CONF ({conf:.2f}): {word_info['start']:.2f}s → {word_info['end']:.2f}s | matched: '{matched}'\n")
                else:
                    self.words_text.insert(tk.END, f"   ✅ OK (conf: {conf:.2f}): {word_info['start']:.2f}s → {word_info['end']:.2f}s | matched: '{matched}'\n")
                self.words_text.insert(tk.END, "\n")
            
            # Formato timings[]
            elif 'timings' in word_info:
                timings = word_info['timings']
                if not timings:
                    self.words_text.insert(tk.END, f"   ⚠️ Array timings VUOTO!\n\n")
                elif len(timings) == 1:
                    t = timings[0]
                    sim = t.get('similarity', 'N/A')
                    if sim == 0.0:
                        self.words_text.insert(tk.END, f"   ⚠️ STIMATO: {t['start']:.2f}s → {t['end']:.2f}s\n\n")
                    else:
                        self.words_text.insert(tk.END, f"   ✓ {t['start']:.2f}s → {t['end']:.2f}s (sim: {sim})\n\n")
                else:
                    self.words_text.insert(tk.END, f"   🔄 RIPETUTO {len(timings)} volte:\n")
                    for j, t in enumerate(timings, 1):
                        sim = t.get('similarity', 'N/A')
                        self.words_text.insert(tk.END, f"      {j}. {t['start']:.2f}s → {t['end']:.2f}s (sim: {sim})\n")
                    self.words_text.insert(tk.END, "\n")
            
            # Formato vecchio start/end
            elif 'start' in word_info and 'end' in word_info:
                self.words_text.insert(tk.END, f"   ⚠️ FORMATO VECCHIO: {word_info['start']:.2f}s → {word_info['end']:.2f}s\n\n")
            
            else:
                self.words_text.insert(tk.END, f"   ❌ NESSUN TIMING!\n\n")
    
    def show_json(self):
        """Mostra JSON raw"""
        self.json_text.delete(1.0, tk.END)
        
        if not self.lyrics_data:
            return
        
        json_str = json.dumps(self.lyrics_data, indent=2, ensure_ascii=False)
        self.json_text.insert(tk.END, json_str)
    
    def analyze_problems(self):
        """Analizza problemi nel file"""
        self.analysis_text.delete(1.0, tk.END)
        
        if not self.lyrics_data:
            return
        
        # Gestisci nuovo formato
        lyrics_list = self.lyrics_data.get('lyrics', self.lyrics_data) if isinstance(self.lyrics_data, dict) else self.lyrics_data
        
        self.analysis_text.insert(tk.END, "🔍 ANALISI PROBLEMI\n")
        self.analysis_text.insert(tk.END, f"{'='*80}\n\n")
        
        # Mostra diagnostics se disponibili
        if isinstance(self.lyrics_data, dict) and 'diagnostics' in self.lyrics_data:
            diag = self.lyrics_data['diagnostics']
            self.analysis_text.insert(tk.END, "📊 DIAGNOSTICS FILE:\n")
            self.analysis_text.insert(tk.END, f"   • Match rate: {diag.get('match_rate', 'N/A')}\n")
            self.analysis_text.insert(tk.END, f"   • Matched words: {diag.get('matched_words', 'N/A')}/{diag.get('total_words', 'N/A')}\n")
            self.analysis_text.insert(tk.END, f"   • Interpolated: {diag.get('interpolated_words', 'N/A')}\n")
            self.analysis_text.insert(tk.END, f"   • Low-confidence: {diag.get('low_confidence_words', 'N/A')}\n")
            if 'improvements' in diag:
                self.analysis_text.insert(tk.END, f"   • Improvements: {diag['improvements']}\n")
            self.analysis_text.insert(tk.END, "\n")
        
        problems = []
        
        # 1. Righe senza parole
        empty_lines = [i+1 for i, lyric in enumerate(lyrics_list) if not lyric.get('words')]
        if empty_lines:
            problems.append(f"❌ {len(empty_lines)} righe SENZA parole: {empty_lines}")
        
        # 2. Parole interpolate / low-confidence
        interpolated_count = 0
        interpolated_lines = set()
        low_conf_count = 0
        low_conf_lines = set()
        
        for i, lyric in enumerate(lyrics_list):
            for w in lyric.get('words', []):
                # Nuovo formato con confidence
                if 'confidence' in w:
                    if w['confidence'] == 0.0:
                        interpolated_count += 1
                        interpolated_lines.add(i+1)
                    elif 0 < w['confidence'] <= 0.5:
                        low_conf_count += 1
                        low_conf_lines.add(i+1)
                # Vecchio formato con timings
                elif 'timings' in w and w['timings']:
                    if w['timings'][0].get('similarity', 1.0) == 0.0:
                        interpolated_count += 1
                        interpolated_lines.add(i+1)
        
        if interpolated_count > 0:
            problems.append(f"🔧 {interpolated_count} parole INTERPOLATE (confidence=0.0) in righe: {sorted(interpolated_lines)}")
        
        if low_conf_count > 0:
            problems.append(f"⚠️ {low_conf_count} parole LOW-CONFIDENCE (0-0.5) in righe: {sorted(low_conf_lines)}")
        
        # 3. Formato misto
        mixed_format = []
        for i, lyric in enumerate(lyrics_list):
            has_timings = any('timings' in w for w in lyric.get('words', []))
            has_start_end = any('start' in w and 'end' in w for w in lyric.get('words', []))
            if has_timings and has_start_end:
                mixed_format.append(i+1)
        
        if mixed_format:
            problems.append(f"⚠️ FORMATO MISTO in righe: {mixed_format}")
        
        # 4. Timing anomali
        anomalies = []
        for i, lyric in enumerate(lyrics_list):
            lyric_time = lyric['time']
            for w in lyric.get('words', []):
                # Controllo per nuovo formato
                if 'start' in w:
                    if abs(w['start'] - lyric_time) > 20:
                        anomalies.append(f"Riga {i+1}: '{w['word']}' @ {w['start']:.1f}s (riga @ {lyric_time:.1f}s, distanza: {abs(w['start']-lyric_time):.1f}s)")
                # Controllo per vecchio formato con timings
                elif 'timings' in w and w['timings']:
                    for t in w['timings']:
                        if abs(t['start'] - lyric_time) > 20:
                            anomalies.append(f"Riga {i+1}: '{w['word']}' @ {t['start']:.1f}s (riga @ {lyric_time:.1f}s, distanza: {abs(t['start']-lyric_time):.1f}s)")
        
        if anomalies:
            problems.append(f"⚠️ {len(anomalies)} timing ANOMALI (>20s dalla riga):")
            for a in anomalies[:10]:  # Mostra primi 10
                problems.append(f"   • {a}")
            if len(anomalies) > 10:
                problems.append(f"   ... e altri {len(anomalies)-10}")
        
        # 5. Parole ripetute (solo vecchio formato)
        repeated = sum(1 for lyric in lyrics_list 
                      for w in lyric.get('words', []) 
                      if 'timings' in w and len(w.get('timings', [])) > 1)
        
        if repeated > 0:
            problems.append(f"ℹ️ {repeated} parole con timing multipli (OK se gestite correttamente)")
        
        # Mostra risultati
        if problems:
            for p in problems:
                self.analysis_text.insert(tk.END, f"{p}\n\n")
        else:
            self.analysis_text.insert(tk.END, "✅ Nessun problema rilevato!\n")
        
        # Raccomandazioni
        self.analysis_text.insert(tk.END, f"\n{'='*80}\n")
        self.analysis_text.insert(tk.END, "💡 RACCOMANDAZIONI:\n\n")
        
        total_words = sum(len(lyric.get('words', [])) for lyric in lyrics_list)
        
        # Valuta qualità basandoti sui diagnostics se disponibili
        match_rate = 0
        if isinstance(self.lyrics_data, dict) and 'diagnostics' in self.lyrics_data:
            match_rate_str = self.lyrics_data['diagnostics'].get('match_rate', '0%')
            match_rate = float(match_rate_str.rstrip('%'))
        
        if match_rate >= 85:
            self.analysis_text.insert(tk.END, "✅ QUALITÀ ECCELLENTE (≥85%)!\n")
            self.analysis_text.insert(tk.END, "   • File production-ready\n")
            if low_conf_count > 0:
                self.analysis_text.insert(tk.END, f"   • Considera modalità interattiva per migliorare {low_conf_count} parole low-confidence\n")
        elif match_rate >= 70:
            self.analysis_text.insert(tk.END, "✓ QUALITÀ BUONA (70-85%)\n")
            self.analysis_text.insert(tk.END, "   • Usabile ma con margini di miglioramento\n")
            self.analysis_text.insert(tk.END, "   • Esegui secondo passaggio o modalità interattiva\n")
        elif empty_lines or interpolated_count > total_words * 0.15:  # >15% interpolate
            self.analysis_text.insert(tk.END, "⚠️ QUALITÀ BASSA - File da migliorare!\n")
            self.analysis_text.insert(tk.END, "   • Usa modello Whisper 'medium' o 'large'\n")
            self.analysis_text.insert(tk.END, "   • Verifica che l'audio sia chiaro\n")
            self.analysis_text.insert(tk.END, "   • Applica ottimizzazioni FASE 1 (gap penalty, windowing, secondo passaggio)\n")
        elif mixed_format:
            self.analysis_text.insert(tk.END, "⚠️ FORMATO MISTO - Rischio di bug nel player!\n")
            self.analysis_text.insert(tk.END, "   • Ricrea il file con karaoke_dp_optimized.py\n")
        elif anomalies:
            self.analysis_text.insert(tk.END, "⚠️ TIMING ANOMALI - Possibili salti durante la riproduzione\n")
            self.analysis_text.insert(tk.END, "   • Controlla le righe segnalate\n")
        else:
            self.analysis_text.insert(tk.END, "✅ File OK - Qualità accettabile!\n")

def main():
    root = tk.Tk()
    app = KTWViewer(root)
    root.mainloop()

if __name__ == "__main__":
    main()
