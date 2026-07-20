# Passo 6: Normalização Setorial e Lógica Cross-Empresa

## O que foi realizado
1. **Desenvolvimento do Módulo (`analise_cross.py`):**
   - Criamos o módulo `/home/fabiorjvr/.hermes/instalação_skill_v3/staging/analise_cross.py`.
2. **Definição de Benchmarks Setoriais Brasileiros:**
   - Criamos o dicionário de benchmarks `BENCHMARKS_SETORIAIS` contendo faixas típicas de Margem Bruta, Margem EBITDA, Margem Líquida, ROE, Dívida Líquida/EBITDA e Liquidez Corrente para setores chaves brasileiros:
     * *Atacarejo* (ex: Assaí, Carrefour, Grupo Mateus)
     * *Varejo* (ex: Lojas Renner, Arezzo, Grupo Soma)
     * *Bancos* (ex: Itaú, Bradesco, Banco do Brasil)
     * *Indústria* (ex: Ambev, Weg, Suzano)
     * *Energia* (ex: Eletrobras, Equatorial, CPFL)
     * *Saúde* (ex: Rede D'Or, Hapvida, Fleury)
     * *Telecom* (ex: Vivo, Tim)
3. **Mecanismo de Proteção Setorial (`verificar_compatibilidade_setorial`):**
   - Compara o setor declarado das empresas em análise.
   - Emite um alerta crítico e explícito caso o usuário tente comparar empresas de setores diferentes (ex: Assaí vs Ambev), informando que a comparação direta de margens ou alavancagem pode induzir a erros.
4. **Posicionamento Relativo Setorial (`posicionar_vs_setor`):**
   - Avalia os indicadores reais de uma empresa contra os limites de benchmark do seu próprio setor.
   - Classifica o indicador em: "abaixo", "dentro" ou "acima" do benchmark e calcula o spread/distância do centro da faixa setorial em pontos percentuais ou múltiplos.
5. **Comparação de Indicadores (`comparar_empresas`):**
   - Localiza indicadores comuns entre as empresas que o usuário deseja comparar e extrai a melhor e pior empresa para cada linha, computando o spread do indicador.
6. **Validação do Módulo:**
   - Foi executada uma validação simulando a comparação entre Assaí (Atacarejo) e Americanas (Varejo).
   - O aviso de setores incompatíveis foi gerado de forma correta e os indicadores da empresa de Atacarejo foram perfeitamente enquadrados nos benchmarks setoriais (ex: margem EBITDA de 9.5% classificada como "dentro" do intervalo setorial de 6-10%).

## Status da Etapa
- **Resultado:** 🟢 SUCESSO. O normalizador setorial e a inteligência cross-empresa foram implementados e validados.
- **Ocorrências/Erros:** Nenhum.
