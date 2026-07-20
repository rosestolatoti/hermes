# Debug Session: browser-step5-fail
- **Status**: [OPEN]
- **Issue**: Os testes de validacao do browser no Passo 5 falham mesmo com `check_browser_requirements()` retornando `True`.
- **Debug Server**: http://127.0.0.1:7777/event
- **Log File**: .dbg/trae-debug-log-browser-step5-fail.ndjson

## Reproduction Steps
1. Executar a validacao do browser para o runtime atual em `/home/fabiorjvr/.hermes`.
2. Executar a validacao do browser para o perfil oficial em `/home/fabiorjvr/.hermes/profiles/fabricio`.
3. Confirmar navegacao publica, navegacao local, snapshot, interacao e console.
4. Comparar resultado esperado com o JSON real retornado por `browser_tool.py`.

## Hypotheses & Verification
| ID | Hypothesis | Likelihood | Effort | Evidence |
|----|------------|------------|--------|----------|
| A | O `browser_tool.py` esta falhando ao iniciar o navegador real, apesar de `check_browser_requirements()` passar. | High | Med | Confirmed |
| B | O problema esta na captura de output e nao no browser; os testes podem estar rodando mas o erro real nao esta sendo visto. | High | Low | Rejected |
| C | O formato real do snapshot nao bate com o regex do harness (`@eNN` na mesma linha do label), causando falso negativo. | Med | Low | Confirmed |
| D | O `agent-browser` ou o Chrome conseguem abrir paginas publicas, mas falham em URL local, console ou interacao. | Med | Med | Rejected |
| E | O reuso de estado no mesmo processo entre suites ou tarefas esta contaminando a execucao. | Med | Med | Rejected |

## Log Evidence
- `browser_tool.py` falhava no `open` com erro real de runtime:
  - `Auto-launch failed: Chrome exited early ...`
  - `The SUID sandbox helper binary was found, but is not configured correctly`
  - `Hint: try --args "--no-sandbox"`
- O Chrome headless puro abriu `https://example.com` com `--no-sandbox`, provando que o binario existia e funcionava no sandbox.
- O `agent-browser` puro sem `AGENT_BROWSER_SOCKET_DIR` falhou por diretório de socket read-only, entao a prova relevante ficou concentrada no `browser_tool.py`, que ja cria seu próprio socket dir.
- Os logs enviados ao Debug Server mostraram que a autodeteccao original nao injetava bypass neste ambiente:
  - `geteuid=1000`
  - `running_in_docker=false`
  - `apparmor_userns_value=0`
  - `injected_nosandbox=false`
- O mesmo `browser_tool.py` passou a navegar com sucesso quando executado com `AGENT_BROWSER_ARGS='--no-sandbox'`, confirmando a causa raiz.
- O harness antigo tambem estava fraco: o formato real do snapshot usa `ref=eN`, nao `@eN` na mesma linha em todos os casos. O novo harness corrigiu esse parse.

## Verification Conclusion
- Causa raiz confirmada: o launch automatico do Chrome falhava neste sandbox por necessidade real de `--no-sandbox`, mas a heuristica preventiva nao reconhecia o ambiente.
- Correcao aplicada: retry automatico uma vez com `AGENT_BROWSER_ARGS=--no-sandbox,--disable-dev-shm-usage` quando o erro de launch indica explicitamente esse caso, sem sobrescrever flags do usuario.
- Validacao pos-fix:
  - runtime atual `/home/fabiorjvr/.hermes`: `overall_ok=true`
  - perfil oficial `/home/fabiorjvr/.hermes/profiles/fabricio`: `overall_ok=true`
  - testes aprovados em ambos: `requirements`, `public_navigate`, `public_snapshot`, `public_eval_title`, `local_navigate`, `local_snapshot`, `local_interaction`, `local_console`
- Artefatos:
  - `.dbg/browser_step5_runtime.json`
  - `.dbg/browser_step5_profile.json`
  - `.dbg/trae-debug-log-browser-step5-fail.ndjson`
