import requests
import json


BASE_URL = "http://localhost:8000"


### Utilziação total de LLM para geração de arquivo de simulação/teste

def print_step(title):
    print(f"\n{'='*50}")
    print(f"TESTE: {title}")
    print(f"{'='*50}")

def run_simulation():
    # 1. Teste de Health Check
    print_step("Verificando API")
    try:
        resp = requests.get(f"{BASE_URL}/")
        print(f"Status API: {resp.json()}")
    except requests.exceptions.ConnectionError:
        print("❌ ERRO: A API não está rodando! Rode 'python main.py' em outro terminal.")
        return

    # Dados do Cliente Fictício
    user_id = "user_123"
    perfil_cliente = {
        "nome": "Dona Maria",
        "idade": 65,
        "objetivo": "preservação de capital",
        "montante": 50000.00,
        "risco": "conservador"
    }

    # 2. Teste do Chat (Conversa Inicial)
    print_step("1. Agente Chat (Conversa)")
    chat_payload = {
        "user_id": user_id,
        "message": "Olá, sou a Maria. Como vocês tratam a segurança dos meus dados?",
        "history": []
    }
    resp_chat = requests.post(f"{BASE_URL}/agent/chat", json=chat_payload)
    if resp_chat.status_code == 200:
        print(f"🤖 NeuroTech: {resp_chat.json()['response']}")
    else:
        print(f"❌ Erro: {resp_chat.text}")

    # 3. Teste do Criador (Gerar Proposta)
    print_step("2. Agente Creator (Gerar Proposta)")
    creator_payload = {
        "user_id": user_id,
        "profile": perfil_cliente
    }
    
    # Variável para guardar a proposta gerada para usar depois
    proposta_gerada = {} 

    resp_creator = requests.post(f"{BASE_URL}/agent/propose", json=creator_payload)
    if resp_creator.status_code == 200:
        data = resp_creator.json()
        proposta_gerada = data['proposal']
        print("✅ Proposta Gerada:")
        print(json.dumps(proposta_gerada, indent=2, ensure_ascii=False))
    else:
        print(f"❌ Erro: {resp_creator.text}")
        return # Para o teste se falhar aqui

    # 4. Teste do Validador (Validar a proposta gerada)
    print_step("3. Agente Validator (Validar Proposta)")
    
    # Vamos simular que o usuário achou a proposta ok, mas quer validar
    validator_payload = {
        "user_id": user_id,
        "profile": perfil_cliente,
        "proposal": proposta_gerada
    }

    resp_validator = requests.post(f"{BASE_URL}/agent/validate", json=validator_payload)
    if resp_validator.status_code == 200:
        validation = resp_validator.json()['validation']
        print("✅ Resultado da Validação:")
        print(f"Status: {validation.get('status')}")
        if validation.get('reasons'):
            print(f"Motivos: {validation.get('reasons')}")
    else:
        print(f"❌ Erro: {resp_validator.text}")

if __name__ == "__main__":
    run_simulation()