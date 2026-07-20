# Configuração do Nemotron Nano VL para Extração de Documentos

## Por que Nemotron Nano VL?

Modelo de visão leve e gratuito da NVIDIA NIM, ideal para extrair dados de
demonstrativos financeiros (DRE, BP, DFC) enviados como foto/print pelo WhatsApp.

## Configuração no config.yaml

```bash
hermes config set auxiliary.vision.provider nvidia
hermes config set auxiliary.vision.model nvidia/nemotron-nano-12b-v2-vl
```

Resultado no config.yaml:
```yaml
auxiliary:
  vision:
    provider: nvidia
    model: nvidia/nemotron-nano-12b-v2-vl
```

## Pitfall CRÍTICO: `/think` vs `/no_think`

O Nemotron Nano VL tem modo de raciocínio (`/think`). Quando usado com `/think`,
ele queima TODOS os tokens disponíveis no campo `reasoning_content` e retorna
`content: null` — ou seja, você não recebe resposta nenhuma.

**Solução**: usar SEMPRE `/no_think` no system prompt para extração de dados.

### Evidência do problema (teste real — 10/07/2026)

Com `/think` + max_tokens=1000:
- Status 200
- `reasoning_content`: ~1000 tokens (raciocínio interno, invisível)
- `content`: null ← NADA entregue ao usuário
- `finish_reason`: "length"

Com `/no_think` + max_tokens=4000:
- Status 200
- `content`: 2052 tokens de extração completa e correta
- Todos os números da DFC Sendas extraídos

## Chave de API

A NVIDIA_API_KEY está no `~/.hermes/.env`:
```
NVIDIA_API_KEY=nvapi-...
```

O modelo é gratuito (NVIDIA NIM free tier).

## Endpoint

```
https://integrate.api.nvidia.com/v1/chat/completions
```

## Quando usar

- Toda vez que Fábio enviar foto/print de demonstrativo financeiro
- A config `auxiliary.vision` redireciona automaticamente
- Não precisa de código adicional — o Hermes lida com o roteamento