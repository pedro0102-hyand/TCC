from pathlib import Path
import re

import matplotlib.pyplot as plt
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = BASE_DIR / "dados" / "data.csv"
OUTPUT_DIR = BASE_DIR / "resultados" / "analise_5_5"


def locate_column(df, number):
    pattern = re.compile(rf"^\s*{number}\s*[\).\-:]")
    matches = [column for column in df.columns if pattern.match(str(column))]
    if not matches:
        raise ValueError(f"Coluna da Q{number} não encontrada.")
    if len(matches) > 1:
        raise ValueError(f"Mais de uma coluna encontrada para a Q{number}.")
    return matches[0]


def clean(series):
    return series.astype("string").str.strip().replace("", pd.NA)


def save(name, figure):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUTPUT_DIR / name, dpi=300, bbox_inches="tight")
    plt.close(figure)


def plot_crossheat(table, counts, title, xlabel, ylabel, name):
    if table.empty:
        return
    fig, ax = plt.subplots(figsize=(12, 7))
    image = ax.imshow(table.fillna(0).values, cmap="Blues", aspect="auto", vmin=0, vmax=100)
    ax.set_xticks(range(len(table.columns)))
    ax.set_yticks(range(len(table.index)))
    ax.set_xticklabels(table.columns, rotation=25, ha="right")
    ax.set_yticklabels(table.index)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title, pad=15)
    for i in range(len(table.index)):
        for j in range(len(table.columns)):
            value = table.iloc[i, j]
            if pd.notna(value):
                ax.text(j, i, f"{value:.1f}%\n(n={counts.iloc[i, j]})",
                        ha="center", va="center", fontsize=9)
    fig.colorbar(image, ax=ax, label="Percentual dentro da categoria da variável de linha")
    fig.tight_layout()
    save(name, fig)


def plot_distribution(series, title, name, order):
    counts = series.dropna().value_counts().reindex(order, fill_value=0)
    total = series.dropna().size
    reversed_counts = counts.iloc[::-1]

    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.barh(reversed_counts.index, reversed_counts.values)
    ax.set_title(title)
    ax.set_xlabel("Número de participantes")
    ax.set_xlim(0, max(reversed_counts.max() * 1.35, 1))
    for bar, count in zip(bars, reversed_counts.values):
        percent = count / total * 100 if total else 0
        ax.text(bar.get_width() + 0.15, bar.get_y() + bar.get_height() / 2,
                f"{int(count)} ({percent:.1f}%)", va="center")
    fig.tight_layout()
    save(name, fig)


def plot_q24_cross(data, variable, title, name, order):
    data = data[["Q24_group", variable]].dropna()
    table = pd.crosstab(data["Q24_group"], data[variable]).reindex(
        index=["Percepção positiva", "Sem concordância"],
        columns=order,
        fill_value=0,
    )
    percent = table.div(table.sum(axis=1).replace(0, pd.NA), axis=0).mul(100).fillna(0)

    fig, ax = plt.subplots(figsize=(13, 5.5))
    left = [0] * len(table.index)
    colors = plt.get_cmap("Set2").colors
    for i, category in enumerate(order):
        values = percent[category].to_numpy()
        bars = ax.barh(range(len(table.index)), values, left=left,
                       label=category, color=colors[i % len(colors)], height=0.55)
        for j, bar in enumerate(bars):
            if bar.get_width() >= 8:
                ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_y() + bar.get_height() / 2,
                        f"{bar.get_width():.1f}%", ha="center", va="center", fontsize=9)
        left = [left[j] + values[j] for j in range(len(left))]

    sizes = table.sum(axis=1)
    ax.set_yticks(range(len(table.index)))
    ax.set_yticklabels([f"{group} (n={sizes[group]})" for group in table.index])
    ax.set_xlim(0, 100)
    ax.set_xlabel("Percentual dentro de cada grupo (%)")
    ax.set_title(title)
    ax.legend(title="Categorias", bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False)
    ax.grid(axis="x", linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)
    fig.tight_layout()
    save(name, fig)


def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Arquivo CSV não encontrado: {DATA_FILE}")
    df = pd.read_csv(DATA_FILE, encoding="utf-8-sig")
    columns = {number: locate_column(df, number) for number in range(16, 25)}
    data = df[[column for column in columns.values()]].copy()
    for column in data:
        data[column] = clean(data[column])

    q16 = clean(df[columns[16]])
    q17 = clean(df[columns[17]])
    q20 = clean(df[columns[20]])
    q21 = clean(df[columns[21]])
    q22 = clean(df[columns[22]])
    q23 = clean(df[columns[23]])
    q24 = clean(df[columns[24]])

    q16_order = ["Diminuiu muito.", "Diminuiu.", "Permaneceu igual.", "Aumentou.", "Aumentou muito.", "Não sei avaliar."]
    q17_order = ["Discordo totalmente.", "Discordo.", "Nem concordo nem discordo.", "Concordo.", "Concordo totalmente."]
    evolution_order = ["Piorou muito.", "Piorou.", "Permaneceu semelhante.", "Melhorou.", "Melhorou muito."]
    frequency_order = ["Nunca.", "Raramente.", "Às vezes.", "Frequentemente.", "Sempre."]

    base = pd.DataFrame({"Q16": q16, "Q17": q17}).dropna()
    counts = pd.crosstab(base["Q16"], base["Q17"]).reindex(
        index=[value for value in q16_order if value in base["Q16"].unique()],
        columns=q17_order,
        fill_value=0,
    )
    percent = counts.div(counts.sum(axis=1), axis=0).mul(100)
    plot_crossheat(percent, counts,
                   "Q16 × Q17 — Dependência percebida e retenção do conhecimento",
                   "Dificuldade de retenção (Q17)", "Evolução da dependência (Q16)",
                   "q16_q17_cruzamento.png")

    base = pd.DataFrame({"Q20": q20, "Q21": q21}).dropna()
    counts = pd.crosstab(base["Q20"], base["Q21"]).reindex(
        index=[value for value in evolution_order if value in base["Q20"].unique()],
        columns=[value for value in evolution_order if value in base["Q21"].unique()],
        fill_value=0,
    )
    percent = counts.div(counts.sum(axis=1), axis=0).mul(100)
    plot_crossheat(percent, counts,
                   "Q20 × Q21 — Resolução sem IA e compreensão de conceitos",
                   "Compreensão de conceitos (Q21)", "Resolução sem IA (Q20)",
                   "q20_q21_cruzamento.png")

    plot_distribution(q22, "Frequência de validação em fontes externas", "q22_fontes_externas.png", frequency_order)
    plot_distribution(q23, "Frequência de aprendizagem de conceitos com IA", "q23_aprendizado_conceitos.png", frequency_order)
    plot_distribution(q24, "Percepção da IAG como facilitadora da aprendizagem", "q24_facilitadora_aprendizado.png", q17_order)

    relation = pd.DataFrame({"Q23": q23, "Q24": q24}).dropna()
    relation["Q24_group"] = relation["Q24"].map({
        "Concordo.": "Percepção positiva",
        "Concordo totalmente.": "Percepção positiva",
        "Discordo.": "Sem concordância",
        "Discordo totalmente.": "Sem concordância",
        "Nem concordo nem discordo.": "Sem concordância",
    })

    q17_group = data[columns[17]].map({
        "Discordo.": "Sem concordância",
        "Discordo totalmente.": "Sem concordância",
        "Nem concordo nem discordo.": "Sem concordância",
        "Concordo.": "Concordância",
        "Concordo totalmente.": "Concordância",
    })

    grouped = pd.DataFrame({
        "Q24_group": relation["Q24_group"],
        "Q17": q17.map({
            "Discordo totalmente.": "Discordo / discordo totalmente",
            "Discordo.": "Discordo / discordo totalmente",
            "Nem concordo nem discordo.": "Neutro",
            "Concordo.": "Concordo / concordo totalmente",
            "Concordo totalmente.": "Concordo / concordo totalmente",
        }),
        "Q19": clean(df[columns[19]]),
        "Q20": q20,
        "Q23": q23,
    })

    plot_q24_cross(grouped, "Q17", "Q24 × Q17 — Retenção do conhecimento",
                   "q24_q17_retencao.png",
                   ["Discordo / discordo totalmente", "Neutro", "Concordo / concordo totalmente"])
    plot_q24_cross(grouped, "Q19", "Q24 × Q19 — Desenvolvimento sem assistência",
                   "q24_q19_autonomia.png",
                   ["Raramente.", "Às vezes.", "Frequentemente.", "Sempre."])
    plot_q24_cross(grouped, "Q20", "Q24 × Q20 — Evolução da resolução autônoma",
                   "q24_q20_resolucao.png", evolution_order)
    plot_q24_cross(grouped, "Q23", "Q24 × Q23 — Frequência de aprendizagem de conceitos",
                   "q24_q23_aprendizado.png", frequency_order)


if __name__ == "__main__":
    main()
