---
name: influenciador-digital-brasil
description: "Planejamento de monetização como criador de conteúdo tech/IA no Brasil: pipeline de vídeos, produtos digitais, estratégia de plataformas (Instagram, YouTube, TikTok, X/Twitter), precificação e funil de vendas para público leigo brasileiro. Inclui pipeline @quiz_financas (quiz educativo Instagram: HTML→Playwright→PNG→WhatsApp)."
version: 2.2.0
platforms: [linux]
metadata:
  hermes:
    tags: [monetizacao, criador-conteudo, ia, brasil, produto-digital, whatsapp, automacao, quiz, instagram]
    category: finance
    related_skills: [youtube-content, xurl, computer-use, analista-financeiro-brasil]
---

# Planejamento de Monetização como Criador Tech/IA no Brasil

## Quando usar

Quando o Fábio quiser planejar, revisar ou executar estratégias de monetização como criador de conteúdo digital focado em IA, automação e agentes pessoais para o público brasileiro leigo. Também quando surgir necessidade de pesquisar tendências de mercado, precificar produtos digitais, ou desenhar pipeline de conteúdo para redes sociais. Inclui o pipeline completo do @quiz_financas (quiz educativo financeiro para Instagram).

## Contexto do Projeto (Fábio & Fabricio)

O Fabricio é o agente pessoal do Fábio com arsenal técnico de demonstração:
- Resposta por voz (Edge TTS, pt-BR-AntonioNeural)
- Transcrição de vídeos YouTube
- Geração de gráficos (matplotlib/seaborn)
- Análise de fotos/prints (Nemotron Nano VL)
- Leitura e extração de PDF com OCR
- Navegador nativo (Chrome headless + Playwright)
- Terminal com execução de código
- Computer-use (captura de tela do desktop Linux)

O canal principal de comunicação é WhatsApp. O conteúdo é gerado pelo Fabricio e filmado pelo Fábio via screen recording (OBS Studio) do PC.

## Arsenal Técnico para Postagem

| Plataforma | Status | Detalhe |
|---|---|---|
| X/Twitter | ✅ Funcional | xurl CLI disponível; requer credenciais manuais do Fábio no X Developer Dashboard |
| Instagram | ⚠️ Limitado | API oficial restrita; estratégia: Fabricio prepara conteúdo (imagem + legenda + hashtags), Fábio posta manualmente |
| TikTok | ❌ Manual | Sem API; conteúdo precisa ser postado manualmente |
| YouTube | ✅ Parcial | Transcrição funciona (youtube-content); upload é manual |
| Agendamento | ✅ Interno | Cronjobs do Hermes para gerar e agendar posts; para Instagram, gerar material e entregar via WhatsApp |

## Dados de Mercado (Brasil 2026)

Ver `references/dados-mercado-brasil-2026.md` para o relatório completo.
Ver `references/roteiros-conteudo.md` para os 10 roteiros de vídeos prontos.

## Plataformas de Venda de Produtos Digitais

| Plataforma | Taxa | Margem Afiliado | Público |
|---|---|---|---|
| Hotmart | ~10% | 30-50% | Maior marketplace BR |
| Kiwify | ~8-12% | 30-50% | Crescendo rápido |
| Monetizze | ~9% | 30-50% | Alternativa sólida |
| Gumroad | ~10% | Customizável | Público internacional |

## Estrutura do Plano (3 Fases)

### Fase 1 — Conteúdo e Audiência (Mês 1-3)
Volume: 1 vídeo/dia, 30-90 segundos. Screen recording do PC.

### Fase 2 — Produto Digital (Mês 2-4)
Curso: "Como Criar Seu Robô Pessoal no WhatsApp em 1 Dia" — R$ 47 → R$ 97.

### Fase 3 — Recorrente e Escala (Mês 4-6)
Assinatura: R$ 47/mês. Meta: 100 assinantes = R$ 4.700/mês recorrente.

## Pesquisa de Mercado (Workflow)

1. Use `delegate_task` com 3 subagentes paralelos
2. Ferramentas: `['web', 'terminal', 'search']`
3. Contexto em português do Brasil

### Pitfall: Pesquisa via Browser

Evite `browser_navigate` diretamente contra Google Search — IP pode ser bloqueado (HTTP 429/captcha). Prefira subagentes ou fontes diretas.

## Postura Estratégica

- O Fabricio não executa postagens sem confirmação do Fábio
- Todo conteúdo gerado deve ser salvo em `/home/fabiorjvr/Fabricio/` para revisão
- Antes de qualquer ação irreversível, confirmar com o Fábio
- Priorizar o que gera impacto visual imediato para o público leigo

---

## Pipeline @quiz_financas — Quiz Educativo Financeiro para Instagram (v3.0)

> **NOVIDADES v3.0 (Julho/2026):** Virada conceitual — quizzes deixam de ser "cálculo puro" e passam a focar em CONCEITOS com contexto de negócio real (padaria, Uber, academia, loja de roupa, banco). Novo banco JSON com segmentos e níveis. 3 layouts HTML com fundo CLARO (Fábio rejeitou fundo preto). Playwright validado com servidor HTTP local (file:// bloqueado pelo Chromium).

Para detalhes completos da virada conceitual, segmentos, níveis, gatilhos e layout V5, ver `references/quiz-conceitual-v3.md`.
Template mestre V5: `templates/quiz_layout_v5.html`.
Script de renderização: `scripts/render_quiz.py`.

### Visão geral

Perfil: **@quiz_financas** no Instagram. Meta: 1.000 seguidores em 30 dias.
Frequência: 1 quiz por dia, entregue no WhatsApp às 8h da manhã para revisão e postagem manual.

Cada quiz é um carrossel de **5 slides** em 1080×1350px (proporção 4:5), sempre com **4 alternativas A/B/C/D e uma única resposta correta**.

### Filosofia do @quiz_financas: Dado > Intuição (17/07/2026)

O quiz existe para **PROVAR que dado > intuição** no negócio brasileiro. O empreendedor médio:
- Precifica de qualquer jeito, usa heurísticas e vieses
- Confunde patrimônio pessoal com saúde da empresa ("sou o mais rico do bairro")
- Mistura dinheiro pessoal (PF) com caixa da empresa (PJ)
- Usa desculpas de gastos como "investimentos" ("tenho agência de viagem, então tenho que viajar")
- Pega Pronampe 400k sem análise de viabilidade (só vê os 400k, não os 10k/mês)
- Acha que DRE/DFC é besteira
- Bota ego na frente: "quero 100 lojas" e se fode pelo ego

Cada quiz deve atacar uma dessas armadilhas mostrando que "achar" não é "saber".

### Funil de monetização (3 camadas — 17/07/2026)

1. **Quiz diário (GRÁTIS)** → aquisição, mostra que "você não sabe tanto quanto acha"
2. **Análises de balanços reais B3 (middle)** → motor PDF da skill `analista-financeiro-brasil` → curte autoridade → "quer aprender? Link na bio"
3. **Produto/mentoria (PAGO)** → curso de leitura de balanço pra não-contadores, mentoria PME, relatório de balanço como serviço

### Nova direção: CONCEITOS com contexto de negócio real

Fábio decidiu em 17/07/2026: **"quero tirar a trava de cálculos e focar em conceitos"**.

- ❌ ANTES: "Quanto é 15% de R$ 3.200?" — cálculo puro, engessado
- ✅ AGORA: "Numa padaria, qual item é Ativo Imobilizado?" — conceito + contexto real

**Segmentos de negócio** (contexto real, não abstrato):

| Segmento | Emoji | Exemplos |
|----------|-------|----------|
| Padaria | 🥐 | Forno, farinha, pão-fiado, fluxo de caixa |
| Mercado/Supermercado | 🛒 | Giro, perecíveis, ruptura, margem |
| Loja de Roupa | 👕 | Estoque sazonal, margem, capital de giro |
| Uber/Transportadora | 🚗 | Combustível, depreciação, manutenção |
| Bar/Restaurante | 🍺 | CMV, desperdício, ticket médio |
| Academia | 🏋️ | MRR, inadimplência, churn |
| Salão de Beleza | 💇 | Serviço vs produto, margem |
| Oficina Mecânica | 🔧 | Peças vs mão de obra, markup |
| Pequena Indústria | 🏭 | Matéria-prima, lote econômico |
| Banco (Grande) | 🏦 | Basileia, spread, ROAE — difícil |
| SaaS/Tech | 💻 | MRR/ARR, CAC, LTV, churn |
| Distribuidora | 🚚 | Margem atacado, NCG, efeito tesoura |
| Farmácia | 💊 | Mix, Convênio x Balcão |

### Gatilhos: Taxonomia de 3 Níveis (validado com Fábio 17/07/2026)

O gatilho do slide 1 NÃO é uma afirmação — é uma ACUSAÇÃO INDIRETA ou DESAFIO DIRETO que cria uma lacuna de curiosidade. O cérebro quer preencher a lacuna → engajamento.

| Nível | Tipo | Exemplo | Eficácia |
|-------|------|---------|----------|
| Nível 1 | Afirmação | "Caixa vale mais que lucro." | FRACO — pessoa concorda e rola |
| Nível 2 | Acusação indireta | "Seu contador nunca explicou isso." | OURO — cria desconforto + curiosidade |
| Nível 3 | Desafio direto | "Você realmente entende seu negócio?" | PORRADA — mexe com ego empresarial |

**Regras de ouro para gatilhos:**
- SEMPRE Nível 2 ou 3 no slide 1 (NUNCA Nível 1)
- Afirmações (Nível 1) podem virar TÍTULO do slide 5 (resposta), não gatilho do slide 1
- Máximo 6-8 palavras — gatilho longo força fonte pequena e perde impacto
- SEMPRE quebrado em 2 linhas com uma palavra-chave em LARANJA
- Exemplos Nível 2: "Seu financeiro está escondendo um problema." / "90% erram essa pergunta." / "Você tá comemorando o número errado." / "A maioria dos gestores erra aqui."
- Exemplos Nível 3: "Você NÃO ENTENDE de estoque." / "Aposto que você responderia errado." / "Seu lucro é MENTIRA."

### Níveis de dificuldade

| Nível | Tag | Descrição | % ideal |
|-------|-----|-----------|---------|
| Fácil | Cor verde #15803D | Conceito básico | ~30% |
| Médio | Cor laranja escuro #B45309 | Aplicação prática | ~40% |
| Difícil | Cor vermelho #B91C1C | "1% dos gestores sabe" — porrada no ego | ~30% |

**Tags sem emojis**: cores sólidas com borda 2px, sem 🟢🟡🔴.

### Estrutura dos 5 slides (v3.1 — atualizado 17/07/2026)

| Slide | Função | Conteúdo |
|---|---|---|
| 1 — Pergunta | Engajar | Gatilho (85-95px) + pergunta + A/B/C/D (1 certa, 2 próximas, 1 idiota) |
| 2 — Conceito Errado | Provocar | "Se tu marcou X, caiu na armadilha..." Mostra o raciocínio errado |
| 3 — Ferramenta/Dado | Demonstrar | Terminal SQL/Python colorido, gráfico, estatística (boxplot, z-score). Pode ter comparação Excel vs SQL ("3h 20min vs 5 seg") |
| 4 — Aplicação Prática | Conectar | "Na tua padaria, isso significa..." Cenário real do segmento + ação concreta |
| 5 — Resposta + CTA | Fechar | Resposta em verde + explicação + CTA ("Teu concorrente já faz isso. E tu?") |

Para exemplo completo do formato (quiz Curva ABC com terminal SQL), ver `references/quiz-conceitual-v3.md` secção "Estrutura do Quiz v3.1".

### Formato do Banco de Questões (JSON)

Arquivo principal: `/home/fabiorjvr/Fabricio/banco_questoes.json`

```json
{
  "id": 1,
  "categoria": "Balanço Patrimonial",
  "segmento": "Padaria",
  "nivel": "facil",
  "gatilho": "🔥 Numa padaria, isso aqui separa quem sabe contabilidade de quem só decora nome de conta.",
  "pergunta": "Qual item se classifica como Ativo Imobilizado numa padaria?",
  "alternativas": ["Farinha em estoque", "Forno industrial", "Conta a receber de cliente", "Dinheiro em caixa"],
  "correta": 1,
  "explicacao": "Forno industrial é bem durável, usado na operação."
}
```

Campos:
- `correta`: índice 0-based (0=A, 1=B, 2=C, 3=D)
- `alternativas`: array de exatamente 4 strings
- `segmento`: contexto de negócio real (obrigatório)
- `nivel`: "facil", "medio" ou "dificil"
- `gatilho`: frase curta de engajamento (≤100 chars, NUNCA entrega a resposta)
- `explicacao`: 1-2 frases didáticas para o slide 2

### Layout: V5 Neo-Brutalista (aprovado 17/07/2026)

Após 5 iterações (v2→v3→v4→v5) com feedback direto do Fábio, o layout final é o **V5 Neo-Brutalista**. Os 3 templates antigos (corporate, modern, tropical) foram substituídos por este padrão único.

Especificação técnica:

| Elemento | Especificação |
|----------|---------------|
| Fundo | #FFFBF5 (creme quente, brasileiro) |
| Gatilho | Playfair Display / Georgia serif, ~90px, itálico, bold 900, cor #1C1917, palavra-chave em laranja #EA580C |
| Gatilho (quebra) | SEMPRE quebrado em 2 linhas com `<br>` (ex: "Você `não<br>entende` de estoque.") |
| Gatilho (tamanho) | MAIOR que a pergunta — é o socão visual |
| Pergunta | Georgia serif, ~42px, bold 700, cor #44403C |
| Pergunta (posição) | NO MESMO BLOCO das alternativas, gap máximo 18px |
| Alternativas | Neo-brutalistas: borda 2px solid #1C1917 + box-shadow 4px 4px 0px rgba(28,25,23,0.3) |
| Letra (A/B/C/D) | Barra lateral laranja (#FFF7ED + border-right 2px preta), fonte 26-28px bold 900, cor #EA580C |
| Texto alternativas | MAIÚSCULAS, 26-28px bold 700, cor #1C1917, fonte Segoe UI |
| Marca d'água | "@quiz_financas" rotacionada -25°, 3 posições no fundo, opacidade 0.03-0.04, fonte 100-160px |
| Tags | "Balanço Patrimonial" (laranja) + "Fácil/Médio/Difícil" (verde/amarelo/vermelho), borda 2px, sem emojis |
| Rodapé | "Arraste para ver resposta" (cinza #A8A29E) + contador "1 / 5" (laranja) |

**Template mestre**: `templates/quiz_layout_v5.html` (1080×1350px, placeholders para automação).

**Regras visuais críticas** (validado com Fábio — 17/07/2026):
- **Gatilho: fonte SEMPRE 85-95px** — NUNCA encolher fonte pra caber texto. Se o texto for longo (10-12 palavras), quebra em 3 linhas e MANTÉM o impacto. Testado e aprovado com gatilho de 10 palavras a 95px.
- Gatilho é o SOCÃO, pergunta é o desafio — hierarquia visual gatilho (~90px) > pergunta (~42px) > alternativas (~28px)
- **Alternativas: 1 certa + 2 próximas + 1 idiota** — estrutura fixa de 4 alternativas
- NUNCA usar emojis decorativos (🥐📊📈🏪), nem ícones de IA, nem degradês
- NUNCA usar emoji 🔥 no texto do gatilho no JSON — gatilho é texto puro
- Cores das tags de nível: verde #15803D (fácil), laranja escuro #B45309 (médio), vermelho #B91C1C (difícil) — sem圈子 🟢🟡🔴

### Pipeline Playwright para renderização de PNG (VALIDADO ✅ 17/07/2026)

O pipeline HTML → servidor HTTP local → Playwright screenshot → PNG **funciona**. O método `file://` é BLOQUEADO pelo Chromium — é obrigatório usar servidor HTTP.

| Método | Status | Quando usar |
|--------|--------|-------------|
| HTML + servidor HTTP local + Playwright (venv) | ✅ FUNCIONA | Carrosséis, quizzes, layouts tipográficos |
| Python Pillow/matplotlib direto | ✅ FUNCIONA | Gráficos, cards KPI simples |

#### Setup do Playwright (ONE-TIME)

```bash
cd /home/fabiorjvr/Fabricio
python3 -m venv venv
venv/bin/pip install playwright
venv/bin/playwright install chromium
```

#### Script de renderização (validado — servidor HTTP obrigatório)

```python
import http.server, socketserver, threading, time, os
from playwright.sync_api import sync_playwright

PORT = 8777
HTML_DIR = "/home/fabiorjvr/Fabricio"
HTML_FILES = ["slide1.html", "slide2.html", "slide3.html", "slide4.html", "slide5.html"]

# Servidor HTTP em thread separada
def serve():
    os.chdir(HTML_DIR)
    with socketserver.TCPServer(("", PORT), http.server.SimpleHTTPRequestHandler) as httpd:
        httpd.serve_forever()
t = threading.Thread(target=serve, daemon=True)
t.start()
time.sleep(1)

# Renderização
with sync_playwright() as p:
    browser = p.chromium.launch()
    for i, html_file in enumerate(HTML_FILES):
        page = browser.new_page(viewport={'width': 1080, 'height': 1350})
        page.goto(f'http://localhost:{PORT}/{html_file}', wait_until='networkidle', timeout=15000)
        page.screenshot(path=f'{HTML_DIR}/slide_{i+1}.png', full_page=False)
        page.close()
    browser.close()
```

⚠️ **Pitfalls do Playwright:**
- `file://` é bloqueado → sempre usar servidor HTTP local
- Viewport EXATAMENTE 1080×1350 (proporção 4:5 Instagram)
- venv dedicado em `/home/fabiorjvr/Fabricio/venv/` (PEP 668 bloqueia pip global no Mint)
- Playwright sync API (não async) para compatibilidade com execute_code

### Design: Diretrizes Anti-IA (atualizado v5 — 17/07/2026)

Fábio rejeitou explicitamente o estilo "padrão IA":
- ❌ Fontes Inter, Geist, Poppins
- ❌ Degradês (roxo-azul-ciano, laranja-ciano)
- ❌ Cores elétricas (#FF6B35, #00D4FF)
- ❌ Glow effects, glassmorphism, círculos com blur decorativo
- ❌ Ícones de IA (cérebro, robô, rede neural)
- ❌ Emojis decorativos (🥐📊📈🏪) — NENHUM emoji no layout
- ❌ Fundo preto — rejeitado explicitamente

✅ **Preferências validadas (v5 final)**:
- Fundo CREME #FFFBF5 (quente, brasileiro)
- Gatilho: Playfair Display / Georgia serif, itálico, ~90px (MAIOR que tudo)
- Pergunta: Georgia serif, ~42px
- Alternativas: Segoe UI, MAIÚSCULAS, 26-28px, caixas neo-brutalistas (borda 2px preta + sombra 4px)
- Marca d'água: "@quiz_financas" rotacionada -25°, opacidade 0.03-0.04
- Tags sem emojis: cores sólidas com borda 2px (verde=fácil, laranja=médio, vermelho=difícil)
- Cores sólidas, sem degradê — laranja #EA580C como acento único

### Catálogo de JSONs Fonte

Ver `references/json-fonte-quiz.md` para o inventário completo de JSONs disponíveis (Simples Nacional v3, Lucro Presumido, Lucro Real, DRE/KPIs) com status de cada um (pronto / a criar).

### Integração com analista-financeiro-brasil — Quiz com Dados Reais (NOVO v2.1)

A skill `analista-financeiro-brasil` agora mantém um banco central de dados reais (`_universo.json`) extraídos de PDFs oficiais do RI de empresas B3. Após cada análise de balanço, o agente propõe 3 ideias de quiz baseadas em dados REAIS.

O fluxo de integração:

1. `analista-financeiro-brasil` extrai PDF → alimenta `_universo.json` com métricas reais
2. O agente propõe 3 quizzes que ENSINAM conceitos usando os dados reais (NUNCA pergunta óbvia)
3. Fábio aprova ou ajusta a proposta
4. Se aprovado → pipeline de imagem: HTML → Playwright → PNG → WhatsApp
5. Publicação manual no @quiz_financas

**Regras da proposta de quiz (da skill analista-financeiro-brasil):**
- ❌ NUNCA: "Vamos fazer quiz de EBITDA?" (óbvio)
- ❌ NUNCA: "Quem teve lucro maior?" (idiota)
- ✅ ENSINAR um conceito usando o dado real como gancho
- ✅ Gerar CURIOSIDADE — a pessoa erra e quer aprender

**Fonte dos dados reais:** `~/.hermes/finance/data/_universo.json`
- Empresas organizadas por ticker + setor + período
- Dados segregados para conglomerados (ex: Bradesco banco vs seguradora)
- Só entra PDF oficial do RI (foto/print não entra)

### Novo tipo de quiz: Dados Reais da B3

Além dos quizzes numéricos e conceituais existentes, agora há um terceiro modo: quiz com dados reais de balanços publicados.

- **Âncora**: valor extraído do PDF oficial + validado por dupla leitura + delta declarado
- **Contexto**: "No 1T26, o Bradesco reportou..."
- **Exemplo**: "A seguradora do Bradesco teve ROAE de 21,6%. O banco teve 15,8%. Por que a seguradora é mais rentável?"

Este modo usa o pipeline de renderização existente (HTML → Playwright → PNG), mas com dados do `_universo.json` em vez do `banco_conteudo.json`.

1. **Compilar**: `python3 /home/fabiorjvr/Fabricio/compilador.py --output payload.json` — pega um brief do banco, calcula resposta deterministicamente, gera payload fechado com A/B/C/D embaralhadas
2. **Redigir**: preencher `template_quiz.html` com os dados do payload (gatilho, pergunta, opções, fórmula, explicação, código, CTA)
3. **Renderizar**: `venv/bin/python3 /tmp/render_quiz.py` — Playwright/Chromium gera 5 PNGs de 1080×1350px
4. **Entregar**: enviar 5 PNGs no WhatsApp para revisão do Fábio
5. **Postar**: Fábio posta manualmente no @quiz_financas

### Gate de Revisão Pré-Design (REVISÃO DE CONTEÚDO — antes de virar arte)

Este gate nasceu de feedback externo (LLM anônima, 18/07/2026) que expôs falhas recorrentes. Antes de QUALQUER quiz virar HTML/Playwright, o conteúdo deve passar por esta checklist. O Fabricio aplica o gate, registra achados, corrige, e só então gera arte. Para o feedback original completo e a análise de discordâncias, ver `references/feedback-externo-18jul2026.md`.

#### G1 — Consistência do enunciado
- [ ] Mesmo mês/valor no título E na pergunta do slide 1 (nunca "dezembro" num lugar e "janeiro" no outro)
- [ ] Números do slide 5 decorrem dos slides 2-4 (nunca "número solto" sem proveniência)
- [ ] Se há progressão temporal, cada slide declara o período que representa

#### G2 — Correção técnica do código SQL/Python
- [ ] SQL com agregação SEMPRE tem GROUP BY (erro recorrente: SUM(strftime(...)) sem GROUP BY)
- [ ] SQL não projeta coluna não-agregada junto com função de agregação sem GROUP BY
- [ ] Python sem bugs de sintaxe óbvios
- [ ] Código serve ao propósito didático, não é só "enfeite"

#### G3 — Qualidade das alternativas
- [ ] 1 correta + 2 próximas (plausíveis, mesmo domínio) + 1 distrator (idiota, mas da mesma categoria)
- [ ] Nenhuma alternativa é de categoria diferente (ex: A/B/C são métodos de análise, D é fluxo de caixa → quebra a lógica do quiz)
- [ ] Distrator idiota não é absurdo a ponto de tornar a resposta óbvia

#### G4 — Hierarquia do bold
- [ ] Máximo 1-2 palavras em destaque por bloco de texto
- [ ] Bold reservado para palavra-chave de virada (ex: "CUSTO FIXO", "não ENTREGUE")
- [ ] NUNCA frase inteira em bold — quando tudo grita, nada se destaca

#### G5 — Espaço no topo do slide 1
- [ ] Título começa logo abaixo das tags de categoria (sem espaço morto nos primeiros 15% do viewport)
- [ ] Gatilho visível mesmo no preview parado do feed (quem não expande vê o gancho)

#### G6 — Gráfico/visual quando fizer sentido
- [ ] Se o quiz é sobre comparação numérica (ex: 40% vs 2%), incluir gráfico de barra simples
- [ ] Gráfico não substitui o texto — complementa
- [ ] Eixos rotulados, fonte legível em 1080×1350

#### G7 — Rastreabilidade dos números
- [ ] Todo número do slide 5 foi apresentado ou calculado nos slides 2-4
- [ ] Nenhum valor "surpresa" na conclusão (ex: "R$38.000" sem explicar quantos anos passaram)
- [ ] Se há depreciação, declarar: valor de compra, residual, vida útil, tempo decorrido

#### G8 — Vocabulário técnico
- [ ] Nenhum erro de digitação em termos-chave (ex: "eguipamento" → "equipamento")
- [ ] Nenhuma simplificação que distorça o conceito contábil (ex: confundir "despesa" com "custo")
- [ ] Analogias são verificáveis por leigo (ex: Netflix é boa; "partida dobrada é igual balança" não)

### Checklist de Renderização (pós-design)

| ID | Teste | Critério |
|---|---|---|
| T02 | Opções | exatamente A/B/C/D |
| T03 | Resposta | 1 único correct_letter |
| T04 | Unicidade | compilador prova que 3 distratores são falsos |
| T05 | Âncora | fórmula/definição/código/fato aprovado |
| T06 | Cálculo | reproduzido por código (numérico) |
| T12 | Layout | sem overflow em 1080×1350 |
| T14 | PNG | 5 arquivos, 1080×1350 cada |

### Blindagem Anti-Repetição e Anti-Erro (v4.0 — 20/07/2026)

> **NOVIDADES v4.0:** Diário de bordo (`log_publicacao.json`), rodízio semanal forçado, embaralhador de gabarito, ficha médica do quiz, e filosofia "JSON como fonte única de verdade" (nunca inventar exemplos).

#### Regra Mestra: JSON é a fonte de verdade

O quiz NUNCA nasce da cabeça do agente. Nasce do JSON fonte. Isso elimina alucinação em 3 níveis: números (já validados), conceitos (já checados), contexto (negócio se encaixa em qual Anexo/faixa/alíquota confirmado no JSON).

Proibido: "Imagina uma empresa de tecnologia que fatura R$ 200 mil/ano..." sem antes confirmar no JSON que tech = Anexo V, R$200k = 2ª faixa, alíquota efetiva = X%.

#### Diário de Bordo (`log_publicacao.json`)

Arquivo: `/home/fabiorjvr/Fabricio/log_publicacao.json`

Toda vez que um quiz é publicado, registra: data, tema, topico_id usado, dificuldade, posição do gabarito (A/B/C/D). O agente consulta esse arquivo ANTES de gerar o próximo quiz.

Bloqueios:
- Nenhum topico_id reutilizado nos últimos 7 dias corridos
- Nenhum tema repetido em quizzes consecutivos
- Posição da resposta certa não pode repetir nos últimos 3 quizzes (embaralhador)

#### Rodízio Semanal Forçado

O agente NÃO pode escolher o tema — o tema é definido pelo dia da semana:

| Dia | Tema | JSON Fonte | Dificuldade Preferida |
|-----|------|------------|----------------------|
| Segunda | Regime Tributário | simples_nacional_v3, lucro_presumido_v1, lucro_real_v1 | 🟡 médio |
| Quarta | Demonstrativo Financeiro | dre_kpi_v1 | 🔴 difícil |
| Sexta | Decisão Prática / Case | qualquer JSON disponível | 🟢 fácil |
| Terça/Quinta | Tema complementar variado | melhor JSON disponível | alternar |

Sem isso, o agente SEMPRE puxaria Simples Nacional (JSON mais completo). O rodízio garante variedade no feed.

#### Ficha Médica do Quiz (antes de gerar PNGs)

Checklist obrigatório ANTES de renderizar:

1. Slide 1 tem gancho forte? (número surpreendente, provocação, caso real — NUNCA "O que é EBITDA?")
2. Resposta certa não é óbvia? (se 80%+ acertariam sem pensar, refazer)
3. Nível declarado bate com dificuldade real? (🟢=básico, 🟡=raciocínio, 🔴=engana especialista)
4. Cálculos conferidos no JSON fonte? (nunca calcular "de cabeça" — usar execute_code Python)
5. Pelo menos 1 slide mostra dado visual? (mini-tabela, número grande, comparação, gráfico de barra)
6. Pelo menos 1 slide é de decisão prática? ("O que você faria?", "Qual recomendação?", "Você é o gestor")
7. Todas as alternativas são verossímeis? (se tem 1 ridícula, refazer)
8. Gabarito, conceito e fonte são auditáveis?

Se falhar em qualquer item, NÃO gerar imagem. Corrigir e reiniciar.

#### 3 Camadas por Quiz (conceito → cálculo real → decisão)

Regra: no mínimo 1x por semana o quiz é "camada 3" (decisão prática). Resto pode ser mais leve, mas SEMPRE deve ter:

1. CONCEITO (ex: Fator R do Simples Nacional)
2. CÁLCULO REAL (ex: folha 28% da receita? Calcula com Python)
3. DECISÃO (ex: "Você é contador. Cliente tem Fator R de 22%. O que recomenda?")

Quiz que só ensina conceito sem decisão prática = não cumpre a missão de "ensinar a pensar".

#### Embaralhador de Gabarito

Depois de criar a pergunta, o gerador sorteia aleatoriamente qual letra (A/B/C/D) será a correta. Verifica os últimos 3 quizzes no `log_publicacao.json` para garantir que não repetiu posição. Se repetir, re-sorteia.

#### Rotação (cooldown) — mantido da v3

- Assunto: 30 dias
- Subassunto: 14 dias
- Área: máx 2x por semana
- Persona: 7 dias
- Nível: alternar (iniciante → intermediário → avançado → intermediário)
- Gatilho: não repetir semanticamente parecido em 90 dias
- Priorizar: nunca usado > menos usado > mais antigo

#### Cron Job 8h

Job ID: `40e1b3d76915` (Quiz Diário 8h). Dispara todo dia às 8h da manhã, carrega as skills `analista-financeiro-brasil` e `influenciador-digital-brasil`, consulta `log_publicacao.json`, gera quiz, renderiza PNGs, entrega no WhatsApp. Fábio revisa manualmente antes de postar.

---

## Modelos de Referência de Design

Ver `references/modelos-design-instagram.md` para análise completa dos 3 modelos:
1. **RAZÃO** — Carrossel Liquidez Seca (IBM Plex, paleta terrosa, storytelling)
2. **CODEX FINANCE** — Identidade visual anti-IA (Playfair Display, cobre queimado, terminal)
3. **Corporate Memphis / infographic.py** — Gráficos Pillow com cards KPI

### Pitfalls do Quiz — Erros que Fábio Corrigiu

#### Pitfall 0: Gatilho e tamanho de fonte (ATUALIZADO — 17/07/2026)
A regra era "máximo 6-8 palavras". NOVA REGRA: **fonte SEMPRE 85-95px, independente do número de palavras**. Testamos gatilho de 10 palavras ("90% dos donos de padaria erram essa classificação.") em 95px — quebrou em 3 linhas e MANTÉVE o impacto. Não encolher a fonte pra caber o texto. Se precisar, deixa quebrar em mais linhas. O que define impacto é o TAMANHO DA FONTE, não o número de palavras.

#### Pitfall 0.1: Gatilho deve ser MAIOR que a pergunta (NOVO — 17/07/2026)
Hierarquia visual: gatilho (~90px) > pergunta (~42px) > alternativas (~28px). O gatilho é o socão que faz parar de rolar. A pergunta é o desafio que vem depois.

#### Pitfall 0.2: Pergunta DEVE ficar próxima das alternativas (NOVO — 17/07/2026)
Pergunta e alternativas no MESMO bloco flex, gap máximo 18px. NUNCA separar com espaçamento grande — quebra o fluxo de leitura.

#### Pitfall 1: NUNCA revelar a resposta nos cartões de dados
O slide 1 deve mostrar APENAS dados de ENTRADA (ex: ativo circulante, passivo circulante, estoques). NUNCA incluir o resultado calculado como terceiro cartão — isso entrega a resposta antes das alternativas. Se o quiz for liquidez corrente, mostrar só AC e PC (2 cartões). Se for liquidez seca, mostrar AC, estoques e PC (3 cartões). O resultado só aparece no slide 2.

#### Pitfall 2: Escala coerente com a persona
Mapear persona → escala de valores:
- Oficina, padaria, loja de roupas → R$ 50 mil a R$ 500 mil
- Distribuidora, agência de carros → R$ 1 mi a R$ 10 mi
- Indústria, atacarejo, SaaS → R$ 10 mi a R$ 100 mi
- Grandes corporações → R$ 100 mi a R$ 5 bi (quando usar dados reais)

Uma oficina NUNCA vai ter ativo circulante de R$ 364 milhões. Isso quebra a credibilidade da cena.

#### Pitfall 3: Slide 1 poluído = menos engajamento
O plano.md define 6 elementos no slide 1. Colocar mais que isso (gatilho + selo + cena longa + aviso + 3 cartões + 4 opções + dica + rodapé + CTA) polui e afasta. Cortar: texto da cena (deixar só no gancho), reduzir cartões ao essencial, aviso compacto.

#### Pitfall 4: Gatilho DEVE combinar com o indicador
"ESTOQUE TRAVOU." combina com liquidez SECA (tira estoque do cálculo), não com liquidez CORRENTE (inclui estoque). O gatilho precisa ser semanticamente casado com o indicador:
- Liquidez corrente → "DÍVIDA BATEU NA PORTA." ou "FORNECEDOR QUER RECEBER."
- Liquidez seca → "ESTOQUE TRAVOU." ou "SEM VENDER, DÁ PRA PAGAR?"
- Margem líquida → "VENDAS SUBIRAM. O LUCRO?" ou "FATUROU ALTO. SOBROU?"
- EBITDA → "LUCRO APERTOU. MAS O CAIXA?"
- Depreciação → "O ELEVADOR ENVELHECEU. QUANTO ELE PERDEU?"

#### Pitfall 5: EBITDA — Regra de ouro pra nunca errar
EBITDA pode ser calculado de 2 jeitos. A depreciação se comporta diferente em cada um:
- **Partindo da Receita Líquida**: depreciação AINDA NÃO foi descontada → NÃO somar de volta
- **Partindo do EBIT / Lucro Operacional**: depreciação JÁ foi descontada → SOMAR de volta
- **Partindo do Lucro Líquido**: depreciação, juros e impostos JÁ foram descontados → SOMAR todos de volta

NUNCA escrever enunciado ambíguo tipo "custos somaram X, mas dentro disso havia depreciação". Em vez disso, dar o EBIT e pedir pra somar depreciação, OU dar receita e custos sem depreciação inclusa.

#### Pitfall 5.2: SQL sem GROUP BY com agregação — bug recorrente (18/07/2026)

Padrão que apareceu em 2 de 3 temas de uma leva — é erro fácil de cometer e difícil de perceber sem revisão explícita:

```sql
-- ERRADO: coluna não-agregada + SUM sem GROUP BY
SELECT strftime('%m', data) as mes, SUM(valor) as total
FROM contratos WHERE status = 'ativo';

-- CORRETO:
SELECT strftime('%m', data) as mes, SUM(valor) as total
FROM contratos WHERE status = 'ativo'
GROUP BY mes;
```

O Gate G2 (acima) captura isso. NUNCA gerar SQL com agregação sem o GROUP BY correspondente. Em Postgres e MySQL modo estrito isso dá erro de sintaxe.

#### Pitfall 5.3: Número solto no slide 5 (18/07/2026)

Quando o slide 5 usa um valor que o leitor não viu sendo calculado, a credibilidade cai. Exemplo real: "O forno valia R$60.000, hoje vale R$38.000" — sem declarar quantos anos passaram. Corrigir: SEMPRE mostrar o cálculo completo (compra − residual, ÷ vida útil, × tempo decorrido, = valor contábil atual) ou pelo menos declarar "após 4 anos de depreciação, R$38.000".

#### Pitfall 5.1: Slide 3 com terminal de código — técnica (17/07/2026)
O slide 3 agora é FERRAMENTA/DADO. Quando envolver SQL/Python, usar um terminal preto com código colorido (VS Code dark theme: keywords azul #569CD6, strings laranja #CE9178, comentários verde #6A9955, funções amarelo #DCDCAA). Combinar com comparação visual ("Excel: 3h 20min" vs "SQL: 5 seg") pra criar porrada visual. Não precisa de código longo — 4-6 linhas de query já demonstram o ponto. Ver `quiz5_slide3.html` em `/home/fabiorjvr/Fabricio/` como exemplo validado.

### Pitfalls Gerais

- ⛔ NUNCA use fontes Inter, degradês, cores elétricas. Use paletas terrosas e fontes com caráter.
- ⛔ NUNCA fique tentando 100 abordagens diferentes quando uma falha. Se falhou 2x, mude de estratégia.
- ✅ Para Playwright: usar venv dedicado em `/home/fabiorjvr/Fabricio/venv/` (PEP 668 impede pip global no Mint).
- ✅ Confirme tom e formato com Fábio antes de gerar.