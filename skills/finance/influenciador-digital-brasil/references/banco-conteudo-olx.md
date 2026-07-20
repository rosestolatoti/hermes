# Banco de Conteúdo OLX — Mapeamento (`banco_conteudo.json`)

**Fonte**: `/home/fabiorjvr/Área de Trabalho/OLX/banco_conteudo.json`
**Versão**: 2.1 (atualizada de 2.0 em 13/07/2026)
**Tamanho**: 11.6 MB, 297 mil linhas

## Visão Geral

Arquivo JSON com 5.040 briefs de pauta para quizzes financeiros. Não são posts finais — cada brief é matéria-prima (cena, persona, tensão, fórmula, âncora) que o compilador transforma em payload fechado e a LLM redige visualmente.

## Contrato Global (NOVO na v2.1)

```json
"contrato_global_quiz": {
  "alternativas": ["A", "B", "C", "D"],
  "total_alternativas": 4,
  "total_corretas": 1,
  "regra": "Publicar somente após validação determinística de uma única resposta correta."
}
```

## Distribuição por Área

| Área | Briefs | % |
|------|--------|---|
| Dados | 1.260 | 25% |
| DRE | 1.050 | 20.8% |
| BP | 1.050 | 20.8% |
| DFC | 840 | 16.7% |
| Valor | 840 | 16.7% |

## Distribuição por Production Type (NOVO)

| production_type | Briefs | truth_anchor_type |
|---|---|---|
| numeric | 882 | formula |
| conceptual | 3.276 | accounting_definition |
| conceptual | 462 | code_execution |
| conceptual | 420 | chart_reading |

## Distribuição por Nível

| Nível | Briefs |
|-------|--------|
| Iniciante | 1.680 |
| Intermediário | 1.680 |
| Avançado | 1.680 |

## Formato (v2.1)

**100% dos 5.040 briefs** agora têm `formato: "4_alternativas_1_correta"`. Os 5 formatos antigos (verdade_mito, ranking, etc.) foram eliminados.

## Personas (5, 1.008 cada)

SaaS, restaurante, oficina, distribuidora, atacarejo

## Fórmulas Validadas (21)

```
liquidez corrente, liquidez seca, liquidez imediata, ciclo operacional,
ciclo financeiro, margem bruta, margem EBITDA, margem EBIT, margem líquida,
margem de contribuição, ponto de equilíbrio, ROE, ROA, ROI, ROIC, EVA,
NOPAT, giro do ativo, giro de estoque, dívida líquida/EBITDA, cobertura de juros
```

## Estrutura de Cada Brief (v2.1)

```json
{
  "id": "QF-00169",
  "area": "BP",
  "assunto": "liquidez corrente",
  "nivel": "iniciante",
  "formato": "4_alternativas_1_correta",
  "contrato_quiz": {
    "alternativas_exatas": ["A", "B", "C", "D"],
    "total_alternativas": 4,
    "total_corretas": 1,
    "posicao_correta": "definida pelo validador; variar A/B/C/D",
    "bloquear_se": "ambiguidade, dado ausente, cálculo inválido..."
  },
  "cena": {
    "persona": "oficina",
    "tensao": "comprou peças para não perder venda e travou capital",
    "pergunta_economica": "o estoque virou solução ou problema"
  },
  "angulo": "cenário pressionado",
  "formula_referencia": "ativo circulante / passivo circulante",
  "production_type": "numeric",
  "truth_anchor_type": "formula",
  "anchor_requirement": "Aplicar ativo circulante / passivo circulante...",
  "answer_source": "calculadora determinística",
  "allowed_distractor_errors": ["denominador incorreto", "sinal incorreto", ...],
  "regra_calculo": "Recalcular deterministicamente com valores e unidade aprovados.",
  "requisitos": [...],
  "limite": "A resposta resolve somente a pergunta definida; não prova causa...",
  "visual": "cartões de dados",
  "reject_if": ["não houver âncora recuperada", "não existir uma única resposta", ...],
  "cooldown": {
    "assunto_dias": 30,
    "subassunto_dias": 14,
    "area_semana_max": 2,
    "persona_dias": 7
  },
  "status": "brief; exige compilação determinística, quatro opções e revisão independente"
}
```

## Tipos de truth_anchor_type

| truth_anchor_type | Quando usar | Exemplo |
|---|---|---|
| `formula` | Quiz numérico — tem fórmula catalogada | liquidez corrente = AC/PC |
| `accounting_definition` | Quiz conceitual — definição CPC | imobilizado vs despesa |
| `code_execution` | Quiz de SQL/Pandas — saída de código | NULLIF evita divisão por zero |
| `chart_reading` | Quiz de gráfico — leitura inequívoca | qual mês tem maior intensidade |

## Catálogo Normativo (NOVO)

`/home/fabiorjvr/Fabricio/catalogo_normativo.json` — 120 definições contábeis baseadas em CPC 00, 03, 04, 16, 26, 27, 48 e Lei 6.404/76. Destrava os 3.276 briefs com `accounting_definition`.

## Script Gerador

`/home/fabiorjvr/Área de Trabalho/OLX/gerar_banco_v2.mjs` — 37 linhas de Node.js. Função `truthProfile(c)` classifica automaticamente cada conceito em numeric/conceptual e atribui o `truth_anchor_type` correto.

## Como Usar no Pipeline

1. **Compilar**: `compilador.py` seleciona brief elegível (pela rotação), recupera âncora/fórmula, calcula resposta deterministicamente (se numérico), gera 3 distratores, embaralha A/B/C/D
2. **Redigir**: LLM recebe payload fechado e só redige gatilho, cena, pergunta, explicação e CTA
3. **Validar**: validador confere 15 testes (T01-T15)
4. **Renderizar**: HTML → Playwright → 5 PNGs 1080×1350px
5. **Entregar**: PNGs no WhatsApp para revisão do Fábio

## Outros Arquivos da Pasta OLX

- `plano.md` — Especificação robusta de produção (regra máxima, pipeline de 6 etapas, 15 testes, mega prompts)
- `gerar_banco_v2.mjs` — Script gerador do banco
- `quiz_liquidez_seca_3.png` — PNG antigo (não reflete o novo formato com A/B/C/D + dica)