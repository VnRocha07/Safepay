import customtkinter as ctk
from frontend.views.auth_view import AuthView

class SafePayApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Safepay - Análise de Anomalias")
        self.geometry("1000x650")
        self.minsize(900, 600)
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.current_view = None
        self.show_auth_view()
        
    def show_auth_view(self):
        if self.current_view is not None:
            self.current_view.destroy()
            
        self.current_view = AuthView(self, on_login_success=self.show_dashboard_view, show_register=self.show_register_view)

    def show_register_view(self):
        if self.current_view is not None:
            self.current_view.destroy()
            
        from frontend.views.register_view import RegisterView
        self.current_view = RegisterView(self, on_register_success=self.show_auth_view, show_login=self.show_auth_view)
        
    def show_dashboard_view(self):
        if self.current_view is not None:
            self.current_view.destroy()
            
        from frontend.views.dashboard_view import DashboardView
        self.current_view = DashboardView(self, on_logout=self.show_auth_view)

if __name__ == "__main__":
    app = SafePayApp()
    app.mainloop()
