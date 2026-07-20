#!/usr/bin/env python3
"""Gera DRE completa em Excel com coluna de valores, margem e explicação em comentário.
Salva em: ~/.hermes/finance/exports/DRE_Modelo_Profissional.xlsx
Requer: openpyxl (pip install openpyxl)
"""

import sys
sys.path.insert(0, '/home/fabiorjvr/.local/lib/python3.12/site-packages')

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment

wb = Workbook()
ws = wb.active
ws.title = "DRE Completa"

# ── Linhas da DRE com explicações ──
# (categoria, item, explicação, é_total)
linhas_dre = [
    ("header", "DEMONSTRAÇÃO DO RESULTADO DO EXERCÍCIO (DRE)", "", False),
    ("header", "Empresa: __________ | Período: __________ | R$ Milhares", "", False),
    ("blank", "", "", False),
    ("section", "1. RECEITA OPERACIONAL", "", False),
    ("item", "   (+) Receita Bruta de Vendas/Serviços", "Valor total faturado antes de qualquer dedução. Inclui vendas brutas + serviços prestados.", False),
    ("item", "   (–) Deduções da Receita Bruta", "Devoluções, cancelamentos, descontos comerciais, abatimentos.", False),
    ("item", "   (–) Impostos sobre Vendas (ICMS, PIS, COFINS, ISS)", "Tributos incidentes diretamente sobre o faturamento.", False),
    ("subtotal", "   = RECEITA LÍQUIDA", "Receita Bruta menos deduções e impostos. É a linha mais importante do topo — base para margens.", True),
    ("blank", "", "", False),
    ("section", "2. CUSTO DOS PRODUTOS/SERVIÇOS VENDIDOS", "", False),
    ("item", "   (–) CMV / CSP (Custo da Mercadoria/Serviço Prestado)", "Matéria-prima, mão de obra direta, custo fabril. Variável com volume de vendas.", False),
    ("subtotal", "   = LUCRO BRUTO", "Receita Líquida – CMV. Mede a eficiência da operação antes das despesas indiretas.", True),
    ("blank", "", "", False),
    ("section", "3. DESPESAS OPERACIONAIS", "", False),
    ("item", "   (–) Despesas com Vendas", "Marketing, comissões, fretes, lojas. Relacionadas ao esforço de venda.", False),
    ("item", "   (–) Despesas Gerais e Administrativas", "Backoffice: salários admin, TI, aluguel escritório, advocacia, etc.", False),
    ("item", "   (–) Outras Despesas Operacionais", "Perdas com crédito (PCLD), impairment, contingências.", False),
    ("item", "   (+) Outras Receitas Operacionais", "Venda de ativo imobilizado, recuperação de PCLD, subvenções.", False),
    ("item", "   (–) Depreciação & Amortização (D&A)", "Desgaste do ativo fixo (depreciação) + intangível (amortização). Não é saída de caixa.", False),
    ("blank", "", "", False),
    ("subtotal", "   = EBITDA (Lucro Antes de Juros, Impostos, Deprec. e Amort.)", "Lucro Bruto – Despesas Operacionais + D&A. Métrica de eficiência operacional pura — exclui estrutura de capital. Fórmula: Lucro Bruto – SG&A – Outras + Outras Rec. + D&A.", True),
    ("blank", "", "", False),
    ("subtotal", "   = EBIT (Lucro Antes de Juros e Impostos / LAJIR)", "EBITDA – D&A. Resultado operacional líquido da depreciação. Usado em valuation (EV/EBIT).", True),
    ("blank", "", "", False),
    ("section", "4. RESULTADO FINANCEIRO", "", False),
    ("item", "   (+) Receitas Financeiras", "Rendimentos de aplicações, juros recebidos, variação cambial positiva.", False),
    ("item", "   (–) Despesas Financeiras", "Juros de empréstimos/financiamentos, variação cambial negativa.", False),
    ("subtotal", "   = Resultado Financeiro Líquido", "Receitas – Despesas Financeiras. Negativo = dívida custa caro.", True),
    ("blank", "", "", False),
    ("subtotal", "   = LAIR (Lucro Antes do IR e CSLL)", "EBIT + Resultado Financeiro Líquido. Antes dos tributos sobre o lucro.", True),
    ("blank", "", "", False),
    ("section", "5. IRPJ E CSLL", "", False),
    ("item", "   (–) IRPJ (Imposto de Renda Pessoa Jurídica)", "Alíquota 15% + adicional 10% sobre lucro acima de R$ 240 mil/ano.", False),
    ("item", "   (–) CSLL (Contribuição Social sobre o Lucro Líquido)", "Alíquota 9%. Base = LAIR ajustado conforme legislação.", False),
    ("subtotal", "   = IRPJ + CSLL Correntes", "Soma dos tributos correntes (exclui diferidos).", True),
    ("blank", "", "", False),
    ("grand_total", "   = LUCRO LÍQUIDO DO EXERCÍCIO", "Resultado final: LAIR – IRPJ/CSLL. O que sobra para reinvestir ou distribuir.", True),
    ("blank", "", "", False),
    ("section", "6. PARTICIPAÇÕES (se houver)", "", False),
    ("item", "   (–) Participação de Debêntures", "", False),
    ("item", "   (–) Participação de Empregados", "", False),
    ("item", "   (–) Participação de Administradores", "", False),
    ("item", "   (–) Participação de Partes Beneficiárias", "", False),
    ("blank", "", "", False),
    ("grand_total", "   = LUCRO LÍQUIDO ATRIBUÍDO AOS ACIONISTAS", "Lucro Líquido – Participações. É o bottom line definitivo para dividendos e LPA.", True),
]

# ── ESTILOS ──
AZUL_ESCURO = "1B3A5C"
AZUL_MEDIO  = "2C5F8A"
LARANJA     = "E87722"
CINZA_CLARO = "F2F2F2"
BRANCO      = "FFFFFF"
TEXTO_PRINCIPAL = "1A1A1A"

thin_border = Border(
    left=Side(style='thin', color='D0D0D0'),
    right=Side(style='thin', color='D0D0D0'),
    top=Side(style='thin', color='D0D0D0'),
    bottom=Side(style='thin', color='D0D0D0')
)

# Colunas: A=Item, B=Valor (R$ Milhares), C=% Margem
ws.column_dimensions['A'].width = 62
ws.column_dimensions['B'].width = 22
ws.column_dimensions['C'].width = 16

# ── HEADER PRINCIPAL ──
row = 1
ws.merge_cells('A1:C1')
cell = ws['A1']
cell.value = "DEMONSTRAÇÃO DO RESULTADO DO EXERCÍCIO (DRE)"
cell.font = Font(name='Calibri', size=16, bold=True, color=AZUL_ESCURO)
cell.alignment = Alignment(horizontal='center', vertical='center')
ws.row_dimensions[1].height = 35

row = 2
ws.merge_cells('A2:C2')
cell = ws['A2']
cell.value = "Empresa: ____________________    |    Período: ____________________    |    Valores em R$ Milhares"
cell.font = Font(name='Calibri', size=10, italic=True, color='555555')
cell.alignment = Alignment(horizontal='center', vertical='center')
ws.row_dimensions[2].height = 22

# ── HEADER DAS COLUNAS (linha 3) ──
row = 3
headers = [
    ("A", "ITEM", Font(name='Calibri', size=10, bold=True, color=BRANCO), PatternFill(start_color=AZUL_ESCURO, end_color=AZUL_ESCURO, fill_type='solid')),
    ("B", "VALOR (R$ Mil)", Font(name='Calibri', size=10, bold=True, color=BRANCO), PatternFill(start_color=AZUL_ESCURO, end_color=AZUL_ESCURO, fill_type='solid')),
    ("C", "MARGEM (%)", Font(name='Calibri', size=10, bold=True, color=BRANCO), PatternFill(start_color=AZUL_ESCURO, end_color=AZUL_ESCURO, fill_type='solid')),
]
for col_letter, title, font, fill in headers:
    cell = ws[f'{col_letter}{row}']
    cell.value = title
    cell.font = font
    cell.fill = fill
    cell.alignment = Alignment(horizontal='center', vertical='center')
    cell.border = thin_border
ws.row_dimensions[row].height = 24

# ── LINHAS DE DADOS ──
row = 4
for tipo, texto, explicacao, is_total in linhas_dre:
    ws.row_dimensions[row].height = 20
    cell_a = ws[f'A{row}']
    cell_b = ws[f'B{row}']
    cell_c = ws[f'C{row}']

    font_base = Font(name='Calibri', size=10, color=TEXTO_PRINCIPAL)
    fill_a = PatternFill(start_color=BRANCO, end_color=BRANCO, fill_type='solid')
    fill_bc = PatternFill(start_color=BRANCO, end_color=BRANCO, fill_type='solid')

    if tipo == "header":
        font_base = Font(name='Calibri', size=11, bold=True, color=AZUL_ESCURO)
        ws.row_dimensions[row].height = 26
    elif tipo == "section":
        font_base = Font(name='Calibri', size=11, bold=True, color=AZUL_MEDIO)
        fill_a = PatternFill(start_color=CINZA_CLARO, end_color=CINZA_CLARO, fill_type='solid')
        fill_bc = PatternFill(start_color=CINZA_CLARO, end_color=CINZA_CLARO, fill_type='solid')
        ws.row_dimensions[row].height = 24
    elif tipo == "subtotal":
        font_base = Font(name='Calibri', size=10, bold=True, color=AZUL_ESCURO)
        fill_a = PatternFill(start_color="E8EDF3", end_color="E8EDF3", fill_type='solid')
        fill_bc = PatternFill(start_color="E8EDF3", end_color="E8EDF3", fill_type='solid')
        ws.row_dimensions[row].height = 22
    elif tipo == "grand_total":
        font_base = Font(name='Calibri', size=11, bold=True, color=BRANCO)
        fill_bc = PatternFill(start_color=AZUL_ESCURO, end_color=AZUL_ESCURO, fill_type='solid')
        fill_a = PatternFill(start_color=AZUL_ESCURO, end_color=AZUL_ESCURO, fill_type='solid')
        ws.row_dimensions[row].height = 26
    elif tipo == "blank":
        ws.row_dimensions[row].height = 8
    elif tipo == "item":
        font_base = Font(name='Calibri', size=10, color="333333")

    cell_a.value = texto
    cell_a.font = font_base
    cell_a.fill = fill_a
    cell_a.alignment = Alignment(vertical='center', wrap_text=True)

    cell_b.value = ""
    cell_b.number_format = '#,##0'
    cell_b.font = Font(name='Calibri', size=10, color=TEXTO_PRINCIPAL, bold=is_total)
    cell_b.fill = fill_bc
    cell_b.alignment = Alignment(horizontal='right', vertical='center')

    cell_c.value = ""
    cell_c.number_format = '0.0%'
    cell_c.font = Font(name='Calibri', size=10, color=TEXTO_PRINCIPAL, bold=is_total)
    cell_c.fill = fill_bc
    cell_c.alignment = Alignment(horizontal='center', vertical='center')

    cell_a.border = thin_border
    cell_b.border = thin_border
    cell_c.border = thin_border

    if explicacao:
        comment = Comment(explicacao, "Fabricio — Agente Analista Financeiro")
        comment.width = 350
        comment.height = 100
        cell_a.comment = comment

    row += 1

# ── CONGELAR PAINEL ──
ws.freeze_panes = 'A4'

# ── SALVAR ──
import os
output_dir = os.path.expanduser('~/.hermes/finance/exports')
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, 'DRE_Modelo_Profissional.xlsx')
wb.save(output_path)
print(f"DRE salva em: {output_path}")
print(f"Total de linhas: {row-1}")