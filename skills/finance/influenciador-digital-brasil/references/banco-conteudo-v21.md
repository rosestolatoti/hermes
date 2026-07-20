# Banco de Conteúdo @quiz_financas — v2.1

## Localização

`/home/fabiorjvr/Área de trabalho/OLX/banco_conteudo.json`

## Estrutura

- **Versão**: 2.1 (atualizada da v2.0)
- **Total**: 5.040 briefs
- **Arquivo**: 11.6 MB, 297 mil linhas
- **Fórmulas validadas**: 21

## Contrato global

```json
{
  "alternativas": ["A", "B", "C", "D"],
  "total_alternativas": 4,
  "total_corretas": 1,
  "regra": "Publicar somente após validação determinística de uma única resposta correta."
}
```

100% dos briefs têm `formato: "4_alternativas_1_correta"`.

## Distribuição por área

| Área | Briefs |
|------|--------|
| Dados | 1.260 |
| BP | 1.050 |
| DRE | 1.050 |
| DFC | 840 |
| Valor | 840 |

## Distribuição por production_type

| Tipo | Briefs |
|------|--------|
| numeric (com fórmula) | 882 |
| conceptual | 4.158 |

## Distribuição por truth_anchor_type

| Âncora | Briefs |
|--------|--------|
| accounting_definition | 3.276 |
| formula | 882 |
| code_execution | 462 |
| chart_reading | 420 |

## Distribuição por nível

| Nível | Briefs |
|-------|--------|
| iniciante | 1.680 |
| intermediário | 1.680 |
| avançado | 1.680 |

## Estrutura de cada brief (v2.1)

```json
{
  "id": "QF-00001",
  "area": "BP",
  "assunto": "caixa e equivalentes",
  "nivel": "iniciante",
  "formato": "4_alternativas_1_correta",
  "contrato_quiz": {
    "alternativas_exatas": ["A","B","C","D"],
    "total_alternativas": 4,
    "total_corretas": 1,
    "posicao_correta": "definida pelo validador; variar A/B/C/D",
    "bloquear_se": "..."
  },
  "cena": {
    "persona": "distribuidora",
    "tensao": "o fornecedor encurtou o prazo de pagamento",
    "pergunta_economica": "o caixa aguenta a nova negociação"
  },
  "angulo": "gráfico adequado",
  "formula_referencia": null,
  "production_type": "conceptual",
  "truth_anchor_type": "accounting_definition",
  "anchor_requirement": "Recuperar definição/classificação aprovada...",
  "answer_source": "catálogo normativo interno: BP/caixa e equivalentes",
  "allowed_distractor_errors": ["classificação contábil errada", ...],
  "regra_calculo": "Não usar número inventado...",
  "requisitos": ["fonte e período...", ...],
  "limite": "A resposta resolve somente...",
  "visual": "cartões de dados",
  "reject_if": ["não houver âncora recuperada", ...],
  "cooldown": {
    "assunto_dias": 30,
    "subassunto_dias": 14,
    "area_semana_max": 2,
    "persona_dias": 7
  },
  "status": "brief; exige compilação determinística..."
}
```

## Personas (10 tipos)

padaria, atacarejo, e-commerce, oficina, indústria, SaaS, clínica, distribuidora, agência de carros, restaurante

## Ângulos (20 tipos)

contradição observável, erro comum verificável, decisão de curto prazo, comparação proporcional, efeito no caixa, limite do indicador, sazonalidade, evento não recorrente, qualidade do dado, consulta SQL, checagem Pandas, gráfico adequado, risco de interpretação, debate profissional, mudança de prazo, mudança de mix, custo fixo versus variável, fonte primária, nota explicativa, cenário pressionado

## Assets externos que destravam os briefs

- `catalogo_normativo.json` → destrava 3.276 briefs com `accounting_definition`
- Datasets de teste SQL/Pandas → destrava 462 briefs com `code_execution`
- Gráficos versionados → destrava 420 briefs com `chart_reading`