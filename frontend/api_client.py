import requests

BASE_URL = "http://127.0.0.1:8000"

class APIClient:
    @staticmethod
    def register(nome, email, senha, cnpj):
        try:
            response = requests.post(f"{BASE_URL}/register", json={"nome": nome, "email": email, "cnpj": cnpj, "senha": senha})
            if response.status_code == 201:
                return True, "Conta criada com sucesso!"
            
            try:
                msg = response.json().get("detail", response.text)
            except:
                msg = response.text
                
            return False, str(msg)
        except requests.exceptions.ConnectionError:
            return False, "Erro: Servidor / Backend offline."
        except Exception as e:
            return False, f"Falha na conexao: {e}"

    @staticmethod
    def login(email, password):
        try:
            response = requests.post(f"{BASE_URL}/login", json={"email": email, "password": password})
            if response.status_code == 200:
                return True, response.json().get("message")
                
            try:
                msg = response.json().get("detail", response.text)
            except:
                msg = response.text
                
            return False, str(msg)
        except requests.exceptions.ConnectionError:
            return False, "Erro: Servidor / Backend offline. (127.0.0.1:8000)"
        except Exception as e:
            return False, f"Falha na conexao: {e}"

    @staticmethod
    def process_file(file_path):
        import traceback
        import os
        try:
            filename = os.path.basename(file_path)
            with open(file_path, 'rb') as f:
                files = {'file': (filename, f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
                response = requests.post(f"{BASE_URL}/processamento", files=files)
            
            if response.status_code == 200:
                data = response.json()
                return True, data.get("data", [])
            return False, response.json().get("detail", "Erro no processamento")
        except Exception as e:
            traceback.print_exc()
            return False, f"Falha no envio: {e}"

    @staticmethod
    def export_data(data, save_path):
        try:
            response = requests.post(f"{BASE_URL}/exportar", json=data)
            if response.status_code == 200:
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                return True, "Exportado com sucesso"
            return False, "Falha na exportacao"
        except Exception as e:
            return False, f"Erro: {e}"
