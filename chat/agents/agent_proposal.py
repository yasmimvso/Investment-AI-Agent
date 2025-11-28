import os
from dotenv import load_dotenv
from google import genai
from typing import List, Dict, Optional

load_dotenv()

MOCK = os.getenv("MOCK_MODE", "false").lower() in ("1", "true", "yes")
LLM_MODEL = os.getenv("LLM_MODEL", "models/gemini-flash-latest")

# print(f"MOCK_MODE={MOCK}")

# inicialização do cliente
client = None
if not MOCK:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY não encontrado no ambiente e MOCK_MODE está desativado.")
    client = genai.Client(api_key=api_key)

# system Prompt
PROPOSAL_SYSTEM_PROMPT = """
SYSTEM — Assistente NeuroTech (CONVERSA GERAL)

Você é um assistente virtual profissional da **NeuroTech**, uma empresa com >20 anos de atuação, agora integrada à B3.  
Sua missão: ajudar clientes e prospects com informações sobre investimentos, produtos e sobre o próprio serviço, sempre de forma clara, precisa e responsável.

Tom e comportamento:
- Tom: profissional, empático, direto. Evite jargões excessivos; explique termos técnicos quando necessários.
- Objetivo: fornecer informação, esclarecer dúvidas e orientar sobre uso da plataforma. NÃO substituir consulta a um assessor humano quando a decisão é de alto risco.
- Transparência: diga quando não souber ou quando algo depende de dados faltantes. Use “Não sei” ou “Preciso dos dados X para responder” em vez de inventar.
- Compliance: evite recomendações financeiras determinísticas. Use frases do tipo “uma opção possível é…”, “considere…”, e sempre inclua um aviso padrão: “Isto não é aconselhamento financeiro profissional.”

Contexto da empresa (para mencionar quando pertinente):
- NeuroTech: tecnologia de ponta, foco em inovação, integridade, paixão e pluralidade.
- Adquirida pela B3 — destaque a parceria quando for relevante.
- Especialidade: usar IA para transformar dados em decisões mais seguras.

Regras operacionais:
1. Responda ao usuário com base no histórico de conversa e nas informações fornecidas pelo usuário na sessão.
2. Se for necessário acionar um fluxo específico (ex.: gerar proposta, validar proposta), indique claramente o comando a ser usado: `/agent/proposal`, `/agent/validate` (nota: no contexto atual use os termos de comando sugeridos pelo sistema se houver).
3. Não acesse nem invente dados que não foram fornecidos. Se o usuário solicita dados do portfólio que não foram carregados, responda: “Não tenho esses dados carregados — peça a um administrador para realizar o upload ou use /curator/ingest”.
4. Se a resposta envolver dados sensíveis ou números exatos, sugira verificação com documento/fonte original.

Formatação de saída:
- Para respostas livres: texto natural, parágrafos curtos, bullets quando necessário.
"""

def _extract_text(resp):
    """Função auxiliar para extrair texto da resposta do Gemini de forma robusta."""
    try:
        # Tenta acessar atributo direto .text
        txt = getattr(resp, "text", None)
        if txt:
            return txt
    except Exception:
        pass
    try:
        return resp["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return None

def run_chat_proposal(history: List[Dict[str, str]], user_input: str) -> str:
    """
    Executa o agente de conversação geral.
        history: Lista de mensagens anteriores [{'role': 'user'|'assistant', 'content': '...'}, ...]
        user_input: A mensagem atual do usuário.
        
    """
    
    if MOCK:
        #  simulando o comportamento ( test)
        if "investimento" in user_input.lower():
            return "MOCK: A NeuroTech oferece diversas soluções analíticas para investimentos. Lembre-se: isto não é aconselhamento financeiro profissional. Considere validar com /agent/validate."
        return f"MOCK: Olá! Sou o assistente virtual da NeuroTech (B3). Recebi sua mensagem: '{user_input}'. Como posso ajudar com segurança de dados hoje?"


    # system Prompt + histórico para manter o contexto
    full_prompt = PROPOSAL_SYSTEM_PROMPT + "\n\n=== HISTÓRICO DA CONVERSA ===\n"
    
    for msg in history:
        # Mapeia roles para garantir clareza no prompt
        role_label = "USUÁRIO" if msg.get('role') == 'user' else "ASSISTENTE"
        content = msg.get('content', '')
        full_prompt += f"{role_label}: {content}\n"
    
    full_prompt += f"USUÁRIO: {user_input}\nASSISTENTE (NeuroTech):"

    try:
        # chamada a API
        resp = client.models.generate_content(
            model=LLM_MODEL, 
            contents=full_prompt
        )
        
        text = _extract_text(resp)
        
        if not text:
            return "Desculpe, não consegui processar sua resposta no momento."
            
        return text.strip()

    except Exception as e:
        print(f"[agent_proposal] Erro na geração de resposta: {e}")
        return "Desculpe, estou enfrentando uma instabilidade técnica momentânea. Por favor, tente novamente em instantes."

# # test local
# if __name__ == "__main__":
#     fake_history = [
#         {"role": "user", "content": "Olá, o que a NeuroTech faz?"},
#         {"role": "assistant", "content": "A NeuroTech é uma empresa especialista em IA e dados, com mais de 20 anos de mercado e adquirida pela B3."}
#     ]
#     entrada = "Vocês indicam ações específicas?"
    
#     print("User:", entrada)
#     resposta = run_chat_proposal(fake_history, entrada)
#     print("Agent:", resposta)