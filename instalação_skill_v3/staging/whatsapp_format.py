"""
Módulo WhatsApp Chunker e Formatador — analista-financeiro-brasil v3.0
Quebra mensagens longas em blocos de 400-500 chars para WhatsApp.
"""

MAX_CHUNK_SIZE = 450  # chars por mensagem (margem de segurança para emojis UTF-8)

def chunkar_mensagem(texto: str, max_size: int = MAX_CHUNK_SIZE) -> list:
    """
    Divide texto longo em blocos ≤ max_size chars.
    Respeita quebras de parágrafo e não corta no meio de palavras.
    Adiciona marcador (1/N), (2/N)... quando há múltiplos chunks.
    """
    if len(texto) <= max_size:
        return [texto]
    
    # Dividir por parágrafos primeiro
    paragrafos = texto.split('\n\n')
    chunks = []
    chunk_atual = ""
    
    for paragrafo in paragrafos:
        paragrafo = paragrafo.strip()
        if not paragrafo:
            continue
        
        # Se o parágrafo inteiro cabe no chunk atual
        candidato = (chunk_atual + '\n\n' + paragrafo).strip() if chunk_atual else paragrafo
        if len(candidato) <= max_size:
            chunk_atual = candidato
        else:
            # Salvar chunk atual se tiver conteúdo
            if chunk_atual:
                chunks.append(chunk_atual)
            
            # Se o parágrafo sozinho é maior que max_size, quebrar por linhas
            if len(paragrafo) > max_size:
                linhas = paragrafo.split('\n')
                chunk_atual = ""
                for linha in linhas:
                    candidato = (chunk_atual + '\n' + linha).strip() if chunk_atual else linha
                    if len(candidato) <= max_size:
                        chunk_atual = candidato
                    else:
                        if chunk_atual:
                            chunks.append(chunk_atual)
                        # Se uma única linha é maior que max_size, quebrar por palavras
                        if len(linha) > max_size:
                            palavras = linha.split(' ')
                            chunk_atual = ""
                            for palavra in palavras:
                                candidato = (chunk_atual + ' ' + palavra).strip() if chunk_atual else palavra
                                if len(candidato) <= max_size:
                                    chunk_atual = candidato
                                else:
                                    if chunk_atual:
                                        chunks.append(chunk_atual)
                                    chunk_atual = palavra
                        else:
                            chunk_atual = linha
            else:
                chunk_atual = paragrafo
    
    if chunk_atual:
        chunks.append(chunk_atual)
    
    # Adicionar marcadores se múltiplos chunks
    if len(chunks) > 1:
        total = len(chunks)
        for i in range(len(chunks)):
            if i < total - 1:
                chunks[i] = f"{chunks[i]}\n\n_continua... ({i+1}/{total})_"
            else:
                chunks[i] = f"{chunks[i]}\n\n_({total}/{total}) ✅_"
    
    return chunks

def formatar_para_whatsapp(texto: str) -> str:
    """
    Remove formatação Markdown incompatível com WhatsApp.
    Converte para formato WhatsApp: *bold*, _itálico_.
    """
    import re
    
    # Remover tabelas Markdown (pipes)
    linhas = texto.split('\n')
    linhas_filtradas = []
    for linha in linhas:
        # Pular linhas de separação de tabela (|---|---|)
        if re.match(r'^\|[-:\s|]+\|$', linha.strip()):
            continue
        # Converter linhas de tabela em formato limpo
        if '|' in linha and linha.strip().startswith('|'):
            cells = [c.strip() for c in linha.strip('|').split('|')]
            cells = [c for c in cells if c]
            linhas_filtradas.append(' • '.join(cells))
        else:
            linhas_filtradas.append(linha)
    
    texto = '\n'.join(linhas_filtradas)
    
    # Converter headers Markdown para bold WhatsApp
    texto = re.sub(r'^#{1,6}\s+(.+)$', r'*\1*', texto, flags=re.MULTILINE)
    
    # Converter **bold** para *bold* (WhatsApp usa asterisco simples)
    texto = re.sub(r'\*\*(.+?)\*\*', r'*\1*', texto)
    
    # Remover code blocks (```)
    texto = re.sub(r'```[\s\S]*?```', '', texto)
    
    # Converter inline code para aspas
    texto = re.sub(r'`([^`]+)`', r'"\1"', texto)
    
    return texto.strip()

def formatar_numero_br(valor, tipo: str = 'moeda') -> str:
    """Formata número para padrão brasileiro."""
    if valor is None:
        return 'N/D'
    
    if tipo == 'moeda':
        if abs(valor) >= 1_000_000_000:
            return f'R$ {valor/1_000_000_000:,.1f}B'.replace(',', 'X').replace('.', ',').replace('X', '.')
        elif abs(valor) >= 1_000_000:
            return f'R$ {valor/1_000_000:,.1f}M'.replace(',', 'X').replace('.', ',').replace('X', '.')
        elif abs(valor) >= 1_000:
            return f'R$ {valor/1_000:,.1f}K'.replace(',', 'X').replace('.', ',').replace('X', '.')
        else:
            return f'R$ {valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    elif tipo == 'percentual':
        return f'{valor:.1f}%'.replace('.', ',')
    elif tipo == 'multiplo':
        return f'{valor:.2f}x'.replace('.', ',')
    else:
        return f'{valor:,.1f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

def montar_resumo_executivo(ticker: str, periodo: str, indicadores: dict) -> str:
    """Monta mensagem de resumo executivo formatada para WhatsApp."""
    mb = indicadores.get('margem_bruta')
    me = indicadores.get('margem_ebitda')
    ml = indicadores.get('margem_liquida')
    rl = indicadores.get('receita_liquida')
    ll = indicadores.get('lucro_liquido')
    ebitda = indicadores.get('ebitda_publicado')
    cj = indicadores.get('cobertura_juros')
    
    linhas = [f"📊 *{ticker} — {periodo}*\n"]
    
    if ll is not None:
        emoji_ll = '🚀' if ll > 0 else '📉'
        linhas.append(f"💰 Lucro: R$ {ll:,.0f}M {emoji_ll}")
    if ebitda is not None and me is not None:
        linhas.append(f"📈 EBITDA: R$ {ebitda:,.0f}M | Margem {me:.1f}%")
    if rl is not None:
        linhas.append(f"📊 Receita: R$ {rl:,.0f}M")
    
    linhas.append("")
    
    # Semáforo
    if me is not None:
        if me > 10:
            linhas.append(f"🟢 Margem EBITDA sólida ({me:.1f}%)")
        elif me > 6:
            linhas.append(f"🟡 Margem EBITDA moderada ({me:.1f}%)")
        else:
            linhas.append(f"🔴 Margem EBITDA comprimida ({me:.1f}%)")
    
    if cj is not None:
        if cj > 3:
            linhas.append(f"🟢 Cobertura de juros confortável ({cj:.1f}x)")
        elif cj > 1.5:
            linhas.append(f"🟡 Cobertura de juros moderada ({cj:.1f}x)")
        else:
            linhas.append(f"🔴 Cobertura de juros apertada ({cj:.1f}x)")
    
    linhas.append("\nQuer que eu aprofunde algum ponto?")
    
    return '\n'.join(linhas)
