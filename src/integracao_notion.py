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

# Endpoint oficial da API REST do Notion para criar páginas (linhas/cards)
NOTION_URL = "https://api.notion.com/v1/pages"
HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28",
}


def criar_card_notion(proposta: dict) -> bool:
    """
    Envia uma proposta parada para o banco de dados do Notion via POST.
    Ajuste os nomes das propriedades abaixo caso use nomes diferentes no Notion.
    """
    # Monta o título do card (ex: ID da proposta ou nome do associado)
    # Tenta pegar algumas variações comuns de nome de coluna do CSV
    id_proposta = str(
        proposta.get("id_proposta")
        or proposta.get("codigo_associado")
        or "Proposta Sem ID"
    )
    agencia = str(proposta.get("agencia", "Não informada"))
    linha_credito = str(proposta.get("linha_credito", "Não informada"))
    dias_parado = proposta.get("dias_parado", proposta.get("dias_em_analise", 0))
    valor = proposta.get("valor_solicitado", 0.0)

    payload = {
        "parent": {"database_id": NOTION_DATABASE_ID},
        "properties": {
            # Propriedade do tipo Title (obrigatória no Notion)
            "Proposta": {
                "title": [{"text": {"content": f"#{id_proposta} - {agencia}"}}]
            },
            # Propriedade do tipo Select (ótimo para agrupar no Kanban)
            "Status": {"select": {"name": "Aguardando Análise"}},
            # Propriedade do tipo Select
            "Agência": {"select": {"name": agencia}},
            # Propriedade do tipo Rich Text
            "Linha de Crédito": {
                "rich_text": [{"text": {"content": linha_credito}}]
            },
            # Propriedade do tipo Number
            "Dias Parado": {"number": float(dias_parado) if pd.notna(dias_parado) else 0},
            # Propriedade do tipo Number
            "Valor Solicitado": {"number": float(valor) if pd.notna(valor) else 0.0},
        },
    }

    try:
        response = requests.post(NOTION_URL, headers=HEADERS, json=payload, timeout=15)
        if response.status_code == 200:
            print(f"  [OK] Card criado no Notion: #{id_proposta} ({agencia})")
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

    # 1. Validação das credenciais
    if not NOTION_TOKEN or not NOTION_DATABASE_ID:
        print(
            "\n[AVISO] Credenciais não encontradas nas variáveis de ambiente.\n"
            "Defina no PowerShell antes de executar:\n"
            '  $env:NOTION_TOKEN="seu_token_aqui"\n'
            '  $env:NOTION_DATABASE_ID="seu_database_id_aqui"\n'
        )
        sys.exit(1)

    # 2. Leitura do CSV
    if not os.path.exists(CSV_PATH):
        print(f"\n[ERRO] Arquivo não encontrado: {CSV_PATH}")
        sys.exit(1)

    try:
        df = pd.read_csv(CSV_PATH)
    except Exception as e:
        print(f"\n[ERRO] Falha ao ler o CSV: {e}")
        sys.exit(1)

    print(f"Total de propostas lidas no CSV: {len(df)}\n")

    # 3. Envio para o Notion
    sucessos = 0
    for _, linha in df.iterrows():
        if criar_card_notion(linha.to_dict()):
            sucessos += 1

    print(f"\n=== FINALIZADO: {sucessos}/{len(df)} cards enviados com sucesso ===")


if __name__ == "_main_":
    main()