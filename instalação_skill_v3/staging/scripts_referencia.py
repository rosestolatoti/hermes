"""
═══════════════════════════════════════════════════════════════════════════════════════
SCRIPTS DE REFERÊNCIA — analista-financeiro-brasil v3.0
═══════════════════════════════════════════════════════════════════════════════════════

Este arquivo contém o código Python que o LLM DEVE chamar via `execute_code`
para fazer cálculos. NÃO modifique as funções centrais. Adicione novas no final.

USO PADRÃO:
    1. LLM lê este arquivo (read_file)
    2. Constrói dados de entrada (dict ou DataFrame)
    3. Chama função via execute_code
    4. Recebe resultado (dict)
    5. Interpreta e formata resposta WhatsApp

Localização: ~/.hermes/finance/scripts_referencia.py
"""

import os
import json
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional, Any

# ═══════════════════════════════════════════════════════════════════════════════
# SEÇÃO 1: UTILITÁRIOS
# ═══════════════════════════════════════════════════════════════════════════════

def safe_div(a, b):
    """Divisão segura. Retorna None se dados faltam — força tratamento explícito."""
    if a is None or b is None or b == 0:
        return None
    return a / b


def parse_br(s):
    """
    Normaliza números brasileiros para float.
    Aceita: '1.234,56', '1,234.56', '1234.56', '(1.234,56)', 'R$ 1.234', '(15.087)'
    REGRA BR: '.' = milhar, ',' = decimal. Se só tem '.' e tem 3 dígitos após = milhar.
              Se só tem '.' e tem 1-2 dígitos após, pode ser decimal (assume decimal).
    """
    if s is None:
        return 0
    if isinstance(s, (int, float)):
        return float(s)
    s = str(s).strip()
    if not s or s in ['-', '–', '—', '.', ',']:
        return 0
    # remove prefixos comuns (cuidado: 'R$' pode ter espaço)
    import re
    s = re.sub(r'^(R\$|US\$|BRL|€|\$)\s*', '', s)
    s = s.strip()
    # parênteses = negativo (contabil)
    negativo = False
    if '(' in s and ')' in s:
        negativo = True
        s = s.replace('(', '').replace(')', '')
    s = s.strip()
    if not s:
        return 0
    # Normaliza separadores
    tem_virgula = ',' in s
    tem_ponto = '.' in s
    if tem_virgula and tem_ponto:
        # Ambos: o ÚLTIMO é o decimal
        if s.rfind(',') > s.rfind('.'):
            s = s.replace('.', '').replace(',', '.')  # BR (1.234,56 → 1234.56)
        else:
            s = s.replace(',', '')  # US (1,234.56 → 1234.56)
    elif tem_virgula and not tem_ponto:
        # Só vírgula: se houver mais de uma, são milhares (BR antigo); se uma, é decimal
        if s.count(',') > 1:
            s = s.replace(',', '')  # múltiplas vírgulas = milhares
        else:
            # uma vírgula: se tiver exatamente 3 dígitos após, é milhar (ex: "1,234" = 1234)
            # caso contrário, é decimal (ex: "1,5" = 1.5)
            partes = s.split(',')
            if len(partes) == 2 and len(partes[1]) == 3 and partes[1].isdigit():
                s = partes[0] + partes[1]  # "1,234" → "1234"
            else:
                s = s.replace(',', '.')  # decimal BR
    elif tem_ponto and not tem_virgula:
        # Só ponto: pode ser milhar BR (1.234 = 1234) ou decimal US (1.5 = 1.5)
        # Heurística: se houver mais de um ponto OU último grupo tem 3 dígitos, é milhar
        partes = s.split('.')
        if len(partes) > 2:
            # múltiplos pontos = milhares
            s = s.replace('.', '')
        elif len(partes) == 2 and len(partes[1]) == 3 and partes[1].isdigit():
            # exatamente 1 ponto com 3 dígitos após = milhar BR (ex: "1.234" → 1234)
            s = partes[0] + partes[1]
        # caso contrário, é decimal US (1.5, 1.55, 1.555)
    try:
        val = float(s) if s else 0
        return -val if negativo else val
    except ValueError:
        return 0


# ═══════════════════════════════════════════════════════════════════════════════
# SEÇÃO 2: VALIDAÇÃO
# ═══════════════════════════════════════════════════════════════════════════════

def validar_dre(dre: dict, tolerancia_abs: float = 1.0) -> dict:
    """
    Valida integridade matemática do DRE.
    Retorna dict com 'valido', 'erros', 'avisos'.
    """
    erros = []
    avisos = []
    
    # LB = RL - CMV (aproximado, pode ter outras deduções OU D&A Logística dentro do CMV)
    if dre.get('lucro_bruto') and dre.get('receita_liquida') and dre.get('cmv'):
        lb_calc = dre['receita_liquida'] - dre['cmv']
        diff = dre['lucro_bruto'] - lb_calc
        if abs(diff) > tolerancia_abs:
            # Diferença típica = Depreciação Logística dentro do CMV (Assaí, atacarejo)
            # OU outras deduções (impostos sobre receita, devoluções)
            # É AVISO, não erro — estrutura depende da empresa
            avisos.append(
                f"LB: declarado {dre['lucro_bruto']:.1f} vs RL-CMV {lb_calc:.1f} "
                f"(diff {diff:.1f}). Provavelmente D&A Logística dentro do CMV "
                f"(Assaí) ou outras deduções."
            )
    
    # EBIT = LB - Desp_Vendas - Desp_GA + Equiv - Outras_Op - D&A
    if dre.get('ebit'):
        componentes = ['lucro_bruto', 'despesas_vendas', 'despesas_gerais_administrativas',
                       'resultado_equivalencia_patrimonial', 'outras_despesas_operacionais',
                       'depreciacao_amortizacao']
        if all(dre.get(c) is not None for c in componentes):
            ebit_calc = (
                dre['lucro_bruto']
                - dre['despesas_vendas']
                - dre['despesas_gerais_administrativas']
                + dre['resultado_equivalencia_patrimonial']
                - dre['outras_despesas_operacionais']
                - dre['depreciacao_amortizacao']
            )
            if abs(dre['ebit'] - ebit_calc) > tolerancia_abs:
                erros.append(
                    f"EBIT: declarado {dre['ebit']:.1f} ≠ cálculo bottom-up "
                    f"{ebit_calc:.1f} (diff {dre['ebit'] - ebit_calc:.1f})"
                )
    
    # EBITDA = EBIT + D&A (incluindo D&A fragmentada em CMV)
    if dre.get('ebitda_publicado') and dre.get('ebit'):
        da_total = abs(dre.get('depreciacao_amortizacao', 0))
        da_total += abs(dre.get('depreciacao_logistica', 0))  # dentro do CMV
        ebitda_calc = dre['ebit'] + da_total
        diff = dre['ebitda_publicado'] - ebitda_calc
        if abs(diff) > tolerancia_abs:
            # Se diferença for pequena (≤50) e consistente com aviso do LB,
            # provavelmente é a D&A Logística que está faltando no CMV
            if abs(diff) <= 50 and dre.get('depreciacao_logistica') is None:
                avisos.append(
                    f"EBITDA: declarado {dre['ebitda_publicado']:.1f} vs EBIT+D&A "
                    f"{ebitda_calc:.1f} (diff {diff:.1f}). Provavelmente há D&A "
                    f"Logística fragmentada no CMV. Buscar linha separada."
                )
            else:
                erros.append(
                    f"EBITDA: declarado {dre['ebitda_publicado']:.1f} ≠ EBIT+D&A_total "
                    f"{ebitda_calc:.1f} (diff {diff:.1f}). Diferença grande — revisar."
                )
    
    # LAIR = EBIT + Resultado Financeiro
    if dre.get('lair') and dre.get('ebit') and dre.get('resultado_financeiro_liquido'):
        lair_calc = dre['ebit'] + dre['resultado_financeiro_liquido']
        if abs(dre['lair'] - lair_calc) > tolerancia_abs:
            avisos.append(
                f"LAIR: declarado {dre['lair']:.1f} ≠ EBIT+ResFin {lair_calc:.1f}"
            )
    
    # LL = LAIR - IRPJ - CSLL
    if dre.get('lucro_liquido') and dre.get('lair'):
        ir_total = abs(dre.get('irpj_csll_juntos', 0) or 
                      (abs(dre.get('irpj', 0)) + abs(dre.get('csll', 0))))
        ll_calc = dre['lair'] - ir_total
        if abs(dre['lucro_liquido'] - ll_calc) > tolerancia_abs:
            erros.append(
                f"LL: declarado {dre['lucro_liquido']:.1f} ≠ LAIR-IR {ll_calc:.1f} "
                f"(diff {dre['lucro_liquido'] - ll_calc:.1f})"
            )
    
    return {
        'valido': len(erros) == 0,
        'erros': erros,
        'avisos': avisos,
        'severidade': 'CRITICA' if erros else 'OK' if not avisos else 'LEVE'
    }


def validar_bp(bp: dict, tolerancia_abs: float = 1.0) -> dict:
    """Valida BP: ATIVO = PASSIVO + PL."""
    erros = []
    if bp.get('total_ativo') and bp.get('passivo_total_PL'):
        if abs(bp['total_ativo'] - bp['passivo_total_PL']) > tolerancia_abs:
            erros.append(
                f"BP: Ativo Total {bp['total_ativo']:.1f} ≠ "
                f"Passivo+PL {bp['passivo_total_PL']:.1f} "
                f"(diff {bp['total_ativo'] - bp['passivo_total_PL']:.1f})"
            )
    return {'valido': not erros, 'erros': erros, 'severidade': 'OK' if not erros else 'CRITICA'}


def validar_dfc(dfc: dict, tolerancia_abs: float = 1.0) -> dict:
    """Valida DFC: FCO + FCI + FCF + Câmbio = ΔCaixa."""
    erros = []
    fco = dfc.get('fluxo_caixa_operacional', {}).get('total_fco', 0)
    fci = dfc.get('fluxo_caixa_investimento', {}).get('total_fci', 0)
    fcf = dfc.get('fluxo_caixa_financiamento', {}).get('total_fcf', 0)
    cambio = dfc.get('efeito_cambio', 0) or 0
    delta = dfc.get('variacao_caixa', 0)
    if delta:
        delta_calc = fco + fci + fcf + cambio
        if abs(delta - delta_calc) > tolerancia_abs:
            erros.append(
                f"DFC: ΔCaixa {delta:.1f} ≠ FCO+FCI+FCF+Câmbio {delta_calc:.1f}"
            )
    return {'valido': not erros, 'erros': erros, 'severidade': 'OK' if not erros else 'CRITICA'}


# ═══════════════════════════════════════════════════════════════════════════════
# SEÇÃO 3: INDICADORES (subset — os mais usados)
# ═══════════════════════════════════════════════════════════════════════════════

def calcular_taxa_ir_efetiva(dre: dict) -> float:
    """Taxa IR efetiva brasileira com guard de prejuízo."""
    lair = dre.get('lair', 0) or 0
    ir = abs(dre.get('irpj_csll_juntos', 0) or 
            (abs(dre.get('irpj', 0)) + abs(dre.get('csll', 0))))
    if lair <= 0:
        return 0.0
    taxa = ir / lair
    return max(0.0, min(taxa, 0.34))


def calcular_indicadores_dre(dre: dict) -> dict:
    """Calcula indicadores que dependem só do DRE."""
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
    
    # Custos como % da receita
    if rl > 0:
        cmv = dre.get('cmv', 0) or 0
        dv = dre.get('despesas_vendas', 0) or 0
        dga = dre.get('despesas_gerais_administrativas', 0) or 0
        df = abs(dre.get('despesas_financeiras', 0) or 0)
        res['cmv_pct'] = (cmv / rl) * 100
        res['desp_vendas_pct'] = (dv / rl) * 100
        res['desp_ga_pct'] = (dga / rl) * 100
        res['desp_fin_pct'] = (df / rl) * 100
    
    # Cobertura de juros (CORRIGIDO — abs + safe_div)
    ebit = dre.get('ebit', 0) or 0
    desp_fin = abs(dre.get('despesas_financeiras', 0) or 0)
    if desp_fin == 0:
        res['cobertura_juros'] = float('inf') if ebit > 0 else None
    else:
        res['cobertura_juros'] = safe_div(ebit, desp_fin)
    
    # Taxa IR efetiva
    res['taxa_ir_efetiva'] = calcular_taxa_ir_efetiva(dre) * 100
    
    # NOPAT (CORRIGIDO — guard de prejuízo)
    taxa_ir = calcular_taxa_ir_efetiva(dre)
    res['nopat'] = ebit * (1 - taxa_ir)
    
    return res


def calcular_indicadores_bp(bp: dict, dre: dict = None, dfc: dict = None, 
                            wacc: float = 0.12) -> dict:
    """Calcula indicadores que dependem do BP."""
    res = {}
    if not bp:
        return res
    
    # Caminhos alternativos (alguns BP usam snake_case diferente)
    ac = bp.get('ativo', {}).get('circulante', {}).get('total_circulante') or \
         bp.get('ativo_circulante', 0) or 0
    pc = bp.get('passivo', {}).get('circulante', {}).get('total_circulante') or \
         bp.get('passivo_circulante', 0) or 0
    estoque = bp.get('ativo', {}).get('circulante', {}).get('estoque') or \
              bp.get('estoque', 0) or 0
    elp = bp.get('passivo', {}).get('nao_circulante', {}).get('total_nao_circulante') or \
          bp.get('passivo_nao_circulante', 0) or 0
    rlp = bp.get('ativo', {}).get('nao_circulante', {}).get('contas_receber_lp') or \
          bp.get('realizavel_longo_prazo', 0) or 0
    pl_val = bp.get('patrimonio_liquido', 0)
    pl = pl_val.get('total_pl') if isinstance(pl_val, dict) else pl_val
    if pl is None:
        pl = 0
    at = bp.get('ativo', {}).get('total_ativo') or bp.get('ativo_total', 0) or 0
    
    # Liquidez
    res['liquidez_corrente'] = safe_div(ac, pc)
    res['liquidez_seca'] = safe_div(ac - estoque, pc) if ac is not None else None
    res['liquidez_geral'] = safe_div(ac + (rlp or 0), pc + (elp or 0))
    
    # Endividamento
    divida_cp = bp.get('passivo', {}).get('circulante', {}).get('emprestimos_financiamentos_cp') or \
                bp.get('divida_curto_prazo', 0) or 0
    divida_lp = bp.get('passivo', {}).get('nao_circulante', {}).get('emprestimos_financiamentos_lp') or \
                bp.get('divida_longo_prazo', 0) or 0
    divida_total = divida_cp + divida_lp
    
    # CAIXA TOTAL = caixa + bancos + aplicacoes CP + aplicacoes LP (CORRIGIDO)
    caixa = bp.get('ativo', {}).get('circulante', {}).get('caixa_equivalentes') or \
            bp.get('caixa_equivalentes', 0) or 0
    bancos = bp.get('ativo', {}).get('circulante', {}).get('bancos') or \
             bp.get('bancos', 0) or 0
    aplic_cp = bp.get('ativo', {}).get('circulante', {}).get('aplicacoes_financeiras_cp') or \
               bp.get('aplicacoes_cp', 0) or 0
    aplic_lp = bp.get('ativo', {}).get('nao_circulante', {}).get('aplicacoes_financeiras_lp') or \
               bp.get('aplicacoes_lp', 0) or 0
    caixa_total = caixa + bancos + aplic_cp + aplic_lp
    
    divida_liquida = divida_total - caixa_total
    res['divida_liquida'] = divida_liquida
    res['divida_bruta'] = divida_total
    res['endividamento_geral'] = safe_div(divida_total, pl)
    res['divida_liquida_pl'] = safe_div(divida_liquida, pl)
    
    # Composição
    res['composicao_endividamento'] = safe_div(divida_cp, divida_total) if divida_total else None
    
    # Dívida/EBITDA (precisa DRE)
    if dre and dre.get('ebitda_publicado'):
        ebitda = dre['ebitda_publicado']
        res['dl_ebitda'] = safe_div(divida_liquida, ebitda)
        res['db_ebitda'] = safe_div(divida_total, ebitda)
    
    # ROE e ROA
    if dre:
        ll = dre.get('lucro_liquido', 0) or 0
        res['roe'] = safe_div(ll, pl) * 100 if pl else None
        res['roa'] = safe_div(ll, at) * 100 if at else None
        
        # ROIC
        if pl and divida_liquida is not None:
            capital_investido = pl + divida_liquida
            nopat = res.get('nopat', 0)
            if not nopat:
                ebit = dre.get('ebit', 0) or 0
                taxa_ir = calcular_taxa_ir_efetiva(dre)
                nopat = ebit * (1 - taxa_ir)
            res['roic'] = safe_div(nopat, capital_investido) * 100
            res['eva'] = nopat - (capital_investido * wacc)
            res['spread_eva_pct'] = res['roic'] - (wacc * 100) if res['roic'] is not None else None
    
    return res


def calcular_indicadores_dfc(dfc: dict, dre: dict = None) -> dict:
    """Calcula indicadores que dependem do DFC."""
    res = {}
    if not dfc:
        return res
    fco = dfc.get('fluxo_caixa_operacional', {}).get('total_fco') or dfc.get('FCO', 0) or 0
    capex = abs(dfc.get('fluxo_caixa_investimento', {}).get('aquisicao_imobilizado_capex') or
                dfc.get('CAPEX', 0) or 0)
    fco_livre = fco - capex
    res['fco'] = fco
    res['capex'] = capex
    res['fco_livre'] = fco_livre
    res['fco_livre_fco'] = safe_div(fco_livre, fco) if fco else None
    
    if dre and dre.get('lucro_liquido'):
        ll = dre['lucro_liquido']
        res['fco_ll'] = safe_div(fco, ll)
        # Accrual ratio (Sloan)
        res['accrual_ratio'] = safe_div(ll - fco, abs(ll)) if ll else None
    
    if dre and dre.get('ebitda_publicado'):
        res['conversao_ebitda'] = safe_div(fco, dre['ebitda_publicado'])
    
    return res


def calcular_todos(dre=None, bp=None, dfc=None, wacc=0.12) -> dict:
    """Pipeline principal. Retorna dict unificado."""
    res = {}
    if dre:
        res.update(calcular_indicadores_dre(dre))
    if bp:
        res.update(calcular_indicadores_bp(bp, dre, dfc, wacc))
    if dfc:
        res.update(calcular_indicadores_dfc(dfc, dre))
    return res


# ═══════════════════════════════════════════════════════════════════════════════
# SEÇÃO 4: CRESCIMENTO (YoY, QoQ, CAGR)
# ═══════════════════════════════════════════════════════════════════════════════

def calcular_yoy(atual: dict, anterior: dict) -> dict:
    """Crescimento Year-over-Year."""
    res = {}
    campos = ['receita_liquida', 'ebit', 'ebitda_publicado', 'lucro_liquido',
              'margem_bruta', 'margem_ebitda']
    for c in campos:
        a = atual.get(c, 0) or 0
        b = anterior.get(c, 0) or 0
        if b != 0 and isinstance(a, (int, float)) and isinstance(b, (int, float)):
            res[f'yoy_{c}'] = (a / b - 1) * 100
    return res


def calcular_qoq(atual: dict, anterior_tri: dict) -> dict:
    """Crescimento Quarter-over-Quarter."""
    return calcular_yoy(atual, anterior_tri)  # mesma fórmula


def calcular_cagr(valores: list, n_periodos: int = None) -> dict:
    """
    CAGR (Compound Annual Growth Rate).
    valores: lista cronológica [v_inicio, ..., v_fim].
    n_periodos: número de períodos entre início e fim (default = len(valores)-1)
    """
    if not valores or len(valores) < 2:
        return {'cagr': None, 'erro': 'Dados insuficientes'}
    v_ini = valores[0]
    v_fim = valores[-1]
    if v_ini is None or v_fim is None or v_ini <= 0:
        return {'cagr': None, 'erro': 'Valor inicial zero/negativo — CAGR indefinido'}
    if n_periodos is None:
        n_periodos = len(valores) - 1
    if n_periodos <= 0:
        return {'cagr': None, 'erro': 'n_periodos deve ser > 0'}
    try:
        cagr = (v_fim / v_ini) ** (1 / n_periodos) - 1
        return {'cagr': cagr * 100, 'n_periodos': n_periodos, 'erro': None}
    except (ValueError, ZeroDivisionError) as e:
        return {'cagr': None, 'erro': str(e)}


# ═══════════════════════════════════════════════════════════════════════════════
# SEÇÃO 5: ESTATÍSTICA
# ═══════════════════════════════════════════════════════════════════════════════

def calcular_zscore(serie: list, valor_atual: float = None) -> dict:
    """
    Z-score de cada valor da série vs média/desvio.
    Se valor_atual fornecido, retorna só z dele.
    """
    if not serie or len(serie) < 2:
        return {'erro': 'Série muito curta'}
    arr = np.array([v for v in serie if v is not None], dtype=float)
    if len(arr) < 2:
        return {'erro': 'Dados válidos insuficientes'}
    media = np.mean(arr)
    std = np.std(arr, ddof=1) if len(arr) > 1 else 0
    if std == 0:
        return {'media': media, 'std': 0, 'zscore_atual': None, 'erro': 'std=0 (sem variação)'}
    if valor_atual is not None:
        z = (valor_atual - media) / std
        outlier = abs(z) > 2
        return {
            'media': float(media),
            'std': float(std),
            'zscore_atual': float(z),
            'outlier': outlier,
            'classificacao': '🟢 normal' if abs(z) < 1 else 
                            '🟡 atenção' if abs(z) < 2 else '🔴 outlier'
        }
    return {'media': float(media), 'std': float(std)}


def regressao_linear(x: list, y: list) -> dict:
    """
    Regressão linear simples y = α + β*x.
    Retorna slope, intercept, R², p-value, projeção.
    """
    from scipy import stats as scipy_stats
    if len(x) != len(y) or len(x) < 3:
        return {'erro': 'Pontos insuficientes ou tamanhos diferentes'}
    x_arr = np.array(x, dtype=float)
    y_arr = np.array(y, dtype=float)
    # remove pares com nan
    mask = ~(np.isnan(x_arr) | np.isnan(y_arr))
    x_arr = x_arr[mask]
    y_arr = y_arr[mask]
    if len(x_arr) < 3:
        return {'erro': 'Dados válidos insuficientes'}
    slope, intercept, r_value, p_value, std_err = scipy_stats.linregress(x_arr, y_arr)
    r_squared = r_value ** 2
    # IC95% para o slope
    n = len(x_arr)
    t_val = scipy_stats.t.ppf(0.975, df=n-2)
    ic_inf_slope = slope - t_val * std_err
    ic_sup_slope = slope + t_val * std_err
    return {
        'slope': float(slope),
        'intercept': float(intercept),
        'r_squared': float(r_squared),
        'p_value': float(p_value),
        'std_err': float(std_err),
        'significativo_5pct': p_value < 0.05,
        'ic95_slope': (float(ic_inf_slope), float(ic_sup_slope)),
        'equacao': f'y = {slope:.4f}*x + {intercept:.4f}',
        'qualidade': 'forte' if r_squared > 0.7 else 'moderada' if r_squared > 0.4 else 'fraca'
    }


def projetar_regressao(reg_result: dict, x_futuro: float) -> dict:
    """Projeta valor futuro com IC95%."""
    if 'erro' in reg_result:
        return reg_result
    y_pred = reg_result['intercept'] + reg_result['slope'] * x_futuro
    # IC95% simplificado (usa std_err do slope)
    erro_pred = abs(reg_result['std_err'] * x_futuro)
    return {
        'valor_projetado': float(y_pred),
        'margem_erro_95': float(erro_pred * 1.96),
        'ic_inferior': float(y_pred - erro_pred * 1.96),
        'ic_superior': float(y_pred + erro_pred * 1.96)
    }


def matriz_correlacao(serie_dict: dict) -> pd.DataFrame:
    """
    Matriz de correlação Pearson entre indicadores.
    serie_dict: {nome_indicador: [valores_cronologicos]}
    """
    df = pd.DataFrame(serie_dict)
    return df.corr(method='pearson')


# ═══════════════════════════════════════════════════════════════════════════════
# SEÇÃO 6: PERSISTÊNCIA
# ═══════════════════════════════════════════════════════════════════════════════

DATA_DIR = os.path.expanduser("~/.hermes/finance/data")
CHARTS_DIR = os.path.expanduser("~/.hermes/finance/charts")
INDICE_FILE = os.path.join(DATA_DIR, "_index.json")


def garantir_diretorios():
    """Cria diretórios se não existirem."""
    for d in [DATA_DIR, CHARTS_DIR,
              os.path.expanduser("~/.hermes/finance/memory"),
              os.path.expanduser("~/.hermes/finance/exports")]:
        os.makedirs(d, exist_ok=True)


def carregar_empresa(ticker: str) -> dict:
    """Carrega JSON de uma empresa. Retorna dict vazio se não existir."""
    path = os.path.join(DATA_DIR, f"{ticker}.json")
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'schema_version': '3.0',
        'empresa': {'ticker': ticker, 'nome': None, 'setor': None},
        'documentos': {},
        'historico_indicadores': {},
        'analises_anteriores': [],
        'insights_acumulados': []
    }


def salvar_empresa(ticker: str, dados: dict) -> bool:
    """Salva JSON de uma empresa. Atualiza _index.json."""
    garantir_diretorios()
    dados['empresa']['ultima_atualizacao'] = datetime.now().isoformat()
    path = os.path.join(DATA_DIR, f"{ticker}.json")
    # backup antes de salvar
    if os.path.exists(path):
        backup = f"{path}.bak.{datetime.now().strftime('%Y%m%d%H%M%S')}"
        os.rename(path, backup)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)
    # atualiza índice
    atualizar_indice(dados)
    return True


def atualizar_indice(dados_empresa: dict):
    """Atualiza _index.json com a entrada da empresa."""
    garantir_diretorios()
    ticker = dados_empresa['empresa']['ticker']
    if os.path.exists(INDICE_FILE):
        with open(INDICE_FILE, 'r', encoding='utf-8') as f:
            indice = json.load(f)
    else:
        indice = {'schema_version': '3.0', 'empresas': [], 'total_empresas': 0}
    entrada = {
        'ticker': ticker,
        'nome': dados_empresa['empresa'].get('nome'),
        'setor': dados_empresa['empresa'].get('setor'),
        'periodos_disponiveis': list(dados_empresa['documentos'].keys()),
        'ultima_atualizacao': dados_empresa['empresa']['ultima_atualizacao']
    }
    indice['empresas'] = [e for e in indice['empresas'] if e['ticker'] != ticker]
    indice['empresas'].append(entrada)
    indice['total_empresas'] = len(indice['empresas'])
    indice['ultima_atualizacao'] = datetime.now().isoformat()
    with open(INDICE_FILE, 'w', encoding='utf-8') as f:
        json.dump(indice, f, indent=2, ensure_ascii=False)


def listar_empresas() -> list:
    """Retorna lista de tickers salvos."""
    garantir_diretorios()
    if not os.path.exists(INDICE_FILE):
        return []
    with open(INDICE_FILE, 'r', encoding='utf-8') as f:
        indice = json.load(f)
    return [e['ticker'] for e in indice.get('empresas', [])]


# ═══════════════════════════════════════════════════════════════════════════════
# SEÇÃO 7: AUTO-TESTE
# ═══════════════════════════════════════════════════════════════════════════════

def autoteste() -> dict:
    """Roda auto-teste da skill."""
    resultados = {}
    
    # Teste 1: parse_br_number
    casos_parse = [
        ('1.234,56', 1234.56),
        ('(15.087)', -15087),
        ('R$ 1.234', 1234),
        ('', 0),
        ('abc', 0),
        ('1,5', 1.5),
    ]
    resultados['parse_br'] = all(
        abs(parse_br(caso[0]) - caso[1]) < 0.01 for caso in casos_parse
    )
    
    # Teste 2: safe_div
    resultados['safe_div'] = (
        safe_div(10, 2) == 5 and
        safe_div(10, 0) is None and
        safe_div(None, 5) is None
    )
    
    # Teste 3: Assaí 1T26 (DRE)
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
    margem_ebitda_esperada = (1778 / 18638) * 100
    resultados['indicadores_assai'] = abs(ind_assai['margem_ebitda'] - margem_ebitda_esperada) < 0.1
    
    # Teste 4: validador DRE Assaí (espera OK ou LEVE — diferença de R$28 é D&A Logística conhecida)
    val = validar_dre(dre_assai)
    resultados['validador_assai'] = val['severidade'] in ['OK', 'LEVE']
    if not resultados['validador_assai']:
        resultados['validador_assai_detalhe'] = val
    
    # Teste 5: NOPAT com prejuízo (deve dar 0 de taxa IR)
    dre_prejuizo = {
        'ebit': -200,
        'lair': -300,
        'irpj_csll_juntos': 100,
        'receita_liquida': 1000
    }
    taxa = calcular_taxa_ir_efetiva(dre_prejuizo)
    resultados['nopat_prejuizo'] = taxa == 0.0
    
    # Teste 6: zscore (com série maior, 9.5 deve ser outlier)
    zs = calcular_zscore([7.0, 7.2, 7.4, 7.3, 7.5, 7.6, 7.5, 7.4, 9.5], valor_atual=9.5)
    resultados['zscore'] = zs.get('outlier') == True
    
    # Teste 7: regressão linear
    reg = regressao_linear([1, 2, 3, 4, 5], [7.4, 7.6, 7.5, 7.8, 9.5])
    resultados['regressao'] = reg.get('r_squared') is not None and reg.get('r_squared') > 0.3
    
    tudo_ok = all(resultados.values())
    return {
        'tudo_ok': tudo_ok,
        'testes': resultados,
        'resumo': f"{sum(resultados.values())}/{len(resultados)} testes passaram"
    }


if __name__ == '__main__':
    # Se rodado direto, executa auto-teste
    res = autoteste()
    # Converte numpy.bool_ para bool nativo (json serialization)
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