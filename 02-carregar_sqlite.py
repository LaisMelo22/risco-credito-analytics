import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = "risco_credito.db"
CSV_TRATADO = "credito_tratado.csv"
SQL_VIEW = "02-camada_analitica_risco.sql"


def fmt_brl(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


df = pd.read_csv(CSV_TRATADO)
sql_script = Path(SQL_VIEW).read_text(encoding="utf-8")

with sqlite3.connect(DB_PATH) as conn:
    df.to_sql("credito_tratado", conn, if_exists="replace", index=False)
    conn.executescript(sql_script)

    q_comprometimento = """
        SELECT
            faixa_comprometimento AS "Faixa de Comprometimento",
            COUNT(*) AS "Contratos",
            ROUND(AVG(flag_inadimplencia) * 100.0, 2) AS default_rate_pct,
            ROUND(AVG(valor_emprestimo), 2) AS ticket_medio
        FROM vw_dm_risco_credito
        WHERE flag_registro_tipico = 1
        GROUP BY faixa_comprometimento
        ORDER BY default_rate_pct DESC
    """

    q_finalidade = """
        SELECT
            finalidade_credito AS "Finalidade",
            COUNT(*) AS "Contratos",
            ROUND(SUM(valor_emprestimo), 2) AS exposicao_total,
            ROUND(AVG(valor_emprestimo), 2) AS ticket_medio,
            ROUND(AVG(flag_inadimplencia) * 100.0, 2) AS default_rate_pct
        FROM vw_dm_risco_credito
        WHERE flag_registro_tipico = 1
        GROUP BY finalidade_credito
        ORDER BY exposicao_total DESC
    """

    df_comp = pd.read_sql_query(q_comprometimento, conn)
    df_comp["Inadimplência"] = df_comp.pop("default_rate_pct").map(lambda x: f"{x:.2f}%")
    df_comp["Ticket Médio"] = df_comp.pop("ticket_medio").map(fmt_brl)

    df_fin = pd.read_sql_query(q_finalidade, conn)
    df_fin["Exposição Total"] = df_fin.pop("exposicao_total").map(fmt_brl)
    df_fin["Ticket Médio"] = df_fin.pop("ticket_medio").map(fmt_brl)
    df_fin["Inadimplência"] = df_fin.pop("default_rate_pct").map(lambda x: f"{x:.2f}%")

    dm = pd.read_sql_query("SELECT * FROM vw_dm_risco_credito", conn)
    dm.to_csv("dm_risco_credito.csv", index=False)

print(f"\nBanco atualizado: {DB_PATH} (view vw_dm_risco_credito)")

print("\nInadimplência por comprometimento de renda:")
print(df_comp.to_string(index=False))

print("\nExposição e risco por finalidade:")
print(df_fin.to_string(index=False))

print(f"\nArquivo exportado: dm_risco_credito.csv ({len(dm):,} registros)\n".replace(",", "."))