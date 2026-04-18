import customtkinter as ctk
from tkinter import messagebox
from frontend.api_client import APIClient

class RegisterView(ctk.CTkFrame):
    def __init__(self, master, on_register_success, show_login):
        super().__init__(master)
        self.on_register_success = on_register_success
        self.show_login = show_login
        
        self.configure(fg_color="#1e1e1e")
        self.place(relx=0.5, rely=0.5, anchor="center")
        
        self.lbl_title = ctk.CTkLabel(self, text="Criar Conta", font=("Segoe UI Light", 32), text_color="#ffffff")
        self.lbl_title.pack(pady=(20, 5), padx=50)
        
        self.entry_nome = ctk.CTkEntry(self, placeholder_text="Nome", width=250, height=35, fg_color="#2d2d2d", border_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.entry_nome.pack(pady=(15,5), padx=50)
        
        self.entry_email = ctk.CTkEntry(self, placeholder_text="E-mail corporativo", width=250, height=35, fg_color="#2d2d2d", border_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.entry_email.pack(pady=5, padx=50)
        
        self.entry_cnpj = ctk.CTkEntry(self, placeholder_text="CNPJ", width=250, height=35, fg_color="#2d2d2d", border_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.entry_cnpj.pack(pady=5, padx=50)
        
        self.entry_password = ctk.CTkEntry(self, placeholder_text="Senha", width=250, height=35, show="*", fg_color="#2d2d2d", border_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.entry_password.pack(pady=5, padx=50)
        
        self.btn_register = ctk.CTkButton(self, text="Registrar Banco", command=self.handle_register, width=250, height=40, font=("Segoe UI", 14), fg_color="#007acc", hover_color="#005a9e", text_color="#ffffff")
        self.btn_register.pack(pady=(15, 10), padx=50)
        
        self.btn_back = ctk.CTkButton(self, text="Voltar pro Login", command=self.show_login, width=250, height=30, fg_color="transparent", hover_color="#333333", text_color="#aaaaaa")
        self.btn_back.pack(pady=(0, 20), padx=50)
        
    def handle_register(self):
        nome = self.entry_nome.get()
        email = self.entry_email.get()
        cnpj = self.entry_cnpj.get()
        senha = self.entry_password.get()
        
        if not email or not senha or not nome or not cnpj:
            messagebox.showwarning("Aviso", "Preencha todos os campos!")
            return
            
        success, message = APIClient.register(nome, email, senha, cnpj)
        if success:
            messagebox.showinfo("Postgres V2", "Credencial inserida no banco e separada em hashes com sucesso!")
            self.on_register_success()
        else:
            messagebox.showerror("Erro Local", message)
