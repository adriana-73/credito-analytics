# Consolidação de Propostas de Crédito — Sicredi Vale do Cacau

Solução em Python e Pandas para automatizar a consolidação de propostas de crédito das agências *Itabuna*, *Ilhéus* e *Jequié*, auditar CEPs e áreas de atuação, calcular indicadores executivos, monitorar SLAs em dias úteis e gerar alertas para propostas paradas.

---

## Sumário
- [1. Contexto e Problema](#1-contexto-e-problema)

- [2. Estrutura do Repositório](#2-estrutura-do-repositório)

- [3. Como Executar](#3-como-executar)

- [4. Auditoria de Qualidade e Reconciliação](#4-auditoria-de-qualidade-e-reconciliação)

- [5. Indicadores da Diretoria](#5-indicadores-da-diretoria)

- [6. Principais Decisões e Regras de Negócio](#6-principais-decisões-e-regras-de-negócio)

- [7. Alertas, Bônus de Feriados e Integração BPM](#7-alertas-bônus-de-feriados-e-integração-bpm)

- [8. Integração com API REST (Notion) e SQL](#8-integração-com-api-rest-notion-e-sql)

- [9. Próximos Passos / Melhorias Futuras](#8-próximos-passos--melhorias-futuras)

---

## 1. Contexto e Problema
Toda segunda-feira, a consolidação manual das propostas de crédito entre as três agências gera atrasos no retorno aos associados, risco de inconsistências/duplicidades e retrabalho operacional, além de exigir conformidade com auditoria interna sobre CEPs e áreas de atuação da cooperativa.

---

## 2. Estrutura do Repositório

<pre>
credito-analytics/
├── Dados/
├── data/
│   ├── processed/
│   └── raw/
├── docs/
│   ├── painel_indicadores_parte4.png
│   └── trecho_readme.md
├── notebooks/
│   ├── output/
│   │   ├── base_consolidada_sicredi.csv
│   │   ├── execucao_log.txt
│   │   ├── ind_propostas_paradas.csv
│   │   ├── ind_solicitado_agencia_linha.csv
│   │   ├── ind_taxa_aprovacao_agencia.csv
│   │   ├── ind_tempo_decisao_linha.csv
│   │   ├── indicadores_diretoria.xlsx
│   │   ├── mensagens_alerta_gerentes.csv
│   │   └── mensagens_alerta_gerentes.txt
│   └── analise_sicredi.ipynb
├── reports/
├── src/
│   ├── consultas_indicadores.sql
│   └── integracao_notion.py
├── .gitignore
├── README.md
└── requirements.txt
</pre>

## 3. Como Executar

1. Instale as dependências especificadas em requirements.txt (pandas, numpy, requests, openpyxl, matplotlib).
2. Mantenha os CSVs brutos das agências em data/raw/.
3. Abra notebooks/analise_sicredi.ipynb no VS Code / Jupyter e execute as células em sequência (ou clique em Executar Tudo).

4. Confira os artefatos gerados:
   * Base processada: data/processed/base_consolidada_sicredi.csv
   * Indicadores e gráficos: reports/indicadores_diretoria.xlsx, reports/painel_indicadores_parte4.png e CSVs ind_*.csv
   * Alertas e auditoria: reports/mensagens_alerta_gerentes.txt, reports/mensagens_alerta_gerentes.csv e reports/execucao_log.txt

## 4. Auditoria de Qualidade e Reconciliação

* Volumetria: 145 linhas brutas → 143 após limpeza/deduplicação inicial (Ilhéus: 45, Itabuna: 60, Jequié: 38) → 141 registros na base consolidada/log (Novas: 0 | Atualizadas: 141).
* Pendências de data: 29 propostas sem data_decisao (12 em Ilhéus, 11 em Itabuna e 6 em Jequié).
* CEPs e área de atuação: 17 ocorrências de CEP (14 não encontrados no ViaCEP + 3 inválidos/nulos, resultando em municipio = 'Não informado').


| Classificação de CEP / Área | Quantidade |
| :--- | :---: |

| CEP inválido | 126 |
| Fora da área de atuação | 14 |
| CEP vazio | 3 |

## 5. Indicadores da Diretoria

### Taxa de aprovação por agência
| Agência | Aprovadas | Recusadas | Taxa de aprovação |
| :--- | :---: | :---: | :---: |
| Ilhéus | 24 | 9 | 72,73% (72,7% no painel) |
| Itabuna | 34 | 15 | 69,39% |
| Jequié | 25 | 7 | 78,12% |


### Tempo médio de decisão por linha de crédito (dias corridos)
| Linha de crédito | Propostas decididas | Tempo médio (dias corridos) |
| :--- | :---: | :---: |
| Microcrédito | 20 | 41,40 |
| Capital de giro | 23 | 24,43 |
| Custeio agrícola | 21 | 11,33 |
| Financiamento de veículos | 17 | 10,82 |
| Crédito pessoal | 33 | 2,79 |

**Painel Executivo**
<img src="./docs/painel_indicadores_parte4.png" alt="Painel Executivo" width="100%" />


## 6. Principais Decisões e Regras de Negócio 
* Padronização de colunas e textos: remoção de espaços extras, normalização de caixa e mapeamento de domínios antes de agregações.
* Duplicidades e valores nulos: identificação e tratamento de registros duplicados e campos ausentes com registro de auditoria antes das análises.
* Datas e dias úteis: conversão de datas para formato temporal e cálculo de dias úteis em aberto (np.busday_count) considerando a data de referência 11/12/2026.
* Propostas paradas: filtro de propostas em aberto/pendentes com mais de 5 dias úteis em aberto, ordenadas por gerente e tempo de espera para priorização.
* Auditoria de CEP e área de atuação: validação de CEPs e classificação em relação à área de atuação da cooperativa para apoiar a conformidade.

## 7. Alertas, Bônus de Feriados e Integração BPM
* Alertas ativos: 22 propostas paradas (> 5 dias úteis em 11/12/2026), consolidadas em reports/mensagens_alerta_gerentes.txt e reports/mensagens_alerta_gerentes.csv.
* Bônus de dias úteis: calendário de 9 feriados nacionais de 2026 aplicado no cálculo (dias_uteis_com_feriados) e registrado em reports/execucao_log.txt.
* Integração BPM: temporizador de SLA na etapa Em análise, com aviso preventivo em D+3 dias úteis, escalonamento ao gerente em D+5 dias úteis e pausa formal apenas em pendência documental registrada.

## 8. Integração com API REST (Notion) e SQL

*Kanban no Notion:* [Abrir painel](https://app.notion.com/p/43e4d27e391e8035bc91f2997a80560f?v=43f4d27e391e8035b925000cd22fa9e3&source=copy_link)

* Automação via API REST (src/integracao_notion.py): script em Python que lê notebooks/output/ind_propostas_paradas.csv (separado por ;) e consome a API REST do Notion (POST /v1/pages) para criar automaticamente cards em um Kanban de acompanhamento para os gerentes, resolvendo dinamicamente o mapeamento das propriedades do database.
Marcador Boas práticas aplicadas: autenticação via Bearer Token em variáveis de ambiente (NOTION_TOKEN e NOTION_DATABASE_ID), timeout nas requisições, tratamento de erros HTTP e separação de credenciais fora do código.
Marcador Consultas em SQL (src/consultas_indicadores.sql): queries equivalentes aos indicadores do notebook sobre a base base_consolidada_sicredi — taxa de aprovação por agência (GROUP BY, CASE WHEN,  NULLIF), volume e ticket médio (SUM, AVG), tempo médio de decisão/SLA (MIN, MAX, AVG) e resumo de propostas paradas por gerente.

## Evidências de Execução

![Consolidação em Python](docs/execucao_notebook.png)

![Envio via API REST (Notion)](docs/execucao_notion_terminal.png)

![Kanban atualizado no Notion](docs/notion_kanban_preenchido.png)

![Painel de indicadores](docs/painel_indicadores_parte4.png)


## 9. Próximos Passos / Melhorias Futuras 
* Incluir feriados municipais e estaduais adicionais da Bahia no cálculo de dias úteis (complementando os 9 feriados nacionais já aplicados).
* Adicionar cache local para consultas de CEP (ex.: ViaCEP) a fim de deixar a execução mais rápida e resiliente a quedas de rede.
* Integrar o envio automático das mensagens de alerta por e-mail ou mensageria interna após revisão da coordenação.
* Criar testes automatizados para validar novas remessas de CSVs antes da geração dos indicadores.
