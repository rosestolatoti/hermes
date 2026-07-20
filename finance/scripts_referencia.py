"""
═══════════════════════════════════════════════════════════════════════════════════════
SCRIPTS DE REFERÊNCIA CONSOLIDADO — analista-financeiro-brasil v3.0
═══════════════════════════════════════════════════════════════════════════════════════

Entry point unificado dos scripts Python para o LLM.
Delega para submódulos na pasta da skill para manter a organização limpa.
"""
import os
import sys
import json
import numpy as np
import pandas as pd
from datetime import datetime

# Adiciona diretório de scripts da skill ao path para imports modulares
SKILL_SCRIPTS_PATH = os.path.expanduser("~/.hermes/skills/finance/analista-financeiro-brasil/scripts")
if SKILL_SCRIPTS_PATH not in sys.path:
    sys.path.append(SKILL_SCRIPTS_PATH)

# Imports modulares dos novos recursos implementados
try:
    import persistencia
    import estatistica
    import graficos
    import analise_cross
    import whatsapp_format
    import pdf_parser
except ImportError as e:
    print(f"Erro ao importar módulos modulares da skill: {e}")

# ═══════════════════════════════════════════════════════════════════════════════
# RE-EXPORTANDO APIS DOS SUBMÓDULOS PARA RETROCOMPATIBILIDADE E FÁCIL ACESSO
# ═══════════════════════════════════════════════════════════════════════════════

# Persistência
carregar_empresa = persistencia.carregar_empresa
salvar_empresa = persistencia.salvar_empresa
cruzar_empresas = persistencia.cruzar_empresas
garantir_diretorios = persistencia.garantir_diretorios

# Estatística
calcular_zscore = estatistica.calcular_zscore
regressao_linear = estatistica.regressao_linear
teste_t_student = estatistica.teste_t_student
teste_anova = estatistica.teste_anova
teste_durbin_watson = estatistica.teste_durbin_watson
teste_granger = estatistica.teste_granger

# Gráficos e PCA
escolher_graficos = graficos.escolher_graficos
grafico_waterfall = graficos.grafico_waterfall
grafico_linha = graficos.grafico_linha
grafico_radar = graficos.grafico_radar
grafico_boxplot = graficos.grafico_boxplot
grafico_heatmap_correlacao = graficos.grafico_heatmap_correlacao
grafico_barras_agrupadas = graficos.grafico_barras_agrupadas
grafico_pca = graficos.grafico_pca
grafico_tabela_indicadores = graficos.grafico_tabela_indicadores

# Cross-Empresa / Normalização
verificar_compatibilidade_setorial = analise_cross.verificar_compatibilidade_setorial
posicionar_vs_setor = analise_cross.posicionar_vs_setor
comparar_empresas = analise_cross.comparar_empresas

# WhatsApp
chunkar_mensagem = whatsapp_format.chunkar_mensagem
formatar_para_whatsapp = whatsapp_format.formatar_para_whatsapp
formatar_numero_br = whatsapp_format.formatar_numero_br
montar_resumo_executivo = whatsapp_format.montar_resumo_executivo

# PDF Parser
extrair_tabelas_pdf = pdf_parser.extrair_tabelas_pdf
parse_resultado_completo = pdf_parser.parse_resultado_completo

# ═══════════════════════════════════════════════════════════════════════════════
# CÁLCULOS E VALIDACÕES FINANCEIRAS BÁSICAS (NATIVOS DO ARQUIVO)
# ═══════════════════════════════════════════════════════════════════════════════

def safe_div(a, b):
    """Divisão segura. Retorna None se dados faltam ou divisor é zero."""
    if a is None or b is None or b == 0:
        return None
    return a / b

def parse_br(s):
    """Normaliza números brasileiros/contábeis para float."""
    if s is None:
        return 0
    if isinstance(s, (int, float)):
        return float(s)
    s = str(s).strip()
    if not s or s in ['-', '–', '—', '.', ',']:
        return 0
    import re
    s = re.sub(r'^(R\$|US\$|BRL|€|\$)\s*', '', s)
    s = s.strip()
    negativo = False
    if '(' in s and ')' in s:
        negativo = True
        s = s.replace('(', '').replace(')', '')
    s = s.strip()
    if not s:
        return 0
    
    tem_virgula = ',' in s
    tem_ponto = '.' in s
    if tem_virgula and tem_ponto:
        if s.rfind(',') > s.rfind('.'):
            s = s.replace('.', '').replace(',', '.')
        else:
            s = s.replace(',', '')
    elif tem_virgula and not tem_ponto:
        if s.count(',') > 1:
            s = s.replace(',', '')
        else:
            partes = s.split(',')
            if len(partes) == 2 and len(partes[1]) == 3 and partes[1].isdigit():
                s = partes[0] + partes[1]
            else:
                s = s.replace(',', '.')
    elif tem_ponto and not tem_virgula:
        partes = s.split('.')
        if len(partes) > 2:
            s = s.replace('.', '')
        elif len(partes) == 2 and len(partes[1]) == 3 and partes[1].isdigit():
            s = partes[0] + partes[1]
            
    try:
        val = float(s) if s else 0
        return -val if negativo else val
    except ValueError:
        return 0

def validar_dre(dre: dict, tolerancia_abs: float = 1.0) -> dict:
    """Valida integridade matemática da DRE."""
    erros = []
    avisos = []
    
    if dre.get('lucro_bruto') and dre.get('receita_liquida') and dre.get('cmv'):
        lb_calc = dre['receita_liquida'] - dre['cmv']
        diff = dre['lucro_bruto'] - lb_calc
        if abs(diff) > tolerancia_abs:
            avisos.append(
                f"LB: declarado {dre['lucro_bruto']:.1f} vs RL-CMV {lb_calc:.1f} (diff {diff:.1f}). D&A Logística dentro do CMV ou deduções."
            )
            
    if dre.get('ebit'):
        componentes = ['lucro_bruto', 'despesas_vendas', 'despesas_gerais_administrative', 
                       'despesas_gerais_administrativas', 'resultado_equivalencia_patrimonial', 
                       'outras_despesas_operacionais', 'depreciacao_amortizacao']
        # despesas_gerais_administrative é variação de chave comum
        dga = dre.get('despesas_gerais_administrativas') or dre.get('despesas_gerais_administrative') or 0
        ebit_calc = (
            dre.get('lucro_bruto', 0)
            - dre.get('despesas_vendas', 0)
            - dga
            + dre.get('resultado_equivalencia_patrimonial', 0)
            - dre.get('outras_despesas_operacionais', 0)
            - dre.get('depreciacao_amortizacao', 0)
        )
        if abs(dre['ebit'] - ebit_calc) > tolerancia_abs:
            erros.append(
                f"EBIT: declarado {dre['ebit']:.1f} ≠ cálculo bottom-up {ebit_calc:.1f} (diff {dre['ebit'] - ebit_calc:.1f})"
            )
            
    if dre.get('ebitda_publicado') and dre.get('ebit'):
        da_total = abs(dre.get('depreciacao_amortizacao', 0))
        da_total += abs(dre.get('depreciacao_logistica', 0))
        ebitda_calc = dre['ebit'] + da_total
        diff = dre['ebitda_publicado'] - ebitda_calc
        if abs(diff) > tolerancia_abs:
            if abs(diff) <= 50 and dre.get('depreciacao_logistica') is None:
                avisos.append(
                    f"EBITDA: declarado {dre['ebitda_publicado']:.1f} vs EBIT+D&A {ebitda_calc:.1f}. Há D&A Logística fragmentada no CMV."
                )
            else:
                erros.append(
                    f"EBITDA: declarado {dre['ebitda_publicado']:.1f} ≠ EBIT+D&A_total {ebitda_calc:.1f} (diff {diff:.1f})."
                )
                
    if dre.get('lair') and dre.get('ebit') and dre.get('resultado_financeiro_liquido'):
        lair_calc = dre['ebit'] + dre['resultado_financeiro_liquido']
        if abs(dre['lair'] - lair_calc) > tolerancia_abs:
            avisos.append(
                f"LAIR: declarado {dre['lair']:.1f} ≠ EBIT+ResFin {lair_calc:.1f}"
            )
            
    if dre.get('lucro_liquido') and dre.get('lair'):
        ir_total = abs(dre.get('irpj_csll_juntos', 0) or 
                      (abs(dre.get('irpj', 0)) + abs(dre.get('csll', 0))))
        ll_calc = dre['lair'] - ir_total
        if abs(dre['lucro_liquido'] - ll_calc) > tolerancia_abs:
            erros.append(
                f"LL: declarado {dre['lucro_liquido']:.1f} ≠ LAIR-IR {ll_calc:.1f} (diff {dre['lucro_liquido'] - ll_calc:.1f})"
            )
            
    return {
        'valido': len(erros) == 0,
        'erros': erros,
        'avisos': avisos,
        'severidade': 'CRITICA' if erros else 'OK' if not avisos else 'LEVE'
    }

def validar_bp(bp: dict, tolerancia_abs: float = 1.0) -> dict:
    """Valida Balanço Patrimonial: Ativo = Passivo + PL."""
    erros = []
    if bp.get('total_ativo') and bp.get('passivo_total_PL'):
        if abs(bp['total_ativo'] - bp['passivo_total_PL']) > tolerancia_abs:
            erros.append(
                f"BP: Ativo Total {bp['total_ativo']:.1f} ≠ Passivo+PL {bp['passivo_total_PL']:.1f} (diff {bp['total_ativo'] - bp['passivo_total_PL']:.1f})"
            )
    return {'valido': not erros, 'erros': erros, 'severidade': 'OK' if not erros else 'CRITICA'}

def validar_dfc(dfc: dict, tolerancia_abs: float = 1.0) -> dict:
    """Valida Demonstrativo de Fluxo de Caixa."""
    erros = []
    fco = dfc.get('fluxo_caixa_operacional', {}).get('total_fco', 0) or dfc.get('FCO', 0)
    fci = dfc.get('fluxo_caixa_investimento', {}).get('total_fci', 0) or dfc.get('FCI', 0)
    fcf = dfc.get('fluxo_caixa_financiamento', {}).get('total_fcf', 0) or dfc.get('FCF', 0)
    cambio = dfc.get('efeito_cambio', 0) or 0
    delta = dfc.get('variacao_caixa', 0)
    if delta:
        delta_calc = fco + fci + fcf + cambio
        if abs(delta - delta_calc) > tolerancia_abs:
            erros.append(
                f"DFC: ΔCaixa {delta:.1f} ≠ FCO+FCI+FCF+Câmbio {delta_calc:.1f}"
            )
    return {'valido': not erros, 'erros': erros, 'severidade': 'OK' if not erros else 'CRITICA'}

def calcular_taxa_ir_efetiva(dre: dict) -> float:
    """Calcula taxa de IR efetiva com proteção para prejuízo operacional."""
    lair = dre.get('lair', 0) or 0
    ir = abs(dre.get('irpj_csll_juntos', 0) or 
            (abs(dre.get('irpj', 0)) + abs(dre.get('csll', 0))))
    if lair <= 0:
        return 0.0
    taxa = ir / lair
    return max(0.0, min(taxa, 0.34))

def calcular_indicadores_dre(dre: dict) -> dict:
    """Cálculo de margens e indicadores operacionais da DRE."""
    res = {}
    rl = dre.get('receita_liquida') or 0
    lb = dre.get('lucro_bruto') or 0
    ebit = dre.get('ebit') or 0
    ebitda = dre.get('ebitda_publicado') or 0
    ebitda_aj = dre.get('ebitda_ajustado') or ebitda
    ll = dre.get('lucro_liquido') or 0
    
    if rl > 0:
        res['margem_bruta'] = (lb / rl) * 100
        res['margem_ebitda'] = (ebitda / rl) * 100
        res['margem_ebitda_ajustada'] = (ebitda_aj / rl) * 100
        res['margem_ebit'] = (ebit / rl) * 100
        res['margem_liquida'] = (ll / rl) * 100
        
        cmv = dre.get('cmv', 0) or 0
        dv = dre.get('despesas_vendas', 0) or 0
        dga = dre.get('despesas_gerais_administrativas') or dre.get('despesas_gerais_administrative') or 0
        df = abs(dre.get('despesas_financeiras', 0) or 0)
        res['cmv_pct'] = (cmv / rl) * 100
        res['desp_vendas_pct'] = (dv / rl) * 100
        res['desp_ga_pct'] = (dga / rl) * 100
        res['desp_fin_pct'] = (df / rl) * 100
        
    desp_fin = abs(dre.get('despesas_financeiras', 0) or 0)
    if desp_fin == 0:
        res['cobertura_juros'] = float('inf') if ebit > 0 else None
    else:
        res['cobertura_juros'] = safe_div(ebit, desp_fin)
        
    res['taxa_ir_efetiva'] = calcular_taxa_ir_efetiva(dre) * 100
    taxa_ir = calcular_taxa_ir_efetiva(dre)
    res['nopat'] = ebit * (1 - taxa_ir)
    return res

def calcular_indicadores_bp(bp: dict, dre: dict = None, dfc: dict = None, wacc: float = 0.12) -> dict:
    """Cálculo de indicadores de liquidez, endividamento e retorno do BP."""
    res = {}
    if not bp:
        return res
        
    ac = bp.get('ativo_circulante') or bp.get('ativo', {}).get('circulante', {}).get('total_circulante') or 0
    pc = bp.get('passivo_circulante') or bp.get('passivo', {}).get('circulante', {}).get('total_circulante') or 0
    estoque = bp.get('estoque') or bp.get('ativo', {}).get('circulante', {}).get('estoque') or 0
    elp = bp.get('passivo_nao_circulante') or bp.get('passivo', {}).get('nao_circulante', {}).get('total_nao_circulante') or 0
    rlp = bp.get('realizavel_longo_prazo') or bp.get('ativo', {}).get('nao_circulante', {}).get('contas_receber_lp') or 0
    pl_val = bp.get('patrimonio_liquido', 0)
    pl = pl_val.get('total_pl') if isinstance(pl_val, dict) else pl_val
    if pl is None:
        pl = 0
    at = bp.get('ativo_total') or bp.get('total_ativo') or bp.get('ativo', {}).get('total_ativo') or 0
    
    res['liquidez_corrente'] = safe_div(ac, pc)
    res['liquidez_seca'] = safe_div(ac - estoque, pc)
    res['liquidez_geral'] = safe_div(ac + rlp, pc + elp)
    
    divida_cp = bp.get('divida_curto_prazo') or bp.get('passivo', {}).get('circulante', {}).get('emprestimos_financiamentos_cp') or 0
    divida_lp = bp.get('divida_longo_prazo') or bp.get('passivo', {}).get('nao_circulante', {}).get('emprestimos_financiamentos_lp') or 0
    divida_total = divida_cp + divida_lp
    
    caixa = bp.get('caixa_equivalentes') or bp.get('ativo', {}).get('circulante', {}).get('caixa_equivalentes') or 0
    bancos = bp.get('bancos') or bp.get('ativo', {}).get('circulante', {}).get('bancos') or 0
    aplic_cp = bp.get('aplicacoes_cp') or bp.get('ativo', {}).get('circulante', {}).get('aplicacoes_financeiras_cp') or 0
    aplic_lp = bp.get('aplicacoes_lp') or bp.get('ativo', {}).get('nao_circulante', {}).get('aplicacoes_financeiras_lp') or 0
    caixa_total = caixa + bancos + aplic_cp + aplic_lp
    
    divida_liquida = divida_total - caixa_total
    res['divida_liquida'] = divida_liquida
    res['divida_bruta'] = divida_total
    res['endividamento_geral'] = safe_div(divida_total, pl)
    res['divida_liquida_pl'] = safe_div(divida_liquida, pl)
    res['composicao_endividamento'] = safe_div(divida_cp, divida_total) if divida_total else None
    
    if dre and dre.get('ebitda_publicado'):
        res['dl_ebitda'] = safe_div(divida_liquida, dre['ebitda_publicado'])
        res['db_ebitda'] = safe_div(divida_total, dre['ebitda_publicado'])
        
    if dre:
        ll = dre.get('lucro_liquido', 0) or 0
        res['roe'] = safe_div(ll, pl) * 100 if pl else None
        res['roa'] = safe_div(ll, at) * 100 if at else None
        
        capital_investido = pl + divida_liquida
        nopat = calcular_indicadores_dre(dre).get('nopat', 0)
        res['roic'] = safe_div(nopat, capital_investido) * 100
        res['eva'] = nopat - (capital_investido * wacc)
        res['spread_eva_pct'] = res['roic'] - (wacc * 100) if res['roic'] is not None else None
        
    return res

def calcular_indicadores_dfc(dfc: dict, dre: dict = None) -> dict:
    """Cálculo de indicadores de geração e conversão de caixa da DFC."""
    res = {}
    if not dfc:
        return res
    fco = dfc.get('fluxo_caixa_operacional', {}).get('total_fco', 0) or dfc.get('FCO', 0)
    capex = abs(dfc.get('fluxo_caixa_investimento', {}).get('aquisicao_imobilizado_capex', 0) or dfc.get('CAPEX', 0))
    fco_livre = fco - capex
    res['fco'] = fco
    res['capex'] = capex
    res['fco_livre'] = fco_livre
    res['fco_livre_fco'] = safe_div(fco_livre, fco)
    
    if dre and dre.get('lucro_liquido'):
        ll = dre['lucro_liquido']
        res['fco_ll'] = safe_div(fco, ll)
        res['accrual_ratio'] = safe_div(ll - fco, abs(ll)) if ll else None
        
    if dre and dre.get('ebitda_publicado'):
        res['conversao_ebitda'] = safe_div(fco, dre['ebitda_publicado'])
        
    return res

def calcular_todos(dre=None, bp=None, dfc=None, wacc=0.12) -> dict:
    """Unifica o cálculo de todos os demonstrativos disponíveis."""
    res = {}
    if dre:
        res.update(calcular_indicadores_dre(dre))
    if bp:
        res.update(calcular_indicadores_bp(bp, dre, dfc, wacc))
    if dfc:
        res.update(calcular_indicadores_dfc(dfc, dre))
    return res

def calcular_yoy(atual: dict, anterior: dict) -> dict:
    """Cálculo Year-over-Year (YoY) de crescimento de indicadores chaves."""
    res = {}
    campos = ['receita_liquida', 'ebit', 'ebitda_publicado', 'lucro_liquido', 'margem_bruta', 'margem_ebitda']
    for c in campos:
        a = atual.get(c, 0) or 0
        b = anterior.get(c, 0) or 0
        if b != 0 and isinstance(a, (int, float)) and isinstance(b, (int, float)):
            res[f'yoy_{c}'] = (a / b - 1) * 100
    return res

def calcular_qoq(atual: dict, anterior_tri: dict) -> dict:
    """Cálculo Quarter-over-Quarter (QoQ) de crescimento."""
    return calcular_yoy(atual, anterior_tri)

def calcular_cagr(valores: list, n_periodos: int = None) -> dict:
    """Cálculo de Taxa Composta de Crescimento Anual (CAGR)."""
    if not valores or len(valores) < 2:
        return {'cagr': None, 'erro': 'Dados insuficientes'}
    v_ini = valores[0]
    v_fim = valores[-1]
    if v_ini is None or v_fim is None or v_ini <= 0:
        return {'cagr': None, 'erro': 'Valor inicial zero ou negativo.'}
    if n_periodos is None:
        n_periodos = len(valores) - 1
    if n_periodos <= 0:
        return {'cagr': None, 'erro': 'Períodos devem ser > 0'}
    try:
        cagr = (v_fim / v_ini) ** (1 / n_periodos) - 1
        return {'cagr': cagr * 100, 'n_periodos': n_periodos, 'erro': None}
    except Exception as e:
        return {'cagr': None, 'erro': str(e)}

# ═══════════════════════════════════════════════════════════════════════════════
# AUTO-TESTES DO PIPELINE v3.0
# ═══════════════════════════════════════════════════════════════════════════════

def autoteste() -> dict:
    """Roda a bateria de auto-testes da Skill."""
    resultados = {}
    
    # Teste 1: parse_br
    casos_parse = [
        ('1.234,56', 1234.56),
        ('(15.087)', -15087),
        ('R$ 1.234', 1234.0),
        ('', 0.0)
    ]
    resultados['parse_br'] = all(abs(parse_br(c[0]) - c[1]) < 0.01 for c in casos_parse)
    
    # Teste 2: safe_div
    resultados['safe_div'] = (safe_div(10, 2) == 5 and safe_div(10, 0) is None and safe_div(None, 5) is None)
    
    # Teste 3: DRE Assaí
    dre_assai = {
        'receita_liquida': 18638,
        'cmv': 15087,
        'lucro_bruto': 3523,
        'despesas_vendas': 1534,
        'despesas_gerais_administrativas': 214,
        'resultado_equivalencia_patrimonial': 16,
        'outras_despesas_operacionais': 41,
        'depreciacao_amortizacao': 435,
        'ebit': 1315,
        'ebitda_publicado': 1778,
        'ebitda_ajustado': 1819,
        'receitas_financeiras': 74,
        'despesas_financeiras': 944,
        'resultado_financeiro_liquido': -870,
        'lair': 445,
        'irpj_csll_juntos': 125,
        'lucro_liquido': 320
    }
    ind_assai = calcular_indicadores_dre(dre_assai)
    resultados['indicadores_assai'] = abs(ind_assai['margem_ebitda'] - (1778/18638)*100) < 0.1
    
    # Teste 4: validador
    val = validar_dre(dre_assai)
    resultados['validador_assai'] = val['severidade'] in ['OK', 'LEVE']
    
    # Teste 5: NOPAT com prejuízo
    dre_preju = {'ebit': -200, 'lair': -300, 'irpj_csll_juntos': 100}
    resultados['nopat_prejuizo'] = calcular_taxa_ir_efetiva(dre_preju) == 0.0
    
    # Teste 6: zscore
    zs = calcular_zscore([7.0, 7.2, 7.4, 7.3, 7.5, 7.6, 9.5], valor_atual=9.5)
    resultados['zscore'] = zs.get('outlier') == True
    
    # Teste 7: regressão
    reg = regressao_linear([1, 2, 3, 4, 5], [7.4, 7.6, 7.5, 7.8, 9.5])
    resultados['regressao'] = reg.get('r_squared') is not None and reg.get('r_squared') > 0.4
    
    tudo_ok = all(resultados.values())
    return {
        'tudo_ok': tudo_ok,
        'testes': resultados,
        'resumo': f"{sum(resultados.values())}/{len(resultados)} testes passaram"
    }

if __name__ == '__main__':
    res = autoteste()
    # Limpa tipos do numpy para serialização JSON limpa
    def clean(obj):
        if isinstance(obj, dict):
            return {k: clean(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [clean(x) for x in obj]
        if isinstance(obj, (np.bool_,)):
            return bool(obj)
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            return float(obj)
        return obj
    print(json.dumps(clean(res), indent=2, ensure_ascii=False))
