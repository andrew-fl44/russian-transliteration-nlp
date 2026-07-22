"""Tkinter desktop GUI for the Russian transliteration NLP project.

This interface is designed for classroom presentation and explains the real
three-stage fallback logic used by the underlying statistical model:
1. Exact Map (trained vocabulary)
2. Character Map (single-character probability)
3. Context Map (trigram window)
"""

from __future__ import annotations

import re
import threading
import tkinter as tk
import webbrowser
from tkinter import filedialog, messagebox, ttk
from typing import Any

from . import baseline, data_pipeline, visualize
from .demo_data import PRESET_EXAMPLES, load_random_training_pair
from .model import INITIAL_MAP, MODEL_PATH, REVERSE_INITIAL_MAP, align_chunks, load_model, predict_one, reverse_predict_one, train_and_evaluate


class TransliterationApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Russian Transliteration NLP Demo")
        self.geometry("1120x780")
        self.minsize(1000, 720)

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.model = load_model(MODEL_PATH)
        self.direction = "ru_to_lat"
        self.current_slide = 0

        self._build_ui()

    def _apply_theme(self, theme: str) -> None:
        self.theme = theme
        if theme == "dark":
            bg = "#121826"
            fg = "#f5f7fb"
            card = "#1c2433"
            accent = "#7dd3fc"
            muted = "#94a3b8"
            border = "#334155"
            entry_bg = "#0f172a"
            output_bg = "#14213d"
        else:
            bg = "#f4f7fb"
            fg = "#17212b"
            card = "#ffffff"
            accent = "#2563eb"
            muted = "#64748b"
            border = "#d1d5db"
            entry_bg = "#ffffff"
            output_bg = "#eef4ff"

        self.configure(bg=bg)
        self.style.configure("TFrame", background=bg)
        self.style.configure("Card.TFrame", background=card, borderwidth=1, relief="solid")
        self.style.configure("TLabel", background=bg, foreground=fg, font=("Segoe UI", 10))
        self.style.configure("Heading.TLabel", background=bg, foreground=accent, font=("Segoe UI", 12, "bold"))
        self.style.configure("Muted.TLabel", background=bg, foreground=muted, font=("Segoe UI", 9))
        self.style.configure("TButton", font=("Segoe UI", 10), padding=(10, 6))
        self.style.configure("Accent.TButton", background=accent, foreground="white")
        self.style.map("Accent.TButton", background=[("active", "#38bdf8")])
        self.style.configure("TEntry", fieldbackground=entry_bg, foreground=fg)
        self.style.configure("TText", background=entry_bg, foreground=fg)
        self.style.configure("TNotebook", background=bg, borderwidth=0)
        self.style.configure("TNotebook.Tab", padding=(12, 8), font=("Segoe UI", 10, "bold"))
        self.style.configure("TLabelframe", background=bg)
        self.style.configure("TLabelframe.Label", background=bg, foreground=fg)
        self.style.configure("TCombobox", fieldbackground=entry_bg, foreground=fg)
        self.style.configure("TProgressbar", background=accent)

        for widget in self.winfo_children():
            self._update_widget_theme(widget, bg, fg, card, accent, entry_bg, output_bg, border)

    def _update_widget_theme(self, widget: Any, bg: str, fg: str, card: str, accent: str, entry_bg: str, output_bg: str, border: str) -> None:
        try:
            if isinstance(widget, tk.Frame):
                widget.configure(bg=bg)
            elif isinstance(widget, ttk.Frame):
                widget.configure(style="Card.TFrame")
            elif isinstance(widget, ttk.LabelFrame):
                widget.configure(style="TLabelframe")
            elif isinstance(widget, ttk.Notebook):
                widget.configure(style="TNotebook")
            if isinstance(widget, tk.Label):
                widget.configure(bg=bg, fg=fg)
            if isinstance(widget, tk.Text):
                widget.configure(bg=output_bg, fg=fg, insertbackground=fg)
            if isinstance(widget, tk.Entry):
                widget.configure(bg=entry_bg, fg=fg, insertbackground=fg)
            if isinstance(widget, tk.Button):
                widget.configure(bg=accent, fg="white", activebackground="#38bdf8")
        except Exception:
            pass

        try:
            for child in widget.winfo_children():
                self._update_widget_theme(child, bg, fg, card, accent, entry_bg, output_bg, border)
        except Exception:
            pass

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)

        self.trans_tab = ttk.Frame(self.notebook)
        self.rules_tab = ttk.Frame(self.notebook)
        self.info_tab = ttk.Frame(self.notebook)
        self.keyboard_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.trans_tab, text="Transliterate")
        self.notebook.add(self.rules_tab, text="Rule Table")
        self.notebook.add(self.info_tab, text="About iuliia")
        self.notebook.add(self.keyboard_tab, text="Keyboard")
        self.tools_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.tools_tab, text="Project Tools")

        self._build_trans_tab()
        self._build_rules_tab()
        self._build_info_tab()
        self._build_keyboard_tab()
        self._build_tools_tab()

        self.status_var = tk.StringVar(value="Ready")
        self.status_bar = ttk.Label(self, textvariable=self.status_var, relief="sunken", anchor="w")
        self.status_bar.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 8))

        self.bind("<Control-Return>", self.on_transliterate)
        self.bind("<Control-k>", self.clear_input)

    def _build_trans_tab(self) -> None:
        self.trans_tab.columnconfigure(0, weight=1)
        self.trans_tab.rowconfigure(1, weight=1)
        self.trans_tab.rowconfigure(3, weight=1)
        self.trans_tab.rowconfigure(4, weight=1)

        top = ttk.Frame(self.trans_tab)
        top.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        top.columnconfigure(1, weight=0)
        top.columnconfigure(3, weight=0)
        top.columnconfigure(4, weight=1)

        ttk.Label(top, text="Direction", style="Heading.TLabel").grid(row=0, column=0, sticky="w")
        self.direction_var = tk.StringVar(value="Russian → Latin")
        self.direction_combo = ttk.Combobox(top, textvariable=self.direction_var, state="readonly", width=20)
        self.direction_combo["values"] = ["Russian → Latin", "Latin → Russian"]
        self.direction_combo.grid(row=0, column=1, sticky="w")

        self.swap_button = ttk.Button(top, text="⇄ Swap", command=self.swap_direction)
        self.swap_button.grid(row=0, column=2, padx=(10, 0))

        ttk.Label(top, text="Examples", style="Heading.TLabel").grid(row=0, column=3, sticky="w", padx=(20, 0))
        self.example_var = tk.StringVar(value="Select an example")
        self.example_combo = ttk.Combobox(top, textvariable=self.example_var, state="readonly", width=32)
        self.example_combo["values"] = [f"{example['russian']} → {example['latin']}" for example in PRESET_EXAMPLES]
        self.example_combo.grid(row=0, column=4, sticky="ew")

        self.use_example_button = ttk.Button(top, text="Load", command=self._use_selected_example)
        self.use_example_button.grid(row=0, column=5, padx=(8, 0))

        self.input_text = tk.Text(self.trans_tab, height=8, wrap="word")
        self.input_text.grid(row=1, column=0, sticky="nsew", padx=16, pady=(8, 8))

        button_row = ttk.Frame(self.trans_tab)
        button_row.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 8))
        ttk.Button(button_row, text="Convert", style="Accent.TButton", command=self.on_transliterate).pack(side="left")
        ttk.Button(button_row, text="Copy Output", command=self.copy_output).pack(side="left", padx=(8, 0))
        ttk.Button(button_row, text="Clear", command=self.clear_input).pack(side="left", padx=(8, 0))

        self.output_text = tk.Text(self.trans_tab, height=8, wrap="word")
        self.output_text.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 8))

        mapping_frame = ttk.LabelFrame(self.trans_tab, text="Conversion details")
        mapping_frame.grid(row=4, column=0, sticky="nsew", padx=16, pady=(0, 8))
        mapping_frame.columnconfigure(0, weight=1)

        self.mapping_text = tk.Text(mapping_frame, height=8, wrap="word", state="disabled")
        self.mapping_text.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self.mapping_text.configure(bg="black", fg="white", insertbackground="white")

    def _build_tools_tab(self) -> None:
        self.tools_tab.columnconfigure(0, weight=1)
        self.tools_tab.columnconfigure(1, weight=1)
        self.tools_tab.rowconfigure(0, weight=0)
        self.tools_tab.rowconfigure(1, weight=1)

        left = ttk.Frame(self.tools_tab, style="Card.TFrame")
        left.grid(row=0, column=0, sticky="nsew", padx=16, pady=16)
        left.columnconfigure(0, weight=1)

        ttk.Label(left, text="Project commands", style="Heading.TLabel").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 10))
        ttk.Label(left, text="Run the same project steps from the README inside this GUI.").grid(row=1, column=0, sticky="w", padx=16, pady=(0, 12))

        ttk.Button(left, text="Run preprocessing & EDA", command=lambda: self._run_tool(self._run_pipeline, "Pipeline complete")).grid(row=2, column=0, sticky="ew", padx=16, pady=4)
        ttk.Button(left, text="Run iuliia baseline evaluation", command=lambda: self._run_tool(self._run_baseline, "Baseline complete")).grid(row=3, column=0, sticky="ew", padx=16, pady=4)
        ttk.Button(left, text="Train & evaluate model", command=lambda: self._run_tool(self._run_model_training, "Model training complete")).grid(row=4, column=0, sticky="ew", padx=16, pady=4)
        ttk.Button(left, text="Generate visualizations", command=lambda: self._run_tool(self._run_visualizations, "Visualizations complete")).grid(row=5, column=0, sticky="ew", padx=16, pady=4)

        demo_frame = ttk.LabelFrame(left, text="One-line demo", padding=(12, 12))
        demo_frame.grid(row=6, column=0, sticky="ew", padx=16, pady=(16, 8))
        demo_frame.columnconfigure(1, weight=1)
        ttk.Label(demo_frame, text="Russian input:").grid(row=0, column=0, sticky="w")
        self.demo_entry = ttk.Entry(demo_frame)
        self.demo_entry.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        ttk.Button(demo_frame, text="Run demo", command=self._run_one_line_demo).grid(row=0, column=2, padx=(8, 0))

        note_text = (
            "This tab runs the same code behind the README commands: preprocessing, baseline evaluation, model training, and final visuals.",
            "The GUI transliteration view already provides the interactive demo experience in a graphical way.",
            "Use the one-line demo field here for quick single-input checks like the command-line demo."
        )
        for idx, text in enumerate(note_text, start=7):
            ttk.Label(left, text=text, wraplength=320, style="Muted.TLabel").grid(row=idx, column=0, sticky="w", padx=16, pady=4)

        right = ttk.Frame(self.tools_tab, style="Card.TFrame")
        right.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(0, 16), pady=16)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)

        ttk.Label(right, text="Tool output and explanation", style="Heading.TLabel").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        self.tools_output_text = tk.Text(right, height=22, wrap="word", state="disabled")
        self.tools_output_text.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.tools_output_text.configure(bg="#f9fafb", fg="#17212b", insertbackground="#17212b")

    def _run_tool(self, action: callable, finish_message: str) -> None:
        def target() -> None:
            try:
                self._append_tools_output(f"Running: {finish_message}...\n")
                action()
                self._append_tools_output(f"{finish_message}\n")
                self.status_var.set(finish_message)
            except Exception as exc:
                self._append_tools_output(f"Error: {exc}\n")
                self.status_var.set("Error")

        thread = threading.Thread(target=target, daemon=True)
        thread.start()

    def _append_tools_output(self, text: str) -> None:
        self.tools_output_text.configure(state="normal")
        self.tools_output_text.insert("end", text)
        self.tools_output_text.see("end")
        self.tools_output_text.configure(state="disabled")

    def _run_pipeline(self) -> None:
        summary = data_pipeline.run_pipeline()
        self._append_tools_output(f"Pipeline summary: {summary['valid_pairs']} valid pairs, {summary['train_pairs']} train rows, {summary['test_pairs']} test rows\n")

    def _run_baseline(self) -> None:
        results = baseline.run_baseline()
        for result in results:
            self._append_tools_output(f"{result['schema']}: accuracy={result['exact_match_accuracy']}, cer={result['character_error_rate']}\n")

    def _run_model_training(self) -> None:
        results = train_and_evaluate()
        self._append_tools_output(f"Training complete. Test accuracy={results['test']['exact_match_accuracy']}, CER={results['test']['character_error_rate']}\n")

    def _run_visualizations(self) -> None:
        visualize.main()
        self._append_tools_output("Visualizations written to figures/project_dashboard.png and figures/model_comparison.png\n")

    def _run_one_line_demo(self) -> None:
        text = self.demo_entry.get().strip()
        if not text:
            messagebox.showwarning("Missing input", "Please enter some Russian text for the demo.")
            return
        result = predict_one(self.model, text)
        self._append_tools_output(f"Demo input: {text} -> {result}\n")

    def _build_rules_tab(self) -> None:
        self.rules_tab.columnconfigure(0, weight=1)
        # Keep the short descriptive text compact (row 1) and let the tree expand (row 2)
        self.rules_tab.rowconfigure(1, weight=0)
        self.rules_tab.rowconfigure(2, weight=1)

        ttk.Label(self.rules_tab, text="A simple guide to the rules the model learned", style="Heading.TLabel").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        ttk.Label(self.rules_tab, text="These are the common letter patterns the system uses when it turns Russian into a readable Latin-style form.", wraplength=760).grid(row=1, column=0, sticky="w", padx=16, pady=(0, 8))

        self.rules_tree = ttk.Treeview(self.rules_tab, columns=("Russian", "Output", "Example"), show="headings", height=12)
        self.rules_tree.heading("Russian", text="Russian")
        self.rules_tree.heading("Output", text="Latin-style output")
        self.rules_tree.heading("Example", text="Example")
        self.rules_tree.column("Russian", width=120)
        self.rules_tree.column("Output", width=180)
        self.rules_tree.column("Example", width=260)
        self.rules_tree.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 16))

        for row in [
            ("а", "a", "авто → avto"),
            ("б", "b", "борода → boroda"),
            ("в", "v", "вода → voda"),
            ("г", "g", "город → gorod"),
            ("д", "d", "дом → dom"),
            ("е", "e", "еда → yeda"),
            ("ё", "yo", "ёлка → yolka"),
            ("ж", "zh", "журнал → zhurnal"),
            ("з", "z", "зима → zima"),
            ("и", "i", "игра → igra"),
            ("й", "y", "йод → yod"),
            ("к", "k", "книга → kniga"),
            ("л", "l", "лето → leto"),
            ("м", "m", "мама → mama"),
            ("н", "n", "ночь → noch"),
            ("о", "o", "окно → okno"),
            ("п", "p", "парк → park"),
            ("р", "r", "рыба → ryba"),
            ("с", "s", "солнце → solntse"),
            ("т", "t", "текст → tekst"),
            ("у", "u", "улица → ulitsa"),
            ("ф", "f", "факт → fakt"),
            ("х", "kh", "хлеб → khleb"),
            ("ц", "ts", "царь → tsar"),
            ("ч", "ch", "человек → chelovek"),
            ("ш", "sh", "школа → shkola"),
            ("щ", "shch", "щука → shchuka"),
            ("ъ", "", "подъезд → pod"),
            ("ы", "y", "крыша → krysha"),
            ("ь", "", "мягкий знак → (soft sign, not transliterated)"),
            ("э", "e", "это → eto"),
            ("ю", "yu", "юг → yug"),
            ("я", "ya", "язык → yazyk"),
        ]:
            self.rules_tree.insert("", "end", values=row)

    def _build_info_tab(self) -> None:
        self.info_tab.columnconfigure(0, weight=1)
        self.info_tab.rowconfigure(0, weight=1)

        container = ttk.Frame(self.info_tab)
        container.grid(row=0, column=0, sticky="nsew")
        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        canvas = tk.Canvas(container, borderwidth=0, highlightthickness=0, background=self.cget("bg"))
        canvas.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        canvas.configure(yscrollcommand=scrollbar.set)

        scroll_frame = ttk.Frame(canvas, style="Card.TFrame")
        window_id = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

        def _resize_scroll_region(event: Any) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _resize_window(event: Any) -> None:
            canvas.itemconfigure(window_id, width=event.width)

        scroll_frame.bind("<Configure>", _resize_scroll_region)
        canvas.bind("<Configure>", _resize_window)

        ttk.Label(scroll_frame, text="What is iuliia and why does it matter?", style="Heading.TLabel").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        info_text = (
            "iuliia is a rule-based Python library for turning Russian text into Latin letters. "
            "It follows a set of predetermined transliteration rules rather than learning from examples. "
            "That makes iuliia great for consistent, dictionary-style romanization, and it serves as a strong baseline for our project."
        )
        ttk.Label(scroll_frame, text=info_text, wraplength=760).grid(row=1, column=0, sticky="w", padx=16, pady=(0, 12))

        info_frame = ttk.Frame(scroll_frame, style="Card.TFrame")
        info_frame.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 16))
        info_frame.columnconfigure(0, weight=1)
        info_frame.columnconfigure(1, weight=1)

        ttk.Label(info_frame, text="How iuliia works", style="Heading.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(16, 4))

        points = [
            "It reads Russian text and matches Cyrillic letters to Latin equivalents.",
            "Some letters use two Latin letters, like ш → sh and щ → shch.",
            "It is deterministic: the same input always gives the same output.",
            "Our project compares iuliia with a trained model to see what's better on this dataset."
        ]
        for idx, text in enumerate(points, start=1):
            ttk.Label(info_frame, text=f"{idx}. {text}", wraplength=360).grid(row=idx, column=0, sticky="w", padx=16, pady=4)

        ttk.Label(info_frame, text="Why the Kaikki dataset helps", style="Heading.TLabel").grid(row=0, column=1, sticky="w", padx=16, pady=(16, 4))

        data_text = (
            "Our dataset comes from Kaikki.org Russian Wiktionary.",
            "It includes many forms of words, not just names, so the model learns real Russian usage.",
            "We keep only clean Cyrillic inputs and readable Latin targets before training.",
            "That means the trained model can learn from the same data source while iuliia is a fixed rule system."
        )
        for idx, text in enumerate(data_text, start=1):
            ttk.Label(info_frame, text=f"• {text}", wraplength=360).grid(row=idx, column=1, sticky="w", padx=16, pady=4)

        example_frame = ttk.LabelFrame(scroll_frame, text="Quick comparison", padding=(12, 12))
        example_frame.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 16))
        example_frame.columnconfigure(0, weight=1)
        example_frame.columnconfigure(1, weight=1)

        ttk.Label(example_frame, text="Russian", style="Heading.TLabel").grid(row=0, column=0, sticky="w", padx=8, pady=(0, 8))
        ttk.Label(example_frame, text="iuliia output", style="Heading.TLabel").grid(row=0, column=1, sticky="w", padx=8, pady=(0, 8))

        example_pairs = [
            ("Москва", "moskva"),
            ("хороший", "khoroshiy"),
            ("ёлка", "yolka"),
            ("щука", "shchuka"),
        ]
        for row_idx, (ru, lat) in enumerate(example_pairs, start=1):
            ttk.Label(example_frame, text=ru).grid(row=row_idx, column=0, sticky="w", padx=8, pady=2)
            ttk.Label(example_frame, text=lat).grid(row=row_idx, column=1, sticky="w", padx=8, pady=2)

        explanation_frame = ttk.LabelFrame(scroll_frame, text="Why the soft sign looks like it can't be transliterated", padding=(12, 12))
        explanation_frame.grid(row=4, column=0, sticky="ew", padx=16, pady=(0, 16))
        explanation = (
            "In Russian, some symbols like the soft sign (ь) or hard sign (ъ) do not have sounds of their own.",
            "They change how the nearby consonants are pronounced rather than becoming a Latin letter themselves.",
            "That is why iuliia shows the soft sign as '(soft sign, not transliterated)' instead of trying to force a Latin character.",
            "For a Latin speaker, this can look strange, but the soft sign is not a letter you can transliterate directly. It is a pronunciation marker."
        )
        for idx, text in enumerate(explanation, start=1):
            ttk.Label(explanation_frame, text=f"• {text}", wraplength=760).grid(row=idx, column=0, sticky="w", padx=16, pady=4)

        notes = (
            "iuliia is useful for standard transliteration and gives a quick way to compare rule-based output.",
            "Our project data from Kaikki is broader than name transliteration: it includes verbs, nouns, adjectives, and phrases.",
            "That is why we call iuliia a baseline rather than the final answer."
        )
        ttk.Label(scroll_frame, text="Notes:", style="Heading.TLabel").grid(row=5, column=0, sticky="w", padx=16, pady=(0, 8))
        for idx, note in enumerate(notes, start=1):
            ttk.Label(scroll_frame, text=f"• {note}", wraplength=760).grid(row=5 + idx, column=0, sticky="w", padx=24, pady=2)

        links_frame = ttk.Frame(scroll_frame)
        links_frame.grid(row=9, column=0, sticky="w", padx=16, pady=(12, 16))
        links_frame.columnconfigure(0, weight=1)

        ttk.Label(links_frame, text="Useful links:", style="Heading.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 8))
        self._add_link(links_frame, "Kaikki.org Russian dictionary", "https://kaikki.org/dictionary/Russian/index.html", 1)
        self._add_link(links_frame, "Kaikki raw data", "https://kaikki.org/dictionary/rawdata.html", 2)
        self._add_link(links_frame, "iuliia transliteration library", "https://github.com/nalgeon/iuliia", 3)

    def load_example(self, example: dict[str, str]) -> None:
        self.input_text.delete("1.0", "end")
        self.input_text.insert("end", example["russian"])
        self.on_transliterate()

    def _add_link(self, parent: ttk.Frame, text: str, url: str, row: int) -> None:
        def callback(event: Any, link=url) -> None:
            webbrowser.open_new(link)

        label = ttk.Label(parent, text=text, foreground="#2563eb", cursor="hand2")
        label.grid(row=row, column=0, sticky="w", padx=24, pady=2)
        label.bind("<Button-1>", callback)

    def _build_keyboard_tab(self) -> None:
        self.keyboard_tab.columnconfigure(0, weight=1)
        self.keyboard_tab.rowconfigure(0, weight=0)
        self.keyboard_tab.rowconfigure(1, weight=1)
        self.keyboard_tab.rowconfigure(2, weight=0)
        self.keyboard_tab.rowconfigure(3, weight=1)
        self.keyboard_tab.rowconfigure(4, weight=0)

        top = ttk.Frame(self.keyboard_tab)
        top.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        top.columnconfigure(1, weight=1)

        ttk.Label(top, text="Keyboard mode", style="Heading.TLabel").grid(row=0, column=0, sticky="w")
        self.keyboard_var = tk.StringVar(value="Russian")
        self.keyboard_combo = ttk.Combobox(top, textvariable=self.keyboard_var, state="readonly", width=20)
        self.keyboard_combo["values"] = ["Russian", "Latin"]
        self.keyboard_combo.grid(row=0, column=1, sticky="w", padx=(12, 0))
        self.keyboard_combo.bind("<<ComboboxSelected>>", lambda e: self._render_keyboard())

        self.keyboard_buttons_frame = ttk.Frame(self.keyboard_tab)
        self.keyboard_buttons_frame.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 8))
        for col in range(8):
            self.keyboard_buttons_frame.columnconfigure(col, weight=1)

        self.keyboard_credit_label = ttk.Label(self.keyboard_tab, text="", style="Muted.TLabel")
        self.keyboard_credit_label.grid(row=2, column=0, sticky="w", padx=18, pady=(0, 8))

        self.keyboard_text = tk.Text(self.keyboard_tab, height=5, wrap="word", font=("Segoe UI", 12))
        self.keyboard_text.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 8))

        control_row = ttk.Frame(self.keyboard_tab)
        control_row.grid(row=4, column=0, sticky="ew", padx=16, pady=(0, 16))
        ttk.Button(control_row, text="Backspace", command=self._keyboard_backspace).pack(side="left")
        ttk.Button(control_row, text="Clear", command=self._clear_keyboard_text).pack(side="left", padx=(8, 0))
        ttk.Button(control_row, text="Copy", command=self._copy_keyboard_text).pack(side="left", padx=(8, 0))
        ttk.Button(control_row, text="Send to Transliterate", command=self._send_keyboard_to_input).pack(side="left", padx=(8, 0))

        self._render_keyboard()

    def _render_keyboard(self) -> None:
        for child in self.keyboard_buttons_frame.winfo_children():
            child.destroy()

        russian_letters = [
            "а", "б", "в", "г", "д", "е", "ё", "ж", "з", "и", "й", "к", "л", "м", "н", "о", "п", "р", "с", "т", "у", "ф", "х", "ц", "ч", "ш", "щ", "ъ", "ы", "ь", "э", "ю", "я",
        ]
        latin_letters = list("abcdefghijklmnopqrstuvwxyz")
        if self.keyboard_var.get() == "Russian":
            letters = russian_letters
            credit = "ANDREI FILONOV (71502250001)"
        else:
            letters = latin_letters
            credit = "RAVA BAYUPUTRA (41524010094)"

        self.keyboard_credit_label.configure(text=credit)

        max_cols = 8
        for index, letter in enumerate(letters):
            row = index // max_cols
            col = index % max_cols
            button = ttk.Button(
                self.keyboard_buttons_frame,
                text=letter,
                command=lambda letter=letter: self._append_keyboard_letter(letter),
            )
            button.grid(row=row, column=col, sticky="ew", padx=2, pady=2)

    def _append_keyboard_letter(self, letter: str) -> None:
        self.keyboard_text.insert("end", letter)
        self.keyboard_text.see("end")

    def _copy_keyboard_text(self) -> None:
        self.clipboard_clear()
        self.clipboard_append(self.keyboard_text.get("1.0", "end").strip())
        self.status_var.set("Keyboard text copied")

    def _clear_keyboard_text(self) -> None:
        self.keyboard_text.delete("1.0", "end")
        self.status_var.set("Keyboard cleared")

    def _keyboard_backspace(self) -> None:
        current = self.keyboard_text.get("1.0", "end")
        if current:
            self.keyboard_text.delete("end-2c", "end-1c")

    def _send_keyboard_to_input(self) -> None:
        value = self.keyboard_text.get("1.0", "end").strip()
        if value:
            self.input_text.delete("1.0", "end")
            self.input_text.insert("end", value)
            self.status_var.set("Keyboard text sent to transliteration input")

    def _use_selected_example(self) -> None:
        """Load the selected example from the example dropdown into the input field and convert."""
        text = self.example_var.get()
        if not text or text == "Select an example":
            return
        ru = text.split(" → ")[0]
        self.input_text.delete("1.0", "end")
        self.input_text.insert("end", ru)
        self.on_transliterate()

    def load_random_example(self) -> None:
        pair = load_random_training_pair()
        self.input_text.delete("1.0", "end")
        self.input_text.insert("end", pair["russian"])
        self.on_transliterate()

    def _build_mapping_details(self, text: str, direction: str) -> str:
        text = text.strip().lower()
        if direction == "Russian → Latin":
            lines = []
            for idx, ch in enumerate(text):
                prev_ch = text[idx - 1] if idx > 0 else "^"
                next_ch = text[idx + 1] if idx + 1 < len(text) else "$"
                ctx = f"{prev_ch}{ch}{next_ch}"
                output = self.model["context_map"].get(ctx, self.model["char_map"].get(ch, INITIAL_MAP.get(ch, "")))
                if ch in {" ", "-"}:
                    lines.append(f"{ch!r} → {ch!r}")
                else:
                    if output == "":
                        output = "(ignored)"
                    lines.append(f"{ch} → {output}")
            return "Russian → Latin mapping details:\n" + "\n".join(lines)

        lines = []
        idx = 0
        while idx < len(text):
            if text[idx] in {" ", "-"}:
                lines.append(f"{text[idx]!r} → {text[idx]!r}")
                idx += 1
                continue
            matched = None
            matched_size = 0
            for size in range(min(6, len(text) - idx), 0, -1):
                chunk = text[idx: idx + size]
                if chunk in REVERSE_INITIAL_MAP:
                    matched = REVERSE_INITIAL_MAP[chunk]
                    matched_size = size
                    break
            if matched is None:
                lines.append(f"{text[idx]} → {text[idx]}")
                idx += 1
            else:
                lines.append(f"{chunk} → {matched}")
                idx += matched_size
        return "Latin → Russian mapping details:\n" + "\n".join(lines)

    def _set_mapping_text(self, details: str) -> None:
        self.mapping_text.configure(state="normal")
        self.mapping_text.delete("1.0", "end")
        self.mapping_text.insert("end", details)
        self.mapping_text.configure(state="disabled")

    def on_transliterate(self, event: Any | None = None) -> None:
        text = self.input_text.get("1.0", "end").strip()
        if not text:
            messagebox.showwarning("Missing input", "Please enter some text first.")
            return

        if self.direction_var.get() == "Russian → Latin":
            if re.search(r"[a-zA-Z]", text) and not re.search(r"[а-яё]", text):
                messagebox.showwarning("Script mismatch", "This mode expects Russian Cyrillic input.")
                return
            if not re.search(r"[а-яё]", text):
                messagebox.showwarning("Script mismatch", "Please enter Russian text to transliterate.")
                return
            result = predict_one(self.model, text)
            mapping_details = self._build_mapping_details(text, "Russian → Latin")
        else:
            if re.search(r"[а-яё]", text) and not re.search(r"[a-zA-Z]", text):
                messagebox.showwarning("Script mismatch", "This mode expects Latin-script input.")
                return
            if not re.search(r"[a-zA-Z]", text):
                messagebox.showwarning("Script mismatch", "Please enter Latin text to reverse-transliterate.")
                return
            result = reverse_predict_one(self.model, text)
            mapping_details = self._build_mapping_details(text, "Latin → Russian")

        self.output_text.delete("1.0", "end")
        self.output_text.insert("end", result)
        self._set_mapping_text(mapping_details)
        self.status_var.set("Conversion complete")

    def copy_output(self) -> None:
        self.clipboard_clear()
        self.clipboard_append(self.output_text.get("1.0", "end").strip())

    def clear_input(self, event: Any | None = None) -> None:
        self.input_text.delete("1.0", "end")
        self.output_text.delete("1.0", "end")
        self._set_mapping_text("")
        self.status_var.set("Cleared")

    def swap_direction(self) -> None:
        if self.direction_var.get() == "Russian → Latin":
            self.direction_var.set("Latin → Russian")
        else:
            self.direction_var.set("Russian → Latin")


def main() -> None:
    app = TransliterationApp()
    app.mainloop()


if __name__ == "__main__":
    main()
