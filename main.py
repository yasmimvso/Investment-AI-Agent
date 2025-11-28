import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, conint, confloat
from typing import Literal, List, Dict, Optional
from chat.agents.agent_creator import generate_proposal
from chat.agents.agent_validator import validate_proposal
from chat.agents.agent_proposal import run_chat_proposal

app = FastAPI(
    title="Investment AI Agents",
    description="API Multi-Agente para Consultoria de Investimentos",
    version="1.0.0"
)

## permissões (locais)
## modifique conforme necessidade

origins = [
    "http://localhost",
    "http://localhost:8000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Schema do Perfil do Usuário (esquema local, no entanto seria necessário coletar de informações de acesso ao sistema)
class UserProfile(BaseModel):
    nome: str
    idade: Optional[int] = None
    objetivo: str
    montante: float
    risco: Literal["baixo", "moderado", "alto", "conservador", "arrojado"]

# Schema da Proposta 
class ProposalSchema(BaseModel):
    instrument: Literal["CDB","LCI","LCA","TESOURO","FII","AÇÕES","CRYPTO"] = Field(..., alias="investimento") 
    amount: confloat(gt=0) = Field(..., alias="montante")
    currency: str = "BRL"
    tenor_months: conint(gt=0) = Field(..., alias="prazo")
    expected_return: str = Field(..., alias="retorno_esperado")
    risk_level: str = Field(..., alias="risco") 
    justification: str = Field(..., max_length=400, alias="justificativa")

    class Config:
        populate_by_name = True

# Request para Criar Proposta
class CreatorRequest(BaseModel):
    user_id: str
    profile: UserProfile

class ValidatorRequest(BaseModel):
    user_id: str
    profile: UserProfile
    proposal: Dict 

class ChatRequest(BaseModel):
    user_id: str
    message: str
    history: List[Dict[str, str]] = [] # Lista de mensagens anteriores

# -- endpoints ---

@app.get("/")
def health_check():
    return {"status": "online", "system": "Investment API"}

@app.post("/agent/propose")
def propose(req: CreatorRequest):
  
    try:
        proposal_dict, raw_text = generate_proposal(req.profile.model_dump())
        return {
            "status": "success", 
            "proposal": proposal_dict,
            "raw_response": raw_text
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agent/validate")
def validate(req: ValidatorRequest):
    """Agente Validador: ecebe Perfil + proposta, devolve aprovação/rejeição."""
    try:
        # dicionários para a função do agente
        validation_result = validate_proposal(req.profile.model_dump(), req.proposal)
        return {"validation": validation_result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agent/chat")
def chat_general(req: ChatRequest):
    """Agente de Chat: Conversa livre com histórico."""
    try:
        response_text = run_chat_proposal(req.history, req.message)
        return {
            "user_id": req.user_id,
            "response": response_text
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    # roda o servidor diretamente (teste local)
    uvicorn.run(app, host="0.0.0.0", port=8000)