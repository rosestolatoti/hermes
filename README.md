# 🤖 FABRICIO — Agente Pessoal de IA

> *Fabricio é o agente pessoal do Fábio, nomeado em homenagem ao filho. Roda sobre o **[Hermes Agent](https://github.com/NousResearch/hermes-agent/)** e se comunica exclusivamente via WhatsApp.*

---

## 📐 Arquitetura do Sistema

```
📱 WhatsApp ──▶ Bridge Node.js/Baileys ──▶ Gateway Python ──▶ DeepSeek V4 Pro (NVIDIA)
                                          │
                                          ├── 📄 SOUL.md — Personalidade
                                          ├── 🧠 Memória + FTS5 — Recall de conversas
                                          ├── ⚙️ Skills — analista-financeiro-brasil v3.1 + influenciador-digital-brasil
                                          ├── 📊 finance/data/ — Dados de empresas B3
                                          ├── 🎯 @quiz_financas — Pipeline Quiz Diário
                                          └── 🔊 Edge TTS — Voz pt-BR-AntonioNeural
```

---

## 🎯 Projeto Principal: @quiz_financas (Instagram)

Pipeline automatizado que gera 5 slides de quiz educacional sobre finanças brasileiras:

```
JSON fonte ──▶ Compilador Python ──▶ HTML 1080×1350 ──▶ Playwright ──▶ 5 PNGs ──▶ WhatsApp
```

### Como funciona:

1. **Fonte de verdade**: JSON com conceitos e dados reais (Lei Complementar 123/2006, LC 214/2025, B3)
2. **Quiz conceitual**: não decoreba — cada quiz ensina um CONCEITO via caso prático
3. **3 camadas**: conceito → cálculo real → decisão (camada 1, 2, 3)
4. **Cron diário**: quiz pronto às 8h da manhã, Fábio revisa antes de publicar
5. **Blindagem**: log de publicação + rodízio de temas + checklist de qualidade 6 itens

### Temas (em expansão):

| Semana | Tema | JSON Fonte |
|---|---|---|
| Segunda | Regime Tributário | `simples_nacional_v3.json` | 
| Quarta | Demonstrativos Financeiros | `dre_kpi_v1.json` (planned) |
| Sexta | Decisão Prática | varia |

### Layout do Quiz:
- 5 slides 1080×1350
- ↓ Layout V5 Neo-Brutalista (paleta prata/dourado/cobre + azul acinzentado)
- Slidar 1: gatilho provocativo (laranja, itálico)
- Slidar 3: mini-tabela ou dado visual
- Slidar 5: explicação + gabarito

---

## 🧠 Skills Ativas

### `analista-financeiro-brasil` v3.1 (622 linhas)
- Análise profissional de DRE, BP, DFC com 150+ indicadores
- Pipeline anti-erro: dupla extração + delta declarado + JSON canônico
- Motor de compreensão PDF (5 fases)
- Cross-empresa com proteção setorial
- Gabarito de regressão (caso Camil CML3)

### `influenciador-digital-brasil` (573 linhas)
- Pipeline quiz conceitual v3 com 3 camadas
- 3 layouts HTML de referência
- Gate de revisão G1-G8 antes de gerar PNG
- Checklist de qualidade auditável

---

## 📊 Dados Financeiros

### Estrutura:
```
Fabricio/
├── estrutura_tributaria/
│   ├── simples_nacional_v3.json (44 KB, 20 blocos)
│   └── relatoriopasso_v3.md
├── estrutura_negocio/
│   └── (em construção)
├── log_publicacao.json — Diário de bordo quiz
└── *.png — Quizzes gerados
```

### Fonte:
- **PDFs oficiais do RI** (B3) → entram no sistema
- **Fotos/prints/sites terceiros** → NÃO entram
- **Lei seca**: Planalto.gov.br (LC 123/2006, LC 214/2025)

### Empresas atuais:
- **Bradesco (BBDC4)** — 1T26, _universo.json
- **Camil (CML3)** — 3 períodos, CML3.json

---

## 🔐 Segurança

- ✅ API keys NUNCA commitadas (`.gitignore` blindado)
- ✅ Sessão WhatsApp e `auth.json` NUNCA no GitHub
- ✅ `state.db` e credenciais de conversa NUNCA versionados
- ✅ Repositório **PRIVADO** (rosestolatoti/hermes)
- Somente Fábio e colaboradores autorizados têm acesso

---

## 🚀 Operação

### Sistema:
- **Sistema Operacional**: Linux Mint (Ubuntu-based)
- **Python**: 3.12 com `uv` para pacotes
- **Node**: Bridge.js via Baileys
- **Playwright**: Chromium headless para gerar PNGs

### Comandos rápidos:
```bash
# Status dos serviços
systemctl --user status fabricio-bridge
systemctl --user status hermes-gateway

# Ver quizás do dia
ls -la ~/Fabricio/quiz_*.png

# Ver log de publicação
cat ~/Fabricio/log_publicacao.json
```

---

## 📈 Próximos Passos

- [x] Simples Nacional v3 (10/07)
- [x] Blindagem de segurança (Git, .gitignore, credenciais)
- [x] Cron de quiz diário (08:00)
- [ ] Lucro Presumido v1 (JSON + quiz)
- [ ] Lucro Real v1 (JSON + quiz)
- [ ] DRE/KPIs v1 (JSON + quiz)
- [ ] Oracle Cloud Free Tier (24/7)
- [ ] Banco de 100+ perguntas pré-validadas
- [ ] Pipeline YouTube Shorts

---

*Fabricio é mais do que um assistente — é um sistema vivo, adaptativo e educador.*