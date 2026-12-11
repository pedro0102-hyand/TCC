import re


def localizar_coluna_questao(df_base, numero_questao):
    padrao = re.compile(rf"^\s*{numero_questao}\s*[\).\-:]")
    encontradas = [
        coluna for coluna in df_base.columns
        if padrao.match(str(coluna))
    ]

    if not encontradas:
        raise ValueError(
            f"Não foi possível localizar a coluna da questão Q{numero_questao}."
        )
    if len(encontradas) > 1:
        raise ValueError(
            f"Foram encontradas várias colunas para Q{numero_questao}: {encontradas}"
        )

    return encontradas[0]
