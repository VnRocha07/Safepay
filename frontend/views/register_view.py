import customtkinter as ctk
from tkinter import messagebox
import re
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


def validar_cnpj(cnpj: str) -> bool:
    """
    Valida um CNPJ brasileiro utilizando o algoritmo oficial dos dois digitos verificadores.
    Aceita entrada com ou sem formatacao (XX.XXX.XXX/XXXX-XX ou apenas digitos).
    """
    # Limpa caracteres nao numericos
    cnpj = re.sub(r'[^0-9]', '', cnpj)

    # Deve ter exatamente 14 digitos
    if len(cnpj) != 14:
        return False

    # Rejeita CNPJs com todos os digitos iguais (ex: 0000000000000, 1111111111111)
    if cnpj == cnpj[0] * 14:
        return False

    # Calculo do primeiro digito verificador
    pesos_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma = sum(int(cnpj[i]) * pesos_1[i] for i in range(12))
    resto = soma % 11
    digito_1 = 0 if resto < 2 else 11 - resto

    if int(cnpj[12]) != digito_1:
        return False

    # Calculo do segundo digito verificador
    pesos_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma = sum(int(cnpj[i]) * pesos_2[i] for i in range(13))
    resto = soma % 11
    digito_2 = 0 if resto < 2 else 11 - resto

    if int(cnpj[13]) != digito_2:
        return False

    return True


class RegisterView(ctk.CTkFrame):
    def __init__(self, master, on_register_success, show_login):
        super().__init__(master)
        self.on_register_success = on_register_success
        self.show_login = show_login
        self.configure(fg_color=BG_DARK)
        self.pack(fill="both", expand=True)

        # Centralizar conteudo
        self.center = ctk.CTkFrame(self, fg_color="transparent")
        self.center.place(relx=0.5, rely=0.5, anchor="center")

        # Card de registro
        card = ctk.CTkFrame(self.center, fg_color=BG_CARD, corner_radius=16, border_width=1, border_color=BORDER)
        card.pack(padx=40, pady=20)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=48, pady=40)

        # Titulo
        ctk.CTkLabel(inner, text="Criar Conta", font=("Segoe UI Semibold", 28), text_color=TEXT_WHITE).pack(pady=(0, 2))
        ctk.CTkLabel(inner, text="Cadastro de equipe corporativa", font=("Segoe UI", 12), text_color=TEXT_MUTED).pack(pady=(0, 24))

        # Inputs
        fields = [
            ("Nome completo", False),
            ("E-mail corporativo", False),
            ("CNPJ (somente números)", False),
            ("Senha", True),
            ("Confirmar senha", True),
        ]
        self.entries = {}
        self.pass_entries = []
        for placeholder, is_pass in fields:
            entry = ctk.CTkEntry(
                inner, placeholder_text=placeholder, width=280, height=42,
                fg_color=BG_INPUT, border_color=BORDER, border_width=1,
                text_color=TEXT_WHITE, placeholder_text_color=TEXT_MUTED,
                font=("Segoe UI", 13), corner_radius=10,
                show="•" if is_pass else ""
            )
            entry.pack(pady=(0, 10))
            self.entries[placeholder] = entry
            if is_pass:
                self.pass_entries.append(entry)

        # Checkbox mostrar senha
        self.show_pass_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            inner, text="Mostrar senhas", variable=self.show_pass_var,
            command=self._toggle_password, font=("Segoe UI", 11),
            text_color=TEXT_MUTED, fg_color=GREEN, hover_color=GREEN_HOVER,
            border_color=BORDER, corner_radius=4, height=20, width=20
        ).pack(anchor="w", pady=(0, 4))

        # Label de feedback do CNPJ
        self.lbl_cnpj_status = ctk.CTkLabel(inner, text="", font=("Segoe UI", 11), text_color=TEXT_MUTED)
        self.lbl_cnpj_status.pack(pady=(0, 6))

        # Botao principal
        self.btn_register = ctk.CTkButton(
            inner, text="Registrar Conta", command=self.handle_register,
            width=280, height=44, font=("Segoe UI Semibold", 14),
            fg_color=GREEN, hover_color=GREEN_HOVER, text_color="#ffffff",
            corner_radius=10
        )
        self.btn_register.pack(pady=(8, 16))

        # Separador
        sep_frame = ctk.CTkFrame(inner, fg_color="transparent")
        sep_frame.pack(fill="x", pady=(0, 16))
        ctk.CTkFrame(sep_frame, fg_color=BORDER, height=1).pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(sep_frame, text="  ou  ", font=("Segoe UI", 11), text_color=TEXT_MUTED).pack(side="left")
        ctk.CTkFrame(sep_frame, fg_color=BORDER, height=1).pack(side="left", fill="x", expand=True)

        # Voltar pro login
        self.btn_back = ctk.CTkButton(
            inner, text="← Voltar ao Login", command=self.show_login,
            width=280, height=38, font=("Segoe UI", 13),
            fg_color="transparent", hover_color=BG_INPUT, text_color=BLUE,
            border_width=1, border_color=BORDER, corner_radius=10
        )
        self.btn_back.pack()

    def handle_register(self):
        nome = self.entries["Nome completo"].get()
        email = self.entries["E-mail corporativo"].get()
        cnpj = self.entries["CNPJ (somente números)"].get()
        senha = self.entries["Senha"].get()
        confirma = self.entries["Confirmar senha"].get()

        if not email or not senha or not nome or not cnpj or not confirma:
            messagebox.showwarning("Aviso", "Preencha todos os campos!")
            return

        if senha != confirma:
            self.lbl_cnpj_status.configure(text="❌ As senhas não coincidem!", text_color=RED)
            return

        # Validacao do CNPJ
        if not validar_cnpj(cnpj):
            self.lbl_cnpj_status.configure(text="❌ CNPJ inválido! Verifique os dígitos.", text_color=RED)
            return
        
        self.lbl_cnpj_status.configure(text="✅ CNPJ válido", text_color=GREEN)

        success, message = APIClient.register(nome, email, senha, cnpj)
        if success:
            messagebox.showinfo("Sucesso", "Credencial inserida no banco com sucesso!")
            self.on_register_success()
        else:
            messagebox.showerror("Erro", message)

    def _toggle_password(self):
        show = "" if self.show_pass_var.get() else "•"
        for entry in self.pass_entries:
            entry.configure(show=show)
