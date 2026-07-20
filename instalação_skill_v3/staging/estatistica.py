"""
Módulo de Estatística Avançada — analista-financeiro-brasil v3.0
Testes de hipótese, regressão, z-score, Durbin-Watson e Granger.
"""
import numpy as np
from scipy import stats
from typing import List, Dict, Tuple, Any

def calcular_zscore(serie: list, valor_atual: float = None) -> dict:
    if not serie or len(serie) < 2:
        return {'erro': 'Série muito curta'}
    arr = np.array([v for v in serie if v is not None], dtype=float)
    if len(arr) < 2:
        return {'erro': 'Dados válidos insuficientes'}
    media = np.mean(arr)
    std = np.std(arr, ddof=1)
    if std == 0:
        return {'media': float(media), 'std': 0.0, 'zscore_atual': None, 'erro': 'std=0 (sem variação)'}
    
    if valor_atual is not None:
        z = (valor_atual - media) / std
        outlier = abs(z) > 2
        classif = '🟢 normal' if abs(z) < 1 else '🟡 atenção' if abs(z) < 2 else '🔴 outlier'
        return {'media': float(media), 'std': float(std), 'zscore_atual': float(z), 'outlier': outlier, 'classificacao': classif}
    
    return {'media': float(media), 'std': float(std)}

def regressao_linear(x: list, y: list) -> dict:
    if len(x) != len(y) or len(x) < 3:
        return {'erro': 'Pontos insuficientes ou tamanhos diferentes'}
    x_arr = np.array(x, dtype=float)
    y_arr = np.array(y, dtype=float)
    mask = ~(np.isnan(x_arr) | np.isnan(y_arr))
    x_arr = x_arr[mask]
    y_arr = y_arr[mask]
    if len(x_arr) < 3:
        return {'erro': 'Dados válidos insuficientes'}
        
    slope, intercept, r_value, p_value, std_err = stats.linregress(x_arr, y_arr)
    r_squared = r_value ** 2
    
    n = len(x_arr)
    t_val = stats.t.ppf(0.975, df=n-2)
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

def teste_t_student(grupo1: list, grupo2: list, pareado: bool = False) -> dict:
    """Compara as médias de dois grupos (ex: Margens Ano A vs Ano B)."""
    arr1 = np.array([v for v in grupo1 if v is not None], dtype=float)
    arr2 = np.array([v for v in grupo2 if v is not None], dtype=float)
    
    if len(arr1) < 2 or len(arr2) < 2:
        return {'erro': 'Tamanho mínimo de 2 observações por grupo exigido'}
        
    if pareado:
        if len(arr1) != len(arr2):
            return {'erro': 'Teste pareado exige grupos do mesmo tamanho'}
        t_stat, p_value = stats.ttest_rel(arr1, arr2)
    else:
        t_stat, p_value = stats.ttest_ind(arr1, arr2, equal_var=False) # Welch's t-test
        
    media1, media2 = float(np.mean(arr1)), float(np.mean(arr2))
    diferenca = media1 - media2
    
    return {
        't_stat': float(t_stat),
        'p_value': float(p_value),
        'media_grupo1': media1,
        'media_grupo2': media2,
        'diferenca_medias': diferenca,
        'significativo_5pct': bool(p_value < 0.05),
        'conclusao': f"Diferença {'significativa' if p_value < 0.05 else 'não significativa'} (p={p_value:.4f})"
    }

def teste_anova(*grupos) -> dict:
    """ANOVA One-Way para comparar médias de 3 ou mais grupos."""
    arrays = [np.array([v for v in g if v is not None], dtype=float) for g in grupos]
    if any(len(arr) < 2 for arr in arrays):
         return {'erro': 'Cada grupo deve ter pelo menos 2 observações'}
    
    f_stat, p_value = stats.f_oneway(*arrays)
    medias = [float(np.mean(arr)) for arr in arrays]
    
    return {
        'f_stat': float(f_stat),
        'p_value': float(p_value),
        'medias_dos_grupos': medias,
        'significativo_5pct': bool(p_value < 0.05),
        'conclusao': f"Existe {'pelo menos uma diferença significativa' if p_value < 0.05 else 'nenhuma diferença significativa'} entre as médias (p={p_value:.4f})"
    }

def teste_durbin_watson(x: list, y: list) -> dict:
    """Testa a presença de autocorrelação nos resíduos de uma regressão linear."""
    res_reg = regressao_linear(x, y)
    if 'erro' in res_reg:
        return res_reg
        
    x_arr = np.array(x, dtype=float)
    y_arr = np.array(y, dtype=float)
    mask = ~(np.isnan(x_arr) | np.isnan(y_arr))
    x_arr = x_arr[mask]
    y_arr = y_arr[mask]
    
    # Calcular previsões e resíduos
    y_pred = res_reg['intercept'] + res_reg['slope'] * x_arr
    residuos = y_arr - y_pred
    
    # Calcular Durbin-Watson: sum((e_t - e_{t-1})^2) / sum(e_t^2)
    diff_residuos = np.diff(residuos)
    dw_stat = np.sum(diff_residuos**2) / np.sum(residuos**2)
    
    autocorr = 'positiva' if dw_stat < 1.5 else 'negativa' if dw_stat > 2.5 else 'nenhuma'
    
    return {
        'durbin_watson_stat': float(dw_stat),
        'autocorrelacao': autocorr,
        'conclusao': f"Estatística de {dw_stat:.2f} sugere {autocorr} autocorrelação."
    }

def teste_granger(y: list, x: list) -> dict:
    """
    Teste de Causalidade de Granger (OLS robusto com lag=1) sem dependência externa.
    Verifica se X ajuda a prever Y.
    """
    arr_x = np.array([v for v in x if v is not None], dtype=float)
    arr_y = np.array([v for v in y if v is not None], dtype=float)
    
    if len(arr_x) != len(arr_y) or len(arr_x) < 4:
        return {'erro': 'Mínimo de 4 observações válidas pareadas exigidas para Granger.'}
        
    # Variáveis defasadas (lag=1)
    y_t = arr_y[1:]
    y_t_1 = arr_y[:-1]
    x_t_1 = arr_x[:-1]
    
    n = len(y_t)
    
    # Modelo Restrito (prever y_t com y_t_1)
    # y_t = alpha + beta * y_t_1 + e
    slope_r, intercept_r, _, _, _ = stats.linregress(y_t_1, y_t)
    pred_r = intercept_r + slope_r * y_t_1
    ssr_r = np.sum((y_t - pred_r)**2)
    
    # Modelo Irrestrito (prever y_t com y_t_1 e x_t_1 via Regressão Múltipla OLS por álgebra linear)
    # y_t = a + b*y_t_1 + c*x_t_1 + e
    X_matrix = np.column_stack((np.ones(n), y_t_1, x_t_1))
    try:
        beta_u = np.linalg.inv(X_matrix.T @ X_matrix) @ X_matrix.T @ y_t
    except np.linalg.LinAlgError:
         return {'erro': 'Matriz singular: não foi possível inverter na regressão irrestrita.'}
         
    pred_u = X_matrix @ beta_u
    ssr_u = np.sum((y_t - pred_u)**2)
    
    # Estatística F
    m = 1 # num parâmetros adicionais
    k = 3 # num parâmetros irrestritos (intercept, y_lag, x_lag)
    
    if ssr_u == 0:
        return {'erro': 'SSR do modelo irrestrito é 0 (Ajuste perfeito), F indefinido.'}
        
    f_stat = ((ssr_r - ssr_u) / m) / (ssr_u / (n - k))
    
    # p-value da distribuição F
    p_value = 1 - stats.f.cdf(f_stat, m, n - k)
    
    return {
        'f_stat': float(f_stat),
        'p_value': float(p_value),
        'significativo_5pct': bool(p_value < 0.05),
        'causalidade': f"X {'causa' if p_value < 0.05 else 'não causa'} Y no sentido de Granger (p={p_value:.4f})"
    }
