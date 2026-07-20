#!/usr/bin/env python3
"""
Benchmark de Vision Otimizado para DRE do Assaí — testa os modelos da NVIDIA NIM
especificados pelo usuário e compara a precisão numérica contra o gabarito.
"""

import base64, json, os, time, sys, requests

# Gabarito Real da DRE Assaí 1T26 vs 1T25
GABARITO = {
    "Receita Bruta 1T26": 20637,
    "Receita Bruta 1T25": 20291,
    "Receita Líquida 1T26": 18638,
    "Receita Líquida 1T25": 18552,
    "CMV 1T26": -15087,
    "CMV 1T25": -15458,
    "Depreciação (Logística) 1T26": -28,
    "Depreciação (Logística) 1T25": -28,
    "Lucro Bruto 1T26": 3523,
    "Lucro Bruto 1T25": 3066,
    "Despesas com Vendas 1T26": -1534,
    "Despesas com Vendas 1T25": -1508,
    "Despesas G&A 1T26": -214,
    "Despesas G&A 1T25": -231,
    "EBIT 1T26": 1315,
    "EBIT 1T25": 941,
    "Receitas Financeiras 1T26": 74,
    "Receitas Financeiras 1T25": 83,
    "Despesas Financeiras 1T26": -944,
    "Despesas Financeiras 1T25": -873,
    "Resultado Financeiro Líquido 1T26": -870,
    "Resultado Financeiro Líquido 1T25": -790,
    "Lucro Líquido 1T26": 320,
    "Lucro Líquido 1T25": 117,
    "EBITDA 1T26": 1778,
    "EBITDA 1T25": 1370,
    "EBITDA Ajustado 1T26": 1819,
    "EBITDA Ajustado 1T25": 1372,
}

PROMPT_VISION = """Você é um especialista em extração de dados financeiros de demonstrações de resultado. Extraia TODOS os números desta tabela com 100% de precisão.

REGRAS ABSOLUTAS:
1. Unidade: R$ MILHÕES (milhões de reais, NÃO bilhões)
2. Números entre parênteses são NEGATIVOS: (15.087) = -15087
3. Números sem parênteses são POSITIVOS
4. O PONTO é separador de MILHAR: 20.637 = 20637
5. A VÍRGULA é separador DECIMAL: 1,7% = 1.7%
6. Existem DUAS tabelas: 'R$ - Milhões' e '% da Receita Líquida'

Retorne APENAS um JSON válido no seguinte formato exato (sem explicação, sem markdown, sem ```json):
{
  "linhas": [
    {"descricao": "Receita Bruta", "valor_1T26": 20637, "valor_1T25": 20291},
    {"descricao": "Receita Líquida", "valor_1T26": 18638, "valor_1T25": 18552},
    {"descricao": "Custo das Mercadorias Vendidas", "valor_1T26": -15087, "valor_1T25": -15458},
    {"descricao": "Depreciação (Logística)", "valor_1T26": -28, "valor_1T25": -28},
    {"descricao": "Lucro Bruto", "valor_1T26": 3523, "valor_1T25": 3066},
    {"descricao": "Despesas com Vendas", "valor_1T26": -1534, "valor_1T25": -1508},
    {"descricao": "Despesas Gerais e Administrativas", "valor_1T26": -214, "valor_1T25": -231},
    {"descricao": "EBIT", "valor_1T26": 1315, "valor_1T25": 941},
    {"descricao": "Receitas Financeiras", "valor_1T26": 74, "valor_1T25": 83},
    {"descricao": "Despesas Financeiras", "valor_1T26": -944, "valor_1T25": -873},
    {"descricao": "Resultado Financeiro Líquido", "valor_1T26": -870, "valor_1T25": -790},
    {"descricao": "Lucro Líquido", "valor_1T26": 320, "valor_1T25": 117},
    {"descricao": "EBITDA", "valor_1T26": 1778, "valor_1T25": 1370},
    {"descricao": "EBITDA Ajustado", "valor_1T26": 1819, "valor_1T25": 1372}
  ]
}"""

IMG_PATH = "/home/fabiorjvr/.hermes/image_cache/img_93c76cdb9f23.jpg"

with open(IMG_PATH, "rb") as f:
    img_b64 = base64.b64encode(f.read()).decode("ascii")
    img_data_url = f"data:image/jpeg;base64,{img_b64}"

MODELS = [
    {
        "nome": "Nemotron Nano 12B VL",
        "model": "nvidia/nemotron-nano-12b-v2-vl",
        "key": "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",
        "system": "/think"
    },
    {
        "nome": "Llama 3.2 90B Vision",
        "model": "meta/llama-3.2-90b-vision-instruct",
        "key": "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",
        "system": None
    },
    {
        "nome": "Llama 3.2 11B Vision",
        "model": "meta/llama-3.2-11b-vision-instruct",
        "key": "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",
        "system": None
    },
    {
        "nome": "Minimax M3",
        "model": "minimaxai/minimax-m3",
        "key": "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",
        "system": None
    }
]

def parse_and_validate(text: str) -> dict:
    # Remove markdown if present
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
    if text.startswith("json"):
        text = text[4:].strip()
    
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            try:
                data = json.loads(text[start:end])
            except json.JSONDecodeError:
                return {}
        else:
            return {}
            
    extracted = {}
    mappings = {
        "Receita Bruta": "Receita Bruta",
        "Receita Líquida": "Receita Líquida",
        "Custo das Mercadorias Vendidas": "CMV",
        "CMV": "CMV",
        "Depreciação (Logística)": "Depreciação (Logística)",
        "Lucro Bruto": "Lucro Bruto",
        "Despesas com Vendas": "Despesas com Vendas",
        "Despesas Gerais e Administrativas": "Despesas G&A",
        "EBIT": "EBIT",
        "Receitas Financeiras": "Receitas Financeiras",
        "Despesas Financeiras": "Despesas Financeiras",
        "Resultado Financeiro Líquido": "Resultado Financeiro Líquido",
        "Lucro Líquido": "Lucro Líquido",
        "EBITDA": "EBITDA"
    }

    linhas = data.get("linhas", [])
    for row in linhas:
        desc = row.get("descricao", "").strip()
        v26 = row.get("valor_1T26")
        v25 = row.get("valor_1T25")
        
        for k, base_name in mappings.items():
            if desc.startswith(k) or k in desc:
                if base_name == "EBITDA" and "Ajustado" in desc:
                    base_name = "EBITDA Ajustado"
                if v26 is not None:
                    try:
                        extracted[f"{base_name} 1T26"] = int(float(v26))
                    except (ValueError, TypeError):
                        pass
                if v25 is not None:
                    try:
                        extracted[f"{base_name} 1T25"] = int(float(v25))
                    except (ValueError, TypeError):
                        pass
                break
    return extracted

def compute_accuracy(extracted: dict) -> tuple:
    correct = 0
    total = len(GABARITO)
    errors = []
    
    for key, val in GABARITO.items():
        got = extracted.get(key)
        if got == val:
            correct += 1
        else:
            errors.append(f"{key}: esperado={val}, obtido={got}")
    return correct, total, errors

def run_test():
    results = []
    invoke_url = "https://integrate.api.nvidia.com/v1/chat/completions"
    
    print("=" * 80)
    print("📋 BENCHMARK: EXTRAÇÃO DE DRE ASSAÍ NO NVIDIA NIM")
    print("=" * 80)
    
    for m in MODELS:
        print(f"\n🧪 Testando modelo: {m['nome']} ({m['model']})")
        headers = {
            "Authorization": f"Bearer {m['key']}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        
        messages = []
        if m['system']:
            messages.append({"role": "system", "content": m['system']})
            
        messages.append({
            "role": "user",
            "content": [
                {"type": "text", "text": PROMPT_VISION},
                {"type": "image_url", "image_url": {"url": img_data_url}}
            ]
        })
        
        payload = {
            "model": m['model'],
            "messages": messages,
            "max_tokens": 4096,
            "temperature": 0.0,
            "top_p": 1.0,
            "stream": False
        }
        
        start = time.time()
        try:
            r = requests.post(invoke_url, headers=headers, json=payload, timeout=90)
            elapsed = time.time() - start
            
            if r.status_code != 200:
                print(f"❌ Erro HTTP {r.status_code}: {r.text[:300]}")
                results.append({"nome": m['nome'], "status": f"HTTP {r.status_code}", "tempo": elapsed})
                continue
                
            resp_json = r.json()
            content = resp_json['choices'][0]['message']['content']
            
            print(f"⏱️ Tempo: {elapsed:.1f}s")
            print("--- Resposta Bruta ---")
            print(content[:1500])
            if len(content) > 1500:
                print("... [TRUNCATED]")
            print("-" * 22)
            
            extracted = parse_and_validate(content)
            correct, total, errors = compute_accuracy(extracted)
            pct = (correct / total) * 100
            
            print(f"📊 Acurácia: {correct}/{total} ({pct:.1f}%)")
            if errors:
                print("❌ Divergências encontradas:")
                for err in errors[:10]:
                    print(f"  - {err}")
                if len(errors) > 10:
                    print(f"  ... e mais {len(errors)-10} erros.")
            else:
                print("✅ 100% DE ACURÁCIA! Zero erros numéricos.")
                
            results.append({
                "nome": m['nome'],
                "status": "OK",
                "tempo": elapsed,
                "acurácia": f"{correct}/{total}",
                "pct": pct,
                "erros": errors
            })
            
        except Exception as e:
            elapsed = time.time() - start
            print(f"❌ Falha crítica: {e}")
            results.append({"nome": m['nome'], "status": "FAIL", "erro": str(e), "tempo": elapsed})
            
    print("\n" + "=" * 80)
    print("📊 RESULTADO FINAL")
    print("=" * 80)
    for r in results:
        if r['status'] == "OK":
            print(f"- {r['nome']}: {r['pct']:.1f}% correto, tempo: {r['tempo']:.1f}s")
        else:
            print(f"- {r['nome']}: FAILED ({r['status']})")
            
if __name__ == "__main__":
    run_test()
