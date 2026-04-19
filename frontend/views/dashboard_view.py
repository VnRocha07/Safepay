import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
from frontend.api_client import APIClient

# Paleta unificada premium (mesma do charts_view)
BG_DARK = "#0d1117"
BG_CARD = "#161b22"
BG_INPUT = "#21262d"
BORDER = "#30363d"
TEXT_WHITE = "#e6edf3"
TEXT_MUTED = "#8b949e"
BLUE = "#58a6ff"
BLUE_HOVER = "#388bfd"
GREEN = "#3fb950"
GREEN_HOVER = "#2ea043"
RED = "#f85149"
ORANGE = "#d29922"
CYAN = "#76e3ea"

class DashboardView(ctk.CTkFrame):
    def __init__(self, master, on_logout, show_charts=None, show_profile=None, user_email=""):
        super().__init__(master)
        self.on_logout = on_logout
        self.show_charts = show_charts
        self.show_profile = show_profile
        self.user_email = user_email
        self.current_data = []
        self.configure(fg_color=BG_DARK)
        self.pack(fill="both", expand=True, padx=0, pady=0)

        # ---------------------------------------------------------------
        # HEADER
        # ---------------------------------------------------------------
        header = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0, height=56, border_width=0)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(header, text="🛡️", font=("Segoe UI", 18)).pack(side="left", padx=(20, 0), pady=12)
        ctk.CTkLabel(header, text="Safepay", font=("Segoe UI Semibold", 20), text_color=BLUE).pack(side="left", padx=(0, 0), pady=12)

        self.lbl_status = ctk.CTkLabel(header, text="Aguardando upload...", text_color=TEXT_MUTED, font=("Segoe UI", 12))
        self.lbl_status.pack(side="left", padx=20)

        self.btn_profile = ctk.CTkButton(
            header, text="👤 Perfil", command=self._go_profile, width=100,
            fg_color="transparent", hover_color=BG_INPUT, text_color=TEXT_MUTED,
            border_width=1, border_color=BORDER, font=("Segoe UI", 12), corner_radius=8
        )
        self.btn_profile.pack(side="right", padx=(0, 8), pady=12)

        self.btn_logout = ctk.CTkButton(
            header, text="Sair", command=self.on_logout, width=80,
            fg_color="transparent", hover_color=BG_INPUT, text_color=TEXT_MUTED,
            border_width=1, border_color=BORDER, font=("Segoe UI", 12), corner_radius=8
        )
        self.btn_logout.pack(side="right", padx=20, pady=12)

        # ---------------------------------------------------------------
        # TOOLBAR
        # ---------------------------------------------------------------
        toolbar = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0, height=52, border_width=0)
        toolbar.pack(fill="x", pady=(1, 0))
        toolbar.pack_propagate(False)

        self.btn_upload = ctk.CTkButton(
            toolbar, text="📂 Importar Planilha", command=self.upload_file,
            fg_color=BLUE, hover_color=BLUE_HOVER, text_color="#ffffff",
            font=("Segoe UI Semibold", 12), corner_radius=8, width=160, height=34
        )
        self.btn_upload.pack(side="left", padx=(20, 8), pady=9)

        self.btn_filter = ctk.CTkButton(
            toolbar, text="🔍 Isolar Anomalias", command=self.toggle_filter,
            fg_color="transparent", hover_color=BG_INPUT, text_color=TEXT_WHITE,
            border_width=1, border_color=BORDER,
            font=("Segoe UI", 12), corner_radius=8, width=160, height=34
        )
        self.btn_filter.pack(side="left", padx=4, pady=9)
        self.filter_on = False

        self.btn_dashboard = ctk.CTkButton(
            toolbar, text="📊 Dashboard", command=self.open_dashboard, state="disabled",
            fg_color="transparent", hover_color=BG_INPUT, text_color=TEXT_MUTED,
            border_width=1, border_color=BORDER,
            font=("Segoe UI", 12), corner_radius=8, width=140, height=34
        )
        self.btn_dashboard.pack(side="left", padx=4, pady=9)

        self.btn_export = ctk.CTkButton(
            toolbar, text="📤 Exportar", command=self.export_file, state="disabled",
            fg_color="transparent", hover_color=BG_INPUT, text_color=TEXT_MUTED,
            border_width=1, border_color=BORDER,
            font=("Segoe UI", 12), corner_radius=8, width=120, height=34
        )
        self.btn_export.pack(side="right", padx=20, pady=9)

        # ---------------------------------------------------------------
        # TABLE AREA
        # ---------------------------------------------------------------
        self.table_frame = ctk.CTkScrollableFrame(self, fg_color=BG_DARK)
        self.table_frame.pack(fill="both", expand=True, padx=16, pady=12)

    # ===================================================================
    # UPLOAD
    # ===================================================================
    def upload_file(self):
        file_path = filedialog.askopenfilename(
            title="Selecione a planilha financeira",
            filetypes=[("Arquivos Excel", "*.xlsx *.xls")]
        )
        if not file_path:
            return

        self.lbl_status.configure(text="⏳ Processando...", text_color=ORANGE)
        self.update()

        success, data = APIClient.process_file(file_path)

        if success:
            self.current_data = data
            self.btn_export.configure(state="normal", text_color=TEXT_WHITE, fg_color="transparent")
            self.btn_dashboard.configure(state="normal", text_color=GREEN, fg_color="transparent", border_color=GREEN)
            self.lbl_status.configure(text=f"✅ {len(data)} registros analisados (IsolationForest)", text_color=GREEN)
            self.render_data(self.current_data)
        else:
            self.lbl_status.configure(text="❌ Falha no processamento", text_color=RED)
            messagebox.showerror("Erro", str(data))

    # ===================================================================
    # TABELA
    # ===================================================================
    def render_data(self, data_list):
        for widget in self.table_frame.winfo_children():
            widget.destroy()

        if not data_list:
            ctk.CTkLabel(self.table_frame, text="Sem dados carregados.", text_color=TEXT_MUTED, font=("Segoe UI", 13)).pack(pady=40)
            return

        available_keys = list(data_list[0].keys())
        keys_to_hide = ['escore_desvio']
        keys_to_show = [k for k in available_keys if k not in keys_to_hide]
        for k in ['is_anomalia', 'grau_risco']:
            if k in keys_to_show:
                keys_to_show.remove(k)
                keys_to_show.append(k)

        # Cabeçalho
        for j, key in enumerate(keys_to_show):
            header_text = str(key).replace('_', ' ').upper()
            if key == 'is_anomalia':
                header_text = "ANOMALIA"
            elif key == 'grau_risco':
                header_text = "INSIGHT"

            lbl = ctk.CTkLabel(self.table_frame, text=header_text, font=("Segoe UI Semibold", 11), text_color=BLUE)
            lbl.grid(row=0, column=j, padx=14, pady=(8, 4), sticky="w")

        # Linha separadora visual
        sep = ctk.CTkFrame(self.table_frame, fg_color=BORDER, height=1)
        sep.grid(row=1, column=0, columnspan=len(keys_to_show), sticky="ew", padx=8, pady=2)

        # Dados
        for i, row in enumerate(data_list[:250]):
            row_bg = BG_CARD if i % 2 == 0 else "transparent"
            for j, key in enumerate(keys_to_show):
                val = row.get(key, "")
                color = TEXT_WHITE

                if key == 'grau_risco':
                    if val == "ALTO":
                        color = RED
                    elif val == "MEDIO":
                        color = ORANGE
                    elif val == "BAIXO":
                        color = GREEN
                elif key == 'is_anomalia':
                    if val:
                        val = "⚠ Suspeito"
                        color = RED
                    else:
                        val = "Normal"
                        color = CYAN

                cell = ctk.CTkLabel(self.table_frame, text=str(val)[:28], text_color=color, font=("Segoe UI", 12))
                cell.grid(row=i + 2, column=j, padx=14, pady=3, sticky="w")

        if len(data_list) > 250:
            ctk.CTkLabel(self.table_frame, text=f"... + {len(data_list) - 250} registros", text_color=TEXT_MUTED, font=("Segoe UI", 12)).grid(row=253, column=0, pady=10)

    # ===================================================================
    # FILTRO
    # ===================================================================
    def toggle_filter(self):
        self.filter_on = not self.filter_on
        if self.filter_on:
            self.btn_filter.configure(text="🔄 Restaurar Tudo", fg_color=BG_INPUT, border_color=RED, text_color=RED)
            filtered = [r for r in self.current_data if r.get('is_anomalia', False)]
            self.render_data(filtered)
            self.lbl_status.configure(text=f"🔍 {len(filtered)} suspeito(s) isolado(s)", text_color=RED)
        else:
            self.btn_filter.configure(text="🔍 Isolar Anomalias", fg_color="transparent", border_color=BORDER, text_color=TEXT_WHITE)
            self.render_data(self.current_data)
            self.lbl_status.configure(text=f"✅ {len(self.current_data)} registros carregados", text_color=GREEN)

    # ===================================================================
    # DASHBOARD
    # ===================================================================
    def _go_profile(self):
        if self.show_profile:
            self.show_profile(self.user_email)

    def open_dashboard(self):
        if not self.current_data:
            messagebox.showwarning("Aviso", "Carregue uma planilha primeiro!")
            return
        if self.show_charts:
            self.show_charts(self.current_data)

    # ===================================================================
    # EXPORTAR
    # ===================================================================
    def export_file(self):
        if not self.current_data:
            return

        save_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            title="Salvar relatório"
        )
        if save_path:
            success, msg = APIClient.export_data(self.current_data, save_path)
            if success:
                messagebox.showinfo("Exportação", "Relatório exportado com sucesso!")
            else:
                messagebox.showerror("Erro", msg)
