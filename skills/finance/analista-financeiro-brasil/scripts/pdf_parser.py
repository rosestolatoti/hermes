"""
Motor de Compreensão de Documentos Financeiros — v1.0
Skill: analista-financeiro-brasil

Arquitetura: 5 fases, sem complexidade desnecessária.
  FASE 1 — Reconhecimento (fingerprint + mapa de seções)
  FASE 2 — Compreensão Estruturada (classifica blocos + índice semântico)
  FASE 3 — Extração Especializada (tabela, KPI, texto — NÃO gráfico)
  FASE 4 — Validação Cruzada (mesmo número em N lugares → consistente?)
  FASE 5 — Consulta Auditável (resposta com página + seção + confiança)

Dependências: pdfplumber, PyMuPDF (fitz) — ambas já instaladas.
Sem frameworks de grafo, sem embeddings, sem OCR automático.
Vision fallback só quando pdfplumber+PyMuPDF ambos falham.
"""

import os
import json
import re
from collections import defaultdict

# ============================================================
# FASE 1 — RECONHECIMENTO DO DOCUMENTO
# ============================================================

def fingerprint_documento(pdf_path: str) -> dict:
    """
    Identifica características rápidas do PDF sem extrair números.
    Decide se usa pdfplumber (texto estruturado) ou vision (visual/escaneado).
    """
    fp = {
        'path': pdf_path,
        'n_paginas': 0,
        'tem_camada_texto': False,
        'qualidade_texto': None,   # 'boa', 'ruim', 'nenhuma'
        'metodo_recomendado': None,  # 'pdfplumber', 'pymupdf', 'vision'
        'texto_paginas': [],  # texto bruto por página
        'erro': None,
    }

    if not os.path.exists(pdf_path):
        fp['erro'] = f'Arquivo não encontrado: {pdf_path}'
        return fp

    # Tentar pdfplumber primeiro
    texto_paginas = []
    try:
        import pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            fp['n_paginas'] = len(pdf.pages)
            for page in pdf.pages:
                texto = page.extract_text() or ''
                texto_paginas.append(texto)
        fp['texto_paginas'] = texto_paginas
        texto_total = ' '.join(texto_paginas).strip()
        fp['tem_camada_texto'] = len(texto_total) > 100

        # Heurística de qualidade: se a média de chars por página > 200, é "boa"
        media_chars = len(texto_total) / max(fp['n_paginas'], 1)
        if media_chars > 200:
            fp['qualidade_texto'] = 'boa'
            fp['metodo_recomendado'] = 'pdfplumber'
        elif media_chars > 50:
            fp['qualidade_texto'] = 'ruim'
            fp['metodo_recomendado'] = 'pdfplumber'  # ainda tenta, mas sinaliza
        else:
            fp['qualidade_texto'] = 'nenhuma'
            fp['metodo_recomendado'] = 'vision'
        return fp

    except Exception as e:
        fp['erro'] = f'pdfplumber falhou: {e}'

    # Fallback PyMuPDF
    try:
        import fitz
        doc = fitz.open(pdf_path)
        fp['n_paginas'] = len(doc)
        for page in doc:
            texto = page.get_text('text')
            texto_paginas.append(texto)
        doc.close()
        fp['texto_paginas'] = texto_paginas
        texto_total = ' '.join(texto_paginas).strip()
        fp['tem_camada_texto'] = len(texto_total) > 100
        media_chars = len(texto_total) / max(fp['n_paginas'], 1)
        if media_chars > 200:
            fp['qualidade_texto'] = 'boa'
            fp['metodo_recomendado'] = 'pymupdf'
        else:
            fp['qualidade_texto'] = 'nenhuma'
            fp['metodo_recomendado'] = 'vision'
        return fp
    except Exception as e2:
        fp['erro'] = f'pdfplumber: {fp["erro"]} | pymupdf: {e2}'
        fp['metodo_recomendado'] = 'vision'
        return fp


def detectar_empresa(texto_completo: str) -> dict:
    """Extrai nome da empresa, ticker, período e unidade do texto."""
    info = {'empresa': None, 'ticker': None, 'periodo': None, 'unidade': None}

    # Ticker: padrão B3 (LETRAS + número)
    match_ticker = re.search(r'\b([A-Z]{4}\d)\b', texto_completo[:5000])
    if match_ticker:
        info['ticker'] = match_ticker.group(1)

    # Empresa: procura por "S.A." ou "S/A" nas primeiras linhas
    match_empresa = re.search(r'([A-Z][A-Za-zÀ-ÿ\s]+?)\s+S\.?\s*A\.?\s*', texto_completo[:5000])
    if match_empresa:
        info['empresa'] = match_empresa.group(1).strip()

    # Fallback: nome comum antes do ticker
    if not info['empresa']:
        padroes = [
            r'(Camil)', r'(Bradesco)', r'(Petrobras)', r'(Vale)', r'(Itaú|Itau)',
            r'(Assaí|Assai)', r'(Ambev)', r'(JBS)', r'(Magazine Luiza|Magalu)',
            r'(Lojas Renner)', r'(RaiaDrogasil|RDR|RD)', r'(Banco do Brasil)',
        ]
        for p in padroes:
            m = re.search(p, texto_completo[:5000], re.IGNORECASE)
            if m:
                info['empresa'] = m.group(1)
                break

    # Período: 1T26, 2T2025, 1º Trimestre 2026
    match_periodo = re.search(r'(\d)[Tt](\d{2,4})', texto_completo[:3000])
    if match_periodo:
        tri = match_periodo.group(1)
        ano = match_periodo.group(2)
        if len(ano) == 4:
            ano = ano[-2:]
        info['periodo'] = f'{tri}T{ano}'
    else:
        match2 = re.search(r'(\d)[ºª]?\s*[Tt]rimestre\s*(?:de\s*)?(\d{4})', texto_completo[:3000])
        if match2:
            info['periodo'] = f'{match2.group(1)}T{match2.group(2)[-2:]}'

    # Unidade
    texto_lower = texto_completo[:5000].lower()
    if 'em milhões' in texto_lower or 'r$ milhões' in texto_lower or 'milhões de reais' in texto_lower:
        info['unidade'] = 'R$ Milhões'
    elif 'em milhares' in texto_lower or 'r$ mil' in texto_lower:
        info['unidade'] = 'R$ Mil'
    elif 'em bilhões' in texto_lower or 'r$ bilhões' in texto_lower or 'bilhões de reais' in texto_lower:
        info['unidade'] = 'R$ Bilhões'
    else:
        info['unidade'] = 'Não detectada'

    return info


def construir_mapa_secoes(texto_paginas: list) -> list:
    """
    Mapeia seções do documento lendo headings de cada página.
    Retorna lista de {pagina, titulo, tipo_provavel}.
    """
    # Palavras-chave para classificar tipo de seção
    secoes_financeiras = {
        'DRE': ['demonstração do resultado', 'demonstração de resultado',
                'resultado consolidado', 'dre', 'demonstração deResultado'],
        'BP': ['balanço patrimonial', 'balanco patrimonial', 'balanço consolidado'],
        'DFC': ['fluxo de caixa', 'demonstração do fluxo'],
        'KPI': ['destaques', 'kpi', 'indicadores', 'resumo executivo',
                'press release', 'summary'],
        'CARTERA': ['carteira de crédito', 'carteira de credito', 'credit portfolio'],
        'MARGEM': ['margem financeira', 'margem', 'spread'],
        'CAPTACAO': ['captação', 'funding', 'fontes de captação'],
        'PDD': ['pdd', 'provisão', 'despesa com crédito', 'custo de crédito'],
        'SEGUROS': ['seguros', 'previdência', 'capitalização'],
        'BASILEIA': ['basileia', 'capital', 'solvência'],
        'GUIDANCE': ['guidance', 'perspectivas', 'orientação'],
        'ESG': ['esg', 'sustentabilidade', 'governança'],
        'VOLUME': ['volume', 'volumes', 'desempenho operacional'],
        'PRECO': ['preço', 'preços', 'price', 'pricing'],
        'EBITDA': ['ebitda'],
        'LUCRO': ['lucro líquido', 'lucro liquido', 'resultado líquido'],
        'CAPEX': ['capex', 'investimento', 'investimentos'],
        'DIVIDA': ['endividamento', 'dívida', 'divida', 'alavancagem'],
        'SEGMENTO': ['segmento', 'por segmento', 'desempenho por'],
    }

    mapa = []
    for i, texto in enumerate(texto_paginas):
        if not texto.strip():
            continue

        # Título da página = primeira linha não vazia (limpa)
        linhas = texto.strip().split('\n')
        titulo = linhas[0].strip() if linhas else f'Página {i+1}'
        # Limpar título de números de página
        titulo = re.sub(r'^\d+\s*', '', titulo).strip()[:100]

        # Classificar tipo provável
        texto_lower = texto.lower()
        tipos_detectados = []
        for tipo, keywords in secoes_financeiras.items():
            for kw in keywords:
                if kw in texto_lower:
                    tipos_detectados.append(tipo)
                    break

        # Sumário: procura por "sumário" ou padrão de índice
        eh_sumario = 'sumário' in texto_lower or 'índice' in texto_lower
        if eh_sumario:
            tipos_detectados.insert(0, 'SUMARIO')

        # Capa: primeira página com pouco texto
        if i == 0 and len(texto.strip()) < 500:
            tipos_detectados.insert(0, 'CAPA')

        mapa.append({
            'pagina': i + 1,
            'titulo': titulo,
            'tipos': list(set(tipos_detectados)) if tipos_detectados else ['TEXTO'],
            'n_chars': len(texto.strip()),
        })

    return mapa


# ============================================================
# FASE 2 — COMPREENSÃO ESTRUTURADA
# ============================================================

def classificar_bloco(texto_bloco: str) -> dict:
    """Classifica um bloco de texto como tabela, KPI, texto, ou gráfico."""
    linhas = texto_bloco.strip().split('\n')
    n_linhas = len(linhas)

    # Heurística de tabela: muitas linhas com números separados por espaço ou |
    linhas_com_numeros = 0
    for linha in linhas:
        # Conta ocorrências de números (incluindo formato BR com vírgula)
        nums = re.findall(r'[\d.,]+\d', linha)
        if len(nums) >= 2:
            linhas_com_numeros += 1

    densidade_numeros = linhas_com_numeros / max(n_linhas, 1)

    # Tabela: >40% das linhas têm 2+ números
    if densidade_numeros > 0.4 and n_linhas > 3:
        # Verifica se parece DRE/BP/DFC (tem palavras-chave)
        texto_lower = texto_bloco.lower()
        for kw in ['receita', 'lucro', 'ativo', 'passivo', 'fluxo', 'margem',
                    'ebitda', 'patrimônio', 'caixa', 'despesa']:
            if kw in texto_lower:
                return {'tipo': 'tabela_financeira', 'confianca': 0.85}
        return {'tipo': 'tabela', 'confianca': 0.70}

    # KPI: linha curta com número grande + símbolo (% ou bi ou tri)
    if n_linhas <= 5:
        for linha in linhas:
            if re.search(r'r\$\s*[\d.,]+\s*(bi|tri|mi|milhões|bilhões)', linha, re.IGNORECASE):
                return {'tipo': 'kpi', 'confianca': 0.80}
            if re.search(r'[\d.,]+\s*%', linha):
                # Mas não é só um número solto — precisa ter contexto
                if any(kw in texto_lower for kw in ['lucro', 'ebitda', 'roe', 'roa',
                        'margem', 'índice', 'carteira', 'spread', 'roi', 'roic']):
                    return {'tipo': 'kpi', 'confianca': 0.75}

    # Gráfico: texto com muitos números curtos grudados + séries temporais
    # Detectado pela presença de 5+ números curtos numa linha (eixo de gráfico)
    for linha in linhas:
        nums = re.findall(r'\b\d+[,.]?\d*\b', linha)
        if len(nums) > 8:
            return {'tipo': 'grafico', 'confianca': 0.60, 'nota': 'não extraído — usar vision se necessário'}

    # Texto narrativo
    return {'tipo': 'texto', 'confianca': 0.50}


def construir_indice_semantico(mapa_secoes: list, texto_paginas: list) -> dict:
    """
    Constrói índice semântico: para cada indicador, onde ele mora no documento.
    Usa as palavras-chave das seções classificadas.
    """
    # Dicionário semântico: indicador → categorias
    indice_semantico = {
        'Receita Líquida': {'categorias': ['DRE', 'VOLUME'], 'paginas': []},
        'Lucro Bruto': {'categorias': ['DRE'], 'paginas': []},
        'EBITDA': {'categorias': ['EBITDA', 'DRE', 'KPI'], 'paginas': []},
        'Lucro Líquido': {'categorias': ['LUCRO', 'DRE', 'KPI'], 'paginas': []},
        'Margem Bruta': {'categorias': ['DRE', 'MARGEM'], 'paginas': []},
        'Margem EBITDA': {'categorias': ['EBITDA', 'MARGEM', 'DRE'], 'paginas': []},
        'Margem Líquida': {'categorias': ['LUCRO', 'DRE'], 'paginas': []},
        'Carteira de Crédito': {'categorias': ['CARTERA'], 'paginas': []},
        'PDD': {'categorias': ['PDD'], 'paginas': []},
        'Margem Financeira': {'categorias': ['MARGEM'], 'paginas': []},
        'Spread': {'categorias': ['MARGEM'], 'paginas': []},
        'Capex': {'categorias': ['CAPEX'], 'paginas': []},
        'Dívida/Alavancagem': {'categorias': ['DIVIDA', 'BASILEIA'], 'paginas': []},
        'ROE/ROAE/ROA': {'categorias': ['KPI', 'LUCRO'], 'paginas': []},
        'Basileia': {'categorias': ['BASILEIA'], 'paginas': []},
        'Seguros': {'categorias': ['SEGUROS'], 'paginas': []},
        'Guidance': {'categorias': ['GUIDANCE'], 'paginas': []},
        'Volume': {'categorias': ['VOLUME', 'KPI'], 'paginas': []},
        'Preço/Mix': {'categorias': ['PRECO', 'VOLUME'], 'paginas': []},
        'ESG': {'categorias': ['ESG'], 'paginas': []},
        'DFC': {'categorias': ['DFC'], 'paginas': []},
        'Balanço Patrimonial': {'categorias': ['BP'], 'paginas': []},
    }

    # Procurar páginas que contêm cada indicador
    for indicador, dados in indice_semantico.items():
        # Palavras de busca para este indicador
        palavras =indicador.lower().split()
        for entrada in mapa_secoes:
            for cat in dados['categorias']:
                if cat in entrada['tipos']:
                    dados['paginas'].append(entrada['pagina'])
                    break

        # Também buscar por palavra-chave no texto da página
        for i, texto in enumerate(texto_paginas):
            texto_lower = texto.lower()
            if any(p in texto_lower for p in palavras):
                pg = i + 1
                if pg not in dados['paginas']:
                    dados['paginas'].append(pg)

        # Ordenar por proximidade e limitar
        dados['paginas'] = sorted(set(dados['paginas']))

    return indice_semantico


# ============================================================
# FASE 3 — EXTRAÇÃO ESPECIALIZADA
# ============================================================

def extrair_tabela_dre(texto_paginas: list, paginas_alvo: list) -> dict:
    """
    Extrai valores da DRE de páginas específicas.
    Procura por linhas com "Receita", "Lucro Bruto", "EBITDA", "Lucro Líquido" + números.
    """
    indicadores_dre = [
        ('receita bruta', 'receita_bruta'),
        ('receita líquida', 'receita_liquida'),
        ('receita operacional', 'receita_liquida'),
        ('lucro bruto', 'lucro_bruto'),
        ('despesas operacionais', 'despesas_operacionais'),
        ('despesas com vendas', 'despesas_vendas'),
        ('despesas gerais', 'despesas_ga'),
        ('ebitda', 'ebitda'),
        ('ebit', 'ebit'),
        ('resultado financeiro', 'resultado_financeiro'),
        ('resultado antes', 'lair'),
        ('lucro antes', 'lair'),
        ('imposto de renda', 'irpj_csll'),
        ('lucro líquido', 'lucro_liquido'),
        ('lucro liquido', 'lucro_liquido'),
    ]

    resultado = defaultdict(list)

    for pg_num in paginas_alvo:
        if pg_num < 1 or pg_num > len(texto_paginas):
            continue
        texto = texto_paginas[pg_num - 1]

        for linha in texto.split('\n'):
            linha_lower = linha.lower()
            for label, chave in indicadores_dre:
                if label in linha_lower:
                    # Extrair números da linha (formato BR: 2.668,0 ou 2668 ou 2,7)
                    numeros = re.findall(r'[\d.]+,\d+|\d+\.?\d*', linha)
                    # Filtrar números que parecem valores financeiros (não anos, não páginas)
                    valores = []
                    for n in numeros:
                        # Remover pontos de milhar e converter
                        val_str = n.replace('.', '').replace(',', '.')
                        try:
                            val = float(val_str)
                            if 1990 < val < 2100 and '.' not in n and ',' not in n:
                                continue  # provavelmente é ano
                            if val > 100000:
                                continue  # número irreal
                            valores.append({'original': n, 'valor': val})
                        except ValueError:
                            continue

                    if valores:
                        resultado[chave].append({
                            'pagina': pg_num,
                            'linha': linha.strip()[:200],
                            'label': label,
                            'valores': valores,
                        })

    return dict(resultado)


def extrair_kpis(texto_paginas: list, paginas_alvo: list) -> list:
    """
    Extrai KPIs (cards/destaques) de páginas específicas.
    Procura por padrões: "R$ X,Y bi" + "% variação".
    """
    kpis = []
    padroes_kpi = [
        # R$ X,Y bilhões
        (r'(ra?\$)\s*([\d.,]+)\s*(bi|bilhões?|tri|tri|mi|milhões?)', 'valor_monetario'),
        # X,Y%
        (r'([\d.,]+)\s*%', 'percentual'),
        # Lucro Líquido / EBITDA / ROE seguido de número
        (r'(lucro l[ií]quido|ebitda|roe|roa|roae|roic|margem)\s*:?\s*(ra?\$)?\s*([\d.,]+)', 'kpi_nomeado'),
    ]

    for pg_num in paginas_alvo:
        if pg_num < 1 or pg_num > len(texto_paginas):
            continue
        texto = texto_paginas[pg_num - 1]

        for linha in texto.split('\n'):
            for padrao, tipo in padroes_kpi:
                matches = re.finditer(padrao, linha, re.IGNORECASE)
                for m in matches:
                    kpis.append({
                        'pagina': pg_num,
                        'tipo': tipo,
                        'match': m.group(0).strip(),
                        'linha_completa': linha.strip()[:200],
                    })

    return kpis


def extrair_tabela_numerica(texto_paginas: list, paginas_alvo: list, indicador: str) -> list:
    """
    Busca um indicador específico em todo o documento.
    Retorna todas as ocorrências com página e valor.
    Úso: extrair_tabela_numerica(paginas, [8], "ebitda")
    """
    ocorrencias = []
    padroes = [
        re.compile(re.escape(indicador), re.IGNORECASE),
    ]

    for pg_num in paginas_alvo:
        if pg_num < 1 or pg_num > len(texto_paginas):
            continue
        texto = texto_paginas[pg_num - 1]
        for linha in texto.split('\n'):
            for padrao in padroes:
                if padrao.search(linha):
                    # Extrair números da linha
                    numeros = re.findall(r'[\d.]+,\d+|\d+\.?\d*', linha)
                    valores = []
                    for n in numeros:
                        val_str = n.replace('.', '').replace(',', '.')
                        try:
                            val = float(val_str)
                            if 1990 < val < 2100 and '.' not in n and ',' not in n:
                                continue
                            valores.append(val)
                        except ValueError:
                            continue
                    if valores:
                        ocorrencias.append({
                            'pagina': pg_num,
                            'linha': linha.strip()[:200],
                            'valores': valores,
                        })

    return ocorrencias


# ============================================================
# FASE 4 — VALIDAÇÃO CRUZADA
# ============================================================

def validar_cruzada(indicador: str, ocorrencias: list, tolerancia_pct: float = 0.3) -> dict:
    """
    Compara todas as ocorrências de um indicador no documento.
    Se valores divergem acima da tolerância, sinaliza conflito.
    """
    if not ocorrencias:
        return {'indicador': indicador, 'status': 'nao_encontrado', 'ocorrencias': 0}

    # Pegar o primeiro valor de cada ocorrência como "valor principal"
    valores_por_pagina = []
    for occ in ocorrencias:
        if occ.get('valores'):
            valores_por_pagina.append({
                'pagina': occ['pagina'],
                'valor': occ['valores'][0],
                'linha': occ.get('linha', '')[:100],
            })

    if not valores_por_pagina:
        return {'indicador': indicador, 'status': 'sem_valores', 'ocorrencias': len(ocorrencias)}

    # Comparar valores
    valor_referencia = valores_por_pagina[0]['valor']
    conflitos = []
    consistentes = []

    for v in valores_por_pagina:
        if v['valor'] == 0 and valor_referencia == 0:
            consistentes.append(v)
            continue
        diff_pct = abs(v['valor'] - valor_referencia) / max(abs(valor_referencia), 0.01) * 100
        if diff_pct > tolerancia_pct:
            conflitos.append(v)
        else:
            consistentes.append(v)

    if conflitos:
        status = 'conflito'
    else:
        status = 'consistente'

    return {
        'indicador': indicador,
        'status': status,
        'valor_referencia': valor_referencia,
        'n_ocorrencias': len(valores_por_pagina),
        'consistentes': consistentes,
        'conflitos': conflitos,
    }


# ============================================================
# FASE 5 — CONSULTA AUDITÁVEL
# ============================================================

def consultar_indicador(indicador: str, documento: dict) -> dict:
    """
    Responde a uma consulta sobre um indicador específico.
    Retorna valor + fonte (página + seção) + confiança.
    """
    indice = documento.get('indice_semantico', {})
    texto_paginas = documento.get('texto_paginas', [])
    mapa = documento.get('mapa_secoes', [])

    # Buscar indicador no índice semântico
    indicador_lower = indicador.lower()
    paginas_alvo = []
    for nome, dados in indice.items():
        if indicador_lower in nome.lower():
            paginas_alvo = dados['paginas']
            break

    # Se não encontrou no índice, buscar em todas as páginas
    if not paginas_alvo:
        paginas_alvo = list(range(1, len(texto_paginas) + 1))

    # Extrair ocorrências
    ocorrencias = extrair_tabela_numerica(texto_paginas, paginas_alvo, indicador)

    # Validar
    validacao = validar_cruzada(indicador, ocorrencias)

    # Construir resposta auditável
    resposta = {
        'indicador': indicador,
        'valor': validacao.get('valor_referencia'),
        'status': validacao.get('status'),
        'n_fontes': validacao.get('n_ocorrencias', 0),
        'fontes': [],
        'confianca': None,
    }

    # Adicionar fontes
    for occ in ocorrencias[:5]:
        pg = occ['pagina']
        secao = None
        for m in mapa:
            if m['pagina'] == pg:
                secao = m['titulo']
                break
        resposta['fontes'].append({
            'pagina': pg,
            'secao': secao,
            'linha': occ.get('linha', '')[:100],
        })

    # Score de confiança
    if validacao['status'] == 'consistente' and validacao['n_ocorrencias'] >= 2:
        resposta['confianca'] = 'alta'
    elif validacao['status'] == 'consistente' and validacao['n_ocorrencias'] == 1:
        resposta['confianca'] = 'media'
    elif validacao['status'] == 'conflito':
        resposta['confianca'] = 'baixa — conflito detectado'
    else:
        resposta['confianca'] = 'nenhuma'

    return resposta


def responder_com_fonte(indicador: str, documento: dict) -> str:
    """
    Responde com texto formatado incluindo fonte e confiança.
    """
    r = consultar_indicador(indicador, documento)

    if r['status'] == 'nao_encontrado' or r['valor'] is None:
        return f"❌ {indicador}: não encontrado no documento."

    texto = f"📊 {r['indicador']}: {r['valor']}"
    if r['fontes']:
        f = r['fontes'][0]
        texto += f"\n\nFonte: página {f['pagina']}"
        if f.get('secao'):
            texto += f" | Seção: {f['secao']}"
    texto += f"\nConfiança: {r['confianca']}"
    if r['n_fontes'] > 1:
        texto += f" | Validado em {r['n_fontes']} fontes"
    if r['status'] == 'conflito':
        texto += f"\n⚠️ Conflito detectado — validação humana necessária."

    return texto


# ============================================================
# PIPELINE COMPLETO — COMPOE TODAS AS FASES
# ============================================================

def compreender_documento(pdf_path: str) -> dict:
    """
    Pipeline completo: FASE 1 → 2 → 3 → cache.
    Retorna um modelo intermediário (dict) que serve para consultas subsequentes.
    """
    # FASE 1 — Reconhecimento
    fp = fingerprint_documento(pdf_path)

    if fp['metodo_recomendado'] == 'vision':
        return {
            'status': 'precisa_vision',
            'mensagem': 'PDF sem camada de texto útil. Recomenda-se vision_analyze.',
            'path': pdf_path,
            'n_paginas': fp['n_paginas'],
        }

    if fp['erro'] and not fp['texto_paginas']:
        return {'status': 'erro', 'mensagem': fp['erro']}

    texto_completo = ' '.join(fp['texto_paginas'])
    info_empresa = detectar_empresa(texto_completo)
    mapa = construir_mapa_secoes(fp['texto_paginas'])

    # FASE 2 — Compreensão Estruturada
    indice_sem = construir_indice_semantico(mapa, fp['texto_paginas'])

    # FASE 3 — Extração (lazy: só roda quandoconsultado)
    # Pré-extração: DRE se existir página de DRE
    dre_dados = {}
    for entrada in mapa:
        if 'DRE' in entrada['tipos']:
            dre_dados = extrair_tabela_dre(fp['texto_paginas'], [entrada['pagina']])
            break

    # Modelo intermediário
    documento = {
        'status': 'ok',
        'path': pdf_path,
        'empresa': info_empresa['empresa'],
        'ticker': info_empresa['ticker'],
        'periodo': info_empresa['periodo'],
        'unidade': info_empresa['unidade'],
        'n_paginas': fp['n_paginas'],
        'metodo': fp['metodo_recomendado'],
        'qualidade_texto': fp['qualidade_texto'],
        'mapa_secoes': mapa,
        'indice_semantico': indice_sem,
        'texto_paginas': fp['texto_paginas'],  # cache pra consultas
        'dre_extraida': dre_dados,
    }

    return documento


def selecionar_opcoes_menu(documento: dict) -> list:
    """
    Gera as 5 opções de navegação para o usuário, baseado no que existe no documento.
    """
    opcoes = []

    tem_dre = False
    tem_bp = False
    tem_dfc = False
    for entrada in documento['mapa_secoes']:
        if 'DRE' in entrada['tipos']:
            tem_dre = True
        if 'BP' in entrada['tipos']:
            tem_bp = True
        if 'DFC' in entrada['tipos']:
            tem_dfc = True

    if tem_dre:
        opcoes.append(('DRE — Demonstração de Resultado', 'dre'))
    if tem_bp:
        opcoes.append(('BP — Balanço Patrimonial', 'bp'))
    if tem_dfc:
        opcoes.append(('DFC — Fluxo de Caixa', 'dfc'))
    opcoes.append(('Informações gerais (dividendos, guidance, ESG, eventos)', 'geral'))
    opcoes.append(('Pergunta livre (ex: quantos funcionários? Qual o capex?)', 'livre'))

    return opcoes


# ============================================================
# MANTER COMPATIBILIDADE COM FUNCOES ANTIGAS
# ============================================================

def extrair_tabelas_pdf(pdf_path: str) -> dict:
    """Compatibilidade: usa pdfplumber como antes, mas com info extra."""
    fp = fingerprint_documento(pdf_path)

    resultado = {
        'path': pdf_path,
        'metodo': fp['metodo_recomendado'],
        'n_paginas': fp['n_paginas'],
        'tabelas': [],
        'texto_bruto': '\n\n--- PÁGINA ---\n\n'.join(fp['texto_paginas']),
        'precisa_vision': fp['metodo_recomendado'] == 'vision',
        'erro': fp['erro'],
    }

    # Extrair tabelas com pdfplumber (mantém compatibilidade)
    try:
        import pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            todas_tabelas = []
            for i, page in enumerate(pdf.pages):
                tabelas_pagina = page.extract_tables()
                if tabelas_pagina:
                    for t_idx, tabela in enumerate(tabelas_pagina):
                        if tabela and len(tabela) > 1:
                            todas_tabelas.append({
                                'pagina': i + 1,
                                'indice': t_idx,
                                'headers': tabela[0] if tabela else [],
                                'dados': tabela[1:] if len(tabela) > 1 else [],
                                'n_linhas': len(tabela) - 1,
                                'n_colunas': len(tabela[0]) if tabela else 0,
                            })
            resultado['tabelas'] = todas_tabelas
    except Exception:
        pass  # já temos texto_bruto

    return resultado


def detectar_tipo_demonstrativo(texto: str) -> str:
    """Mantém compatibilidade com função antiga."""
    texto_lower = texto.lower()
    scores = {'DRE': 0, 'BP': 0, 'DFC': 0}

    for kw in ['receita bruta', 'receita líquida', 'lucro bruto', 'ebitda', 'lucro líquido']:
        if kw in texto_lower:
            scores['DRE'] += 1
    for kw in ['ativo circulante', 'ativo total', 'passivo circulante', 'patrimônio líquido']:
        if kw in texto_lower:
            scores['BP'] += 1
    for kw in ['fluxo de caixa', 'atividades operacionais', 'atividades de investimento']:
        if kw in texto_lower:
            scores['DFC'] += 1

    if max(scores.values()) == 0:
        return 'DESCONHECIDO'
    return max(scores, key=scores.get)


def detectar_unidade(texto: str) -> str:
    """Mantém compatibilidade."""
    texto_lower = texto.lower()
    if 'em milhares' in texto_lower or 'r$ mil' in texto_lower:
        return 'R$ Mil'
    elif 'em milhões' in texto_lower or 'r$ milhões' in texto_lower:
        return 'R$ Milhões'
    elif 'em bilhões' in texto_lower:
        return 'R$ Bilhões'
    return 'R$ (não detectada)'


def detectar_periodo(texto: str) -> str:
    """Mantém compatibilidade."""
    match = re.search(r'(\d)[Tt](\d{2,4})', texto)
    if match:
        tri, ano = match.group(1), match.group(2)
        if len(ano) == 4:
            ano = ano[-2:]
        return f'{tri}T{ano}'
    match2 = re.search(r'(\d)[ºª]?\s*[Tt]rimestre\s*(?:de\s*)?(\d{4})', texto)
    if match2:
        return f'{match2.group(1)}T{match2.group(2)[-2:]}'
    return None


def parse_resultado_completo(pdf_path: str) -> dict:
    """
    Pipeline completo v1.0: compreende documento → retorna modelo intermediário.
    Substitui parse_resultado_completo antigo.
    """
    return compreender_documento(pdf_path)
