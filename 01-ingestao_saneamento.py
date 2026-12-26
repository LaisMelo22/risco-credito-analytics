import numpy as np
import pandas as pd

np.random.seed(42)
def gerar_base(n=5000):
    finalidades = ["Consignado", "Emprestimo Pessoal", "Veiculos", "Educacao", "Reforma"]

    df = pd.DataFrame({
        "id_contrato": np.arange(1, n + 1),
        "idade": np.random.randint(18, 72, size=n),
        "renda_mensal": np.round(np.random.lognormal(mean=8.2, sigma=0.6, size=n), 2),
        "tempo_emprego_anos": np.round(np.random.exponential(scale=5, size=n), 1),
        "finalidade_credito": np.random.choice(finalidades, size=n, p=[0.28, 0.25, 0.22, 0.13, 0.12]),
        "valor_emprestimo": np.round(np.random.uniform(1500, 45000, size=n), 2),
        "taxa_juros_mensal": np.round(np.random.uniform(1.4, 7.8, size=n), 2),
    })

    comprometimento = df["valor_emprestimo"] / (df["renda_mensal"] * 12)
    prob = np.clip(0.04 + 0.35 * comprometimento + 0.015 * (df["taxa_juros_mensal"] - 2), 0.02, 0.65)
    df["status_inadimplencia"] = np.random.binomial(1, prob)

    # simula problemas da base bruta
    df.loc[np.random.choice(df.index, int(n * 0.06), replace=False), "tempo_emprego_anos"] = np.nan
    df.loc[np.random.choice(df.index, int(n * 0.04), replace=False), "taxa_juros_mensal"] = np.nan

    df.loc[np.random.choice(df.index, 12, replace=False), "idade"] = np.random.choice([125, 134, 140, 999], 12)
    df.loc[np.random.choice(df.index, 15, replace=False), "renda_mensal"] = np.random.uniform(180000, 650000, 15).round(2)

    return pd.concat([df, df.sample(50, random_state=42)], ignore_index=True)


def limpar_base(df_bruto):
    df = df_bruto.drop_duplicates().reset_index(drop=True)

    df["flag_outlier_idade"] = ((df["idade"] < 18) | (df["idade"] > 90)).astype(int)

    q1, q3 = df["renda_mensal"].quantile([0.25, 0.75])
    limite_sup = q3 + 1.5 * (q3 - q1)
    df["flag_outlier_renda"] = (df["renda_mensal"] > limite_sup).astype(int)

    df["tempo_emprego_nulo_orig"] = df["tempo_emprego_anos"].isna().astype(int)
    df["taxa_juros_nula_orig"] = df["taxa_juros_mensal"].isna().astype(int)

    medianas = df.groupby("finalidade_credito")[["tempo_emprego_anos", "taxa_juros_mensal"]].transform("median")
    df[["tempo_emprego_anos", "taxa_juros_mensal"]] = df[["tempo_emprego_anos", "taxa_juros_mensal"]].fillna(medianas)

    return df


if __name__ == "__main__":
    raw = gerar_base()
    raw.to_csv("credito_bruto.csv", index=False)

    clean = limpar_base(raw)
    clean.to_csv("credito_tratado.csv", index=False)

    duplicatas = raw.duplicated().sum()
    nulos_restantes = clean.isna().sum().sum()
    out_idade = clean["flag_outlier_idade"].sum()
    out_renda = clean["flag_outlier_renda"].sum()

    print("\nResumo do saneamento")
    print(f"  Registros brutos : {len(raw):,} ({duplicatas} duplicados removidos)".replace(",", "."))
    print(f"  Registros finais : {len(clean):,} ({nulos_restantes} nulos restantes)".replace(",", "."))
    print(f"  Outliers (flag)  : {out_idade} idade | {out_renda} renda")
    print("  Arquivos salvos  : credito_bruto.csv, credito_tratado.csv\n")