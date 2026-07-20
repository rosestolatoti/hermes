"""
Módulo Cross-Empresa e Normalização Setorial — analista-financeiro-brasil v3.0
Comparação entre empresas com alertas de setor e normalização.
"""
import os
import json

# Benchmarks setoriais médios brasileiros (referência mercado)
BENCHMARKS_SETORIAIS = {
    'atacarejo': {
        'margem_bruta': (18, 22), 'margem_ebitda': (6, 10), 'margem_liquida': (1, 3),
        'roe': (8, 18), 'dl_ebitda': (1.5, 3.5), 'liquidez_corrente': (0.8, 1.2),
        'peers': ['ASAI3', 'CRFB3', 'GMAT3']
    },
    'varejo': {
        'margem_bruta': (45, 55), 'margem_ebitda': (12, 20), 'margem_liquida': (4, 10),
        'roe': (15, 30), 'dl_ebitda': (0.5, 2.0), 'liquidez_corrente': (1.0, 1.8),
        'peers': ['LREN3', 'ARZZ3', 'SOMA3', 'CEAB3']
    },
    'banco': {
        'margem_bruta': None, 'margem_ebitda': None, 'margem_liquida': (15, 25),
        'roe': (15, 22), 'dl_ebitda': None, 'liquidez_corrente': None,
        'peers': ['ITUB4', 'BBDC4', 'BBAS3', 'SANB11']
    },
    'industria': {
        'margem_bruta': (30, 50), 'margem_ebitda': (15, 25), 'margem_liquida': (8, 15),
        'roe': (12, 25), 'dl_ebitda': (1.0, 3.0), 'liquidez_corrente': (1.2, 2.0),
        'peers': ['AMBV3', 'WEGE3', 'SUZB3']
    },
    'energia': {
        'margem_bruta': (25, 40), 'margem_ebitda': (30, 50), 'margem_liquida': (10, 20),
        'roe': (10, 20), 'dl_ebitda': (2.0, 4.0), 'liquidez_corrente': (0.8, 1.5),
        'peers': ['ELET3', 'EQTL3', 'ENGI11', 'CPFE3']
    },
    'saude': {
        'margem_bruta': (25, 35), 'margem_ebitda': (10, 18), 'margem_liquida': (3, 10),
        'roe': (8, 18), 'dl_ebitda': (1.5, 3.5), 'liquidez_corrente': (1.0, 1.5),
        'peers': ['RDOR3', 'HAPV3', 'FLRY3']
    },
    'telecom': {
        'margem_bruta': (45, 55), 'margem_ebitda': (35, 45), 'margem_liquida': (10, 18),
        'roe': (10, 20), 'dl_ebitda': (1.0, 2.5), 'liquidez_corrente': (0.8, 1.2),
        'peers': ['VIVT3', 'TIMS3']
    },
}

def verificar_compatibilidade_setorial(empresas: list) -> dict:
    """
    Verifica se as empresas comparadas são do mesmo setor.
    empresas: lista de dicts com 'ticker' e 'setor'.
    """
    setores = set(e.get('setor', '').lower() for e in empresas if e.get('setor'))
    mesmo_setor = len(setores) <= 1
    
    resultado = {
        'mesmo_setor': mesmo_setor,
        'setores_encontrados': list(setores),
        'n_empresas': len(empresas),
    }
    
    if not mesmo_setor:
        resultado['aviso'] = (
            f"⚠️ ATENÇÃO: Empresas de setores DIFERENTES ({', '.join(setores)}). "
            f"Comparação direta pode ser enganosa. "
            f"Margens, endividamento e liquidez variam muito entre setores. "
            f"Recomendo comparar cada empresa com seus peers do mesmo setor."
        )
    else:
        resultado['aviso'] = None
    
    return resultado

def posicionar_vs_setor(indicadores: dict, setor: str) -> dict:
    """
    Posiciona os indicadores da empresa contra os benchmarks do setor.
    Retorna classificação: abaixo / dentro / acima da faixa setorial.
    """
    setor_key = setor.lower().strip()
    bench = BENCHMARKS_SETORIAIS.get(setor_key, {})
    
    if not bench:
        return {'erro': f'Setor "{setor}" não encontrado nos benchmarks. Setores: {list(BENCHMARKS_SETORIAIS.keys())}'}
    
    posicoes = {}
    for indicador, valor in indicadores.items():
        if valor is None:
            continue
        faixa = bench.get(indicador)
        if faixa is None:
            posicoes[indicador] = {'valor': valor, 'posicao': 'sem_benchmark', 'faixa': None}
            continue
        
        low, high = faixa
        if valor < low:
            posicao = '🔴 abaixo'
        elif valor > high:
            posicao = '🟢 acima'
        else:
            posicao = '🟡 dentro'
        
        posicoes[indicador] = {
            'valor': round(valor, 2),
            'posicao': posicao,
            'faixa': f'{low}-{high}',
            'distancia_pct': round(((valor - (low+high)/2) / ((high-low)/2)) * 100, 1) if high != low else 0
        }
    
    return {
        'setor': setor_key,
        'peers': bench.get('peers', []),
        'posicoes': posicoes
    }

def comparar_empresas(dados_empresas: dict) -> dict:
    """
    Compara múltiplas empresas lado a lado.
    dados_empresas: {ticker: {indicadores}, ...}
    """
    if len(dados_empresas) < 2:
        return {'erro': 'Precisa de pelo menos 2 empresas para comparar.'}
    
    # Identificar indicadores comuns
    todos_indicadores = set()
    for ind in dados_empresas.values():
        todos_indicadores.update(ind.keys())
    
    comparativo = {}
    for indicador in sorted(todos_indicadores):
        valores = {}
        for ticker, ind in dados_empresas.items():
            if indicador in ind and ind[indicador] is not None:
                valores[ticker] = ind[indicador]
        if len(valores) >= 2:
            melhor = max(valores, key=valores.get)
            pior = min(valores, key=valores.get)
            comparativo[indicador] = {
                'valores': valores,
                'melhor': melhor,
                'pior': pior,
                'spread': round(valores[melhor] - valores[pior], 2)
            }
    
    return {'comparativo': comparativo, 'n_indicadores': len(comparativo)}
