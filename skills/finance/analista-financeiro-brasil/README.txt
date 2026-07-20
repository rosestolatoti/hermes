═══════════════════════════════════════════════════════════════════════════════════════
README — Skill analista-financeiro-brasil v3.0
═══════════════════════════════════════════════════════════════════════════════════════

🎯 O QUE É
  Skill para o Hermes Agent (via WhatsApp) que analisa demonstrativos contábeis
  brasileiros (DRE, BP, DFC). 150+ indicadores, persistência por empresa,
  estatística sob demanda, 20+ tipos de gráfico com sistema anti-repetição.

📦 CONTEÚDO (12 arquivos)
  00_INDEX.txt              ← comece por aqui
  01_SKILL_MASTER.txt       ← entry point da skill
  02_WORKFLOW_FSM.txt       ← máquina de estados completa
  03_DICIONARIO.txt         ← 150+ indicadores com fórmulas
  04_CONVENCOES_BR.txt      ← CPC, IRPJ/CSLL, JCP, sinal de números
  05_ESTATISTICA.txt        ← quando/como aplicar estatística
  06_GRAFICOS.txt           ← 20+ tipos + sistema anti-repetição
  07_PERSISTENCIA.txt       ← schema JSON + paths
  08_OCR_PROMPTS.txt        ← prompts visão específicos
  09_WHATSAPP_FORMAT.txt    ← regras de saída
  10_TRATAMENTO_ERROS.txt   ← edge cases + auto-teste
  scripts_referencia.py     ← código Python (chamar via execute_code)

🚀 DEPLOY (3 PASSOS)
  PASSO 1: Copie os 11 .txt para ~/.hermes/skills/finance/analista-financeiro-brasil/
  PASSO 2: Copie scripts_referencia.py para ~/.hermes/finance/scripts_referencia.py
  PASSO 3: No Hermes Agent, registre a skill:
           name: "analista-financeiro-brasil"
           version: "3.0"
           entry_point: "01_SKILL_MASTER.txt"
           auxiliary_files: ["00_INDEX.txt", "02-10"]
           code_files: ["scripts_referencia.py"]

✅ VALIDAÇÃO (rodar antes de usar)
  $ cd ~/.hermes/finance
  $ python3 scripts_referencia.py
  
  Resultado esperado:
  {
    "tudo_ok": true,
    "testes": {
      "parse_br": true, "safe_div": true, "indicadores_assai": true,
      "validador_assai": true, "nopat_prejuizo": true,
      "zscore": true, "regressao": true
    },
    "resumo": "7/7 testes passaram"
  }

🧪 TESTE RÁPIDO PELO WHATSAPP
  1. Mande uma foto do DRE da Assaí 1T26 (qualquer release)
  2. Espere a skill detectar e perguntar: "salvar assim?"
  3. Responda "s"
  4. Espere: "como quer a análise? (a) só (b) YoY (c) QoQ (d) multi"
  5. Responda "b"
  6. Receba análise completa em 6 mensagens + 3-5 gráficos

📊 DEPENDÊNCIAS
  Python: numpy, pandas, matplotlib, scipy, seaborn
  Hermes: vision_analyze, execute_code, read_file, write_file, edit_file,
          list_files, send_message, send_image, send_document

🆚 MUDANÇAS vs v2.0
  v2.0 (anterior):                         v3.0 (atual):
  ✗ Validador confundia sinais BR          ✓ Normalização no parser ANTES
  ✗ Cobertura juros divisor=1              ✓ safe_div + NaN explícito
  ✗ NOPAT quebrava em prejuízo             ✓ taxa_ir = 0 se LAIR ≤ 0
  ✗ Dívida Líquida só Caixa                ✓ Caixa + Bancos + Aplic CP/LP
  ✗ Defaults 0/inf mascaravam              ✓ None propaga, validador marca
  ✗ Sem parser BP/DFC                      ✓ Parsers dedicados
  ✗ 23 fórmulas vazias no dicionário        ✓ 100% completas (150+)
  ✗ Sem testes                             ✓ 7 testes automáticos
  ✗ Markdown no WhatsApp                   ✓ Formatador nativo WA
  ✗ Sem persistência                       ✓ JSON por empresa + índice
  ✗ Sem gráficos                           ✓ 20+ tipos, anti-repetição
  ✗ Sem estatística                        ✓ 12 testes estatísticos
  ✗ Sem perguntar escopo                   ✓ SEMPRE pergunta (a/b/c/d)
  ✗ Sem cross-empresa                      ✓ /cross ASAI3 RENNER

💡 COMANDOS EXTRAS
  /testar          → roda auto-teste
  /cruzar X Y      → compara 2+ empresas
  /cross X Y       → sinônimo de /cruzar
  /stats           → análise estatística completa
  /whatif          → simulação de cenários
  /valuation       → DCF simplificado
  /leigo           → modo didático
  /exportar        → gera planilha Excel
  /preferencias    → configura preferências persistentes
  /status          → lista empresas salvas

📞 SUPORTE
  Erros: ver 10_TRATAMENTO_ERROS.txt
  Dúvidas: revisar 00_INDEX.txt e 01_SKILL_MASTER.txt
  Auto-teste: rodar `python3 scripts_referencia.py`

═══════════════════════════════════════════════════════════════════════════════════════
Versão 3.0 — 2026-07-08
Auto-teste: 7/7 ✅
Pipeline end-to-end validado contra Assaí 1T26 vs 1T25
═══════════════════════════════════════════════════════════════════════════════════════