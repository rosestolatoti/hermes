# Passo 8: Parser Avançado de PDF

## O que foi realizado
1. **Desenvolvimento do Módulo (`pdf_parser.py`):**
   - Criamos o módulo `/home/fabiorjvr/.hermes/instalação_skill_v3/staging/pdf_parser.py`.
2. **Estratégia de Extração Híbrida (`extrair_tabelas_pdf`):**
   - **pdfplumber:** Primeiro método prioritário. É extremamente preciso em extrair tabelas estruturadas (linhas e colunas de números) de demonstrativos em formato digital/PDF nativo.
   - **PyMuPDF:** Fallback de texto se o pdfplumber por algum motivo falhar no carregamento.
3. **Detecção de PDFs Escaneados (Imagem):**
   - O script conta os caracteres do texto extraído. Se nenhuma tabela for encontrada e o comprimento do texto for inferior a 100 caracteres para um documento completo, o parser sinaliza `precisa_vision = True` e define o método como `fallback_vision`.
   - Isso informa ao Hermes Agent que o PDF é composto por imagens escaneadas/fotos e que ele deve recorrer à ferramenta visual de OCR `vision_analyze` no pipeline.
4. **Inteligência de Metadados Contábeis:**
   - **Classificador de Demonstrativo (`detectar_tipo_demonstrativo`)**: Compara ocorrências de termos contábeis específicos de DRE, BP e DFC e retorna o tipo mais provável.
   - **Detetor de Unidade (`detectar_unidade`)**: Lê o cabeçalho e as notas para encontrar "milhares", "milhões" ou "bilhões".
   - **Detetor de Período (`detectar_periodo`)**: Usa regex para achar marcas de trimestres/anos como "1T26", "2T25" ou "1º Trimestre de 2026".
5. **Validação do Módulo:**
   - Testado importando as funções básicas. O pipeline de detecção e classificação operou sem erros.

## Status da Etapa
- **Resultado:** 🟢 SUCESSO. O parser estruturado e híbrido de PDF foi finalizado e integrado no staging.
- **Ocorrências/Erros:** Nenhum.
