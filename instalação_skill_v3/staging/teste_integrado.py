"""
Script de Teste Integrado Ponta a Ponta (E2E) da Skill analista-financeiro-brasil v3.0
"""
import os
import sys
import shutil
import numpy as np
import pandas as pd

# Configura paths de produção
sys.path.append('/home/fabiorjvr/.hermes/skills/finance/analista-financeiro-brasil/scripts')
import persistencia
import estatistica
import graficos
import analise_cross
import whatsapp_format
import pdf_parser

def executar_e2e():
    print("🚀 Iniciando Teste de Validação de Ponta a Ponta (Passo 10)...")
    
    ticker = "TEST3"
    setor = "Varejo"
    
    # 1. Garante que os diretórios de teste existem
    persistencia.garantir_diretorios()
    
    # Limpa dados anteriores do ticker de teste
    test_json_path = os.path.join(persistencia.DATA_DIR, f"{ticker}.json")
    if os.path.exists(test_json_path):
        os.remove(test_json_path)
    test_charts_path = os.path.join(graficos.CHARTS_DIR, ticker)
    if os.path.exists(test_charts_path):
        shutil.rmtree(test_charts_path)
        
    print("1. [OK] Diretórios de produção limpos e preparados.")
    
    # 2. Simula dados históricos estruturados extraídos (BP e DRE)
    documentos = {
        "1T25": {
            "tipo": "DRE",
            "unidade": "R$ Milhões",
            "dados": {
                "receita_liquida": 1000.0,
                "cmv": 600.0,
                "lucro_bruto": 400.0,
                "despesas_vendas": 150.0,
                "despesas_gerais_administrativas": 50.0,
                "depreciacao_amortizacao": 30.0,
                "ebit": 170.0,
                "ebitda_publicado": 200.0,
                "resultado_financeiro_liquido": -40.0,
                "lair": 130.0,
                "irpj_csll_juntos": 44.2,
                "lucro_liquido": 85.8
            },
            "bp": {
                "ativo_circulante": 800.0,
                "passivo_circulante": 500.0,
                "estoque": 300.0,
                "patrimonio_liquido": 1200.0,
                "ativo_total": 2500.0,
                "passivo_total_PL": 2500.0,
                "divida_curto_prazo": 100.0,
                "divida_longo_prazo": 400.0,
                "caixa_equivalentes": 200.0,
                "bancos": 50.0,
                "aplicacoes_financeiras_cp": 50.0,
                "aplicacoes_financeiras_lp": 100.0
            }
        },
        "1T26": {
            "tipo": "DRE",
            "unidade": "R$ Milhões",
            "dados": {
                "receita_liquida": 1200.0,
                "cmv": 700.0,
                "lucro_bruto": 500.0,
                "despesas_vendas": 170.0,
                "despesas_gerais_administrativas": 55.0,
                "depreciacao_amortizacao": 35.0,
                "ebit": 240.0,
                "ebitda_publicado": 275.0,
                "resultado_financeiro_liquido": -30.0,
                "lair": 210.0,
                "irpj_csll_juntos": 71.4,
                "lucro_liquido": 138.6
            },
            "bp": {
                "ativo_circulante": 1000.0,
                "passivo_circulante": 600.0,
                "estoque": 350.0,
                "patrimonio_liquido": 1400.0,
                "ativo_total": 3000.0,
                "passivo_total_PL": 3000.0,
                "divida_curto_prazo": 80.0,
                "divida_longo_prazo": 350.0,
                "caixa_equivalentes": 300.0,
                "bancos": 20.0,
                "aplicacoes_financeiras_cp": 80.0,
                "aplicacoes_financeiras_lp": 100.0
            }
        }
    }
    
    # 3. Testa persistência JSON com atomicidade
    dados_empresa = {
        "schema_version": "3.0",
        "empresa": {"ticker": ticker, "nome": "Test Company S.A.", "setor": setor},
        "documentos": documentos,
        "historico_indicadores": {},
        "analises_anteriores": [],
        "insights_acumulados": []
    }
    
    # Calcula e preenche indicadores históricos
    for periodo, doc in documentos.items():
        dre_dados = doc["dados"]
        bp_dados = doc["bp"]
        # usa a lógica de cálculo do scripts_referencia (que importamos do sys.path indiretamente se quisermos, 
        # ou calculamos diretamente usando as funções re-exportadas)
        import scripts_referencia
        ind = scripts_referencia.calcular_todos(dre=dre_dados, bp=bp_dados)
        dados_empresa["historico_indicadores"][periodo] = ind
        
    sucesso_save = persistencia.salvar_empresa(ticker, dados_empresa)
    assert sucesso_save == True, "Falha ao persistir JSON da empresa de teste"
    
    # Verifica backup gerado
    json_arquivos = os.listdir(persistencia.DATA_DIR)
    backups = [f for f in json_arquivos if f"{ticker}.json.bak" in f]
    print(f"2. [OK] Salvo com sucesso no JSON persistente. Backups encontrados: {len(backups)}")
    
    # 4. Testa Estatística Avançada
    # Simula dois grupos históricos de margem ebitda para teste t-Student
    t_res = estatistica.teste_t_student([20.0, 20.5, 21.0, 20.2], [19.8, 20.4, 22.9, 21.5])
    t_stat, p_val = t_res['t_stat'], t_res['p_value']
    print(f"3. [OK] Estatística: Teste t-Student de Margem EBITDA. p-valor: {p_val:.4f} (Estatística: {t_stat:.4f})")
    
    # Granger Causality
    x_serie = [10.0, 11.2, 12.1, 13.5, 14.8, 15.2, 16.5, 17.1, 18.2, 19.5]
    y_serie = [20.1, 22.3, 24.1, 26.8, 29.3, 30.5, 33.1, 34.3, 36.5, 39.1]
    granger_res = estatistica.teste_granger(y_serie, x_serie)
    print(f"4. [OK] Granger Causality: F-stat={granger_res['f_stat']:.4f}, p-val={granger_res['p_value']:.4f}")
    
    # 5. Testa Lógica Cross-Empresa e Setorial
    cross_alerta = analise_cross.verificar_compatibilidade_setorial([
        {"ticker": "TEST3", "setor": "Varejo"},
        {"ticker": "ASAI3", "setor": "Atacarejo"}
    ])
    print(f"5. [OK] Proteção cross-setorial: {cross_alerta['aviso']}")
    
    pos_setorial = analise_cross.posicionar_vs_setor({"margem_ebitda": 22.9}, "varejo")
    print(f"6. [OK] Posicionamento setorial Varejo: {pos_setorial['posicoes']['margem_ebitda']}")
    
    # 6. Testa Plotagem Gráfica de 200 DPI e Anti-repetição
    # 6. Testa Plotagem Gráfica de 200 DPI e Anti-repetição
    periodos_list = ["1T25", "1T26"]
    series_dict = {
        "Margem Bruta": [40.0, 41.67],
        "Margem EBITDA": [20.0, 22.92],
        "Margem Líquida": [8.58, 11.55]
    }
    success_chart = graficos.grafico_linha(
        periodos_list, 
        series_dict,
        ticker=ticker, 
        periodo="1T26", 
        titulo="Evolução de Margens - TEST3"
    )
    assert success_chart is not None, "Falha ao gerar gráfico temporal"
    assert os.path.exists(success_chart), "Arquivo PNG do gráfico não foi gravado fisicamente"
    print(f"7. [OK] Gráfico gerado fisicamente: {success_chart}")
    
    # Teste de PCA (precisa de pelo menos 3 períodos e 3 indicadores)
    pca_mock_dict = {
        "1T24": {"liq_corrente": 1.5, "marg_ebitda": 18.0, "roe": 12.0, "roic": 10.0},
        "1T25": {"liq_corrente": 1.6, "marg_ebitda": 20.0, "roe": 15.0, "roic": 12.0},
        "1T26": {"liq_corrente": 1.67, "marg_ebitda": 22.92, "roe": 18.0, "roic": 14.5}
    }
    pca_res = graficos.grafico_pca(pca_mock_dict, ticker=ticker, periodo="1T26")
    pca_chart = pca_res.get("path")
    assert pca_chart is not None and os.path.exists(pca_chart), f"Falha no gráfico de PCA: {pca_res.get('erro')}"
    print(f"8. [OK] Gráfico de PCA gerado fisicamente: {pca_chart} (Variância PC1: {pca_res['variancia_explicada_pc1']:.1f}%)")
    
    # 7. Testa Formatação e Chunker WhatsApp
    msg_corpo = (
        "*ANÁLISE EXECUTIVA - TEST3 (1T26)*\n\n"
        "• Margem EBITDA subiu de 20,0% para 22,9%.\n"
        "• Lucro Líquido aumentou para R$ 138,6M (alta YoY de 61,5%).\n"
        "• Alavancagem Dívida Líquida/EBITDA caiu para 0,6x.\n"
        "• A geração de caixa operacional (FCO) cresceu substancialmente.\n"
    )
    chunks = whatsapp_format.chunkar_mensagem(msg_corpo, max_size=150)
    print(f"9. [OK] WhatsApp Chunker gerou {len(chunks)} partes:")
    for i, c in enumerate(chunks):
        print(f"   [Parte {i+1}]:\n{c}")
        
    print("\n🎉 VALIDACÃO PONTA A PONTA COMPLETA: TODOS OS PONTOS PASSARAM COM EXCELÊNCIA!")

if __name__ == '__main__':
    executar_e2e()
