# Modelos de Design para Posts Instagram — Análise Comparativa

Três modelos analisados como referência para definir o padrão visual dos posts do Fabricio.
Nenhum usa degradê, Inter, Geist, Poppins, ou cores elétricas — todos evitam o "estilo IA".

---

## Modelo 1: "RAZÃO" — Carrossel Liquidez Seca

**Arquivo**: `carrossel-liquidez-seca.html` (HTML puro, 5 slides)

### Design System
| Elemento | Valor |
|----------|-------|
| Formato | 1080×1350px (4:5 feed vertical) |
| Fundo | `#152925` ("ink" — verde escuro) |
| Texto | `#F1EAD6` ("paper" — papel creme) |
| Acento | `#C89B3C` ("brass" — latão/dourado) |
| Código | `#5FA88F` ("terminal" — verde terminal) |
| Alerta | `#A8453A` ("red" — vermelho tijolo) |
| Regras | `#8C8368` ("rule" — cinza quente) |

### Fontes (família IBM Plex completa)
- **Headline**: IBM Plex Serif, 700, 58-70px, letter-spacing -0.01em
- **Corpo**: IBM Plex Sans, 400/500/600, 22-26px, line-height 1.55
- **Código/Dados**: IBM Plex Mono, 14-22px, letter-spacing 0.08-0.14em
- **Eyebrow**: IBM Plex Mono, 17px, letter-spacing 0.08em

### Técnicas CSS Notáveis
- `.drule` — divisor duplo com `::before` (4px) + `::after` (1.5px)
- `.tab` — tag superior absoluta com `::before` content "›"
- `.ledger` — tabela contábil com flexbox, bordas seletivas, `.total` com border-top 3px
- `.formula` — caixa com border-left 3px verde terminal
- `.cta-box` — background rgba(0,0,0,.22), border 1px brass
- `.swipe` — indicador de carrossel posicionado absolutely
- `.post-foot` — footer com `margin-top: auto` + border-top 1px

### Estrutura Narrativa (5 slides)
1. **Capa/Gancho**: Hook emocional com história real ("Ele tinha R$ 500 mil em caixa... ou achava que tinha")
2. **Problema/Storytelling**: Contexto, erro, consequência ("Ativo Circulante alto engana até dono de empresa")
3. **Virada/Conceito**: Explicação do indicador com fórmula destacada
4. **Exemplo Prático**: Ledger linha por linha comparando Liquidez Corrente (1,67) vs Seca (0,75)
5. **CTA + Passos**: 3 passos práticos + comando triplo (Salva → Comenta → Manda pro sócio)

### Copywriting
- Tom: direto, storytelling real, sem rodeios
- Gatilhos: medo de perder dinheiro, "ninguém te contou", números concretos
- CTA: comando específico + indicação de próximo conteúdo

---

## Modelo 2: "CODEX FINANCE" — Identidade Visual Anti-IA

**Fonte**: ZIP com assets e documentação de identidade visual

### Filosofia
Fusão de "dados brutos" (programação/terminal) com "estrutura financeira" (relatório de Wall Street).
Estética "terminal vintage" + "jornal financeiro clássico". Nada de ícones de IA.

### Paleta (anti-IA — nenhuma IA usa essas cores)
| Cor | Hex | Uso |
|-----|-----|-----|
| Preto Fosco | `#1A1A1A` | Fundo principal, contraste máximo |
| Verde Máquina Antiga | `#2D4A3E` | Fundo secundário, cards |
| Papel Envelhecido | `#E8DCC4` | Texto principal, "papel de relatório" |
| Cobre Queimado | `#B87333` | Acentos, CTAs, bordas (cor rara em IAs) |
| Vermelho Tijolo | `#C44536` | Erros, alertas, urgência |
| Verde Musgo | `#6B8F71` | Sucesso, dados positivos, código |
| Cinza Quente | `#8B8680` | Metadados, grid, info secundária |
| Marrom Arquivo | `#3D3522` | Bordas, separações, textura |

### Fontes (anti-IA — nenhuma IA usa como padrão)
- **H1/Títulos**: Playfair Display (serifada, jornal financeiro, estilo The Economist)
- **H2/Subtítulos**: Space Grotesk (geométrica, estrutural — NÃO é Inter)
- **Corpo/Código**: Courier Prime (monoespaçada, terminal, dados)
- **Metadados**: Courier Prime 8px (comentários de código, timestamps)

### Elementos Permitidos
- ✅ Chaves de código `{ }` como ornamentos
- ✅ Linhas de código estilizadas como decoração
- ✅ Grids visíveis (estética blueprint)
- ✅ Candlesticks simplificados (sem ícones)
- ✅ Setas funcionais (não decorativas)
- ✅ Retângulos com bordas (cards, caixas de destaque)
- ✅ Linhas horizontais como separadores

### Elementos Proibidos
- ❌ Ícones de cérebro, robô, rede neural, chip
- ❌ Logos genéricos de IA (hexágonos, ondas, auréolas)
- ❌ Gradiente roxo-azul-ciano
- ❌ Glow effects exagerados
- ❌ Glassmorphism excessivo
- ❌ Fonte "Inter", "Geist", "Poppins" como principal
- ❌ Emojis de IA (🤖, 🧠, ⚡)
- ❌ Formas orgânicas fluidas (use formas geométricas retas)

### Estrutura de Post (exemplo Liquidez Seca)
```
Header: "CODEX FINANCE • ANÁLISE DE BALANÇO • ED. #042"
Hook: "// WARNING: MENTIRA QUE TE CONTARAM"
Título: "SUA EMPRESA ESTÁ QUEBRADA"
Pergunta: "Se seu Ativo Circulante é R$ 500.000, mas sua Liquidez Seca é NEGATIVA..."
Fórmula: "(Ativo Circulante − Estoques) / Passivo Circulante"
Comparativo: Ativo Circulante vs Passivo Circulante lado a lado
Resultado: "Você só cobre 40% das dívidas de curto prazo"
CTA: "Salva esse post → desliza pro próximo → aprende de verdade"
Footer: "CODEX FINANCE • Finanças que código não mente"
```

### Tom de Voz
Direto. Sem rodeios. Como um programador que entende de finanças e não tem paciência pra enrolação.
Usa código como metáfora: `if ativo == passivo + pl: print('Balanço OK')`

---

## Modelo 3: "Corporate Memphis / infographic.py"

**Fonte**: Script Python existente que gerou gráficos com estilo Corporate Memphis

### Características
- Gerado via Python (Pillow), sem dependência de navegador
- Cards KPI com cantos arredondados
- Formas geométricas decorativas
- Cores: coral, teal, gold, purple, soft-green
- Fundo claro (#F7F9FC, #F5F0EB)
- Método validado: funciona e entrega imagem direto

### Pontos Fortes
- ✅ Geração direta Python → PNG (sem HTML, sem browser, sem screenshot)
- ✅ Acabamento profissional
- ✅ Já validado em uso real com Fábio

### Pontos a Melhorar
- ⚠️ Fontes padrão de sistema (trocar por IBM Plex/Playfair/Space Grotesk)
- ⚠️ Cores podem ser ajustadas para paletas terrosas/anti-IA
- ⚠️ Adicionar elementos "terminal vintage" (chaves, grids)

---

## Matriz Comparativa

| Dimensão | RAZÃO (M1) | CODEX (M2) | Corp. Memphis (M3) |
|----------|-----------|------------|---------------------|
| **Geração** | HTML → screenshot manual | HTML/CSS | Python Pillow direto |
| **Formato** | 1080×1350 carrossel | 1080×1350 feed | 1080×1080 feed |
| **Paleta** | Terrosa elegante (verde+latão) | Terminal vintage (cobre+máquina) | Corporativa (coral+teal) |
| **Fontes** | IBM Plex família | Playfair+Space Grotesk+Courier | Sistema (a melhorar) |
| **Tom** | Storytelling financeiro | Programador sem paciência | Dashboard/KPI |
| **Elementos** | Ledger, fórmula, CTA | Chaves { }, grids, candlesticks | Cards, formas geométricas |
| **Anti-IA?** | ✅ Sim (sem degradê, sem Inter) | ✅ Sim (proíbe explicitamente) | ⚠️ Parcial (cores corporativas) |
| **Pipeline** | ❌ Quebrado (screenshot não funciona) | ❌ Quebrado (screenshot não funciona) | ✅ Funciona (Python direto) |

---

---

## Modelo 4: "QUIZ FINANCEIRO" — Template Atual (Manrope + DM Mono) ✅ APROVADO

**Arquivo**: `quiz_liquidez_seca_demo.html` (recebido e validado em 13/07/2026)

### Design System
| Elemento | Valor |
|----------|-------|
| Formato | 1080×1350px (4:5 feed vertical), 5 slides |
| Fundo principal | `#F7F3EA` (marfim) |
| Superfície/cartão | `#FFFDF8` (branco quente) |
| Texto principal | `#173B43` (azul-petróleo) |
| Texto secundário | `#64737A` / `#52636A` (cinza ardósia) |
| Destaque positivo | `#207561` (verde profundo) |
| Alerta/ênfase | `#C9573D` (coral/terracota) |
| Linha e borda | `#DDCFB7` / `#DCCFB9` (areia) |
| Destaque dourado | `#B8832D` (ocre) |
| Fundo página | `#E8E1D3` |

### Fontes
- **Headline**: Manrope, 800, 64px, letter-spacing -0.055em
- **Corpo**: Manrope, 500/600/700, 25-30px, line-height 1.35-1.48
- **Código/Dados**: DM Mono, 500, 23-29px, line-height 1.55-1.7
- **Eyebrow/Chip**: DM Mono, 500, 16-17px, letter-spacing 0.06-0.12em
- **Footer**: DM Mono, 500, 17-18px, letter-spacing 0.06em

### Estrutura dos 5 Slides (formato fixo)

| Slide | Papel | Conteúdo obrigatório |
|-------|-------|---------------------|
| 1 | Quiz | Gatilho grande (caixa alta), selo de assunto, pergunta, 4 opções A/B/C/D, dica curta abaixo |
| 2 | Resposta | Alternativa correta, fórmula, cálculo numérico, explicação |
| 3 | Leitura | 2-3 implicações/ressalvas, 3 facts cards com números |
| 4 | Código | Snippet Pandas ou SQL (máx 6 linhas), destaque coral+verde |
| 5 | Fechamento | Síntese, CTA, próximo conceito |

### Regras de Formato (confirmadas por Fábio)
- 🔒 **Sempre 4 opções (A, B, C, D) e apenas 1 correta** — nunca variar para verdade/mito, ranking, etc.
- 🔒 **Alternativa correta deve variar entre A, B, C, D** — não fixar em B ou C
- 🔒 **Dica abaixo das opções** — aponta direção do raciocínio, nunca a resposta
- 🔒 **Gatilho em caixa alta antes da pergunta** — ex: "ESTOQUE TRAVOU. A empresa ainda paga?"

### Pipeline Validado
1. HTML/CSS inline → arquivo `.html` salvo localmente
2. `browser_navigate(url="file:///...")` → renderiza no navegador
3. Verificar fontes com `document.fonts.check(...)`
4. Screenshot via `browser_vision` ou `mcp_playwright_browser_take_screenshot`
5. PNG enviado como MEDIA:/path → WhatsApp
6. Fábio revisa e publica manualmente

### Checklist de Validação Antes de Exportar
- [ ] 5 slides, 1080×1350px cada
- [ ] Fontes Manrope + DM Mono carregadas (verificar com `document.fonts.check`)
- [ ] Sem overflow de texto
- [ ] 4 opções, 1 correta, correta não é sempre B
- [ ] Gatilho grande + dica abaixo das opções (slide 1)
- [ ] Fórmula com cálculo numérico (slide 2)
- [ ] Código ≤ 6 linhas (slide 4)
- [ ] Sem degradê, sem fundo preto, sem fontes de sistema
- [ ] Contraste AA mínimo (4.5:1)
- [ ] Aviso editorial: "Conteúdo educacional; não é recomendação de investimento"
- [ ] Dados declarados como "didáticos/ilustrativos" se sem fonte real

### O que converge dos 3:
- ✅ Paleta terrosa/sóbria, sem degradê
- ✅ Fontes com personalidade (IBM Plex, Playfair, Space Grotesk)
- ✅ Elementos de código/terminal como decoração
- ✅ Storytelling + dados concretos + CTA direto
- ✅ Tom sem rodeios, profissional mas afiado

### O que precisa de decisão:
- Pipeline de geração: Python Pillow (validado) ou HTML (quebrado)?
- Formato: 1080×1080 (feed) ou 1080×1350 (story/carrossel)?
- Paleta final: verde+latão (RAZÃO) ou cobre+máquina (CODEX)?
- Fontes: manter IBM Plex ou adotar Playfair+Space Grotesk?
- Elementos: incorporar chaves { } e grids blueprint?

### O que Fábio sentiu falta:
- ⚠️ Desenhos, logos, fotos, animações — nenhum dos 3 modelos tem
- Isso será tratado em etapa futura