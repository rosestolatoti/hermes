# Finance/Accounting Video Templates (Manim)

Vídeos educativos financeiros para Instagram (1080×1920, feed vertical).
Usados pelo @quiz_financas e desenvolvidos por Fábio Rosestolato.

## Template: Balanço Patrimonial + Indicador

Estrutura sequencial:

1. **Abertura** — Título + subtítulo + créditos (@quiz_financas, Fábio Rosestolato)
2. **Estrutura do Balanço** — Dois lados: Ativos (esq, verde) e Passivos+PL (dir, vermelho), com linha vertical central
3. **Preenchimento de Ativos** — Valores aparecem um a um, caixa+equivalentes com destaque (flash azul)
4. **Preenchimento de Passivos** — Fornecedores, empréstimos, obrigações, PL
5. **Fórmula do Indicador** — Aparece centralizada, com explicação em texto menor abaixo
6. **Cálculo** — Substituição de valores → simplificação → resultado final com destaque (anel dourado)
7. **Interpretação** — Texto explicativo: o que o resultado significa
8. **Fechamento** — Créditos finais

## Valores Fictícios Padrão

```
Ativo Circulante: 500.000
  Caixa: 80.000
  Equivalentes de Caixa: 40.000
  Contas a Receber: 150.000
  Estoques: 230.000

Ativo Não Circulante: 700.000
  Realizável LP: 300.000
  Investimentos: 150.000
  Imobilizado: 250.000

Passivo Circulante: 300.000
  Fornecedores: 120.000
  Empréstimos CP: 100.000
  Outras Obrigações: 80.000

Passivo Não Circulante: 400.000
  Empréstimos LP: 250.000
  Tributos Diferidos: 150.000

Patrimônio Líquido: 500.000
  Capital Social: 300.000
  Reservas: 200.000

ATIVO TOTAL = PASSIVO TOTAL = 1.200.000
```

## Paleta de Cores (Fundo Preto)

```python
BG = "#000000"
WHITE_TEXT = "#FFFFFF"
GREEN_ACCENT = "#00FF88"    # Ativos, positivo
RED_ACCENT = "#FF4466"      # Passivos, alerta
GOLD_ACCENT = "#FFD700"     # Resultado, destaque
BLUE_ACCENT = "#58C4DD"     # Destaque caixa
PURPLE_ACCENT = "#BB88FF"   # PL
```

## Indicadores Suportados

| Indicador | Fórmula | Interpretação |
|-----------|---------|---------------|
| Liquidez Seca | (AC - Estoques) / PC | < 1,0 = atenção |
| Liquidez Corrente | AC / PC | > 1,0 = saudável |
| Liquidez Imediata | Disponibilidades / PC | capacidade instantânea |
| Endividamento | (PC + PNC) / AT | % de capital de terceiros |

## Fontes

Usar `DejaVu Sans Mono` no Linux (fallback de Menlo). Tamanhos:
- Título: 60
- Subtítulo: 36-48
- Labels de seção: 38
- Valores: 26
- Totais: 28-30
- Fórmula principal: 38
- Cálculo: 34-40
- Resultado: 56
- Explicação: 28-36
- Créditos: 24-28