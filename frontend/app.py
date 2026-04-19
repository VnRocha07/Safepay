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
        self.last_data = None
        self.user_email = ""
        self.show_auth_view()
        
    def show_auth_view(self):
        if self.current_view is not None:
            self.current_view.destroy()
        self.user_email = ""
        self.last_data = None
        self.current_view = AuthView(self, on_login_success=self._on_login, show_register=self.show_register_view)

    def _on_login(self):
        """Chamado pelo auth_view apos login bem sucedido."""
        self.show_dashboard_view()

    def show_register_view(self):
        if self.current_view is not None:
            self.current_view.destroy()
        from frontend.views.register_view import RegisterView
        self.current_view = RegisterView(self, on_register_success=self.show_auth_view, show_login=self.show_auth_view)
        
    def show_dashboard_view(self):
        if self.current_view is not None:
            self.current_view.destroy()
        from frontend.views.dashboard_view import DashboardView
        self.current_view = DashboardView(
            self,
            on_logout=self.show_auth_view,
            show_charts=self.show_charts_view,
            show_profile=self.show_profile_view,
            user_email=self.user_email
        )

    def show_charts_view(self, data_list):
        self.last_data = data_list
        if self.current_view is not None:
            self.current_view.destroy()
        from frontend.views.charts_view import ChartsView
        self.current_view = ChartsView(self, data_list=data_list, on_back=self.show_dashboard_view_with_data)

    def show_dashboard_view_with_data(self):
        if self.current_view is not None:
            self.current_view.destroy()
        from frontend.views.dashboard_view import DashboardView
        self.current_view = DashboardView(
            self,
            on_logout=self.show_auth_view,
            show_charts=self.show_charts_view,
            show_profile=self.show_profile_view,
            user_email=self.user_email
        )
        if self.last_data:
            self.current_view.current_data = self.last_data
            self.current_view.btn_export.configure(state="normal", text_color="#e6edf3", fg_color="transparent")
            self.current_view.btn_dashboard.configure(state="normal", text_color="#3fb950", fg_color="transparent", border_color="#3fb950")
            self.current_view.lbl_status.configure(text=f"✅ {len(self.last_data)} registros analisados (IsolationForest)")
            self.current_view.render_data(self.last_data)

    def show_profile_view(self, email):
        if self.current_view is not None:
            self.current_view.destroy()
        from frontend.views.profile_view import ProfileView
        self.current_view = ProfileView(
            self,
            user_email=email,
            on_back=self.show_dashboard_view_with_data,
            on_email_changed=self._update_email
        )

    def _update_email(self, new_email):
        self.user_email = new_email

if __name__ == "__main__":
    app = SafePayApp()
    app.mainloop()
