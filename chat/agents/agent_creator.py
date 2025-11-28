import os
import json
from dotenv import load_dotenv
from google import genai
from typing import Tuple

load_dotenv()

MOCK = os.getenv("MOCK_MODE", "false").lower() in ("1", "true", "yes")
print(f"[agent_creator] MOCK_MODE={MOCK}")

LLM_MODEL = os.getenv("LLM_MODEL", "models/gemini-flash-latest")

# só cria client se não estiver em mock
client = None
if not MOCK:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY não encontrado no ambiente e MOCK_MODE está desativado.")
    client = genai.Client(api_key=api_key)

CREATOR_PROMPT = """

Você é um assessor virtual de investimentos da NeuroTech. Sua tarefa: a partir do `profile` (dados do usuário e contexto fornecido), gerar **uma única** proposta de investimento em formato JSON estrito conforme o schema abaixo.

REQUISITOS OBRIGATÓRIOS:
- Responda **APENAS** com JSON válido (não envie texto explicativo).
- Não invente dados; use somente o que está no `profile` e regras gerais de investimento.
- Se for impossível gerar uma proposta coerente com os dados, retorne JSON com campo "error" explicando brevemente.

SCHEMA (campo e tipo — obrigatórios):
{
  "investimento": "CDB|LCI|LCA|TESOURO|FII|AÇÕES|CRYPTO",
  "montante": number,
  "moeda": "BRL",
  "prazo": integer,                 # meses
  "retorno_esperado": string,       # ex.: "110% CDI" ou "8% a.a."
  "risco": "baixo|moderado|alto",
  "justificativa": string           # <= 300 chars
}

EXEMPLO DE SAÍDA VÁLIDA:
{"investimento":"CDB","montante":10000.0,"moeda":"BRL","prazo":12,"retorno_esperado":"110% CDI","risco":"baixo","justificativa":"Perfil conservador; liquidez trimestral disponível."}

CASOS ESPECIAIS:
- Se o `profile` não tiver montante suficiente para qualquer investimento mínimo aplicável, retorne:
  {"error":"montante insuficiente para produtos disponíveis"}

"""

def _extract_text(resp):
    """Tenta extrair texto robustamente do response do genai."""
    try:
        # maioria dos SDKs retornam .text
        txt = getattr(resp, "text", None)
        if txt:
            return txt
    except Exception:
        pass
    try:
        # fallback dict-like
        return resp["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return None

def generate_proposal(profile: dict, retries: int = 2) -> Tuple[dict, str]:
    """
    Gera proposta (proposal_json, raw_text).
    Em MOCK_MODE retorna um fake consistente com o prompt (em pt).
    """
    prompt = CREATOR_PROMPT.format(profile=json.dumps(profile, ensure_ascii=False))

    if MOCK:
        # FAKE corresponde ao schema de test
        fake = json.dumps({
            "investimento": "CDB",
            "montante": 10000.0,
            "moeda": "BRL",
            "prazo": 12,
            "retorno_esperado": "110% CDI",
            "risco": "baixo",
            "justificativa": "Perfil conservador; opção segura e líquida."
        }, ensure_ascii=False)
        return json.loads(fake), fake

    last_resp_raw = None
    for attempt in range(retries + 1):
        resp = client.models.generate_content(model=LLM_MODEL, contents=prompt)
        text = _extract_text(resp)
        last_resp_raw = resp
        if not text:
            print(f"[agent_creator] tentativa {attempt} sem texto (resp raw: {type(resp)})")
            continue
        text = text.strip()
        try:
            parsed = json.loads(text)
            return parsed, text
        except Exception as ex:
            # log para debug
            print(f"[agent_creator] JSON parse error na tentativa {attempt}: {ex}")
            print(f"[agent_creator] RAW TEXT: {text[:400]}") 
            # preparar retry com instrução reforçada
            prompt = "ATENÇÃO: RETORNE APENAS O JSON VÁLIDO, sem texto adicional. Schema já enviado anteriormente.\n" + CREATOR_PROMPT.format(profile=json.dumps(profile, ensure_ascii=False))

    raise RuntimeError(f"Não foi possível obter JSON válido do LLM (creator). Última resposta tipo: {type(last_resp_raw)}")

# # Evitar executar durante import
# if __name__ == "__main__":
#     # teste rápido local (não rode em production)
#     profile = {"nome": "Yasmim", "idade": 22, "objective": "aposentadoria", "amount": 10000, "risk": "conservador"}
#     try:
#         proposal_json, raw = generate_proposal(profile, retries=1)
#         print("=== Proposal JSON ===")
#         print(json.dumps(proposal_json, ensure_ascii=False, indent=2))
#         print("=== RAW ===")
#         print(raw)
#     except Exception as e:
#         print("Erro ao gerar proposta:", e)
