# Geração de Quiz Animado com Manim

**Status:** ✅ Funcional — primeiro vídeo gerado com sucesso.

## Setup

```bash
cd /home/fabiorjvr/Fabricio
venv/bin/pip install manim
```

## Script de exemplo

Ver `/home/fabiorjvr/Fabricio/quiz_manim.py` — quiz de liquidez seca com:
- Gatilho grande (ESTOQUE TRAVOU.)
- Selo técnico (LIQUIDEZ SECA)
- Pergunta curta
- 3 cartões de dados animados
- 4 alternativas A/B/C/D animadas uma por uma
- Dica
- CTA
- Fade out suave

## Comando para renderizar

```bash
cd /home/fabiorjvr/Fabricio
venv/bin/manim -ql quiz_manim.py QuizFinanceiro
```

Output: `media/videos/quiz_manim/720p30/quiz_liquidez_seca.mp4`

## Limitações do Manim

- Fontes limitadas ao que o sistema tem (não suporta Manrope/DM Mono). Usar `font="Sans"` e `font="Monospace"`.
- `weight="BOLD"` funciona; `EXTRA_BOLD` e `MEDIUM` não.
- Para fade out final, usar `Group(*self.mobjects)` — `VGroup` falha com objetos mistos.
- Resolução default 720p. Para 1080p: `-qh` (high quality).

## Quando usar

- Reels animados para Instagram
- Conteúdo que se beneficia de revelação progressiva (alternativas surgindo uma por uma)
- Demonstração de transformação de dados (fórmula se montando na tela)

## Quando NÃO usar

- Feed estático (PNG é mais rápido e suporta fontes web)
- Conteúdo com muitas linhas de código (Manim não tem syntax highlighting)
- Volume diário (45s de render vs 3s do PNG)