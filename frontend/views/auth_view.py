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
        
        self.entry_email = ctk.CTkEntry(self, placeholder_text="E-mail", width=250, height=35, fg_color="#2d2d2d", border_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.entry_email.pack(pady=10, padx=50)
        
        self.entry_password = ctk.CTkEntry(self, placeholder_text="Senha", width=250, height=35, show="*", fg_color="#2d2d2d", border_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.entry_password.pack(pady=10, padx=50)
        
        self.btn_login = ctk.CTkButton(self, text="Entrar", command=self.handle_login, width=250, height=40, font=("Segoe UI", 14), fg_color="#007acc", hover_color="#005a9e", text_color="#ffffff")
        self.btn_login.pack(pady=(20, 30), padx=50)
        
    def handle_login(self):
        email = self.entry_email.get()
        password = self.entry_password.get()
        
        if not email or not password:
            messagebox.showwarning("Aviso", "Preencha todos os campos!")
            return
            
        success, message = APIClient.login(email, password)
        if success:
            self.on_login_success()
        else:
            messagebox.showerror("Acesso Negado", message)
