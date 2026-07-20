# Gráficos Estilo Corporate Memphis (Pillow)

Estilo visual para dashboards e infográficos com acabamento profissional.
Inspirado no estilo Corporate Memphis do baoyu-infographic, implementado
com Pillow (Python Imaging Library) para controle total sobre cada elemento.

## Paleta de Cores

```
deep_blue:  #1B2A4A  (títulos, texto principal)
coral:      #FF6B6B  (destaques, alertas)
teal:       #4ECDC4  (positivo, crescimento)
gold:       #FFD166  (atenção, neutro)
purple:     #7B68EE  (contraste)
soft_green: #06D6A0  (margens, lucro)
slate:      #6C7A89  (texto secundário)
white:      #FFFFFF  (cards)
bg:         #F5F0EB  (fundo principal)
```

## Estrutura do Canvas

- Tamanho: 1200x1600 (portrait dashboard) ou 1600x1200 (landscape)
- Margens: 40px em todos os lados
- Header: barra superior com nome da empresa + subtítulo (180px altura)
- Cards KPI: 3 cards lado a lado (340x160px cada, gap 30px)
- Gráficos: áreas brancas com cantos arredondados (radius 18-20px)

## Elementos Decorativos (Corporate Memphis)

- Círculos/elipses soltos em cores vibrantes (coral, teal, gold)
- Cantos arredondados em TODOS os blocos (`rounded_rectangle`)
- Barras de accent color no topo dos cards (8px altura)
- Linhas de grid sutis (cor light_gray, width 1)

## Receita para Gráfico de Barras

```python
bar_w = 110
bar_gap = 25
max_val = maior_valor * 1.15
for i, (label, val, color) in enumerate(dados):
    bx = start_x + i * (bar_w + bar_gap)
    bar_height = int((val / max_val) * area_h)
    by = bottom - bar_height
    draw.rounded_rectangle([bx, by, bx+bar_w, bottom-1], radius=8, fill=color)
    draw.text((bx+10, by-28), f'${val}M', fill=deep_blue)
```

## Receita para Gráfico de Linha com Área

```python
# Pontos com círculos coloridos
for i, (val, color) in enumerate(dados):
    px = x1 + i * (plot_w / (n-1))
    py = y2 - (val / max_val) * plot_h
    draw.ellipse([px-12, py-12, px+12, py+12], fill=color, outline='white', width=3)

# Linhas entre pontos
for j in range(n-1):
    draw.line([points[j], points[j+1]], fill=deep_blue, width=3)

# Preenchimento de área (opcional)
poly = [(points[0][0], y2)] + points + [(points[-1][0], y2)]
```

## Fontes

Preferência (em ordem):
1. DejaVu Sans Bold (títulos)
2. DejaVu Sans (corpo)
3. Liberation Sans Bold
4. default (fallback)

Tamanhos: título 52px, subtítulo 26px, KPI 42px, labels 20px, small 16px.

## Pitfalls

- `rounded_rectangle` do Pillow não aceita `width=` como parâmetro de outline.
  Usar apenas `outline=cor` (a largura padrão é 1px).
- Fontes TrueType precisam existir no sistema. Verificar com `os.path.exists()`.
- Imagens PNG com DPI implícito — salvar sem compressão para qualidade máxima.
- O canvas é estático (1200x1600 fixo). Para dados com muitas linhas, considerar
  landscape ou scroll vertical (múltiplas imagens).