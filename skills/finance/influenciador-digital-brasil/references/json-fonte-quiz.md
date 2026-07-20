# JSONs Fonte do @quiz_financas

Última atualização: 20/07/2026

## Regime Tributário

### Simples Nacional
- **Arquivo**: `/home/fabiorjvr/Fabricio/estrutura_tributaria/simples_nacional_v3.json`
- **Versão**: 3.0
- **Blocos**: 20 (multas, MEI, Reforma consumo com fontes oficiais LC 214/2025)
- **Confianca_fonte**: 60-100% por bloco
- **Fonte base**: Contabilizei (conceitos) + LC 123/2006 (multas, MEI) + LC 214/2025 (Reforma consumo)
- **Relatório**: `/home/fabiorjvr/Fabricio/estrutura_tributaria/relatoriopasso_v3.md`

### Lucro Presumido
- **Status**: A CRIAR (`lucro_presumido_v1.json`)

### Lucro Real
- **Status**: A CRIAR (`lucro_real_v1.json`)

## Demonstrativos Financeiros

### DRE + KPIs
- **Status**: A CRIAR (`dre_kpi_v1.json`)

## Controle Operacional

### Log de Publicação
- **Arquivo**: `/home/fabiorjvr/Fabricio/log_publicacao.json`
- **Função**: Diário de bordo — registra data, tema, bloco usado, dificuldade, posição do gabarito
- **Regras**: Rodízio semanal, bloqueio de repetição 7 dias, embaralhador de gabarito

## Cron Job
- **Job ID**: `40e1b3d76915`
- **Nome**: Quiz Diário 8h
- **Schedule**: `0 8 * * *` (todo dia às 8h da manhã)
- **Skills**: `analista-financeiro-brasil` + `influenciador-digital-brasil`