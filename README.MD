# Investment AI Agents

Sistema multi-agente de consultoria financeira impulsionado por Inteligência Artificial (LLM), focado em criação, validação e discussão de propostas de investimento alinhadas ao perfil do cliente.

O projeto utiliza a tecnologia da **Google Gemini** para processamento de linguagem natural.

## 🚀 Funcionalidades Atuais

O sistema opera através de três agentes especializados:

1.  **Agent Creator:** Gera propostas estruturadas (JSON) de investimento baseadas no perfil do usuário (Risco, Montante, Objetivo).
2.  **Agent Validator:** Analisa propostas de terceiros ou geradas pelo usuário, validando a coerência com o perfil (Compliance/Risco).
3.  **Agent Proposal (Chat):** Interface conversacional para tirar dúvidas e oferecer consultoria geral sobre o mercado.

## 📋 Status do Projeto

### ✅ Requisitos Concluídos
* [x] Configuração de ambiente virtual (`.neuro`).
* [x] Estrutura de diretórios e boas práticas (`.gitignore`, `.env`).
* [x] **Agent Creator:** Implementado com saída estruturada JSON estrito.
* [x] **Agent Validator:** Implementado com lógica de aprovação/rejeição e correções.
* [x] **Agent Proposal:** Implementado com Persona (System Prompt) da Neurotech.
* [x] Modo **MOCK** para testes sem consumo de API.

### 🚧 Em Desenvolvimento (Roadmap)
* [ ] **RAG (Retrieval-Augmented Generation):** Ingestão de documentos institucionais para respostas mais específicas.
* [ ] **Tool:** Desenvolvimento de tools. Desenvolvimento com RAG para simular investimentos reais considerando histórico e perfil do usuário
* [ ] **Banco de Dados:** Persistência de histórico de conversas e perfis de usuários (salvamento e recuperação).
* [ ] **Frontend/API:** Criação de uma interface web para expor os agentes.
* [ ] **Autenticação:** Sistema de login para usuários admin e clientes finais.
* [ ] **Embendding:** Criação de indexação dos chuncks de dados de ingestão por usuário admin.

## 🛠️ Pré-requisitos

* Python 3.9+
* Chave de API do Google Gemini (para modo produção)

## 💻 Instalação e Execução

### 1. Configurar Ambiente

Linux/Mac:
```bash
python3 -m venv .<ambiente>
source .<ambiente>/bin/activate

### 2. Instalação de pacotes

pip install -r requirements.txt


## Arquivo .env

Crie um arquivo .env no root do projeto para registrar as variáveis de ambientes utilizadas

# .env
GOOGLE_API_KEY=sua_chave_aqui
LLM_MODEL=models/gemini-flash-latest

# mudar para true para testar sem gastar créditos Chotas 
MOCK_MODE=false


## Como rodar?

Lembrando que o estado atual do código está restrito para rodar de forma local. Melhorias serão realizadas

###### certifique-se de estar no ambiente virtual (criado)
###### No primeiro terminal rode:
python main.py

Você verá algo: Uvicorn running on http://0.0.0.0:8000 

###### Abra outro terminal e rode:
python test_simulation.py





