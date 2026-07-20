# Feedback Externo — Quiz de Finanças (18/07/2026)

Fábio encaminhou feedback de uma LLM anônima sobre os quizzes. A análise é precisa e expôs padrões recorrentes que agora estão no Gate de Revisão Pré-Design (G1-G8) do skill.

## Acertos da IA (implementamos no gate)

1. **Bold em tudo cancela hierarquia** → Gate G4: máx 1-2 palavras em destaque por bloco
2. **Espaço morto no topo** → Gate G5: título logo abaixo das tags, sem vácuo nos primeiros 15%
3. **Alternativa D quebra lógica do quiz** → Gate G3: alternativas da MESMA categoria conceitual
4. **Falta gráfico quando é post sobre dado** → Gate G6: gráfico de barra quando há comparação numérica
5. **SQL sem GROUP BY** (Tema 2 e Tema 3) → Gate G2 + Pitfall 5.2
6. **Número solto no slide 5** (R$38.000 sem declarar anos) → Gate G7 + Pitfall 5.3
7. **Mês inconsistente entre título e pergunta** (dezembro vs janeiro) → Gate G1
8. **CTA fraco** → observado, mas CTA é ajustável pós-design
9. **Marca d'água competindo com texto** → já é 0.03-0.04 opacidade, ok
10. **Cores sem sistema** → em discussão com Fábio (migração pra paleta prata/dourado/cobre)

## Discordâncias do Fabricio (protegendo a lógica do quiz)

A IA sugeriu:
- **"Número chocante no slide 1 em vez de frase provocativa"** → DISCORDÂNCIA: quiz depende de tensão não resolvida pra forçar o swipe, entregar o número no slide 1 mata o engajamento
- **"Padaria deveria aparecer antes (slide 1)"** → DISCORDÂNCIA: storytelling primeiro finca a dor, depois ancora no concreto — ordem correta é gatilho → pergunta → contexto → ferramenta → resposta
- **"Reduzir slide de conceito em favor de gráfico"** → DISCORDÂNCIA PARCIAL: gráfico é bom como complemento (Gate G2), não como substituto de explicação conceitual

## Resultado

O feedback da IA + a revisão do Fabricio estabeleceram um sistema de dupla checagem: Fábio gera ou recebe conteúdo → Fabricio aplica gate → corrige → Fábio revisa → pipeline de arte. Isso é escalável e auditable.

## Como usar este documento

Quando gerar uma leva de quizzes novos, passar cada um pelo Gate G1-G8 ANTES de mandar para o Fábio. Se o Fábio trouxer feedback de IA externa no, comparar com os gates existentes e adicionar novos gates se necessário.