from pathlib import Path
import re
import unicodedata

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = BASE_DIR / "dados" / "data.csv"
OUTPUT_DIR = BASE_DIR / "resultados" / "analise_5_3"

Q3_ORDER = ["Avançado.", "Intermediário.", "Básico.", "Iniciante."]
Q5_ORDER = ["Mais de 4 anos.", "De 1 a 4 anos.", "Menos de 1 ano.", "Não tenho experiência."]
Q15_GROUPS = ["Frequentemente / Sempre", "Às vezes", "Raramente / Nunca"]
Q15_MAP = {
    "Frequentemente.": Q15_GROUPS[0],
    "Sempre.": Q15_GROUPS[0],
    "Às vezes.": Q15_GROUPS[1],
    "Raramente.": Q15_GROUPS[2],
    "Nunca.": Q15_GROUPS[2],
}
COLORS = ["#1f4e78", "#4472c4", "#8faadc", "#d9e1f2"]


def locate_column(df, number):
    pattern = re.compile(rf"^\s*{number}\s*[\).\-:]")
    matches = [column for column in df.columns if pattern.match(str(column))]
    if not matches:
        raise ValueError(f"Coluna da Q{number} não encontrada.")
    if len(matches) > 1:
        raise ValueError(f"Mais de uma coluna encontrada para a Q{number}.")
    return matches[0]


def clean_series(series):
    return series.astype("string").str.strip().replace("", pd.NA)


def save_figure(figure, name):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUTPUT_DIR / name, dpi=300, bbox_inches="tight")
    plt.close(figure)


def plot_stacked(table, title, xlabel, name, legend_title):
    if table.empty:
        return
    ax = table.plot(kind="bar", stacked=True, figsize=(11, 6), colormap="tab20")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Percentual dentro do grupo (%)")
    ax.set_ylim(0, 100)
    ax.legend(title=legend_title, bbox_to_anchor=(1.02, 1), loc="upper left")
    ax.tick_params(axis="x", rotation=20)
    ax.grid(axis="y", alpha=0.25)
    fig = ax.figure
    fig.tight_layout()
    save_figure(fig, name)


def plot_q4_q7(df, col_q4, col_q7):
    data = df[[col_q4, col_q7]].dropna()
    q4_order = [value for value in [
        "Diariamente.", "Algumas vezes por semana.", "Algumas vezes por mês.", "Raramente.", "Nunca."
    ] if value in set(data[col_q4])]
    q7_order = [value for value in ["Diariamente.", "Frequentemente.", "Às vezes.", "Raramente."]
                if value in set(data[col_q7])]
    table = pd.crosstab(data[col_q4], data[col_q7]).reindex(index=q4_order, columns=q7_order, fill_value=0)
    percentages = table.div(table.sum(axis=1), axis=0).mul(100)

    fig, ax = plt.subplots(figsize=(8.5, 4.4), dpi=300)
    left = np.zeros(len(q4_order))
    positions = np.arange(len(q4_order))
    for index, response in enumerate(q7_order):
        values = percentages[response].to_numpy()
        ax.barh(positions, values, left=left, height=0.55, label=response.rstrip("."),
                color=COLORS[index], edgecolor="white")
        for position, (left_value, value) in enumerate(zip(left, values)):
            if value >= 10:
                ax.text(left_value + value / 2, position, f"{value:.1f}%",
                        ha="center", va="center", fontsize=9,
                        color="white" if index < 2 else "#1a1a1a", fontweight="bold")
        left += values
    ax.set_yticks(positions)
    ax.set_yticklabels([f"{value.rstrip('.')}\n(n={table.loc[value].sum()})" for value in q4_order])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Proporção de participantes (%)")
    ax.set_ylabel("Frequência de desenvolvimento")
    ax.set_title("Frequência de uso de IAG segundo a frequência de desenvolvimento", pad=45)
    ax.legend(title="Frequência de uso de IAG", bbox_to_anchor=(0.5, 1.12),
              loc="center", ncol=len(q7_order), frameon=False)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()
    save_figure(fig, "q4_q7_desenvolvimento_uso_iag.png")


def plot_q15(df, col_q3, col_q5, col_q15):
    data = df[[col_q3, col_q5, col_q15]].copy()
    for column in data:
        data[column] = clean_series(data[column])
    data = data.dropna(subset=[col_q15])
    unknown = set(data[col_q15].dropna()) - set(Q15_MAP)
    if unknown:
        raise ValueError("Respostas não classificadas em Q15: " + ", ".join(sorted(unknown)))
    data["Q15_group"] = data[col_q15].map(Q15_MAP)

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3), dpi=300)
    for ax, column, order, title in [
        (axes[0], col_q3, Q3_ORDER, "(a) Por nível de conhecimento (Q3)"),
        (axes[1], col_q5, Q5_ORDER, "(b) Por tempo de experiência (Q5)"),
    ]:
        categories = [value for value in order if value in set(data[column])]
        table = pd.crosstab(data[column], data["Q15_group"]).reindex(
            index=categories, columns=Q15_GROUPS, fill_value=0
        )
        percentages = table.div(table.sum(axis=1), axis=0).mul(100)
        left = np.zeros(len(percentages))
        positions = np.arange(len(percentages))
        for index, group in enumerate(Q15_GROUPS):
            values = percentages[group].to_numpy()
            ax.barh(positions, values, left=left, height=0.55, label=group,
                    color=COLORS[index], edgecolor="white")
            left += values
        ax.set_yticks(positions)
        ax.set_yticklabels([f"{value.rstrip('.')}\n(n={table.loc[value].sum()})" for value in categories])
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.set_xlabel("Proporção de participantes (%)")
        ax.set_title(title)
        ax.grid(axis="x", linestyle="--", alpha=0.4)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, title="Tentativa prévia sem IA (Q15)",
               bbox_to_anchor=(0.5, 1.08), loc="center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    save_figure(fig, "q15_resolucao_autonoma_perfil.png")


def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Arquivo CSV não encontrado: {DATA_FILE}")
    df = pd.read_csv(DATA_FILE, encoding="utf-8-sig")
    col_q3 = locate_column(df, 3)
    col_q4 = locate_column(df, 4)
    col_q5 = locate_column(df, 5)
    col_q7 = locate_column(df, 7)
    col_q14 = locate_column(df, 14)
    col_q15 = locate_column(df, 15)
    col_q18 = locate_column(df, 18)
    col_q25 = locate_column(df, 25)

    plot_q4_q7(df, col_q4, col_q7)
    plot_q15(df, col_q3, col_q5, col_q15)

    data = df[[col_q3, col_q5, col_q14, col_q25]].copy()
    for column in data:
        data[column] = clean_series(data[column])
    data = data.dropna()
    q3_table = pd.crosstab(data[col_q3], data[col_q14], normalize="index").mul(100)
    q3_table = q3_table.reindex([value for value in Q3_ORDER if value in q3_table.index])
    plot_stacked(q3_table, "Q3 × Q14 — Conhecimento e aceitação sem compreensão",
                 "Nível de conhecimento", "q3_q14_conhecimento_aceitacao.png",
                 "Aceitação sem compreensão")

    q25_labels = data[col_q25].astype(str).str.strip()
    data["Q25_resumida"] = q25_labels
    q5_table = pd.crosstab(data[col_q5], data["Q25_resumida"], normalize="index").mul(100)
    q5_table = q5_table.reindex([value for value in Q5_ORDER if value in q5_table.index])
    plot_stacked(q5_table, "Q5 × Q25 — Experiência e padrão de interação",
                 "Tempo de experiência", "q5_q25_experiencia_interacao.png",
                 "Padrão de interação")

    strategies = {
        "Consulta outras fontes": "Consulto outras fontes de estudo.",
        "Tenta resolver sozinho": "Tento resolver sozinho utilizando meus conhecimentos.",
    }
    q18 = df[[col_q3, col_q18]].copy()
    q18[col_q3] = clean_series(q18[col_q3])
    matrix = pd.DataFrame(index=q18.index)
    normalized_answers = q18[col_q18].fillna("").astype(str).apply(
        lambda value: unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    )
    for name, strategy in strategies.items():
        normalized_strategy = unicodedata.normalize("NFKD", strategy).encode("ascii", "ignore").decode().lower()
        matrix[name] = normalized_answers.str.contains(normalized_strategy, regex=False).astype(int)
    matrix["Knowledge"] = q18[col_q3]
    matrix = matrix.dropna(subset=["Knowledge"])
    group_sizes = matrix.groupby("Knowledge").size()
    public_groups = group_sizes[group_sizes >= 5].index
    table = matrix[matrix["Knowledge"].isin(public_groups)].groupby("Knowledge")[
        list(strategies)
    ].mean().mul(100)
    table = table.reindex([value for value in Q3_ORDER if value in table.index])
    if not table.empty:
        table.index = [f"{value.rstrip('.')}\n(n={group_sizes[value]})" for value in table.index]
        table = table.rename(columns={"Consulta outras fontes": "Consulta outras fontes",
                                      "Tenta resolver sozinho": "Resolve com conhecimentos próprios"})
        fig, ax = plt.subplots(figsize=(12, 5.5))
        table.plot(kind="barh", ax=ax, width=0.72, color=["#1f77b4", "#ed7d31"])
        ax.invert_yaxis()
        ax.set_title("Estratégias da Q18 por nível de conhecimento em programação")
        ax.set_xlabel("Participantes do grupo (%)")
        ax.set_xlim(0, 100)
        ax.grid(axis="x", alpha=0.2)
        ax.legend(title="Estratégias", bbox_to_anchor=(1.02, 0), loc="lower left")
        fig.tight_layout()
        save_figure(fig, "q18_por_conhecimento_q3.png")


if __name__ == "__main__":
    main()
