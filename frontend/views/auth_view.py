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

class AuthView(ctk.CTkFrame):
    def __init__(self, master, on_login_success, show_register):
        super().__init__(master)
        self.on_login_success = on_login_success
        self.show_register = show_register
        self.configure(fg_color=BG_DARK)
        self.pack(fill="both", expand=True)

        # Centralizar conteudo
        self.center = ctk.CTkFrame(self, fg_color="transparent")
        self.center.place(relx=0.5, rely=0.5, anchor="center")

        # Card de login
        card = ctk.CTkFrame(self.center, fg_color=BG_CARD, corner_radius=16, border_width=1, border_color=BORDER)
        card.pack(padx=40, pady=20)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=48, pady=40)

        # $ gigante transparente no fundo do card
        self.dollar_label = ctk.CTkLabel(card, text="$", font=("Segoe UI Black", 220), text_color="#ffffff")
        self.dollar_label.place(relx=0.5, rely=0.48, anchor="center")
        self.dollar_label.configure(text_color=("#ffffff", "#1a2030"))  # quase invisivel no dark
        self.dollar_label.lower()  # manda pra tras de tudo

        # Titulo chamativo
        ctk.CTkLabel(inner, text="Safepay", font=("Segoe UI Black", 48), text_color=TEXT_WHITE).pack(pady=(0, 2))
        ctk.CTkLabel(inner, text="Autenticação Segura", font=("Segoe UI", 12), text_color=TEXT_MUTED).pack(pady=(0, 28))

        # Inputs
        self.entry_email = ctk.CTkEntry(
            inner, placeholder_text="E-mail", width=280, height=42,
            fg_color=BG_INPUT, border_color=BORDER, border_width=1,
            text_color=TEXT_WHITE, placeholder_text_color=TEXT_MUTED,
            font=("Segoe UI", 13), corner_radius=10
        )
        self.entry_email.pack(pady=(0, 12))

        self.entry_password = ctk.CTkEntry(
            inner, placeholder_text="Senha", width=280, height=42, show="•",
            fg_color=BG_INPUT, border_color=BORDER, border_width=1,
            text_color=TEXT_WHITE, placeholder_text_color=TEXT_MUTED,
            font=("Segoe UI", 13), corner_radius=10
        )
        self.entry_password.pack(pady=(0, 6))

        self.show_pass_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            inner, text="Mostrar senha", variable=self.show_pass_var,
            command=self._toggle_password, font=("Segoe UI", 11),
            text_color=TEXT_MUTED, fg_color=BLUE, hover_color=BLUE_HOVER,
            border_color=BORDER, corner_radius=4, height=20, width=20
        ).pack(anchor="w", pady=(0, 18))

        # Botao principal
        self.btn_login = ctk.CTkButton(
            inner, text="Entrar", command=self.handle_login,
            width=280, height=44, font=("Segoe UI Semibold", 14),
            fg_color=BLUE, hover_color=BLUE_HOVER, text_color="#ffffff",
            corner_radius=10
        )
        self.btn_login.pack(pady=(0, 16))

        # Separador
        sep_frame = ctk.CTkFrame(inner, fg_color="transparent")
        sep_frame.pack(fill="x", pady=(0, 16))
        ctk.CTkFrame(sep_frame, fg_color=BORDER, height=1).pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(sep_frame, text="  ou  ", font=("Segoe UI", 11), text_color=TEXT_MUTED).pack(side="left")
        ctk.CTkFrame(sep_frame, fg_color=BORDER, height=1).pack(side="left", fill="x", expand=True)

        # Link de cadastro
        self.btn_register = ctk.CTkButton(
            inner, text="Criar nova conta →", command=self.show_register,
            width=280, height=38, font=("Segoe UI", 13),
            fg_color="transparent", hover_color=BG_INPUT, text_color=BLUE,
            border_width=1, border_color=BORDER, corner_radius=10
        )
        self.btn_register.pack()

    def handle_login(self):
        email = self.entry_email.get()
        password = self.entry_password.get()

        if not email or not password:
            messagebox.showwarning("Aviso", "Preencha todos os campos!")
            return

        success, message, returned_email = APIClient.login(email, password)
        if success:
            # Propaga email pro app para rastreamento de sessao
            self.master.user_email = returned_email or email
            self.on_login_success()
        else:
            messagebox.showerror("Acesso Negado", message)

    def _toggle_password(self):
        self.entry_password.configure(show="" if self.show_pass_var.get() else "•")
