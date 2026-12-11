import hashlib
import re
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

# 1. Carregar os dados
CANDIDATOS = [
    BASE_DIR / 'dados' / 'data.csv',
    BASE_DIR / 'data.csv',
    BASE_DIR / 'dados' / 'respostas_tcc.csv',
    BASE_DIR / 'respostas_tcc.csv',
]
ARQUIVO = next((caminho for caminho in CANDIDATOS if caminho.exists()), None)

if ARQUIVO is None:
    raise FileNotFoundError(
        'Não encontrei a base de dados. Coloque o CSV em ./dados/data.csv ou ./data.csv.'
    )

if ARQUIVO.suffix.lower() in {'.xlsx', '.xls'}:
    df = pd.read_excel(ARQUIVO)
else:
    df = pd.read_csv(ARQUIVO, encoding='utf-8-sig')


def localizar_coluna_por_numero(df_base, numero_questao):
    numero_texto = str(numero_questao)
    padroes = [
        f'{numero_texto})',
        f'{numero_texto} -',
        f'Q{numero_texto}',
        f'q{numero_texto}',
    ]

    for nome_coluna in df_base.columns:
        texto = str(nome_coluna).strip()
        texto_lower = texto.lower()
        if any(texto_lower.startswith(p.lower()) for p in padroes):
            return nome_coluna
        if re.search(rf'(?i)^\s*(?:q|quest(?:ã|a)o)?\s*{re.escape(numero_texto)}\b', texto):
            return nome_coluna
    raise KeyError(f'Não foi encontrada a coluna da questão {numero_questao}.')


q1_col = localizar_coluna_por_numero(df, 1)
q3_col = localizar_coluna_por_numero(df, 3)
q5_col = localizar_coluna_por_numero(df, 5)
q26_col = localizar_coluna_por_numero(df, 26)

# IDs derivados do carimbo de data/hora permanecem associados ao participante
# mesmo quando as linhas da planilha são reordenadas.
coluna_id = 'Carimbo de data/hora'
if coluna_id not in df.columns:
    raise KeyError(f'Coluna de identificação não encontrada: {coluna_id}')

carimbos = df[coluna_id].astype('string').str.strip()
if carimbos.isna().any() or carimbos.eq('').any():
    raise ValueError(f'A coluna {coluna_id} contém valores vazios.')

df = df.copy()
df['ID'] = carimbos.map(
    lambda valor: 'P' + hashlib.sha256(valor.encode('utf-8')).hexdigest()[:16]
)
if df['ID'].duplicated().any():
    raise ValueError(f'A coluna {coluna_id} não identifica participantes unicamente.')


def normalizar_texto(valor):
    if pd.isna(valor):
        return ''
    texto = str(valor).strip()
    return ' '.join(texto.split())


def resposta_invalida(valor):
    texto = normalizar_texto(valor).lower()
    if not texto:
        return True
    if re.fullmatch(r'[\W_]+', texto):
        return True
    texto_sem_pontuacao = re.sub(r'[^a-z0-9à-ÿ]+', '', texto)
    invalid_exact = {
        '',
        'naotemconsideracoesadicionais',
        'nãotenhoconsideraçõesadicionais',
        'nao',
        'nada',
        'semcomentarios',
        'semconsideracoes',
        'semobservacoes',
        'semcomentario',
        'nenhum',
        'nenhuma',
        'n/a',
        'na',
        '--',
        '.',
        '...',
    }
    return texto_sem_pontuacao in invalid_exact or texto in {'', '.', '--'}


df['q26_clean'] = df[q26_col].map(normalizar_texto)
mask_invalid = df['q26_clean'].map(resposta_invalida)

df_excluded = df[mask_invalid].copy()
df_valid = df[~mask_invalid].copy()

print('=' * 70)
print(f'ARQUIVO: {ARQUIVO}')
print(f'TOTAL DE RESPONDENTES: {len(df)}')
print(f'PREENCHIDOS NO FORMULÁRIO (não vazios): {df[q26_col].notna().sum()}')
print(f'DESCARTADOS NA TRIAGEM: {len(df_excluded)}')
for _, row in df_excluded.iterrows():
    print(f"  - {row['ID']}: {repr(row[q26_col])}")
print(f'RELATOS SUBSTANTIVOS ANALISADOS: {len(df_valid)}')
print('=' * 70)

# 2. Mapeamento das categorias temáticas por ID estável do participante.
# Como um relato pode abordar benefícios e riscos ao mesmo tempo, as categorias não são mutuamente exclusivas.
themes_map = {
    'T1 - Aceleração e tutoria personalizada': [
        'Pcd69caac90bf124f', 'Pd88e63c953f55eed', 'Pe6e83db1ae21b3ca',
        'P32e1e3e7433449fb', 'Pab7040bc73e90a1d', 'P25da9b4ea4507442',
        'P536040a4f52576d0', 'Pd1a13cb644cba231', 'Pc3939d2f427c196c',
        'P12bc764d381ee0e0', 'P10c22b77907257ed', 'P8abb6f45d6ec86f4',
        'P3d2adf407d31c8d9', 'Pb35cf0b22cef27ca', 'Pa4d801ce10bbf1d2',
        'Pdb4b9f28f6c62cf4', 'Pb4aa3ddddc2ec07b', 'Pd98eefe73eb6653a',
        'Pd4b0a9ea29c2ff00', 'P0be1f03a7059d9f4', 'Pe3e295cf378c36f4',
        'P3d8196c1c5c3a5bd', 'Pdcf098562264327c', 'P1a37af7d772bcbe2',
        'Pe48247f6c9f64909', 'Pd4b87dde583f65a3', 'P9e90cb19683f1e93',
        'P275da35c2f032714', 'P38128b1b88fc186e', 'P470ee1e29c9f144e',
        'Pd1b1bec206f8b9d7',
    ],
    'T2 - Dependência, perda de retenção e atrofia': [
        'Pcd69caac90bf124f', 'P1f21255cc78ce41f', 'P32e1e3e7433449fb',
        'P25da9b4ea4507442', 'Pc4e37596ba9dac07', 'Pc7b7099d79702c3d',
        'P536040a4f52576d0', 'Pd1a13cb644cba231', 'P3947984e80b5cf2f',
        'P8dde0ee3c644a5fe', 'Pa4d801ce10bbf1d2', 'Pb4aa3ddddc2ec07b',
        'Pe3e295cf378c36f4', 'Pdcf098562264327c', 'Pf7e1e6330b388461',
        'P0d317adc93b6cfe9', 'P1a37af7d772bcbe2', 'Pd4b87dde583f65a3',
        'Pa0944d7904061158', 'P470ee1e29c9f144e', 'P5426ac112a5e6214',
    ],
    'T3 - Uso crítico e condicionalidade': [
        'P5f4d1411205ce9bb', 'P32e1e3e7433449fb', 'Pab7040bc73e90a1d',
        'P536040a4f52576d0', 'Pd1a13cb644cba231', 'P3947984e80b5cf2f',
        'P8479092508c61f5a', 'Pb8eece5d6e9d1828', 'Pdb4b9f28f6c62cf4',
        'Pd98eefe73eb6653a', 'Pe3e295cf378c36f4', 'P3d8196c1c5c3a5bd',
        'P0d317adc93b6cfe9', 'Pd4b87dde583f65a3', 'P9e90cb19683f1e93',
        'P275da35c2f032714', 'P38128b1b88fc186e', 'Pa0944d7904061158',
        'P470ee1e29c9f144e',
    ],
    'T4 - Deslocamento cognitivo (micro -> macro)': [
        'P7099c12cc024bdb0', 'P9f0fe936aa359500', 'P8dde0ee3c644a5fe',
        'P3d8196c1c5c3a5bd', 'P0d317adc93b6cfe9', 'P7781c804b307e406',
    ]
}

# Verificar cobertura (garantir que nenhum relato válido ficou sem categoria)
valid_ids = set(df_valid['ID'])
assigned_ids = set(participant_id for ids in themes_map.values() for participant_id in ids)
unknown_ids = sorted(assigned_ids - set(df['ID']))
if unknown_ids:
    raise ValueError(f'IDs temáticos não encontrados na base: {unknown_ids}')

assigned_invalid_ids = sorted(assigned_ids - valid_ids)
if assigned_invalid_ids:
    raise ValueError(
        f'IDs classificados sem relato substantivo na Q26: {assigned_invalid_ids}'
    )

unassigned = sorted(valid_ids - assigned_ids)
print(
    f'\nRelatos válidos sem categoria: '
    f'{unassigned if unassigned else "Nenhum (100% cobertos)"}\n'
)

# 3. Resumo quantitativo das categorias
n_valid = len(df_valid)
summary_rows = []
for theme, participant_ids in themes_map.items():
    ids_validos = sorted(set(participant_ids) & valid_ids)
    count = len(ids_validos)
    pct = (count / n_valid) * 100 if n_valid else 0.0
    ids_str = ', '.join(ids_validos)
    summary_rows.append({
        'Categoria': theme,
        'n': count,
        '% (sobre base válida)': round(pct, 2),
        'Participantes': ids_str,
    })

df_summary = pd.DataFrame(summary_rows)
print('--- RESUMO DAS CATEGORIAS TEMÁTICAS ---')
print(df_summary[['Categoria', 'n', '% (sobre base válida)']].to_string(index=False))

# 4. Inspeção detalhada por categoria (para revisão manual)
print('\n' + '=' * 70)
print('INSPEÇÃO DETALHADA DOS RELATOS POR CATEGORIA')
print('=' * 70)
df_valid_por_id = df_valid.set_index('ID', drop=False)
for theme, participant_ids in themes_map.items():
    ids_validos = sorted(set(participant_ids) & valid_ids)
    print(f"\n>>> {theme} (n={len(ids_validos)} | {len(ids_validos) / n_valid * 100:.2f}% sobre base válida)")
    for participant_id in ids_validos:
        row = df_valid_por_id.loc[participant_id]
        texto = ' '.join(str(row[q26_col]).split())
        print(f"  [{row['ID']} | {row[q1_col]} | {row[q3_col]} | {row[q5_col]}]: {texto}")

# 5. Cruzamento opcional: Incidência dos temas por Nível de Conhecimento (Q3)
print('\n' + '=' * 70)
print('INCIDÊNCIA DOS TEMAS POR NÍVEL DE CONHECIMENTO (Q3)')
print('=' * 70)

for theme, nums in themes_map.items():
    df_valid[theme] = df_valid['ID'].isin(nums)

ct_q3 = df_valid.groupby(q3_col)[list(themes_map.keys())].agg(['sum', 'mean'])
for col in themes_map.keys():
    ct_q3[(col, 'mean')] = (ct_q3[(col, 'mean')] * 100).round(2)
print(ct_q3)