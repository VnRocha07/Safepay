# Safepay - Sistema de Análise de Anomalias Financeiras (V2)

Este repositório contém a versão mais atual do **Safepay**, focada numa arquitetura escalável **Client-Server** e apoiada por inteligência artificial (Isolation Forest) estruturada nativamente utilizando **CustomTkinter** no frontend e **FastAPI** + **PostgreSQL** no backend.

---

## 🛠️ Requisitos de Instalação (Para a Equipe Desenvolvedora)

Como desacoplamos e evoluímos a arquitetura para garantir alta segurança ponta-a-ponta, novos mantenedores precisam preparar o próprio ambiente.

Para rodar o projeto na sua máquina e fazer os testes, siga os 3 passos abaixo:

### Passo 1: Dependências Básicas
1. Certifique-se de ter o Python 3.10+ instalado.
2. Tenha o **[Poetry](https://python-poetry.org/)** configurado no computador (`pip install poetry`).
3. Baixe e deixe aberto o **[Docker Desktop](https://www.docker.com/products/docker-desktop/)**.

### Passo 2: Configurar Ambientes e Subir o Banco
Por motivos de segurança, não enviamos senhas no GitHub. Antes de iniciar:
1. Duplique ou renomeie o arquivo `.env.example` na sua pasta para exatamente `.env`.
2. (Opcional) Altere a senha se desejar, mas mantenha a integridade.

Abra um terminal na raiz do projeto (`C:\...\Safepay\`) e rode:

```bash
# Isso instalará todas as libs nativas do projeto (Pandas, SQLAlchemy, FastAPI etc)
poetry install

# Isso subirá o contêiner silencioso do PostgreSQL configurado sem sujar seu sistema operacional
docker-compose up -d
```

### Passo 3: Subindo a Arquitetura Completa (Terminal Duplo)
Você precisará de duas abas de terminal ativas simultaneamente na raiz do projeto:

**Terminal A (O Cérebro FastAPI):**
```bash
poetry run python -m backend.main
```
Isso ligará a interface invisível que processará as requisições de Inteligência Artificial e a comunicação criptografada (Hashes ORM) com o banco de dados via URL padrão `127.0.0.1:8000`.

**Terminal B (A Interface Safepay):**
```bash
poetry run python -m frontend.app
```
Isso abrirá a janela gráfica do Desktop de Usuários.

---

## 📁 Como Testar as Funcionalidades

1. **Conta:** Ao clicar em Cadastrar pela primeira vez na tela, crie a conta preenchendo todos os dados perfeitamente limpos e logue!
2. **Dados Analíticos:** Foi disponibilizado o arquivo `dataset_teste.xlsx` localmente! Suba ele no sistema isolado do Desktop e veja a Inteligência pontuar os Rótulos Visuais Dinâmicos! As 5 anomalias plantadas por Motivo Isolado pintarão de cores intensas!

---

**Equipe:**
Qualquer problema na comunicação ORM, lembrem-se que o usuário principal mapeado no docker-compose é `safepay_user` !
