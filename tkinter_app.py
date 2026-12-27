"""Tkinter desktop interface for LLM Prompt Template Validator.

Shares the exact same THEME, presets, two-column layout, and validation engine
as the Streamlit web app (app.py).
"""

import tkinter as tk
from tkinter import ttk

from src.validator import PRESETS, THEME, render_template, validate_template


class PromptValidatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("LLM Prompt Template Validator")
        self.geometry("1160x760")
        self.minsize(920, 620)
        self.configure(bg=THEME["bg"])

        self.var_entries: dict[str, tk.StringVar] = {}
        self._configure_ttk_styles()
        self._build_ui()
        self._load_preset("Valid Prompt")

    def _configure_ttk_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Dark.Treeview",
            background=THEME["input_bg"],
            foreground=THEME["text"],
            fieldbackground=THEME["input_bg"],
            bordercolor=THEME["border"],
            rowheight=26,
            font=("Consolas", 10),
        )
        style.configure(
            "Dark.Treeview.Heading",
            background=THEME["surface"],
            foreground=THEME["accent"],
            relief="flat",
            font=("Segoe UI", 10, "bold"),
        )
        style.map("Dark.Treeview", background=[("selected", THEME["border"])])

    def _build_ui(self):
        # --- Header ---
        header = tk.Frame(
            self,
            bg=THEME["surface"],
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=20,
            pady=14,
        )
        header.pack(fill="x", padx=20, pady=(16, 10))

        tk.Label(
            header,
            text="LLM Prompt Template Validator",
            bg=THEME["surface"],
            fg=THEME["text"],
            font=("Segoe UI", 18, "bold"),
            anchor="w",
        ).pack(fill="x")

        tk.Label(
            header,
            text="Parse, validate, and test placeholder syntax ({variable}) for generative LLM prompts.",
            bg=THEME["surface"],
            fg=THEME["muted"],
            font=("Segoe UI", 10),
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        # --- Preset Bar ---
        preset_bar = tk.Frame(self, bg=THEME["bg"])
        preset_bar.pack(fill="x", padx=20, pady=(0, 12))

        for name in PRESETS:
            btn = tk.Button(
                preset_bar,
                text=name,
                command=lambda n=name: self._load_preset(n),
                bg=THEME["surface"],
                fg=THEME["text"],
                activebackground=THEME["border"],
                activeforeground=THEME["accent"],
                relief="flat",
                bd=0,
                highlightbackground=THEME["border"],
                highlightthickness=1,
                padx=12,
                pady=6,
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            )
            btn.pack(side="left", padx=(0, 8))

        clear_btn = tk.Button(
            preset_bar,
            text="Clear",
            command=self._clear_template,
            bg=THEME["surface"],
            fg=THEME["muted"],
            activebackground=THEME["border"],
            activeforeground=THEME["text"],
            relief="flat",
            bd=0,
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=12,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        clear_btn.pack(side="right")

        # --- Two-Column Workspace ---
        body = tk.Frame(self, bg=THEME["bg"])
        body.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        body.columnconfigure(0, weight=1, uniform="col")
        body.columnconfigure(1, weight=1, uniform="col")
        body.rowconfigure(0, weight=1)

        # Left Column: Prompt Input + Live Variable Preview
        left = tk.Frame(body, bg=THEME["bg"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        tk.Label(
            left,
            text="Prompt Template",
            bg=THEME["bg"],
            fg=THEME["text"],
            font=("Segoe UI", 12, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        self.template_box = tk.Text(
            left,
            height=9,
            bg=THEME["input_bg"],
            fg=THEME["text"],
            insertbackground=THEME["accent"],
            relief="flat",
            highlightbackground=THEME["border"],
            highlightthickness=1,
            font=("Consolas", 11),
            wrap="word",
            padx=12,
            pady=10,
        )
        self.template_box.pack(fill="x")
        self.template_box.bind("<KeyRelease>", lambda _e: self._validate())

        validate_btn = tk.Button(
            left,
            text="Validate Template",
            command=self._validate,
            bg=THEME["accent"],
            fg=THEME["bg"],
            activebackground="#06B6D4",
            activeforeground=THEME["bg"],
            relief="flat",
            bd=0,
            pady=9,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        validate_btn.pack(fill="x", pady=(10, 14))

        # Live Preview Tester
        tk.Label(
            left,
            text="Live Preview Tester",
            bg=THEME["bg"],
            fg=THEME["text"],
            font=("Segoe UI", 12, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        self.vars_frame = tk.Frame(left, bg=THEME["bg"])
        self.vars_frame.pack(fill="x", pady=(0, 8))

        tk.Label(
            left,
            text="Rendered Prompt",
            bg=THEME["bg"],
            fg=THEME["muted"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(2, 4))

        self.preview_box = tk.Text(
            left,
            height=6,
            bg=THEME["input_bg"],
            fg=THEME["text"],
            relief="flat",
            highlightbackground=THEME["border"],
            highlightthickness=1,
            font=("Consolas", 10),
            wrap="word",
            padx=12,
            pady=10,
            state="disabled",
        )
        self.preview_box.pack(fill="both", expand=True)

        # Right Column: Validation Diagnostics
        right = tk.Frame(body, bg=THEME["bg"])
        right.grid(row=0, column=1, sticky="nsew", padx=(12, 0))

        tk.Label(
            right,
            text="Validation Diagnostics",
            bg=THEME["bg"],
            fg=THEME["text"],
            font=("Segoe UI", 12, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        self.status_label = tk.Label(
            right,
            text="",
            bg=THEME["success_bg"],
            fg=THEME["success"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            padx=14,
            pady=10,
            highlightbackground=THEME["success"],
            highlightthickness=1,
            wraplength=480,
            justify="left",
        )
        self.status_label.pack(fill="x", pady=(0, 12))

        # 3 Metric Cards
        metrics_row = tk.Frame(right, bg=THEME["bg"])
        metrics_row.pack(fill="x", pady=(0, 12))
        metrics_row.columnconfigure((0, 1, 2), weight=1, uniform="m")

        self.lbl_tokens = self._make_metric_card(metrics_row, 0, "Total Tokens")
        self.lbl_placeholders = self._make_metric_card(metrics_row, 1, "Placeholders")
        self.lbl_unique = self._make_metric_card(metrics_row, 2, "Unique Variables")

        # Detected Placeholders
        tk.Label(
            right,
            text="Detected Placeholders",
            bg=THEME["bg"],
            fg=THEME["text"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        self.pills_frame = tk.Frame(right, bg=THEME["bg"])
        self.pills_frame.pack(fill="x", pady=(0, 12))

        # Lexer Token Stream Table
        tk.Label(
            right,
            text="Lexer Token Stream",
            bg=THEME["bg"],
            fg=THEME["text"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        table_wrap = tk.Frame(right, bg=THEME["bg"])
        table_wrap.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(
            table_wrap,
            columns=("idx", "type", "value"),
            show="headings",
            style="Dark.Treeview",
        )
        self.tree.heading("idx", text="#")
        self.tree.heading("type", text="Token Type")
        self.tree.heading("value", text="Value")
        self.tree.column("idx", width=45, anchor="center", stretch=False)
        self.tree.column("type", width=140, anchor="w", stretch=False)
        self.tree.column("value", anchor="w")

        scrollbar = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _make_metric_card(self, parent, col: int, label: str) -> tk.Label:
        card = tk.Frame(
            parent,
            bg=THEME["surface"],
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=10,
            pady=10,
        )
        padx = (0, 6) if col == 0 else ((6, 0) if col == 2 else (3, 3))
        card.grid(row=0, column=col, sticky="nsew", padx=padx)

        val_lbl = tk.Label(
            card,
            text="0",
            bg=THEME["surface"],
            fg=THEME["accent"],
            font=("Segoe UI", 18, "bold"),
        )
        val_lbl.pack()
        tk.Label(
            card,
            text=label,
            bg=THEME["surface"],
            fg=THEME["muted"],
            font=("Segoe UI", 9),
        ).pack()
        return val_lbl

    def _load_preset(self, name: str):
        self.template_box.delete("1.0", "end")
        self.template_box.insert("1.0", PRESETS[name])
        self._validate()

    def _clear_template(self):
        self.template_box.delete("1.0", "end")
        self._validate()

    def _validate(self):
        text = self.template_box.get("1.0", "end-1c")
        res = validate_template(text)

        if res.is_valid:
            self.status_label.configure(
                text="✔ VALID TEMPLATE — All placeholders & braces are balanced.",
                bg=THEME["success_bg"],
                fg=THEME["success"],
                highlightbackground=THEME["success"],
            )
        else:
            self.status_label.configure(
                text=f"✖ {res.error_message}",
                bg=THEME["error_bg"],
                fg=THEME["error"],
                highlightbackground=THEME["error"],
            )

        self.lbl_tokens.configure(text=str(len(res.tokens)))
        self.lbl_placeholders.configure(text=str(len(res.placeholders)))
        self.lbl_unique.configure(text=str(len(res.unique_placeholders)))

        # Refresh placeholder pills
        for w in self.pills_frame.winfo_children():
            w.destroy()

        if res.unique_placeholders:
            for p in res.unique_placeholders:
                tk.Label(
                    self.pills_frame,
                    text=f"{{{p}}}",
                    bg=THEME["input_bg"],
                    fg=THEME["accent"],
                    font=("Consolas", 9, "bold"),
                    padx=10,
                    pady=4,
                    highlightbackground=THEME["accent_2"],
                    highlightthickness=1,
                ).pack(side="left", padx=(0, 6), pady=2)
        else:
            tk.Label(
                self.pills_frame,
                text="No placeholders detected.",
                bg=THEME["bg"],
                fg=THEME["muted"],
                font=("Segoe UI", 9),
            ).pack(anchor="w")

        # Refresh token table
        for item in self.tree.get_children():
            self.tree.delete(item)
        for i, tok in enumerate(res.tokens, start=1):
            self.tree.insert("", "end", values=(i, tok.type, tok.value or ""))

        # Rebuild variable input boxes only if placeholder list changed
        if list(self.var_entries.keys()) != res.unique_placeholders:
            old_vals = {k: v.get() for k, v in self.var_entries.items()}
            self.var_entries.clear()
            for w in self.vars_frame.winfo_children():
                w.destroy()

            if res.is_valid and res.unique_placeholders:
                self.vars_frame.columnconfigure((0, 1), weight=1, uniform="v")
                for idx, var in enumerate(res.unique_placeholders):
                    r, c = divmod(idx, 2)
                    cell = tk.Frame(self.vars_frame, bg=THEME["bg"])
                    cell.grid(row=r, column=c, sticky="ew", padx=(0, 8) if c == 0 else (8, 0), pady=3)
                    tk.Label(
                        cell,
                        text=f"{{{var}}}",
                        bg=THEME["bg"],
                        fg=THEME["accent"],
                        font=("Consolas", 9, "bold"),
                        anchor="w",
                    ).pack(fill="x")
                    sv = tk.StringVar(value=old_vals.get(var, ""))
                    sv.trace_add("write", lambda *_args: self._update_preview())
                    ent = tk.Entry(
                        cell,
                        textvariable=sv,
                        bg=THEME["input_bg"],
                        fg=THEME["text"],
                        insertbackground=THEME["accent"],
                        relief="flat",
                        highlightbackground=THEME["border"],
                        highlightthickness=1,
                        font=("Segoe UI", 10),
                    )
                    ent.pack(fill="x", ipady=4)
                    self.var_entries[var] = sv

        self._update_preview()

    def _update_preview(self):
        text = self.template_box.get("1.0", "end-1c")
        vals = {k: v.get() for k, v in self.var_entries.items()}
        rendered = render_template(text, vals)

        self.preview_box.configure(state="normal")
        self.preview_box.delete("1.0", "end")
        self.preview_box.insert("1.0", rendered)
        self.preview_box.configure(state="disabled")


if __name__ == "__main__":
    app = PromptValidatorApp()
    app.mainloop()
