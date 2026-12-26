DROP VIEW IF EXISTS vw_dm_risco_credito;
CREATE VIEW vw_dm_risco_credito AS
WITH base_calculada AS (
    SELECT
        id_contrato,
        idade,
        renda_mensal,
        (renda_mensal * 12.0) AS renda_anual,
        tempo_emprego_anos,
        finalidade_credito,
        valor_emprestimo,
        taxa_juros_mensal,
        status_inadimplencia,
        -- calculo do comprometimento de renda anual
        ROUND(
            CAST(valor_emprestimo AS FLOAT) / NULLIF(renda_mensal * 12.0, 0),
            4
        ) AS pct_comprometimento_renda,
        flag_outlier_idade,
        flag_outlier_renda,
        tempo_emprego_nulo_orig,
        taxa_juros_nula_orig
    FROM credito_tratado
)

SELECT
    id_contrato,
    idade,
    renda_mensal,
    renda_anual,
    tempo_emprego_anos,
    finalidade_credito,
    valor_emprestimo,
    taxa_juros_mensal,
    pct_comprometimento_renda,

    -- 1. faixa etária (CASE WHEN)
    CASE
        WHEN flag_outlier_idade = 1 THEN 'Outlier / Revisao'
        WHEN idade BETWEEN 18 AND 25 THEN '18-25 anos'
        WHEN idade BETWEEN 26 AND 35 THEN '26-35 anos'
        WHEN idade BETWEEN 36 AND 45 THEN '36-45 anos'
        WHEN idade BETWEEN 46 AND 60 THEN '46-60 anos'
        ELSE '60+ anos'
    END AS faixa_etaria,

    -- 2. faixa de renda mensal (CASE WHEN)
    CASE
        WHEN flag_outlier_renda = 1 THEN 'Outlier / Alta Renda'
        WHEN renda_mensal < 2000 THEN 'Ate R$ 2.000'
        WHEN renda_mensal >= 2000 AND renda_mensal < 5000 THEN 'R$ 2.000 - R$ 4.999'
        WHEN renda_mensal >= 5000 AND renda_mensal < 10000 THEN 'R$ 5.000 - R$ 9.999'
        ELSE 'Acima de R$ 10.000'
    END AS faixa_renda,

    -- 3. faixa de comprometimento de renda 
    CASE
        WHEN pct_comprometimento_renda < 0.10 THEN 'Baixo (< 10%)'
        WHEN pct_comprometimento_renda >= 0.10 AND pct_comprometimento_renda < 0.25 THEN 'Moderado (10% - 25%)'
        WHEN pct_comprometimento_renda >= 0.25 AND pct_comprometimento_renda < 0.40 THEN 'Alto (25% - 40%)'
        ELSE 'Critico (>= 40%)'
    END AS faixa_comprometimento,

    -- 4. flag de Inadimplência explícita 
    status_inadimplencia AS flag_inadimplencia,
    CASE
        WHEN status_inadimplencia = 1 THEN 'Inadimplente (Default)'
        ELSE 'Adimplente'
    END AS status_contrato_desc,

    -- 5. indicador de qualidade 
    CASE
        WHEN flag_outlier_idade = 0 AND flag_outlier_renda = 0 THEN 1
        ELSE 0
    END AS flag_registro_tipico,

    -- metadados de auditoria
    flag_outlier_idade,
    flag_outlier_renda,
    tempo_emprego_nulo_orig,
    taxa_juros_nula_orig

FROM base_calculada;