# Safepay - Detector de Fraudes Financeiras (Plano MVP)

O objetivo deste projeto MVP é construir o **Safepay**, um sistema usando Python para detecção de anomalias/fraudes financeiras utilizando dados de faturamento (via tabelas Excel). Nesta primeira versão funcional **não teremos Banco de Dados**, focando em ter a IA funcional e autenticação estática.

As necessidades principais extraídas do seu escopo e feedback incluem:
- **Separação Frontend e Backend**: A equipe tem 3 desenvolvedores (1 no Front e 2 no Back). A abordagem mais madura e escalável para todos colaborarem é o padrão **Client-Server (API)**.
- **Frontend (Tkinter/Desktop)**: Será utilizado o pacote \`customtkinter\` em conjunto com o Tkinter para criar uma aplicação local. Ele permite atingir o requisito de uma interface que "fique com aparência de um Dashboard moderno e bonito".
- **Backend (API Sem BD)**: Uma API construída em **FastAPI** fará todo o fluxo lógico e processamento matemático. Receberá requisições HTTP REST do Client Front-end. A autenticação será **hardcoded** para agilidade do MVP.
- **Modelo de IA**: Utilização do Isolation Forest no Backend para processar o DF Pandas (arquivo Excel), tratar nulos, calcular os escores de desvio e definir os riscos.
- **Fluxograma do Usuário MVP**: Tela Inicial (Login Hardcode) -> Tela Principal -> Inserir Dados (Upload Excel) -> Processar Dados -> Gráficos de Risco -> Exportação com coluna de anomalia.

---

## 🏗️ Arquitetura Proposta (MVP)

### 1. Backend API (Equipe de 2 Pessoas)
*   **Framework**: FastAPI.
*   **Autenticação**: Ao invés de um Banco de Dados, haverá um dicionário estático em memória ou rotina simples para validar se as credenciais são (`admin@gmail.com` / `1234`).
*   **Processamento/IA**: \`pandas\` para o ETL/Limpeza inicial, \`scikit-learn\` (Isolation Forest). Esse módulo da API irá ler o Excel recebido via requisição e enviará os DataFrames de volta processados. No futuro, esse mesmo modelo será facilmente pluvável com Postgres.

### 2. Frontend GUI (Equipe de 1 Pessoa)
*   **Framework Local**: \`customtkinter\` puro código Python que desenha os elementos na tela.
*   **Integração**: \`requests\` fará a ponte enviando dados de Login ou Arquivos do usuário para o Backend via JSON.
*   **Visualização de Dados**: O \`customtkinter\` renderizará as tabelas dinâmicas originadas das respostas e os gráficos interativos simulando um dashboard moderno.

---

## 📚 Plano de Ensino e Trabalho em Sprints (MVP)

A divisão de tarefas abaixo foi simplificada e focada em extrair um MVP rápido:

### Sprint 1: Fundação, Login Estático e Estrutura Inicial
- **Pessoa 1 (Backend)**: Estudar a criação de rotas simples no FastAPI.  Criar as rotas da API: \`POST /login\` que apenas valide se os dados de entrada batem com as credenciais *hardcoded* (`admin@gmail.com` e `1234`). Não haverá DB nem registro complexo. Devolver a resposta "Validado" ou "Inválido".
- **Pessoa 2 (Backend)**: Aprender e configurar a estrutura de arquivos do FastAPI. Criar as formatações Pydantic (\`schemas.py\`) para que a aplicação consiga ler e estruturar o que volta pelo Front.
- **Pessoa 3 (Frontend)**: Estudar componentes básicos do \`customtkinter\`. Construir a **Tela Inicial de Login** conectando a UI com a rota \`/login\` usando `requests.post`. Caso "Validado", construir código que chaveie para a visualização da tela principal.

### Sprint 2: Core: Isolation Forest e Processamento Pandas
- **Pessoas 1 e 2 (Backend)**: Foco total no Data Science e Engenharia de Dados.
  - Criar a Rota \`POST /processamento\`, recebendo arquivos via \`UploadFile\`.
  - Transformar Binário Excel para DataFrame Pandas.
  - Tratar inconsistências (\`df.dropna()\`, etc).
  - Integrar \`Isolation Forest\` para rodar nos dados inseridos, produzindo duas novas saídas visuais: O escore numérico final da classificação daquela linha e booleanos (Anômala). Retornar os novos dados formatados em JSON.
- **Pessoa 3 (Frontend)**: Construção pesada visual do Dashboard. Adicionar botão de "Envio de Arquivo" que aciona nativamente o Windows File Explorer e manda para o Backend. Desenhar componentes de Grid visual e "Cards" no design.

### Sprint 3: Entrega: Tabelas e Exportação
- **Pessoa 1 (Backend)**: Aperfeiçoar o algoritmo se necessário e preparar a roda \`POST /exportar\` que recebe o DataFrame virtual de volta, salva num buffer de \`BytesIO\` como Excel `.xlsx` e retorna arquivo binário para ser salvo.
- **Pessoa 2 (Backend)**: Auxiliar a pessoa 1 na correção do modelo base de predição e limpeza da base caso gere quebras com nomes de colunas do excel de teste.
- **Pessoa 3 (Frontend)**: Conectar os objetos de Tabela Visual (\`CTkTable\` do CustomTkinter) listando os resultados limpos. Programar um filtro "Apenas anomalias" (que omitiria as linhas comuns em cena). Conectar os gráficos e programar uma popup (Aviso) permitindo ao usuário baixar para o Device seu relatório Excel processado.

---

## Estrutura de Diretórios Proposta

```diff
 safepay/
+  backend/
+    main.py             # Arquivo raiz do FastAPI (Endpoints de Auth e ML)
+    schemas.py          # Definição dos Schemas de entrada
+    ml_service.py       # Lógica base do DataFrame e do Isolation Forest
+  frontend/
+    app.py              # A Janela Principal Root
+    views/
+      auth_view.py      # Visão de Login simplificada (Hardcoded auth)
+      dashboard_view.py # Visão de Upload, Renderização de Dados e Exportação
+    api_client.py       # Cliente configurando a lib \`requests\`
```

## User Review Required

> [!IMPORTANT]
> - As alterações contemplam 100% de exclusão do Banco de Dados usando as credenciais *admin@gmail.com* visando a entrega do MVP inicial e mantêm os 3 participantes engajados. Confirma se essa aproximação está aderente ao esperado desta fase?
