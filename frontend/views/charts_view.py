import customtkinter as ctk
import matplotlib
matplotlib.use("Agg")  # Backend sem janela propria — renderiza para canvas
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.ticker as mticker


# -------------------------------------------------------------------
# PALETA PREMIUM (escura e vibrante)
# -------------------------------------------------------------------
BG_DARK = "#0d1117"
BG_CARD = "#161b22"
TEXT_WHITE = "#e6edf3"
TEXT_MUTED = "#8b949e"
BLUE = "#58a6ff"
GREEN = "#3fb950"
RED = "#f85149"
ORANGE = "#d29922"
PURPLE = "#bc8cff"
CYAN = "#76e3ea"
PINK = "#f778ba"

SECTOR_PALETTE = [BLUE, GREEN, ORANGE, RED, PURPLE, CYAN, PINK, "#ffa657", "#7ee787", "#79c0ff"]


class ChartsView(ctk.CTkFrame):
    """
    Painel de Dashboard embedding dentro da aplicacao Desktop.
    Recebe os dados processados (list[dict]) e desenha graficos
    nativos via matplotlib diretamente no Canvas do Tkinter.
    """

    def __init__(self, master, data_list, on_back):
        super().__init__(master)
        self.on_back = on_back
        self.data_list = data_list
        self.configure(fg_color=BG_DARK)
        self.pack(fill="both", expand=True, padx=0, pady=0)

        # ---------------------------------------------------------------
        # PRE-PROCESSAMENTO
        # ---------------------------------------------------------------
        self.anomalias = [r for r in data_list if r.get("is_anomalia")]
        self.normais = [r for r in data_list if not r.get("is_anomalia")]
        self.total = len(data_list)
        self.total_anom = len(self.anomalias)

        sample = data_list[0] if data_list else {}
        keys_lower = {k.lower(): k for k in sample.keys()}

        self.gasto_key = None
        self.orcam_key = None
        self.setor_key = None
        self.motivo_key = None

        for k_low, k_orig in keys_lower.items():
            if "gasto" in k_low or "despesa" in k_low:
                self.gasto_key = k_orig
            if "orcamento" in k_low or "orçamento" in k_low or "budget" in k_low:
                self.orcam_key = k_orig
            if "setor" in k_low or "area" in k_low or "departamento" in k_low:
                self.setor_key = k_orig
            if "motivo" in k_low or "cargo" in k_low:
                self.motivo_key = k_orig

        # ---------------------------------------------------------------
        # HEADER
        # ---------------------------------------------------------------
        header = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(header, text="📊 Safepay Dashboard", font=("Segoe UI Semibold", 20), text_color=BLUE).pack(side="left", padx=20, pady=12)

        badge_text = f"🔍 {self.total_anom} anomalia(s) em {self.total} registros"
        ctk.CTkLabel(header, text=badge_text, font=("Segoe UI", 12), text_color=RED).pack(side="left", padx=10)

        ctk.CTkButton(header, text="← Voltar à Tabela", command=self.on_back, width=140, fg_color="#333333", hover_color="#555555", text_color="#ffffff", font=("Segoe UI", 12)).pack(side="right", padx=20, pady=12)

        # ---------------------------------------------------------------
        # KPI BAR
        # ---------------------------------------------------------------
        kpi_frame = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=10, height=80)
        kpi_frame.pack(fill="x", padx=20, pady=(15, 5))
        kpi_frame.pack_propagate(False)

        total_gasto = sum(self._sf(r.get(self.gasto_key, 0)) for r in data_list) if self.gasto_key else 0
        gasto_anom = sum(self._sf(r.get(self.gasto_key, 0)) for r in self.anomalias) if self.gasto_key else 0
        pct_anom = round((self.total_anom / self.total) * 100, 1) if self.total else 0

        kpis = [
            ("Total Registros", str(self.total), BLUE),
            ("Anomalias", str(self.total_anom), RED),
            ("% Anomalias", f"{pct_anom}%", ORANGE),
            ("Gasto Total", f"R$ {total_gasto:,.0f}", GREEN),
            ("Gasto Suspeito", f"R$ {gasto_anom:,.0f}", PINK),
        ]
        for label, value, color in kpis:
            kpi_item = ctk.CTkFrame(kpi_frame, fg_color="transparent")
            kpi_item.pack(side="left", expand=True, fill="both", padx=10, pady=8)
            ctk.CTkLabel(kpi_item, text=value, font=("Segoe UI Semibold", 22), text_color=color).pack()
            ctk.CTkLabel(kpi_item, text=label, font=("Segoe UI", 10), text_color=TEXT_MUTED).pack()

        # ---------------------------------------------------------------
        # SCROLLABLE CHART AREA
        # ---------------------------------------------------------------
        self.scroll = ctk.CTkScrollableFrame(self, fg_color=BG_DARK)
        self.scroll.pack(fill="both", expand=True, padx=20, pady=10)

        # Linha 1: Pizza + Barras por Setor
        row1 = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row1.pack(fill="x", pady=5)
        row1.columnconfigure(0, weight=1)
        row1.columnconfigure(1, weight=1)

        self._draw_pie(row1, 0)
        self._draw_setor_bars(row1, 1)

        # Linha 2: Top 10 + Risco Setor
        row2 = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row2.pack(fill="x", pady=5)
        row2.columnconfigure(0, weight=1)
        row2.columnconfigure(1, weight=1)

        self._draw_top10(row2, 0)
        self._draw_risk(row2, 1)

        # Linha 3: Orcamento vs Gasto (full width)
        row3 = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row3.pack(fill="x", pady=5)
        row3.columnconfigure(0, weight=1)

        self._draw_budget_vs_spend(row3, 0)

    # ===================================================================
    # UTIL
    # ===================================================================
    @staticmethod
    def _sf(val):
        try:
            return float(val)
        except (ValueError, TypeError):
            return 0.0

    @staticmethod
    def _format_currency(v, _=None):
        if v >= 1_000_000:
            return f"R${v/1_000_000:.1f}M".replace('.0M', 'M')
        elif v >= 1_000:
            return f"R${v/1000:.0f}k"
        else:
            return f"R${v:.0f}"

    def _make_card(self, parent, col, colspan=1):
        """Cria um frame de card escuro e posiciona via grid."""
        card = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=10)
        card.grid(row=0, column=col, columnspan=colspan, sticky="nsew", padx=5, pady=5)
        return card

    def _embed_figure(self, parent, fig):
        """Renderiza Figure do matplotlib dentro de um frame Tkinter."""
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)
        plt.close(fig)

    # ===================================================================
    # GRAFICOS
    # ===================================================================

    def _draw_pie(self, parent, col):
        card = self._make_card(parent, col)
        fig = Figure(figsize=(4.6, 3.3), dpi=100, facecolor=BG_CARD)
        ax = fig.add_subplot(111)
        ax.set_facecolor(BG_CARD)

        sizes = [len(self.normais), self.total_anom]
        labels = ["Normal", "Suspeito"]
        colors = [BLUE, RED]
        explode = (0, 0.06)

        wedges, texts, autotexts = ax.pie(
            sizes, labels=labels, colors=colors, explode=explode,
            autopct="%1.1f%%", startangle=90, pctdistance=0.78,
            wedgeprops=dict(width=0.45, edgecolor=BG_DARK, linewidth=2.5)
        )
        for t in texts:
            t.set_color(TEXT_WHITE)
            t.set_fontsize(10)
        for t in autotexts:
            t.set_color(TEXT_WHITE)
            t.set_fontsize(9)
            t.set_fontweight("bold")

        ax.set_title("Distribuição de Anomalias", color=TEXT_WHITE, fontsize=13, fontweight="semibold", pad=12)
        self._embed_figure(card, fig)

    def _draw_setor_bars(self, parent, col):
        card = self._make_card(parent, col)
        if not self.setor_key or not self.gasto_key:
            ctk.CTkLabel(card, text="Sem dados de setor/gasto", text_color=TEXT_MUTED).pack(pady=40)
            return

        setores = sorted(set(r.get(self.setor_key, "N/A") for r in self.data_list))
        g_norm = [sum(self._sf(r.get(self.gasto_key, 0)) for r in self.normais if r.get(self.setor_key) == s) for s in setores]
        g_anom = [sum(self._sf(r.get(self.gasto_key, 0)) for r in self.anomalias if r.get(self.setor_key) == s) for s in setores]

        fig = Figure(figsize=(4.6, 3.3), dpi=100, facecolor=BG_CARD)
        ax = fig.add_subplot(111)
        ax.set_facecolor(BG_CARD)

        x = range(len(setores))
        ax.bar(x, g_norm, label="Normal", color=BLUE, edgecolor=BG_DARK, linewidth=0.5)
        ax.bar(x, g_anom, bottom=g_norm, label="Suspeito", color=RED, edgecolor=BG_DARK, linewidth=0.5)

        ax.set_xticks(list(x))
        ax.set_xticklabels([s[:10] for s in setores], fontsize=8, color=TEXT_MUTED, rotation=25, ha="right")
        ax.tick_params(axis="y", colors=TEXT_MUTED, labelsize=8)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(self._format_currency))
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#21262d", linewidth=0.5)
        ax.set_title("Gastos por Setor", color=TEXT_WHITE, fontsize=13, fontweight="semibold", pad=12)
        ax.legend(fontsize=8, facecolor=BG_CARD, edgecolor="#21262d", labelcolor=TEXT_MUTED, loc="upper right")
        fig.tight_layout(pad=1.5)
        self._embed_figure(card, fig)

    def _draw_top10(self, parent, col):
        card = self._make_card(parent, col)
        if not self.gasto_key:
            ctk.CTkLabel(card, text="Sem dados de gasto", text_color=TEXT_MUTED).pack(pady=40)
            return

        sorted_data = sorted(self.data_list, key=lambda r: self._sf(r.get(self.gasto_key, 0)), reverse=True)[:10]
        sorted_data.reverse()

        labels = []
        for r in sorted_data:
            parts = []
            if self.setor_key and r.get(self.setor_key):
                parts.append(str(r[self.setor_key])[:10])
            if self.motivo_key and r.get(self.motivo_key):
                parts.append(str(r[self.motivo_key])[:12])
            labels.append(" | ".join(parts) if parts else "—")
        values = [self._sf(r.get(self.gasto_key, 0)) for r in sorted_data]
        colors = [RED if r.get("is_anomalia") else CYAN for r in sorted_data]

        fig = Figure(figsize=(4.6, 3.3), dpi=100, facecolor=BG_CARD)
        ax = fig.add_subplot(111)
        ax.set_facecolor(BG_CARD)
        ax.barh(labels, values, color=colors, edgecolor=BG_DARK, linewidth=0.5, height=0.65)
        ax.tick_params(axis="y", colors=TEXT_MUTED, labelsize=7)
        ax.tick_params(axis="x", colors=TEXT_MUTED, labelsize=8)
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(self._format_currency))
        ax.spines[:].set_visible(False)
        ax.grid(axis="x", color="#21262d", linewidth=0.5)
        ax.set_title("Top 10 Maiores Gastos", color=TEXT_WHITE, fontsize=13, fontweight="semibold", pad=12)
        fig.tight_layout(pad=1.5)
        self._embed_figure(card, fig)

    def _draw_risk(self, parent, col):
        card = self._make_card(parent, col)
        if not self.setor_key:
            ctk.CTkLabel(card, text="Sem dados de setor", text_color=TEXT_MUTED).pack(pady=40)
            return

        setores = sorted(set(r.get(self.setor_key, "N/A") for r in self.data_list))
        alto = [len([r for r in self.data_list if r.get(self.setor_key) == s and r.get("grau_risco") == "ALTO"]) for s in setores]
        medio = [len([r for r in self.data_list if r.get(self.setor_key) == s and r.get("grau_risco") == "MEDIO"]) for s in setores]
        baixo = [len([r for r in self.data_list if r.get(self.setor_key) == s and r.get("grau_risco") == "BAIXO"]) for s in setores]

        fig = Figure(figsize=(4.6, 3.3), dpi=100, facecolor=BG_CARD)
        ax = fig.add_subplot(111)
        ax.set_facecolor(BG_CARD)

        x = range(len(setores))
        ax.bar(x, alto, label="Alto", color=RED, edgecolor=BG_DARK, linewidth=0.5)
        ax.bar(x, medio, bottom=alto, label="Médio", color=ORANGE, edgecolor=BG_DARK, linewidth=0.5)
        bottom2 = [a + m for a, m in zip(alto, medio)]
        ax.bar(x, baixo, bottom=bottom2, label="Baixo", color=GREEN, edgecolor=BG_DARK, linewidth=0.5)

        ax.set_xticks(list(x))
        ax.set_xticklabels([s[:10] for s in setores], fontsize=8, color=TEXT_MUTED, rotation=25, ha="right")
        ax.tick_params(axis="y", colors=TEXT_MUTED, labelsize=8)
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#21262d", linewidth=0.5)
        ax.set_title("Risco por Setor", color=TEXT_WHITE, fontsize=13, fontweight="semibold", pad=12)
        ax.legend(fontsize=8, facecolor=BG_CARD, edgecolor="#21262d", labelcolor=TEXT_MUTED, loc="upper right")
        fig.tight_layout(pad=1.5)
        self._embed_figure(card, fig)

    def _draw_budget_vs_spend(self, parent, col):
        card = self._make_card(parent, col)
        if not (self.setor_key and self.gasto_key and self.orcam_key):
            ctk.CTkLabel(card, text="Sem dados de orçamento/gasto por setor", text_color=TEXT_MUTED).pack(pady=40)
            return

        setores = sorted(set(r.get(self.setor_key, "N/A") for r in self.data_list))
        orc = [sum(self._sf(r.get(self.orcam_key, 0)) for r in self.data_list if r.get(self.setor_key) == s) for s in setores]
        gas = [sum(self._sf(r.get(self.gasto_key, 0)) for r in self.data_list if r.get(self.setor_key) == s) for s in setores]

        fig = Figure(figsize=(9.5, 3.0), dpi=100, facecolor=BG_CARD)
        ax = fig.add_subplot(111)
        ax.set_facecolor(BG_CARD)

        import numpy as np
        x_arr = np.arange(len(setores))
        w = 0.35
        ax.bar(x_arr - w / 2, orc, w, label="Orçamento", color=PURPLE, edgecolor=BG_DARK, linewidth=0.5, alpha=0.8)
        ax.bar(x_arr + w / 2, gas, w, label="Gasto Real", color=PINK, edgecolor=BG_DARK, linewidth=0.5, alpha=0.9)

        ax.set_xticks(x_arr)
        ax.set_xticklabels([s[:12] for s in setores], fontsize=9, color=TEXT_MUTED)
        ax.tick_params(axis="y", colors=TEXT_MUTED, labelsize=8)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(self._format_currency))
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#21262d", linewidth=0.5)
        ax.set_title("Orçamento vs Gasto Real por Setor", color=TEXT_WHITE, fontsize=14, fontweight="semibold", pad=14)
        ax.legend(fontsize=9, facecolor=BG_CARD, edgecolor="#21262d", labelcolor=TEXT_MUTED, loc="upper right")
        fig.tight_layout(pad=1.5)
        self._embed_figure(card, fig)
