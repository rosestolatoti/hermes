# Banco de Questões — @quiz_financas v3.0

## Virada Conceitual (Julho/2026)

Fábio decidiu migrar de quizzes de cálculo para **quizzes conceituais com contexto de negócio real**. A diferença:

- ❌ ANTES: "Quanto é 15% de R$ 3.200?" (cálculo puro, engessado)
- ✅ AGORA: "Numa padaria, qual item é Ativo Imobilizado?" (conceito + contexto real)

## Filosofia do Projeto (Fábio — 17/07/2026)

O @quiz_financas existe para **PROVAR que dado > intuição**. O empreendedor brasileiro médio:

- Precifica de qualquer jeito, usa heurísticas e vieses
- Acha que é o mais rico do bairro → assume que empresa tá bem
- Confunde patrimônio pessoal com saúde da empresa
- Usa desculpas de gastos como "investimentos" ("tenho agência de viagem, então tenho que viajar — é marketing")
- Mistura dinheiro pessoal com caixa da empresa (Pj+PF)
- Acha que 10 seguidores = bom retorno
- Não gosta de DRE, DFC, acha que é besteira
- Pega Pronampe 400k sem análise de viabilidade (só vê os 400k, não os 10k/mês)
- Botar ego na frente: "quero 100 lojas" E às vezes se fode pelo ego

**O quiz ataca isso diretamente.** Cada pergunta mostra que "achar" não é "saber". Conceito puro não muda a vida do comerciante humilde — o conceito precisa vir acompanhado de APLICAÇÃO PRÁTICA no negócio dele.

### Padrão de alternativas (validado 17/07/2026)

Cada quiz tem EXATAMENTE 4 alternativas estruturadas assim:
- **1 correta** — a certa
- **2 próximas** — plausíveis, confundem quem sabe "mais ou menos"
- **1 idiota** — erro conceitual básico óbvio pra quem estudou o tema

### Monetização — Funil de 3 camadas

1. **Quiz diário (GRÁTIS)** → aquisição de audiência, mostra que "você não sabe tanto quanto acha"
2. **Análises de balanços reais (middle)** → usa o motor PDF da skill `analista-financeiro-brasil` pra mostrar análises de empresas B3 reais (CML3, etc.) → "quer aprender a fazer isso? Link na bio"
3. **Produto/mentoria (PAGO)** → curso de leitura de balanço, mentoria de gestão financeira pra PMEs, skill de análise como serviço ("mande seu balanço, devolvo relatório")

## Formato do Banco (JSON)

Arquivo: `/home/fabiorjvr/Fabricio/banco_questoes.json`

```json
{
  "id": 1,
  "categoria": "Balanço Patrimonial",
  "segmento": "Padaria",
  "nivel": "facil",
  "gatilho": "🔥 Numa padaria, isso aqui separa quem sabe contabilidade de quem só decora nome de conta.",
  "pergunta": "Qual item se classifica como Ativo Imobilizado numa padaria?",
  "alternativas": ["Farinha em estoque", "Forno industrial", "Conta a receber de cliente corporativo", "Dinheiro em caixa"],
  "correta": 1,
  "explicacao": "Forno industrial é bem durável, usado na operação — não é estoque, não é financeiro, não é direito a receber."
}
```

- `correta`: índice 0-based da alternativa correta (0=A, 1=B, 2=C, 3=D)
- `alternativas`: array de 4 strings
- `segmento`: contexto de negócio real
- `nivel`: "facil", "medio" ou "dificil"

## Segmentos de Negócio

| Segmento | Emoji | Exemplos típicos |
|----------|-------|-------------------|
| Padaria | 🥐 | Forno industrial, farinha em estoque, pão-fiado, fluxo de caixa |
| Mercado/Supermercado | 🛒 | Giro de estoque, perecíveis, ruptura, margem, funcionários |
| Loja de Roupa | 👕 | Estoque sazonal encalhado, margem, capital de giro, fornecedor |
| Uber/Transportadora | 🚗 | Combustível, depreciação do veículo, manutenção, valor da corrida |
| Bar/Restaurante | 🍺 | CMV bebida, desperdício, ticket médio, fluxo de caixa |
| Academia | 🏋️ | Receita recorrente (MRR), inadimplência, churn, aluno vs mensalidade |
| Salão de Beleza | 💇 | Serviço vs produto, margem, agenda ociosa, ticket médio |
| Oficina Mecânica | 🔧 | Peças vs mão de obra, estoque de peças, giro, markup |
| Pequena Indústria | 🏭 | Matéria-prima, produto em processo, custo fixo, lote econômico |
| Banco (Grande) | 🏦 | Basileia, spread, PDD, ROAE, alavancagem — difícil |
| SaaS/Tech | 💻 | MRR/ARR, CAC, LTV, churn, EBITDA, valuation |
| Distribuidora | 🚚 | Margem atacado, prazo médio, NCG, efeito tesoura |
| Farmácia | 💊 | Mix de produtos, margem por categoria, Convênio x Balcão |

## Níveis de Dificuldade

| Nível | Tag | Público | % da Leva |
|-------|-----|---------|-----------|
| 🟢 Fácil | Conceito básico, leigo entende | Iniciante | ~30% |
| 🟡 Médio | Aplicação prática, exige algum conhecimento | Estudante/Profissional Jr | ~40% |
| 🔴 Difícil | "1% dos gestores sabe essa" — porrada no ego | Profissional experiente | ~30% |

Regra: o difícil NÃO é "cálculo impossível" — é conceito que até gestor experiente erra (Fleuriet, equivalência patrimonial, WACC, DIFAL, CFOP).

## Estrutura do Quiz (5 Slides) — atualizado 17/07/2026 v3.1

| Slide | Função | Conteúdo |
|-------|--------|----------|
| 1 — Pergunta | Engajar | Gatilho (85-95px) + pergunta + A/B/C/D (1 certa, 2 próximas, 1 idiota) |
| 2 — Conceito Errado | Provocar | "Se tu marcou X, caiu na armadilha que 90% dos gestores caem..." Mostra o raciocínio que leva ao erro |
| 3 — Ferramenta/Dado | Demonstrar | Terminal SQL/Python com código real colorido, gráfico comparativo, estatística (boxplot, z-score, mediana). Pode ter comparação Excel vs SQL ("3h 20min vs 5 seg") |
| 4 — Aplicação Prática | Conectar | "Na tua padaria, isso significa..." Cenário real com números daquele segmento + ação concreta ("Faz isso amanhã: abre teu CMV e divide por...") |
| 5 — Resposta + CTA | Fechar | Resposta correta destacada em verde + explicação curta + CTA ("Teu concorrente já faz isso. E tu?" / "Salva esse post") |

### Exemplo completo (quiz "Teu estoque tá MENTINDO pra ti")

```
Slide 1: Gatilho "Teu estoque tá MENTINDO pra ti." + "O que mostra QUAIS produtos tão sugando teu caixa em segundos?"
         A) Feeling do gerente (idiota) / B) Curva ABC com 1 query SQL (certa) / C) Planilha Excel com PROCV (próxima) / D) Contar caixa no fim do dia (idiota)
Slide 2: Caixa vermelha: "Tu marcou A ou D? Tua gestão é ACHISMO." + Caixa verde: "20% dos produtos geram 80% do lucro. O resto é peso mortal."
Slide 3: TERMINAL PRETO com código SQL colorido (SELECT produto, SUM(faturamento) FROM vendas GROUP BY produto ORDER BY total DESC) + comparação Excel 3h20min vs SQL 5seg
Slide 4: "Pão francês gera 40% da receita. Torta alemã gera 2%. Tu gasta o mesmo tempo nos dois." + "Para de produzir o que não gira. Aumenta o que vende."
Slide 5: Resposta B em verde + "Curva ABC classifica por impacto real. Em SQL roda em segundos. Em Excel demora 3h e ainda erra." + CTA preto: "Teu concorrente já faz isso. E TU?"
```

## Gatilhos — Taxonomia de 3 Níveis (validado 17/07/2026)

O gatilho NÃO é uma afirmação — é uma ACUSAÇÃO INDIRETA ou DESAFIO DIRETO que cria lacuna de curiosidade.

### Nível 1 — Afirmações (FRACO — NÃO USAR no slide 1)
"Caixa vale mais que lucro." / "EBITDA não é lucro." / "Lucro não paga boleto."
>> A pessoa lê, concorda e rola o feed. Use como título do slide 5 (resposta), NUNCA como gatilho.

### Nível 2 — Acusações Indiretas (OURO — usar sempre que possível)
"Seu contador nunca explicou isso." / "Você está comemorando o número errado." / "Seu financeiro está escondendo um problema." / "90% erram essa pergunta." / "A maioria dos gestores erra aqui." / "Você está olhando o indicador errado." / "Você tá comemorando lucro que ainda não entrou no caixa." / "Seu concorrente já entendeu isso. E você?"
>> Cria desconforto + curiosidade. O cérebro quer preencher a lacuna.

### Nível 3 — Desafios Diretos (PORRADA NO EGO)
"Você NÃO ENTENDE de estoque." / "Aposto que você responderia errado." / "Você confunde lucro e caixa?" / "Você decide ou chuta?" / "Seu lucro é MENTIRA." / "Você realmente entende seu negócio?"
>> Mexe com ego masculino empresarial. Ideal pra público gestor/dono.

### Regras rígidas
- Gatilho: SEMPRE Nível 2 ou 3 (NUNCA Nível 1)
- SEMPRE quebrado em 2 linhas no layout (com `<br>`)
- Uma palavra-chave em LARANJA (#EA580C) — a palavra da provocação
- **Fonte SEMPRE entre 85-95px** — NUNCA encolher a fonte pra caber texto longo. Se o texto for longo (10-12 palavras), a fonte quebra em 3 linhas naturalmente e MANTÉM o impacto. Testado e aprovado por Fábio em 17/07/2026.
- Exemplos curtos (4-6 palavras): "Seu lucro é MENTIRA." (94px) / "Você NÃO ENTENDE de estoque." (90px)
- Exemplos médios (7-10 palavras): "90% dos donos de padaria erram essa classificação." (95px, 3 linhas)
- Exemplos longos (11-13 palavras): "O problema da sua empresa está escondido nessa linha da DRE." (85px, funciona mas perde um pouco do soco visual)
- **Não usar emoji 🔥 no gatilho do JSON** — o gatilho é texto puro, a formatação visual (cor, tamanho) fica no template HTML

## Pipeline de Renderização (HTML → PNG)

Setup (one-time):
```bash
cd /home/fabiorjvr/Fabricio
python3 -m venv venv
venv/bin/pip install playwright
venv/bin/playwright install chromium
```

Renderização (validado 17/07/2026):
```python
# Servidor HTTP local + Playwright no mesmo script
import http.server, socketserver, threading, time, os
from playwright.sync_api import sync_playwright

PORT = 8777
HTML_DIR = "/home/fabiorjvr/Fabricio"

# Inicia servidor em thread
def serve():
    os.chdir(HTML_DIR)
    with socketserver.TCPServer(("", PORT), http.server.SimpleHTTPRequestHandler) as httpd:
        httpd.serve_forever()
t = threading.Thread(target=serve, daemon=True)
t.start()
time.sleep(1)

# Renderiza
with sync_playwright() as p:
    browser = p.chromium.launch()
    for i, html_file in enumerate(html_files):
        page = browser.new_page(viewport={'width': 1080, 'height': 1350})
        page.goto(f'http://localhost:{PORT}/{html_file}', wait_until='networkidle', timeout=15000)
        page.screenshot(path=f'{HTML_DIR}/slide_{i+1}.png', full_page=False)
        page.close()
    browser.close()
```

⚠️ Pitfalls:
- Playwright precisa de servidor HTTP (file:// bloqueado pelo Chromium)
- Usar venv dedicado (PEP 668 bloqueia pip global no Mint)
- Viewport EXATAMENTE 1080×1350 (proporção 4:5 do Instagram)

## Layout — V5 Neo-Brutalista (aprovado 17/07/2026)

Após 5 iterações (v2→v3→v4→v5) com feedback do Fábio, o layout final é o Neo-Brutalista V5. Os 3 templates antigos foram substituídos.

### Especificação

| Elemento | Especificação |
|----------|---------------|
| Fundo | #FFFBF5 (creme quente brasileiro) |
| Gatilho | Georgia/Playfair serif, ~90px, itálico, bold 900, palavra-chave em laranja #EA580C, quebrado em 2 linhas |
| Pergunta | Georgia serif, ~42px, bold 700, cor #44403C, no MESMO bloco das alternativas (gap ≤18px) |
| Alternativas | Caixas neo-brutalistas: borda 2px #1C1917 + box-shadow 4px 4px 0px rgba(28,25,23,0.3) |
| Letra A/B/C/D | Barra lateral laranja (#FFF7ED + border-right preta 2px), 26-28px bold 900 |
| Texto alternativas | MAIÚSCULAS, 26-28px bold 700, Segoe UI |
| Marca d'água | "@quiz_financas" rotacionada -25°, 3 posições, opacidade 0.03-0.04 |
| Tags | Categoria (laranja) + Nível (verde/amarelo/vermelho conforme dificuldade), borda 2px, SEM emojis |

### Hierarquia visual (regra de ouro)
Gatilho (~90px) > Pergunta (~42px) > Alternativas (~28px). O gatilho é o socão que faz parar de rolar o feed.

Template mestre: `templates/quiz_layout_v5.html` (1080×1350px).