# agents/agent_validator.py
import os, json
from dotenv import load_dotenv
from google import genai
from typing import Dict

load_dotenv()
MOCK = os.getenv("MOCK","false").lower() in ("1","true","yes")
LLM_MODEL = os.getenv("LLM_MODEL", "models/gemini-flash-latest")

if not MOCK:
    client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
else:
    client = None

VALIDATOR_PROMPT = """
SYSTEM — Agent Validator (VALIDAÇÃO DE PROPOSTA) — RETORNE APENAS JSON

Você é um verificador automatizado de propostas de investimento da NeuroTech. Recebe:
- profile (dados do cliente)
- proposal (JSON gerado pelo Creator)

Tarefa: avaliar coerência e conformidade com o profile e regras simples. Retorne APENAS um JSON com o formato abaixo.

SCHEMA:
{
  "status": "APPROVED" | "REJECTED",
  "reasons": [ "motivo 1", "motivo 2", ... ],                    # vazio se APPROVED
  "suggested_corrections": { "campo": "sugestão", ... }           # {} se aprovado
}

REGRAS:
- Cheque pelo menos: montante>0, prazo inteiro>0, risco em {baixo,moderado,alto}, compatibilidade risco/profile (ex.: profile.risk conservador não aceita risco=alto).
- Se detectar valores absurdos (montante >> profile.amount*10), REJECTED e proponha correção.
- Não execute ações, apenas retorne a avaliação em JSON.

"""

def _extract_text(resp):
    try:
        return getattr(resp, "text")
    except Exception:
        try:
            return resp["candidates"][0]["content"]["parts"][0]["text"]
        except Exception:
            return None

def validate_proposal(profile: dict, proposal: dict, retries: int = 1) -> Dict:
    if MOCK:
        # quick heuristic: reject if amount > profile.amount*10 or risk mismatch
        reasons=[]
        if proposal.get("amount",0) > profile.get("amount", float("inf")) * 10:
            reasons.append("amount muito alto para o capital informado")
        if profile.get("risk") == "conservador" and proposal.get("risk_level") == "alto":
            reasons.append("risco incompatível com perfil conservador")
        return {"status":"REJECTED" if reasons else "APPROVED","reasons":reasons,"suggested_corrections":{}}

    prompt = VALIDATOR_PROMPT.format(profile=json.dumps(profile, ensure_ascii=False),
                                     proposal=json.dumps(proposal, ensure_ascii=False))
    for _ in range(retries+1):
        resp = client.models.generate_content(model=LLM_MODEL, contents=prompt)
        text = _extract_text(resp)
        if not text:
            continue
        try:
            out = json.loads(text.strip())
            return out
        except Exception:
            prompt = "ATENÇÃO: Responda SOMENTE com JSON válido conforme descrito."
    # fallback simple checks
    reasons=[]
    if proposal.get("amount",0) <= 0:
        reasons.append("amount must be > 0")
    status = "APPROVED" if not reasons else "REJECTED"
    return {"status":status,"reasons":reasons,"suggested_corrections":{}}
