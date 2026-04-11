import customtkinter as ctk
from tkinter import messagebox
from frontend.api_client import APIClient

class AuthView(ctk.CTkFrame):
    def __init__(self, master, on_login_success):
        super().__init__(master)
        self.on_login_success = on_login_success
        self.configure(fg_color="#1e1e1e") 
        
        self.place(relx=0.5, rely=0.5, anchor="center")
        
        self.lbl_title = ctk.CTkLabel(self, text="Safepay", font=("Segoe UI Light", 42), text_color="#ffffff")
        self.lbl_title.pack(pady=(30, 5), padx=50)
        
        self.lbl_subtitle = ctk.CTkLabel(self, text="Autenticação", font=("Segoe UI", 12), text_color="#aaaaaa")
        self.lbl_subtitle.pack(pady=(0, 25))
        
        self.entry_cnpj = ctk.CTkEntry(self, placeholder_text="CNPJ", width=250, height=35, fg_color="#2d2d2d", border_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.entry_cnpj.pack(pady=10, padx=50)
        
        self.entry_email = ctk.CTkEntry(self, placeholder_text="E-mail", width=250, height=35, fg_color="#2d2d2d", border_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.entry_email.pack(pady=10, padx=50)
        
        self.entry_password = ctk.CTkEntry(self, placeholder_text="Senha", width=250, height=35, show="*", fg_color="#2d2d2d", border_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.entry_password.pack(pady=10, padx=50)
        
        self.btn_login = ctk.CTkButton(self, text="Entrar", command=self.handle_login, width=250, height=40, font=("Segoe UI", 14), fg_color="#007acc", hover_color="#005a9e", text_color="#ffffff")
        self.btn_login.pack(pady=(20, 30), padx=50)
        
    def handle_login(self):
        cnpj = self.entry_cnpj.get()
        email = self.entry_email.get()
        password = self.entry_password.get()
        
        if not cnpj or not email or not password:
            messagebox.showwarning("Aviso", "Preencha todos os campos!")
            return

        if not self.validate_cnpj(cnpj):
            messagebox.showerror("Erro", "CNPJ inválido!")
            return
            
        success, message = APIClient.login(cnpj, email, password)
        if success:
            self.on_login_success()
        else:
            messagebox.showerror("Acesso Negado", message)

    def validate_cnpj(self, cnpj: str) -> bool:
        cnpj = ''.join(filter(str.isdigit, cnpj))
        if len(cnpj) != 14:
            return False
        if cnpj == cnpj[0] * 14:
            return False
            
        def calculate_digit(cnpj_str, weights):
            sum_val = sum(int(digit) * weight for digit, weight in zip(cnpj_str, weights))
            remainder = sum_val % 11
            return 0 if remainder < 2 else 11 - remainder
            
        weights_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        digit1 = calculate_digit(cnpj[:12], weights_1)
        if int(cnpj[12]) != digit1:
            return False
            
        weights_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        digit2 = calculate_digit(cnpj[:13], weights_2)
        if int(cnpj[13]) != digit2:
            return False
            
        return True
