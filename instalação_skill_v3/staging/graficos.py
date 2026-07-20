"""
Módulo de Gráficos — analista-financeiro-brasil v3.0
20+ tipos de gráfico financeiro + PCA + sistema anti-repetição.
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')  # headless
import matplotlib.pyplot as plt
from datetime import datetime

CHARTS_DIR = os.path.expanduser("~/.hermes/finance/charts")
PALETA = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2']

def _garantir_dir(ticker, periodo):
    d = os.path.join(CHARTS_DIR, ticker, periodo)
    os.makedirs(d, exist_ok=True)
    return d

def _salvar(fig, ticker, periodo, nome_arquivo):
    d = _garantir_dir(ticker, periodo)
    path = os.path.join(d, nome_arquivo)
    fig.savefig(path, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return path

# ═══════════════════════════════════════════════════════════════
# ANTI-REPETIÇÃO
# ═══════════════════════════════════════════════════════════════

CATALOGO_TIPOS = [
    'waterfall', 'heatmap', 'boxplot', 'violin', 'scatter_reg',
    'radar', 'barras_agrupadas', 'barras_empilhadas', 'linha',
    'sankey', 'pizza', 'treemap', 'sunburst', 'cascata_delta',
    'strip', 'histograma', 'qq_plot', 'bolhas', 'pareto',
    'funil', 'erro_ic', 'small_multiples', 'dendrograma', 'pca'
]

MAPA_PERGUNTA = {
    'composicao': ['waterfall', 'treemap', 'pizza', 'funil'],
    'evolucao': ['linha', 'barras_empilhadas', 'cascata_delta'],
    'distribuicao': ['boxplot', 'violin', 'strip', 'histograma'],
    'correlacao': ['heatmap', 'scatter_reg', 'pca'],
    'comparacao_empresas': ['radar', 'barras_agrupadas', 'bolhas'],
    'comparacao_periodos': ['linha', 'barras_agrupadas', 'small_multiples'],
    'outliers': ['strip', 'boxplot', 'qq_plot'],
    'tendencia': ['linha', 'erro_ic', 'scatter_reg'],
    'normalidade': ['qq_plot', 'histograma'],
}

def escolher_graficos(pergunta: str, ultimos_usados: list, n: int = 3) -> list:
    """Seleciona N tipos de gráfico evitando repetição."""
    candidatos = MAPA_PERGUNTA.get(pergunta, CATALOGO_TIPOS[:10])
    escolhidos = [c for c in candidatos if c not in ultimos_usados]
    if len(escolhidos) < n:
        extras = [c for c in CATALOGO_TIPOS if c not in ultimos_usados and c not in escolhidos]
        escolhidos.extend(extras)
    return escolhidos[:n]

# ═══════════════════════════════════════════════════════════════
# GRÁFICOS INDIVIDUAIS
# ═══════════════════════════════════════════════════════════════

def grafico_waterfall(componentes: dict, ticker: str, periodo: str, titulo: str = None) -> str:
    """Gráfico cascata para composição do EBITDA/resultado."""
    labels = list(componentes.keys())
    valores = list(componentes.values())
    fig, ax = plt.subplots(figsize=(12, 6))
    cumsum = [0]
    for v in valores[:-1]:
        cumsum.append(cumsum[-1] + v)
    colors = [PALETA[0] if v > 0 else PALETA[3] for v in valores]
    colors[-1] = PALETA[4]  # resultado final em roxo
    ax.bar(labels, valores, bottom=[0]+cumsum[:-1], color=colors, edgecolor='white', linewidth=0.5)
    for i, (v, b) in enumerate(zip(valores, [0]+cumsum[:-1])):
        ax.text(i, b + v/2, f'{v:,.0f}', ha='center', va='center', fontsize=9, fontweight='bold')
    ax.set_title(titulo or f'{ticker} — {periodo} — Composição do Resultado', fontsize=13, fontweight='bold')
    ax.set_ylabel('R$ Milhões')
    ax.grid(axis='y', alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.xticks(rotation=25, ha='right')
    plt.tight_layout()
    return _salvar(fig, ticker, periodo, 'waterfall_resultado.png')

def grafico_linha(periodos: list, series: dict, ticker: str, periodo: str, ylabel: str = '%', titulo: str = None) -> str:
    """Gráfico de linha temporal para múltiplas séries."""
    fig, ax = plt.subplots(figsize=(10, 5))
    for i, (nome, valores) in enumerate(series.items()):
        cor = PALETA[i % len(PALETA)]
        ax.plot(periodos[:len(valores)], valores, marker='o', color=cor, label=nome, linewidth=2)
        ax.fill_between(periodos[:len(valores)], valores, alpha=0.1, color=cor)
    ax.set_title(titulo or f'{ticker} — Evolução Temporal', fontsize=13, fontweight='bold')
    ax.set_ylabel(ylabel)
    ax.legend(loc='best', framealpha=0.9)
    ax.grid(alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.xticks(rotation=30, ha='right')
    plt.tight_layout()
    return _salvar(fig, ticker, periodo, 'linha_evolucao.png')

def grafico_radar(categorias: list, dados: dict, ticker: str, periodo: str, titulo: str = None) -> str:
    """Gráfico radar para comparação multidimensional."""
    n = len(categorias)
    angles = np.linspace(0, 2*np.pi, n, endpoint=False).tolist()
    angles += angles[:1]
    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    for i, (nome, vals) in enumerate(dados.items()):
        vals_plot = vals + vals[:1]
        cor = PALETA[i % len(PALETA)]
        ax.plot(angles, vals_plot, 'o-', color=cor, linewidth=2, label=nome)
        ax.fill(angles, vals_plot, alpha=0.15, color=cor)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categorias, fontsize=10)
    ax.set_title(titulo or f'{ticker} — {periodo} — Radar Comparativo', fontsize=13, fontweight='bold', pad=20)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
    plt.tight_layout()
    return _salvar(fig, ticker, periodo, 'radar_comparativo.png')

def grafico_boxplot(dados: dict, ticker: str, periodo: str, titulo: str = None) -> str:
    """Boxplot para distribuição histórica de indicadores."""
    fig, ax = plt.subplots(figsize=(10, 6))
    labels = list(dados.keys())
    data = [dados[k] for k in labels]
    bp = ax.boxplot(data, labels=labels, patch_artist=True, widths=0.6)
    for patch, color in zip(bp['boxes'], PALETA):
        patch.set_facecolor(color)
        patch.set_alpha(0.6)
    ax.set_title(titulo or f'{ticker} — Distribuição Histórica', fontsize=13, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.xticks(rotation=30, ha='right')
    plt.tight_layout()
    return _salvar(fig, ticker, periodo, 'boxplot_distribuicao.png')

def grafico_heatmap_correlacao(df_corr, ticker: str, periodo: str, titulo: str = None) -> str:
    """Heatmap de correlação entre indicadores."""
    fig, ax = plt.subplots(figsize=(10, 8))
    im = ax.imshow(df_corr.values, cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
    ax.set_xticks(range(len(df_corr.columns)))
    ax.set_yticks(range(len(df_corr.columns)))
    ax.set_xticklabels(df_corr.columns, rotation=45, ha='right', fontsize=9)
    ax.set_yticklabels(df_corr.columns, fontsize=9)
    for i in range(len(df_corr)):
        for j in range(len(df_corr)):
            val = df_corr.values[i, j]
            color = 'white' if abs(val) > 0.5 else 'black'
            ax.text(j, i, f'{val:.2f}', ha='center', va='center', fontsize=8, color=color)
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title(titulo or f'{ticker} — Correlação entre Indicadores', fontsize=13, fontweight='bold')
    plt.tight_layout()
    return _salvar(fig, ticker, periodo, 'heatmap_correlacao.png')

def grafico_barras_agrupadas(periodos: list, series: dict, ticker: str, periodo: str, ylabel: str = '', titulo: str = None) -> str:
    """Barras agrupadas para comparação multi-período."""
    fig, ax = plt.subplots(figsize=(12, 6))
    n_series = len(series)
    x = np.arange(len(periodos))
    width = 0.8 / n_series
    for i, (nome, vals) in enumerate(series.items()):
        cor = PALETA[i % len(PALETA)]
        bars = ax.bar(x + i*width - (n_series-1)*width/2, vals, width, label=nome, color=cor, edgecolor='white')
        for bar, val in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(), f'{val:.1f}', ha='center', va='bottom', fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(periodos, rotation=30, ha='right')
    ax.set_ylabel(ylabel)
    ax.set_title(titulo or f'{ticker} — Comparativo por Período', fontsize=13, fontweight='bold')
    ax.legend(loc='best')
    ax.grid(axis='y', alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    return _salvar(fig, ticker, periodo, 'barras_agrupadas.png')

# ═══════════════════════════════════════════════════════════════
# PCA — Análise de Componentes Principais (Tipo 24)
# ═══════════════════════════════════════════════════════════════

def grafico_pca(indicadores_dict: dict, ticker: str, periodo: str, titulo: str = None) -> dict:
    """
    PCA para reduzir N indicadores a 2 componentes principais.
    indicadores_dict: {periodo: {indicador: valor, ...}, ...}
    Retorna: path do gráfico + variância explicada.
    """
    import pandas as pd
    from sklearn.preprocessing import StandardScaler
    from sklearn.decomposition import PCA

    df = pd.DataFrame(indicadores_dict).T
    df = df.dropna(axis=1, how='any')
    
    if df.shape[0] < 3 or df.shape[1] < 3:
        return {'erro': 'Precisa de pelo menos 3 períodos e 3 indicadores para PCA.'}
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df.values)
    
    n_components = min(2, df.shape[1], df.shape[0])
    pca = PCA(n_components=n_components)
    X_pca = pca.fit_transform(X_scaled)
    
    var_explicada = pca.explained_variance_ratio_
    
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    
    # Plot 1: Scatter dos períodos no espaço PCA
    ax1 = axes[0]
    scatter = ax1.scatter(X_pca[:, 0], X_pca[:, 1] if n_components > 1 else np.zeros(len(X_pca)),
                          c=range(len(df.index)), cmap='viridis', s=120, edgecolors='black', linewidth=0.5, zorder=5)
    for i, periodo_label in enumerate(df.index):
        ax1.annotate(periodo_label, (X_pca[i, 0], X_pca[i, 1] if n_components > 1 else 0),
                     textcoords="offset points", xytext=(8, 8), fontsize=9, fontweight='bold')
    ax1.set_xlabel(f'PC1 ({var_explicada[0]*100:.1f}% var)', fontsize=11)
    ax1.set_ylabel(f'PC2 ({var_explicada[1]*100:.1f}% var)' if n_components > 1 else '', fontsize=11)
    ax1.set_title('Períodos no Espaço PCA', fontsize=12, fontweight='bold')
    ax1.axhline(y=0, color='gray', linestyle='--', alpha=0.3)
    ax1.axvline(x=0, color='gray', linestyle='--', alpha=0.3)
    ax1.grid(alpha=0.2)
    
    # Plot 2: Loadings (contribuição de cada indicador)
    ax2 = axes[1]
    loadings = pca.components_.T
    cols = df.columns.tolist()
    # Ordenar por magnitude do loading no PC1
    importancia = np.abs(loadings[:, 0])
    idx_sorted = np.argsort(importancia)[-15:]  # top 15
    
    y_pos = np.arange(len(idx_sorted))
    ax2.barh(y_pos, loadings[idx_sorted, 0], color=PALETA[0], alpha=0.7, label='PC1')
    if n_components > 1:
        ax2.barh(y_pos + 0.35, loadings[idx_sorted, 1], height=0.35, color=PALETA[1], alpha=0.7, label='PC2')
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([cols[i] for i in idx_sorted], fontsize=9)
    ax2.set_title('Contribuição dos Indicadores (Loadings)', fontsize=12, fontweight='bold')
    ax2.legend()
    ax2.grid(axis='x', alpha=0.3)
    
    fig.suptitle(titulo or f'{ticker} — PCA — Análise de Componentes Principais', fontsize=14, fontweight='bold')
    plt.tight_layout()
    
    path = _salvar(fig, ticker, periodo, 'pca_indicadores.png')
    
    return {
        'path': path,
        'variancia_explicada_pc1': float(var_explicada[0] * 100),
        'variancia_explicada_pc2': float(var_explicada[1] * 100) if n_components > 1 else 0,
        'variancia_total': float(sum(var_explicada) * 100),
        'n_indicadores': df.shape[1],
        'n_periodos': df.shape[0],
        'top_indicadores_pc1': {cols[i]: float(loadings[i, 0]) for i in idx_sorted[-5:]},
    }

def grafico_tabela_indicadores(indicadores: dict, ticker: str, periodo: str, titulo: str = None) -> str:
    """Gera imagem PNG de tabela formatada (para envio WhatsApp)."""
    fig, ax = plt.subplots(figsize=(10, max(4, len(indicadores)*0.4)))
    ax.axis('off')
    
    rows = []
    for k, v in indicadores.items():
        nome = k.replace('_', ' ').title()
        if isinstance(v, float):
            if abs(v) > 100:
                val_fmt = f'{v:,.1f}'
            else:
                val_fmt = f'{v:.2f}%'
        elif v is None:
            val_fmt = 'N/D'
        else:
            val_fmt = str(v)
        rows.append([nome, val_fmt])
    
    table = ax.table(cellText=rows, colLabels=['Indicador', 'Valor'], loc='center', cellLoc='left')
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.5)
    
    # Estilizar header
    for j in range(2):
        cell = table[0, j]
        cell.set_facecolor(PALETA[0])
        cell.set_text_props(color='white', fontweight='bold')
    
    # Zebra striping
    for i in range(1, len(rows)+1):
        for j in range(2):
            cell = table[i, j]
            if i % 2 == 0:
                cell.set_facecolor('#f0f0f0')
    
    ax.set_title(titulo or f'{ticker} — {periodo} — Indicadores', fontsize=13, fontweight='bold', pad=20)
    plt.tight_layout()
    return _salvar(fig, ticker, periodo, 'tabela_indicadores.png')
