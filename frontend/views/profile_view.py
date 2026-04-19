import customtkinter as ctk
from tkinter import messagebox
from frontend.api_client import APIClient

# Paleta unificada premium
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
PURPLE = "#bc8cff"


class ProfileView(ctk.CTkFrame):
    def __init__(self, master, user_email, on_back, on_email_changed=None):
        super().__init__(master)
        self.user_email = user_email
        self.on_back = on_back
        self.on_email_changed = on_email_changed
        self.edit_mode = None  # "email" ou "senha"
        self.configure(fg_color=BG_DARK)
        self.pack(fill="both", expand=True)

        # ---------------------------------------------------------------
        # HEADER
        # ---------------------------------------------------------------
        header = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(header, text="🛡️", font=("Segoe UI", 18)).pack(side="left", padx=(20, 0), pady=12)
        ctk.CTkLabel(header, text="Safepay", font=("Segoe UI Semibold", 20), text_color=BLUE).pack(side="left", padx=(0, 10), pady=12)
        ctk.CTkLabel(header, text="/ Perfil", font=("Segoe UI", 16), text_color=TEXT_MUTED).pack(side="left", pady=12)

        ctk.CTkButton(
            header, text="← Voltar", command=self.on_back, width=100,
            fg_color="transparent", hover_color=BG_INPUT, text_color=TEXT_MUTED,
            border_width=1, border_color=BORDER, font=("Segoe UI", 12), corner_radius=8
        ).pack(side="right", padx=20, pady=12)

        # ---------------------------------------------------------------
        # CONTENT
        # ---------------------------------------------------------------
        self.center = ctk.CTkFrame(self, fg_color="transparent")
        self.center.pack(expand=True)

        card = ctk.CTkFrame(self.center, fg_color=BG_CARD, corner_radius=16, border_width=1, border_color=BORDER)
        card.pack(padx=60, pady=30)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=50, pady=40)

        ctk.CTkLabel(inner, text="👤", font=("Segoe UI", 48)).pack(pady=(0, 4))
        ctk.CTkLabel(inner, text="Meu Perfil", font=("Segoe UI Semibold", 26), text_color=TEXT_WHITE).pack(pady=(0, 24))

        # -- CAMPOS SOMENTE LEITURA --
        self._make_readonly_field(inner, "Nome Completo", "Carregando...")
        self._make_readonly_field(inner, "CNPJ", "Carregando...")
        self._make_readonly_field(inner, "E-mail Atual", "Carregando...")

        # Separador
        ctk.CTkFrame(inner, fg_color=BORDER, height=1).pack(fill="x", pady=16)
        ctk.CTkLabel(inner, text="O que deseja alterar?", font=("Segoe UI Semibold", 13), text_color=PURPLE).pack(anchor="w", pady=(0, 10))

        # -- SELETOR: Email ou Senha --
        selector_frame = ctk.CTkFrame(inner, fg_color="transparent")
        selector_frame.pack(fill="x", pady=(0, 12))

        self.btn_edit_email = ctk.CTkButton(
            selector_frame, text="✉️ Alterar E-mail", command=lambda: self._set_mode("email"),
            width=145, height=36, font=("Segoe UI", 12),
            fg_color="transparent", hover_color=BG_INPUT, text_color=TEXT_MUTED,
            border_width=1, border_color=BORDER, corner_radius=8
        )
        self.btn_edit_email.pack(side="left", padx=(0, 8))

        self.btn_edit_senha = ctk.CTkButton(
            selector_frame, text="🔒 Alterar Senha", command=lambda: self._set_mode("senha"),
            width=145, height=36, font=("Segoe UI", 12),
            fg_color="transparent", hover_color=BG_INPUT, text_color=TEXT_MUTED,
            border_width=1, border_color=BORDER, corner_radius=8
        )
        self.btn_edit_senha.pack(side="left")

        # -- AREA DINAMICA (muda conforme selecao) --
        self.edit_area = ctk.CTkFrame(inner, fg_color="transparent")
        self.edit_area.pack(fill="x", pady=(0, 4))

        # Feedback label
        self.lbl_feedback = ctk.CTkLabel(inner, text="Selecione uma opção acima para editar.", font=("Segoe UI", 11), text_color=TEXT_MUTED)
        self.lbl_feedback.pack(pady=(4, 0))

        # Botao salvar (comeca desabilitado)
        self.btn_save = ctk.CTkButton(
            inner, text="💾 Salvar Alteração", command=self.save_changes, state="disabled",
            width=300, height=44, font=("Segoe UI Semibold", 14),
            fg_color="#333333", hover_color=GREEN_HOVER, text_color=TEXT_MUTED,
            corner_radius=10
        )
        self.btn_save.pack(pady=(14, 0))

        # Carregar dados do backend
        self._load_profile()

    # ===================================================================
    # HELPERS
    # ===================================================================
    def _make_readonly_field(self, parent, label_text, initial_value):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=4)
        ctk.CTkLabel(frame, text=label_text, font=("Segoe UI", 11), text_color=TEXT_MUTED, width=120).pack(side="left")
        lbl = ctk.CTkLabel(frame, text=initial_value, font=("Segoe UI Semibold", 13), text_color=TEXT_WHITE)
        lbl.pack(side="left", padx=10)
        attr_name = label_text.lower().replace(' ', '_').replace('-', '_')
        setattr(self, f"lbl_{attr_name}", lbl)

    def _set_mode(self, mode):
        self.edit_mode = mode

        # Limpa area dinamica
        for w in self.edit_area.winfo_children():
            w.destroy()

        # Reseta botoes visuais
        self.btn_edit_email.configure(fg_color="transparent", text_color=TEXT_MUTED, border_color=BORDER)
        self.btn_edit_senha.configure(fg_color="transparent", text_color=TEXT_MUTED, border_color=BORDER)

        if mode == "email":
            self.btn_edit_email.configure(fg_color=BG_INPUT, text_color=BLUE, border_color=BLUE)
            self.entry_field = ctk.CTkEntry(
                self.edit_area, placeholder_text="Novo e-mail", width=300, height=42,
                fg_color=BG_INPUT, border_color=BORDER, border_width=1,
                text_color=TEXT_WHITE, placeholder_text_color=TEXT_MUTED,
                font=("Segoe UI", 13), corner_radius=10
            )
            self.entry_field.pack(pady=(4, 0))
            self.lbl_feedback.configure(text="Digite o novo e-mail desejado.", text_color=TEXT_MUTED)

        elif mode == "senha":
            self.btn_edit_senha.configure(fg_color=BG_INPUT, text_color=BLUE, border_color=BLUE)
            self.entry_field = ctk.CTkEntry(
                self.edit_area, placeholder_text="Nova senha", width=300, height=42, show="•",
                fg_color=BG_INPUT, border_color=BORDER, border_width=1,
                text_color=TEXT_WHITE, placeholder_text_color=TEXT_MUTED,
                font=("Segoe UI", 13), corner_radius=10
            )
            self.entry_field.pack(pady=(4, 4))

            self.show_pass_var = ctk.BooleanVar(value=False)
            ctk.CTkCheckBox(
                self.edit_area, text="Mostrar senha", variable=self.show_pass_var,
                command=self._toggle_password, font=("Segoe UI", 11),
                text_color=TEXT_MUTED, fg_color=BLUE, hover_color=BLUE_HOVER,
                border_color=BORDER, corner_radius=4, height=20, width=20
            ).pack(anchor="w", pady=(0, 0))

            self.lbl_feedback.configure(text="Digite a nova senha desejada.", text_color=TEXT_MUTED)

        # Ativa botao de salvar
        self.btn_save.configure(state="normal", fg_color=GREEN, text_color="#ffffff")

    def _load_profile(self):
        success, data = APIClient.get_profile(self.user_email)
        if success:
            self.lbl_nome_completo.configure(text=data.get("nome", "—"))
            self.lbl_cnpj.configure(text=data.get("cnpj", "—"))
            self.lbl_e_mail_atual.configure(text=data.get("email", "—"))
        else:
            self.lbl_feedback.configure(text=f"❌ Erro ao carregar: {data}", text_color=RED)

    def save_changes(self):
        if not self.edit_mode:
            return

        value = self.entry_field.get().strip()

        if not value:
            self.lbl_feedback.configure(text="❌ O campo não pode ficar vazio!", text_color=RED)
            return

        new_email = None
        new_password = None

        if self.edit_mode == "email":
            new_email = value
        elif self.edit_mode == "senha":
            new_password = value

        success, msg, updated_email = APIClient.update_profile(
            current_email=self.user_email,
            new_email=new_email,
            new_password=new_password
        )

        if success:
            self.lbl_feedback.configure(text=f"✅ {msg}", text_color=GREEN)
            self.entry_field.delete(0, "end")

            if updated_email and updated_email != self.user_email:
                self.user_email = updated_email
                self.lbl_e_mail_atual.configure(text=updated_email)
                if self.on_email_changed:
                    self.on_email_changed(updated_email)
        else:
            self.lbl_feedback.configure(text=f"❌ {msg}", text_color=RED)

    def _toggle_password(self):
        if hasattr(self, 'entry_field'):
            self.entry_field.configure(show="" if self.show_pass_var.get() else "•")
