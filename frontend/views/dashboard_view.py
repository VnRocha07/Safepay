import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
from frontend.api_client import APIClient

class DashboardView(ctk.CTkFrame):
    def __init__(self, master, on_logout):
        super().__init__(master)
        self.on_logout = on_logout
        self.current_data = []
        self.configure(fg_color="#1e1e1e") # fundo dark visual
        self.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(0, 20))
        
        self.lbl_title = ctk.CTkLabel(self.header_frame, text="Safepay", font=("Segoe UI Light", 28), text_color="#ffffff")
        self.lbl_title.pack(side="left")
        
        self.btn_logout = ctk.CTkButton(self.header_frame, text="Kill Session", command=self.on_logout, width=120, fg_color="#333333", hover_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.btn_logout.pack(side="right")
        
        self.controls_frame = ctk.CTkFrame(self, fg_color="#252526")
        self.controls_frame.pack(fill="x", pady=(0, 20), ipadx=10, ipady=10)
        
        self.btn_upload = ctk.CTkButton(self.controls_frame, text="Build Planilha", command=self.upload_file, fg_color="#007acc", hover_color="#005a9e", text_color="#ffffff", font=("Segoe UI", 12))
        self.btn_upload.pack(side="left", padx=10)
        
        self.btn_filter = ctk.CTkButton(self.controls_frame, text="Isolar Anomalias", command=self.toggle_filter, fg_color="#333333", hover_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.btn_filter.pack(side="left", padx=10)
        self.filter_on = False
        
        self.btn_export = ctk.CTkButton(self.controls_frame, text="Exportar Planilha", command=self.export_file, state="disabled", fg_color="#333333", hover_color="#555555", text_color="#ffffff", font=("Segoe UI", 12))
        self.btn_export.pack(side="right", padx=10)
        
        self.lbl_status = ctk.CTkLabel(self.controls_frame, text="Aguardando source...", text_color="#aaaaaa", font=("Segoe UI", 12))
        self.lbl_status.pack(side="left", padx=20)
        
        self.table_frame = ctk.CTkScrollableFrame(self, fg_color="#1e1e1e")
        self.table_frame.pack(fill="both", expand=True)
        
    def upload_file(self):
        file_path = filedialog.askopenfilename(
            title="Selecione a planilha financeira",
            filetypes=[("Arquivos Excel", "*.xlsx *.xls")]
        )
        if not file_path:
            return
            
        self.lbl_status.configure(text=f"Processando...")
        self.update()
        
        success, data = APIClient.process_file(file_path)
        
        if success:
            self.current_data = data
            self.btn_export.configure(state="normal", fg_color="#007acc", hover_color="#005a9e")
            self.lbl_status.configure(text=f"{len(data)} blocos validados (IsolationForest OK).")
            self.render_data(self.current_data)
        else:
            self.lbl_status.configure(text="Exception raised.")
            messagebox.showerror("Runtime Error", str(data))
            
    def render_data(self, data_list):
        for widget in self.table_frame.winfo_children():
            widget.destroy()
            
        if not data_list:
            ctk.CTkLabel(self.table_frame, text="Sem output.", text_color="#555555", font=("Segoe UI", 12)).pack(pady=20)
            return
            
        available_keys = list(data_list[0].keys())
        keys_to_hide = ['escore_desvio']
        keys_to_show = [k for k in available_keys if k not in keys_to_hide]
        for k in ['is_anomalia', 'grau_risco']:
            if k in keys_to_show:
                keys_to_show.remove(k)
                keys_to_show.append(k)
        
        for j, key in enumerate(keys_to_show):
            header_text = str(key).replace('_', ' ').upper()
            if key == 'is_anomalia':
                header_text = "ANOMALIA" # Simplificado como pedido
            elif key == 'grau_risco':
                header_text = "INSIGHT"
                
            lbl = ctk.CTkLabel(self.table_frame, text=header_text, font=("Segoe UI", 11), text_color="#ffffff")
            lbl.grid(row=0, column=j, padx=15, pady=8, sticky="w")
            
        for i, row in enumerate(data_list[:250]): 
            for j, key in enumerate(keys_to_show):
                val = row.get(key, "")
                
                color = "#cccccc" # text_color default
                
                # Regras de cores pedidas para insights (bem colorido) e anomalia (Suspeito e Normal)
                if key == 'grau_risco':
                    if val == "ALTO": color = "#ff2a2a" # vermelho muito vivo 
                    elif val == "MEDIO": color = "#ffb300" # laranja/amarelo vivo
                    elif val == "BAIXO": color = "#00e676" # verde menta vivo
                elif key == 'is_anomalia':
                    if val:
                        val = "Suspeito"
                        color = "#f44747" # Vermelho no VSCode para erros
                    else:
                        val = "Normal"
                        color = "#569cd6" # Azul claro VSCode para boolean false
                    
                lbl = ctk.CTkLabel(self.table_frame, text=str(val)[:28], text_color=color, font=("Segoe UI", 12))
                lbl.grid(row=i+1, column=j, padx=15, pady=4, sticky="w")
                
        if len(data_list) > 250:
            ctk.CTkLabel(self.table_frame, text=f"... + {len(data_list)-250} amostras", text_color="#555555", font=("Segoe UI", 12)).grid(row=251, column=0, pady=10)

    def toggle_filter(self):
        self.filter_on = not self.filter_on
        if self.filter_on:
            self.btn_filter.configure(text="Restaurar Frame", fg_color="#555555", hover_color="#333333", text_color="#ffffff")
            filtered = [r for r in self.current_data if r.get('is_anomalia', False)]
            self.render_data(filtered)
            self.lbl_status.configure(text=f"{len(filtered)} suspeitos em isolamento.", text_color="#f44747")
        else:
            self.btn_filter.configure(text="Isolar Anomalias", fg_color="#333333", hover_color="#555555", text_color="#ffffff")
            self.render_data(self.current_data)
            self.lbl_status.configure(text=f"{len(self.current_data)} linhas executadas.", text_color="#cccccc")

    def export_file(self):
        if not self.current_data:
            return
            
        save_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")],
            title="Salvar relatorio"
        )
        if save_path:
            success, msg = APIClient.export_data(self.current_data, save_path)
            if success:
                messagebox.showinfo("Export", "Dump gravado!")
            else:
                messagebox.showerror("System Error", msg)
