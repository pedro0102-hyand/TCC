# IA Generativa e Dívida Cognitiva: aprendizagem, retenção e autonomia no desenvolvimento de software

Trabalho de Conclusão de Curso em Ciência da Computação (UFRRJ, Instituto Multidisciplinar, Nova Iguaçu), defendido em dezembro de 2026.

Este repositório reúne a versão final da monografia, os slides da defesa, a base de dados da pesquisa, os scripts de análise em Python e todos os gráficos e tabelas gerados.

## Sobre o projeto

Ferramentas de IA Generativa (ChatGPT, Claude, GitHub Copilot, Gemini, Cursor) entraram na rotina de quem estuda e trabalha com programação e trouxeram ganhos de produtividade. O trabalho investiga o outro lado: quando o raciocínio é delegado à ferramenta sem reflexão crítica, forma-se uma **Dívida Cognitiva (DC)**, isto é, um passivo de compreensão análogo à Dívida Técnica.

A fundamentação combina a Teoria da Carga Cognitiva, o conceito de descarregamento cognitivo e a extensão da metáfora da Dívida Técnica ao plano cognitivo. Para testar isso empiricamente, aplicou-se um questionário a **51 estudantes e profissionais de TI**, com análise quantitativa (estatística descritiva e cruzamentos entre perfis) e qualitativa (análise temática das respostas abertas).

## Objetivos

- Mapear o perfil de adoção de IA Generativa no desenvolvimento de software.
- Categorizar os padrões de interação, distinguindo uso complementar (investigativo) de uso substitutivo (delegação passiva).
- Quantificar sintomas de DC: dificuldade de manutenção, de explicar o código e de programar sem IA.
- Confrontar o aprendizado percebido com a retenção de conhecimento e a autonomia relatadas.

## Hipóteses

| | Hipótese |
|---|---|
| **H1** | Frequência e modo de uso da IA variam conforme experiência, escolaridade e conhecimento; espera-se mais delegação passiva entre perfis menos experientes. |
| **H2** | Usar código gerado por IA sem revisão aprofundada associa-se a mais dificuldade de manutenção, de explicação e de resolução autônoma. |
| **H3** | A IA é percebida como facilitadora do aprendizado, mas isso pode coexistir com dificuldades de retenção e de resolver problemas sem a ferramenta. |

## Metodologia

- **Instrumento:** questionário no Google Forms com 26 questões (25 objetivas/Likert e 1 discursiva), em 4 blocos: perfil e experiência; padrões de adoção e interação com IA; dívida cognitiva, autonomia e retenção; aprendizado percebido, validação e considerações abertas. O formulário completo está em [`dados/TCC2forms.pdf`](dados/TCC2forms.pdf).
- **Amostra:** não probabilística, por conveniência e bola de neve. **N = 51** (58,82% estudantes, 39,22% profissionais, 1 entusiasta; 86,27% cursando ou com ensino superior concluído).
- **Análise:** frequências absolutas e relativas, cruzamentos entre perfis e análise temática das 47 respostas válidas à questão aberta.

## Principais resultados

**Adoção da IA é ampla.** 88,24% usam IA Generativa de forma frequente ou diária. Ferramentas mais citadas: ChatGPT (66,67%), Claude (54,90%), GitHub Copilot (33,33%) e Gemini (31,37%). Finalidades mais comuns: revisão de código (80,39%), codificação (74,51%) e aprendizado de conceitos novos (72,55%).

**H1 — parcialmente corroborada.** Há diferenças entre perfis: avançados revisam mais (80% raramente ou nunca aceitam soluções sem entender) e resolvem impasses por conta própria (73,33%). Mas a gradação não é linear, e a frequência de uso reflete sobretudo o ritmo de desenvolvimento (72,22% entre quem programa diariamente), não o nível de experiência.

**H2 — corroborada descritivamente.** Comparação entre quem usa código sem revisão detalhada ao menos ocasionalmente (Grupo B, n = 17) e quem nunca ou raramente o faz (Grupo A, n = 34), considerando as respostas "frequentemente" ou "sempre":

| Indicador | Grupo A | Grupo B |
|---|---|---|
| Dificuldade frequente de manutenção | 5,88% | 29,41% |
| Consegue explicar o código sem a IA | 52,94% | 17,65% |
| Dificuldade de desenvolver sem IA | 32,35% | 64,71% |

**H3 — corroborada descritivamente.** 70,59% consideram que a IA facilita a aprendizagem e 64,71% percebem melhora na compreensão de conceitos. Ao mesmo tempo, 84,31% relatam aumento de dependência, 60,78% reconhecem dificuldade de retenção e 31,37% relatam piora na resolução de problemas sem a ferramenta. Entre os que a veem como facilitadora (n = 36), 58,33% também relatam dificuldade de retenção.

**Respostas abertas (n = 47).** Temas, não mutuamente exclusivos: aceleração e tutoria personalizada (65,96%); dependência, perda de retenção e "falsa sensação de aprendizado" (44,68%); benefício condicionado a uso crítico e revisão (40,43%); deslocamento do foco da sintaxe para a arquitetura, só entre avançados (12,77%).

<p align="center">
  <img src="resultados/analise_5_2/q8_ferramentas_utilizadas.png" width="48%" alt="Ferramentas de IA mais utilizadas">
  <img src="resultados/analise_5_4/q11_q12_revisao_manutencao.png" width="48%" alt="Revisão de código e dificuldade de manutenção">
</p>

## Conclusão

O fator determinante não é a intensidade de uso da IA, mas **a forma como ela é empregada**: usada como tutor e instrumento de verificação, tende a preservar o esforço cognitivo produtivo; a delegação passiva está associada aos sintomas de dívida cognitiva observados.

## Limitações

Os resultados são associações descritivas, **não relações causais**. A amostra é pequena e não probabilística (N = 51), os dados são autodeclarados, o delineamento é transversal, alguns subgrupos são muito pequenos, o questionário não passou por validação psicométrica formal e a categorização temática foi feita pelos próprios autores. Detalhes e propostas de trabalhos futuros estão na Seção 6.2 da monografia.

## Estrutura do repositório

```
TCC/
├── escrita/versoes/        # versão final da monografia (PDF)
├── defesa/slides/          # slides da apresentação (PDF) e imagens dos slides de resultados
├── dados/
│   ├── data.csv            # respostas anonimizadas do questionário (51 linhas, 27 colunas)
│   └── TCC2forms.pdf       # formulário aplicado
├── analises/               # um script por seção de resultados do cap. 5
│   ├── analise_5_1.py      # 5.1 perfil dos participantes
│   ├── analise_5_2.py      # 5.2 adoção: frequência, ferramentas e finalidades
│   ├── analise_5_3.py      # 5.3 experiência técnica e padrões de interação (H1)
│   ├── analise_5_4.py      # 5.4 revisão de código e autonomia (H2)
│   ├── analise_5_5.py      # 5.5 aprendizado percebido e retenção (H3)
│   └── analise_5_6.py      # 5.6 análise temática das respostas abertas
├── resultados/             # gráficos (PNG) e tabelas (CSV) por análise
├── scripts/validate_all.py # executa todas as análises em cópia temporária e confere se rodam
├── Artigos TCC/            # artigos usados como referência
└── requirements.txt
```

## Como reproduzir as análises

Requer Python 3.10+ (desenvolvido em 3.12).

```bash
git clone https://github.com/pedro0102-hyand/TCC.git
cd TCC
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# rodar uma análise (gera gráficos e CSVs em resultados/analise_5_X/)
python analises/analise_5_1.py

# rodar todas as análises e validar
python scripts/validate_all.py
```

O `analise_5_6.py` não gera arquivos: imprime no terminal a categorização temática e os relatos de cada categoria.

## Documentos

- Monografia final: [`escrita/versoes/tcc final .pdf`](escrita/versoes/tcc%20final%20.pdf)
- Slides da defesa: [`defesa/slides/apresentacao/`](defesa/slides/apresentacao/)

## Autores

- **Pedro Júlio Silva Sucupira**
- **Rodrigo de Souza Gomes**

Orientadora: Profa. Natália Chaves Lessa, D.Sc. (UFRRJ)

## Como citar

> SUCUPIRA, P. J. S.; GOMES, R. S. **Inteligência Artificial Generativa e Dívida Cognitiva: um estudo sobre aprendizagem, retenção e autonomia no desenvolvimento de software**. Trabalho de Conclusão de Curso (Bacharelado em Ciência da Computação) — Instituto Multidisciplinar, Universidade Federal Rural do Rio de Janeiro, Nova Iguaçu, 2026.