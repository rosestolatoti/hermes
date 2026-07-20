"""
Módulo PDF Parser — analista-financeiro-brasil v3.0
Extrai tabelas financeiras de PDFs usando pdfplumber e PyMuPDF.
Fallback para vision_analyze quando PDF é imagem escaneada.
"""
import os
import json
import re

def extrair_tabelas_pdf(pdf_path: str) -> dict:
    """
    Extrai tabelas de um PDF de demonstrativo financeiro.
    Tenta pdfplumber primeiro (melhor para tabelas estruturadas).
    Fallback para PyMuPDF se pdfplumber falhar.
    Retorna dict com tabelas extraídas e metadados.
    """
    resultado = {
        'path': pdf_path,
        'metodo': None,
        'n_paginas': 0,
        'tabelas': [],
        'texto_bruto': '',
        'precisa_vision': False,
        'erro': None
    }
    
    if not os.path.exists(pdf_path):
        resultado['erro'] = f'Arquivo não encontrado: {pdf_path}'
        return resultado
    
    # Método 1: pdfplumber (melhor para tabelas)
    try:
        import pdfplumber
        with pdfplumber.open(pdf_path) as pdf:
            resultado['n_paginas'] = len(pdf.pages)
            todas_tabelas = []
            texto_completo = []
            
            for i, page in enumerate(pdf.pages):
                # Extrair texto
                texto = page.extract_text() or ''
                texto_completo.append(texto)
                
                # Extrair tabelas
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
                                'n_colunas': len(tabela[0]) if tabela else 0
                            })
            
            resultado['tabelas'] = todas_tabelas
            resultado['texto_bruto'] = '\n\n--- PÁGINA ---\n\n'.join(texto_completo)
            resultado['metodo'] = 'pdfplumber'
            
            # Se não extraiu nenhuma tabela e pouco texto, provavelmente é PDF escaneado
            texto_total = ' '.join(texto_completo).strip()
            if not todas_tabelas and len(texto_total) < 100:
                resultado['precisa_vision'] = True
                resultado['metodo'] = 'fallback_vision'
            
            return resultado
            
    except Exception as e:
        resultado['erro'] = f'pdfplumber falhou: {str(e)}'
    
    # Método 2: PyMuPDF (fallback)
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(pdf_path)
        resultado['n_paginas'] = len(doc)
        texto_completo = []
        
        for page in doc:
            texto = page.get_text("text")
            texto_completo.append(texto)
        
        resultado['texto_bruto'] = '\n\n--- PÁGINA ---\n\n'.join(texto_completo)
        resultado['metodo'] = 'pymupdf'
        
        texto_total = ' '.join(texto_completo).strip()
        if len(texto_total) < 100:
            resultado['precisa_vision'] = True
            resultado['metodo'] = 'fallback_vision'
        
        doc.close()
        return resultado
        
    except Exception as e2:
        resultado['erro'] = f'Ambos falharam. pdfplumber: {resultado["erro"]}. pymupdf: {str(e2)}'
        resultado['precisa_vision'] = True
        return resultado

def detectar_tipo_demonstrativo(texto: str) -> str:
    """Detecta se o texto é DRE, BP ou DFC."""
    texto_lower = texto.lower()
    
    scores = {
        'DRE': 0,
        'BP': 0,
        'DFC': 0,
    }
    
    # Palavras-chave DRE
    for kw in ['receita bruta', 'receita líquida', 'receita operacional',
                'custo dos produtos', 'custo das mercadorias', 'cmv',
                'lucro bruto', 'despesas operacionais', 'ebitda',
                'lucro antes', 'resultado antes', 'imposto de renda',
                'lucro líquido', 'resultado líquido', 'lucro por ação']:
        if kw in texto_lower:
            scores['DRE'] += 1
    
    # Palavras-chave BP
    for kw in ['ativo circulante', 'ativo não circulante', 'ativo total',
                'passivo circulante', 'passivo não circulante',
                'patrimônio líquido', 'capital social', 'reserva',
                'empréstimos e financiamentos', 'contas a receber',
                'caixa e equivalentes', 'intangível', 'imobilizado']:
        if kw in texto_lower:
            scores['BP'] += 1
    
    # Palavras-chave DFC
    for kw in ['fluxo de caixa', 'atividades operacionais',
                'atividades de investimento', 'atividades de financiamento',
                'variação de caixa', 'aumento de caixa', 'redução de caixa',
                'depreciação e amortização', 'capex', 'dividendos pagos']:
        if kw in texto_lower:
            scores['DFC'] += 1
    
    if max(scores.values()) == 0:
        return 'DESCONHECIDO'
    
    return max(scores, key=scores.get)

def detectar_unidade(texto: str) -> str:
    """Detecta unidade monetária usada no demonstrativo."""
    texto_lower = texto.lower()
    
    if 'em milhares' in texto_lower or 'r$ mil' in texto_lower or '(r$ mil)' in texto_lower:
        return 'R$ Mil'
    elif 'em milhões' in texto_lower or 'r$ milhões' in texto_lower or '(r$ milhões)' in texto_lower:
        return 'R$ Milhões'
    elif 'em bilhões' in texto_lower or 'r$ bilhões' in texto_lower:
        return 'R$ Bilhões'
    else:
        return 'R$ (unidade não detectada)'

def detectar_periodo(texto: str) -> str:
    """Detecta período do demonstrativo (1T26, 2T25, etc.)."""
    # Procurar padrões como "1T26", "2T2025", "1º Trimestre 2026"
    match = re.search(r'(\d)[TtQq](\d{2,4})', texto)
    if match:
        tri = match.group(1)
        ano = match.group(2)
        if len(ano) == 4:
            ano = ano[-2:]
        return f'{tri}T{ano}'
    
    # Padrão por extenso
    match2 = re.search(r'(\d)[ºªo°]\s*[Tt]rimestre\s*(?:de\s*)?(\d{4})', texto)
    if match2:
        return f'{match2.group(1)}T{match2.group(2)[-2:]}'
    
    return None

def parse_resultado_completo(pdf_path: str) -> dict:
    """
    Pipeline completo: extrai PDF → detecta tipo → detecta unidade → detecta período.
    """
    extracao = extrair_tabelas_pdf(pdf_path)
    
    if extracao.get('precisa_vision'):
        return {
            'status': 'precisa_vision',
            'mensagem': 'PDF parece ser imagem escaneada. Use vision_analyze para OCR.',
            'path': pdf_path,
            'n_paginas': extracao['n_paginas']
        }
    
    if extracao.get('erro') and not extracao.get('texto_bruto'):
        return {'status': 'erro', 'mensagem': extracao['erro']}
    
    texto = extracao['texto_bruto']
    
    return {
        'status': 'ok',
        'metodo': extracao['metodo'],
        'tipo_demonstrativo': detectar_tipo_demonstrativo(texto),
        'unidade': detectar_unidade(texto),
        'periodo': detectar_periodo(texto),
        'n_paginas': extracao['n_paginas'],
        'n_tabelas': len(extracao['tabelas']),
        'tabelas': extracao['tabelas'],
        'texto_bruto': texto[:2000],  # Primeiros 2000 chars para contexto
    }
