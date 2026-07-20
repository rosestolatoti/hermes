# Padrão de Briefing em Português Natural para Vídeos Manim

## Contexto

O usuário Fábio quer gerar vídeos educativos com Manim (feed Instagram, 1080×1920)
sem precisar saber programação ou sintaxe Manim. O padrão validado é: ele descreve
a narrativa visual em português coloquial, e o agente traduz para código Manim.

## Formato do Briefing

O usuário descreve **4 elementos** (não precisa nomeá-los, só descrever naturalmente):

1. **O que aparece primeiro** — tela inicial, título, estrutura estática
2. **O que se move / muda / aparece depois** — sequência de animações
3. **O que está escrito** — fórmulas, números, texto explicativo
4. **Como termina** — resultado final, explicação, créditos

## Exemplo Real (validado nesta sessão)

> "eu queria fazer caixa completa escrito em cima balanço patrimonial
> aí separado ativo circulante (curto prazo) ativo não circulante
> do outro lado passivos e patrimônio líquido
> poderia ser até estático
> aí começaria animação preenchendo valor de caixa equivalente caixa
> aí depois apareceriam os passivos
> apareceria liquidez seca a fórmula
> em seguida pegaria os números e calcularia liquidez
> por último entraria explicação
> que fosse fluido animado interativo
> medida do feed Instagram
> tudo animado sequencial"

## Parâmetros extras que o usuário costuma especificar

- **Estilo visual**: fundo preto, texto branco (padrão @matematicaeemcena)
- **Marcas**: @quiz_financas, "Desenvolvido por: Fábio Rosestolato"
- **Formato**: 1080×1920 (feed Instagram)
- **Fonte**: monoespaçada (DejaVu Sans Mono no Linux)
- **Valores**: fictícios se não especificados
- **Tom**: educativo, sequencial, cuidado com espaçamento e enquadramento

## Tradução do Briefing → Código Manim

1. Extrair a sequência de "momentos" da descrição
2. Cada momento vira uma cena (ou sub-cena com FadeIn/FadeOut)
3. Texto fixo = `Text()` com `font="DejaVu Sans Mono"` no Linux
4. Fórmulas = `MathTex()` (LaTeX)
5. Valores numéricos = `Text()` com `font_size` grande
6. Movimento = `.animate` + `run_time`
7. Ritmo = `self.wait()` generoso entre revelações importantes

## Pitfalls

- Se o usuário ficar impaciente com demora entre briefing e entrega,
  priorize criar o código e renderizar DIRETO — sem planejamento extenso antes.
  Ação > planejamento quando o briefing já está claro.
- Fundo preto ≠ `#1C1C1C` (3B1B) — usar `BLACK` puro quando especificado
  "fundo preto mesmo".
- No Linux, `font="Menlo"` falha — usar `"DejaVu Sans Mono"`.
- `font_size` mínimo 20 para legibilidade em feed Instagram no celular.