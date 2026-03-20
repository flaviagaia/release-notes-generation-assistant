import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from pipeline import releaseNotesPipeline


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data.json"
GOLD_PATH = BASE_DIR / "gold.json"
BG = "#f4f1ea"
PANEL = "#fbf9f4"
ACCENT = "#174c3c"
ACCENT_SOFT = "#dbe9e2"
TEXT = "#1d2a24"
MUTED = "#5f6f67"
BORDER = "#d5ddd7"


class ReleaseNotesApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Assistente de Geração de Release Notes")
        self.root.geometry("1380x900")
        self.root.minsize(1180, 760)

        self.pipeline = releaseNotesPipeline(str(DATA_PATH), str(GOLD_PATH))
        self.data = {}
        self.gold = {}
        self.filtered_pr_indices = []
        self.current_filtered_selection = None
        self.status_var = tk.StringVar(value="Pronto para explorar o conjunto de exemplo.")
        self.metrics_var = tk.StringVar(value="Recall@K: -    Exact Match: -")

        self._configure_style()
        self._build_layout()
        self._bind_shortcuts()
        self._load_sample_files()

    def _configure_style(self):
        self.root.configure(bg=BG)
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(".", background=BG, foreground=TEXT)
        style.configure("App.TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL, relief="flat")
        style.configure("Title.TLabel", background=BG, foreground=TEXT, font=("Helvetica", 20, "bold"))
        style.configure("Subtitle.TLabel", background=BG, foreground=MUTED, font=("Helvetica", 10))
        style.configure("Section.TLabel", background=PANEL, foreground=TEXT, font=("Helvetica", 11, "bold"))
        style.configure("Body.TLabel", background=PANEL, foreground=MUTED, font=("Helvetica", 10))
        style.configure("Metric.TLabel", background=ACCENT_SOFT, foreground=ACCENT, font=("Helvetica", 11, "bold"))
        style.configure("Status.TLabel", background=BG, foreground=MUTED, font=("Helvetica", 10))
        style.configure("Card.TLabelframe", background=PANEL, bordercolor=BORDER, relief="solid")
        style.configure("Card.TLabelframe.Label", background=PANEL, foreground=TEXT, font=("Helvetica", 11, "bold"))
        style.configure("TEntry", fieldbackground="white", bordercolor=BORDER, padding=6)
        style.configure("Primary.TButton", background=ACCENT, foreground="white", padding=(14, 8), borderwidth=0)
        style.map("Primary.TButton", background=[("active", "#1f6450")])
        style.configure("Secondary.TButton", background="#efe9db", foreground=TEXT, padding=(12, 8), borderwidth=0)
        style.map("Secondary.TButton", background=[("active", "#e5ddcd")])
        style.configure("Treeview", background="white", fieldbackground="white", foreground=TEXT, rowheight=30, bordercolor=BORDER)
        style.configure("Treeview.Heading", background="#efe9db", foreground=TEXT, font=("Helvetica", 10, "bold"))
        style.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "white")])
        style.configure("TPanedwindow", background=BG)

    def _build_layout(self):
        container = ttk.Frame(self.root, style="App.TFrame", padding=16)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(1, weight=1)

        header = ttk.Frame(container, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        header.columnconfigure(0, weight=1)

        title_block = ttk.Frame(header, style="App.TFrame")
        title_block.grid(row=0, column=0, sticky="w")
        ttk.Label(title_block, text="Assistente de Geração de Release Notes", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(
            title_block,
            text="Edite o contexto da release, explore os pull requests e valide a recuperação e a geração das notas em um único lugar.",
            style="Subtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        button_bar = ttk.Frame(header, style="App.TFrame")
        button_bar.grid(row=0, column=1, sticky="e")
        ttk.Button(button_bar, text="Carregar Exemplo", style="Secondary.TButton", command=self._load_sample_files).pack(side="left", padx=(0, 8))
        ttk.Button(button_bar, text="Salvar JSON", style="Secondary.TButton", command=self._save_files).pack(side="left", padx=(0, 8))
        ttk.Button(button_bar, text="Gerar Notas", style="Primary.TButton", command=self._generate_notes).pack(side="left")

        workspace = ttk.Panedwindow(container, orient=tk.HORIZONTAL)
        workspace.grid(row=1, column=0, sticky="nsew")

        left_shell = ttk.Frame(workspace, style="App.TFrame")
        right_shell = ttk.Frame(workspace, style="App.TFrame")
        workspace.add(left_shell, weight=5)
        workspace.add(right_shell, weight=4)

        self._build_left_panel(left_shell)
        self._build_right_panel(right_shell)

        footer = ttk.Frame(container, style="App.TFrame")
        footer.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        footer.columnconfigure(0, weight=1)
        ttk.Label(footer, textvariable=self.status_var, style="Status.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(footer, text="Dicas: Cmd/Ctrl+Enter gera as notas, Cmd/Ctrl+S salva os arquivos JSON.", style="Status.TLabel").grid(row=0, column=1, sticky="e")

    def _build_left_panel(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(1, weight=1)

        context_card = ttk.LabelFrame(parent, text="Contexto da Release", style="Card.TLabelframe", padding=12)
        context_card.grid(row=0, column=0, sticky="nsew", pady=(0, 12))
        context_card.columnconfigure(0, weight=1)
        ttk.Label(
            context_card,
            text="Descreva aqui o objetivo da release e os principais tipos de mudança esperados. O pipeline usa esse texto para encontrar os PRs mais relevantes.",
            style="Body.TLabel",
        ).grid(row=0, column=0, sticky="w")
        self.context_text = tk.Text(
            context_card,
            height=6,
            wrap="word",
            bg="white",
            fg=TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            padx=10,
            pady=10,
            insertbackground=TEXT,
        )
        self.context_text.grid(row=1, column=0, sticky="ew", pady=(8, 0))

        prs_card = ttk.LabelFrame(parent, text="Pull Requests", style="Card.TLabelframe", padding=12)
        prs_card.grid(row=1, column=0, sticky="nsew")
        prs_card.columnconfigure(0, weight=1)
        prs_card.rowconfigure(2, weight=1)
        prs_card.rowconfigure(3, weight=1)

        top_row = ttk.Frame(prs_card, style="Panel.TFrame")
        top_row.grid(row=0, column=0, sticky="ew")
        top_row.columnconfigure(1, weight=1)
        ttk.Label(top_row, text="Filtrar PRs", style="Section.TLabel").grid(row=0, column=0, sticky="w")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_pr_list())
        ttk.Entry(top_row, textvariable=self.search_var).grid(row=0, column=1, sticky="ew", padx=(10, 0))

        helper_row = ttk.Frame(prs_card, style="Panel.TFrame")
        helper_row.grid(row=1, column=0, sticky="ew", pady=(6, 10))
        helper_row.columnconfigure(0, weight=1)
        self.pr_count_var = tk.StringVar(value="0 PRs carregados")
        ttk.Label(helper_row, textvariable=self.pr_count_var, style="Body.TLabel").grid(row=0, column=0, sticky="w")

        list_frame = ttk.Frame(prs_card, style="Panel.TFrame")
        list_frame.grid(row=2, column=0, sticky="nsew", pady=(0, 12))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        self.pr_tree = ttk.Treeview(list_frame, columns=("id", "title"), show="headings", selectmode="browse")
        self.pr_tree.heading("id", text="ID")
        self.pr_tree.heading("title", text="Título")
        self.pr_tree.column("id", width=90, stretch=False, anchor="w")
        self.pr_tree.column("title", width=440, anchor="w")
        self.pr_tree.grid(row=0, column=0, sticky="nsew")
        self.pr_tree.bind("<<TreeviewSelect>>", self._on_pr_select)

        tree_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.pr_tree.yview)
        tree_scroll.grid(row=0, column=1, sticky="ns")
        self.pr_tree.configure(yscrollcommand=tree_scroll.set)

        editor = ttk.LabelFrame(prs_card, text="PR Selecionado", style="Card.TLabelframe", padding=12)
        editor.grid(row=3, column=0, sticky="nsew")
        editor.columnconfigure(1, weight=1)

        ttk.Label(editor, text="ID", style="Body.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.pr_id_var = tk.StringVar()
        ttk.Entry(editor, textvariable=self.pr_id_var).grid(row=0, column=1, sticky="ew", pady=(0, 8))

        ttk.Label(editor, text="Título", style="Body.TLabel").grid(row=1, column=0, sticky="w", pady=(0, 8))
        self.pr_title_var = tk.StringVar()
        ttk.Entry(editor, textvariable=self.pr_title_var).grid(row=1, column=1, sticky="ew", pady=(0, 8))

        ttk.Label(editor, text="Descrição", style="Body.TLabel").grid(row=2, column=0, sticky="nw")
        self.pr_body_text = tk.Text(
            editor,
            height=8,
            wrap="word",
            bg="white",
            fg=TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            padx=10,
            pady=10,
            insertbackground=TEXT,
        )
        self.pr_body_text.grid(row=2, column=1, sticky="ew")

        editor_actions = ttk.Frame(editor, style="Panel.TFrame")
        editor_actions.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        ttk.Button(editor_actions, text="Aplicar Alterações", style="Secondary.TButton", command=self._apply_pr_changes).pack(side="left", padx=(0, 8))
        ttk.Button(editor_actions, text="Adicionar PR", style="Secondary.TButton", command=self._add_pr).pack(side="left", padx=(0, 8))
        ttk.Button(editor_actions, text="Remover PR", style="Secondary.TButton", command=self._remove_pr).pack(side="left")

    def _build_right_panel(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(2, weight=1)

        eval_card = ttk.LabelFrame(parent, text="Configurações de Avaliação", style="Card.TLabelframe", padding=12)
        eval_card.grid(row=0, column=0, sticky="nsew", pady=(0, 12))
        eval_card.columnconfigure(1, weight=1)
        eval_card.rowconfigure(2, weight=1)

        ttk.Label(eval_card, text="IDs esperados", style="Body.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.target_ids_var = tk.StringVar()
        ttk.Entry(eval_card, textvariable=self.target_ids_var).grid(row=0, column=1, sticky="ew", pady=(0, 8))

        ttk.Label(eval_card, text="Saída esperada", style="Body.TLabel").grid(row=1, column=0, sticky="nw")
        self.expected_text = tk.Text(
            eval_card,
            height=5,
            wrap="word",
            bg="white",
            fg=TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            padx=10,
            pady=10,
            insertbackground=TEXT,
        )
        self.expected_text.grid(row=1, column=1, sticky="ew")

        help_box = tk.Text(
            eval_card,
            height=7,
            wrap="word",
            bg=ACCENT_SOFT,
            fg=TEXT,
            relief="flat",
            highlightthickness=0,
            padx=10,
            pady=10,
        )
        help_box.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        help_box.insert(
            "1.0",
            "Como usar esta tela:\n"
            "1. Escreva no contexto o foco da release, por exemplo bugs de login, melhorias de busca ou ajustes visuais.\n"
            "2. Revise ou edite os PRs da lista. Cada PR precisa de ID, título e descrição.\n"
            "3. Em IDs esperados, informe os PRs que deveriam ser recuperados, separados por vírgula.\n"
            "4. Em saída esperada, descreva a frase final que você considera ideal.\n"
            "5. Clique em Gerar Notas para comparar recuperação, texto gerado e métricas.",
        )
        help_box.configure(state="disabled")

        metrics_card = ttk.LabelFrame(parent, text="Métricas", style="Card.TLabelframe", padding=12)
        metrics_card.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        metrics_card.columnconfigure(0, weight=1)
        ttk.Label(
            metrics_card,
            textvariable=self.metrics_var,
            style="Metric.TLabel",
            anchor="w",
            padding=(10, 10),
        ).grid(row=0, column=0, sticky="ew")

        results_card = ttk.LabelFrame(parent, text="Resultado da Geração", style="Card.TLabelframe", padding=12)
        results_card.grid(row=2, column=0, sticky="nsew")
        results_card.columnconfigure(0, weight=1)
        results_card.rowconfigure(1, weight=1)

        ttk.Label(
            results_card,
            text="Depois de gerar, esta área mostra quais PRs foram recuperados e qual release note final foi produzida.",
            style="Body.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.results_text = tk.Text(
            results_card,
            wrap="word",
            bg="white",
            fg=TEXT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            padx=12,
            pady=12,
            insertbackground=TEXT,
        )
        self.results_text.grid(row=1, column=0, sticky="nsew")

    def _bind_shortcuts(self):
        self.root.bind("<Command-s>", lambda _event: self._save_files())
        self.root.bind("<Control-s>", lambda _event: self._save_files())
        self.root.bind("<Command-Return>", lambda _event: self._generate_notes())
        self.root.bind("<Control-Return>", lambda _event: self._generate_notes())

    def _load_sample_files(self):
        self.data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        self.gold = json.loads(GOLD_PATH.read_text(encoding="utf-8"))
        self._render_inputs()
        self._refresh_pr_list()
        self._clear_editor()
        self.results_text.delete("1.0", tk.END)
        self.metrics_var.set("Recall@K: -    Exact Match: -")
        self._set_status("Exemplo carregado. Você já pode editar os dados e gerar as notas.")

    def _render_inputs(self):
        self.context_text.delete("1.0", tk.END)
        self.context_text.insert("1.0", self.data.get("context", ""))
        self.target_ids_var.set(", ".join(str(item) for item in self.gold.get("target_ids", [])))
        self.expected_text.delete("1.0", tk.END)
        self.expected_text.insert("1.0", self.gold.get("expected_output", ""))

    def _refresh_pr_list(self):
        self._sync_context_and_gold()
        filter_text = self.search_var.get().strip().lower()
        self.pr_tree.delete(*self.pr_tree.get_children())
        self.filtered_pr_indices = []

        for index, pr in enumerate(self.data.get("prs", [])):
            title = pr.get("title", "")
            searchable = f"{pr.get('id', '')} {title} {pr.get('body', '')}".lower()
            if filter_text and filter_text not in searchable:
                continue
            tree_id = str(len(self.filtered_pr_indices))
            self.filtered_pr_indices.append(index)
            self.pr_tree.insert("", "end", iid=tree_id, values=(pr.get("id", ""), title))

        total = len(self.data.get("prs", []))
        visible = len(self.filtered_pr_indices)
        self.pr_count_var.set(f"{visible} de {total} PRs visíveis")

        if self.current_filtered_selection is not None and str(self.current_filtered_selection) in self.pr_tree.get_children():
            self.pr_tree.selection_set(str(self.current_filtered_selection))
            self.pr_tree.focus(str(self.current_filtered_selection))
        elif self.pr_tree.get_children():
            self.pr_tree.selection_set(self.pr_tree.get_children()[0])
            self.pr_tree.focus(self.pr_tree.get_children()[0])
            self._on_pr_select()

    def _on_pr_select(self, _event=None):
        selected = self.pr_tree.selection()
        if not selected:
            return

        self.current_filtered_selection = int(selected[0])
        pr = self.data["prs"][self.filtered_pr_indices[self.current_filtered_selection]]
        self.pr_id_var.set(str(pr.get("id", "")))
        self.pr_title_var.set(pr.get("title", ""))
        self.pr_body_text.delete("1.0", tk.END)
        self.pr_body_text.insert("1.0", pr.get("body", ""))
        self._set_status(f"Editando o PR #{pr.get('id', '')}.")

    def _apply_pr_changes(self):
        selected = self.pr_tree.selection()
        if not selected:
            messagebox.showinfo("Selecione um PR", "Escolha um PR da lista primeiro.")
            return

        target_index = self.filtered_pr_indices[int(selected[0])]
        self.data["prs"][target_index] = {
            "id": self.pr_id_var.get().strip(),
            "title": self.pr_title_var.get().strip(),
            "body": self.pr_body_text.get("1.0", tk.END).strip(),
        }
        self.current_filtered_selection = int(selected[0])
        self._refresh_pr_list()
        self._set_status("Alterações do PR aplicadas localmente.")

    def _add_pr(self):
        next_id = f"new-{len(self.data.get('prs', [])) + 1}"
        self.data.setdefault("prs", []).append({"id": next_id, "title": "Novo título de PR", "body": "Descreva a mudança aqui."})
        self.search_var.set("")
        self._refresh_pr_list()
        last_item = self.pr_tree.get_children()[-1]
        self.pr_tree.selection_set(last_item)
        self.pr_tree.focus(last_item)
        self._on_pr_select()
        self._set_status("Novo PR adicionado. Atualize os campos e clique em Aplicar Alterações.")

    def _remove_pr(self):
        selected = self.pr_tree.selection()
        if not selected:
            messagebox.showinfo("Selecione um PR", "Escolha um PR da lista primeiro.")
            return

        target_index = self.filtered_pr_indices[int(selected[0])]
        pr_id = self.data["prs"][target_index].get("id", "")
        del self.data["prs"][target_index]
        self.current_filtered_selection = None
        self._refresh_pr_list()
        self._clear_editor()
        self._set_status(f"PR #{pr_id} removido do conjunto local.")

    def _generate_notes(self):
        try:
            self._sync_context_and_gold()
            notes, metrics, relevant_prs = self.pipeline.run_from_payload(self.data, self.gold)
        except Exception as exc:
            messagebox.showerror("Erro na geração", str(exc))
            self._set_status("A geração falhou. Revise os campos e tente novamente.")
            return

        lines = [
            "PRs recuperados",
            *[f"- #{pr['id']}: {pr['title']}" for pr in relevant_prs],
            "",
            "Release note gerada",
            notes,
        ]
        self.results_text.delete("1.0", tk.END)
        self.results_text.insert("1.0", "\n".join(lines))
        self.metrics_var.set(f"Recall@K: {metrics['recall']:.2f}    Exact Match: {metrics['exact_match']:.2f}")
        self._set_status("Pipeline executado com sucesso.")

    def _save_files(self):
        try:
            self._sync_context_and_gold()
            DATA_PATH.write_text(json.dumps(self.data, indent=4, ensure_ascii=False), encoding="utf-8")
            GOLD_PATH.write_text(json.dumps(self.gold, indent=4, ensure_ascii=False), encoding="utf-8")
        except Exception as exc:
            messagebox.showerror("Erro ao salvar", str(exc))
            self._set_status("Falha ao salvar. Suas alterações continuam abertas no aplicativo.")
            return

        self._set_status("data.json e gold.json salvos com sucesso.")
        messagebox.showinfo("Salvo", "data.json e gold.json foram atualizados.")

    def _sync_context_and_gold(self):
        self.data["context"] = self.context_text.get("1.0", tk.END).strip()
        self.gold["target_ids"] = [item.strip() for item in self.target_ids_var.get().split(",") if item.strip()]
        self.gold["expected_output"] = self.expected_text.get("1.0", tk.END).strip()

    def _clear_editor(self):
        self.pr_id_var.set("")
        self.pr_title_var.set("")
        self.pr_body_text.delete("1.0", tk.END)

    def _set_status(self, message):
        self.status_var.set(message)


def main():
    root = tk.Tk()
    ReleaseNotesApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
