## ==============================================================================
-- PROJETO: Credito Analytics (Sicredi - Itabuna, Ilhéus e Jequié)
-- ARQUIVO: src/consultas_indicadores.sql
-- OBJETIVO: Demonstrar a extração dos indicadores gerenciais via SQL,
--           refletindo as regras de negócio implementadas no notebook Python.
-- TABELA BASE: base_consolidada_sicredi (gerada em data/processed/)
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- 1. TAXA DE APROVAÇÃO POR AGÊNCIA
-- Calcula o total de propostas, aprovadas, reprovadas/pendentes e o % de aprovação
------------------------------------------------------------------------------
SELECT
    agencia,
    COUNT(*) AS total_propostas,
    SUM(CASE WHEN UPPER(status) = 'APROVADA' THEN 1 ELSE 0 END) AS qtd_aprovadas,
    SUM(CASE WHEN UPPER(status) = 'REPROVADA' THEN 1 ELSE 0 END) AS qtd_reprovadas,
    ROUND(
        100.0 * SUM(CASE WHEN UPPER(status) = 'APROVADA' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0),
        2
    ) AS taxa_aprovacao_pct
FROM base_consolidada_sicredi
GROUP BY agencia
ORDER BY taxa_aprovacao_pct DESC;


-- ------------------------------------------------------------------------------
-- 2. VOLUME SOLICITADO POR AGÊNCIA E LINHA DE CRÉDITO
-- Mostra a distribuição financeira da carteira entre as cooperativas
-- ------------------------------------------------------------------------------
SELECT
    agencia,
    linha_credito,
    COUNT(*) AS qtd_propostas,
    ROUND(SUM(valor_solicitado), 2) AS valor_total_solicitado,
    ROUND(AVG(valor_solicitado), 2) AS ticket_medio
FROM base_consolidada_sicredi
GROUP BY agencia, linha_credito
ORDER BY agencia ASC, valor_total_solicitado DESC;


-- ------------------------------------------------------------------------------
-- 3. TEMPO MÉDIO DE DECISÃO POR LINHA DE CRÉDITO
-- Avalia o SLA (em dias) considerando apenas propostas já finalizadas
-- ------------------------------------------------------------------------------
SELECT
    linha_credito,
    COUNT(*) AS total_finalizadas,
    ROUND(AVG(dias_em_analise), 1) AS tempo_medio_dias,
    MIN(dias_em_analise) AS menor_tempo_dias,
    MAX(dias_em_analise) AS maior_tempo_dias
FROM base_consolidada_sicredi
WHERE UPPER(status) IN ('APROVADA', 'REPROVADA')
  AND dias_em_analise IS NOT NULL
GROUP BY linha_credito
ORDER BY tempo_medio_dias DESC;


-- ------------------------------------------------------------------------------
-- 4. PROPOSTAS PARADAS (> 5 DIAS EM ANÁLISE) POR GERENTE / AGÊNCIA
-- Base para o disparo de alertas aos gerentes e integração com o Notion
-- ------------------------------------------------------------------------------
SELECT
    codigo_associado,
    agencia,
    git
    gerente,
    linha_credito,
    ROUND(valor_solicitado, 2) AS valor_solicitado,
    dias_em_analise AS dias_parado,
    status
FROM base_consolidada_sicredi
WHERE UPPER(status) IN ('EM ANÁLISE', 'EM ANALISE', 'PENDENTE', 'AGUARDANDO')
  AND dias_em_analise > 5
ORDER BY dias_em_analise DESC, valor_solicitado DESC;


-- ------------------------------------------------------------------------------
-- 5. RESUMO DE GARGALOS POR GERENTE (VISÃO EXECUTIVA)
-- Identifica rapidamente quais gerentes concentram maior volume parado
-- ------------------------------------------------------------------------------
SELECT
    gerente,
    agencia,
    COUNT(*) AS qtd_propostas_paradas,
    ROUND(SUM(valor_solicitado), 2) AS valor_total_retido
FROM base_consolidada_sicredi
WHERE UPPER(status) IN ('EM ANÁLISE', 'EM ANALISE', 'PENDENTE', 'AGUARDANDO')
  AND dias_em_analise > 5
GROUP BY gerente, agencia
ORDER BY qtd_propostas_paradas DESC, valor_total_retido DESC;