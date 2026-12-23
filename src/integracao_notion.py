import os
import sys
import pandas as pd
import requests

# ==============================================================================
# CONFIGURAÇÕES E CREDENCIAIS (via Variáveis de Ambiente para segurança)
# ==============================================================================
# No terminal PowerShell, antes de rodar o script, defina:
# $env:NOTION_TOKEN = "seu_token_secreto_aqui"
# $env:NOTION_DATABASE_ID = "id_da_sua_tabela_no_notion"

NOTION_TOKEN = os.getenv("NOTION_TOKEN")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID")

# Caminho do CSV gerado pelo seu notebook
CSV_PATH = os.path.join("notebooks", "output", "ind_propostas_paradas.csv")

# Endpoints oficiais da API REST do Notion
NOTION_URL = "https://api.notion.com/v1/pages"
HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28",
}


def obter_nome_propriedade(props_api: list[str], termo: str, padrao: str) -> str:
    """Encontra o nome exato da coluna no Notion evitando erro de encoding/acento."""
    for nome in props_api:
        if termo.lower() in nome.lower():
            return nome
    return padrao


def criar_card_notion(proposta: dict, mapa_props: dict) -> bool:
    """
    Envia uma proposta parada para o banco de dados do Notion via POST.
    """
    id_proposta = str(proposta.get("id_proposta", "Proposta Sem ID")).strip()
    agencia = str(proposta.get("agencia", "Não informada")).strip()
    linha_credito = str(proposta.get("linha", "Não informada")).strip()
    status = str(proposta.get("status", "Aguardando Análise")).strip()
    dias_parado = proposta.get("dias_uteis_em_aberto", 0)
    valor = proposta.get("valor_solicitado", 0.0)

    payload = {
        "parent": {"database_id": NOTION_DATABASE_ID},
        "properties": {
            mapa_props["proposta"]: {
                "title": [{"text": {"content": f"#{id_proposta} - {agencia}"}}]
            },
            mapa_props["status"]: {"select": {"name": status}},
            mapa_props["agencia"]: {"select": {"name": agencia}},
            mapa_props["linha"]: {
                "rich_text": [{"text": {"content": linha_credito}}]
            },
            mapa_props["dias"]: {
                "number": float(dias_parado) if pd.notna(dias_parado) else 0
            },
            mapa_props["valor"]: {
                "number": float(valor) if pd.notna(valor) else 0.0
            },
        },
    }

    try:
        response = requests.post(NOTION_URL, headers=HEADERS, json=payload, timeout=15)
        if response.status_code == 200:
            print(f"  [OK] Card criado no Notion: #{id_proposta} ({agencia} - {linha_credito})")
            return True
        else:
            print(
                f"  [ERRO] Falha ao criar #{id_proposta} "
                f"(HTTP {response.status_code}): {response.text}"
            )
            return False
    except requests.exceptions.RequestException as e:
        print(f"  [EXCEÇÃO] Erro de conexão ao enviar #{id_proposta}: {e}")
        return False


def main():
    print("=== INICIANDO INTEGRAÇÃO: CSV -> NOTION API REST ===")

    if not NOTION_TOKEN or not NOTION_DATABASE_ID:
        print(
            "\n[AVISO] Credenciais não encontradas nas variáveis de ambiente.\n"
            "Defina no PowerShell antes de executar:\n"
            '  $env:NOTION_TOKEN="seu_token_aqui"\n'
            '  $env:NOTION_DATABASE_ID="seu_database_id_aqui"\n'
        )
        sys.exit(1)

    if not os.path.exists(CSV_PATH):
        print(f"\n[ERRO] Arquivo não encontrado: {CSV_PATH}")
        sys.exit(1)

    # Lê o CSV com o separador correto (';')
    try:
        df = pd.read_csv(CSV_PATH, sep=";")
    except Exception as e:
        print(f"\n[ERRO] Falha ao ler o CSV: {e}")
        sys.exit(1)

    # Busca os nomes exatos das colunas diretamente na API do Notion
    db_url = f"https://api.notion.com/v1/databases/{NOTION_DATABASE_ID}"
    res_db = requests.get(db_url, headers=HEADERS, timeout=15)
    if res_db.status_code != 200:
        print(f"\n[ERRO] Não foi possível acessar o database no Notion: {res_db.text}")
        sys.exit(1)

    props_api = list(res_db.json().get("properties", {}).keys())
    mapa_props = {
        "proposta": obter_nome_propriedade(props_api, "Proposta", "Proposta"),
        "status": obter_nome_propriedade(props_api, "Status", "Status"),
        "agencia": obter_nome_propriedade(props_api, "Ag", "Agência"),
        "linha": obter_nome_propriedade(props_api, "Linha", "Linha de Crédito"),
        "dias": obter_nome_propriedade(props_api, "Dias", "Dias Parado"),
        "valor": obter_nome_propriedade(props_api, "Valor", "Valor Solicitado"),
    }

    print(f"Total de propostas lidas no CSV: {len(df)}\n")

    sucessos = 0
    for _, linha in df.iterrows():
        if criar_card_notion(linha.to_dict(), mapa_props):
            sucessos += 1

    print(f"\n=== FINALIZADO: {sucessos}/{len(df)} cards enviados com sucesso ===")


if __name__ == "_main_":
       main()