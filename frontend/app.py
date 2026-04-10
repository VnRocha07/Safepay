import customtkinter as ctk
from frontend.views.auth_view import AuthView

class SafePayApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuracao da janela
        self.title("Safepay - Análise de Anomalias")
        self.geometry("1000x650")
        self.minsize(900, 600)
        
        # Configuracao do Tema
        ctk.set_appearance_mode("dark")  # Modes: system (default), light, dark
        ctk.set_default_color_theme("blue")  # Themes: blue (default), dark-blue, green
        
        # View atual ativa
        self.current_view = None
        
        # Iniciar na tela de auth
        self.show_auth_view()
        
    def show_auth_view(self):
        if self.current_view is not None:
            self.current_view.destroy()
            
        self.current_view = AuthView(self, on_login_success=self.show_dashboard_view)
        
    def show_dashboard_view(self):
        if self.current_view is not None:
            self.current_view.destroy()
            
        from frontend.views.dashboard_view import DashboardView
        self.current_view = DashboardView(self, on_logout=self.show_auth_view)

if __name__ == "__main__":
    app = SafePayApp()
    app.mainloop()
