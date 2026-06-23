# 🤖 FABRÍCIO - Agente de IA Pessoal Autônomo

O **Fabricio** é um assistente de inteligência artificial pessoal, proativo, autodidata e em constante evolução. Desenvolvido sobre o framework **Hermes Agent**, o Fabricio atua como o cérebro digital e braço direito do Fabio, integrado diretamente ao WhatsApp e equipado com ferramentas para execução de comandos no terminal, navegação web, visão computacional e processamento de áudio.

---

## 🏗️ Arquitetura do Sistema

O funcionamento do Fabricio baseia-se na comunicação integrada entre a API do WhatsApp, uma ponte de mensageria em Node.js e um gateway orquestrador em Python:

```mermaid
graph TD
    User[📱 WhatsApp do Usuário] <-->|Mensagens / Áudios| Bridge[🟢 WhatsApp Bridge - Node.js / Baileys]
    Bridge <-->|Porta 3000| Gateway[🐍 Hermes Gateway - Python]
    Gateway <-->|Prompt & Regras| Soul[📄 Persona - SOUL.md]
    Gateway <-->|Memórias e Skills| Agent[🧠 Agent Core]
    Agent <-->|Cadeia de Modelos| LLM[☁️ Provedores de IA - Groq / Nvidia / Gemini]
    Agent <-->|Ações Locais| OS[💻 Terminal / Web / Mídia]
```

1. **WhatsApp Bridge (`bridge.js`)**: Ponte Node.js (via Baileys) que conecta com o WhatsApp, gerencia a sessão (`whatsapp/session`) e trafega as mensagens em formato de bot (não self-chat). Roda como um serviço persistente systemd (`fabricio-bridge.service`).
2. **Hermes Gateway (`gateway/run.py`)**: Orquestrador central em Python. Recebe mensagens da ponte, gerencia o estado da sessão e instacia o agente de IA com as ferramentas e configurações. Roda sob o serviço `hermes-gateway.service`.
3. **Agente Core / Persona (`SOUL.md`)**: A mente do Fabricio. Define sua personalidade (brasileira, direta, proativa), suas diretrizes de conduta e como ele deve responder.
4. **Cadeia de Modelos (Groq, NVIDIA, Gemini, GLM)**: Provedores de modelos LLM configurados com uma cadeia robusta de fallback para tolerância a falhas ou esgotamento de limites de API (quota 429).

---

## 🧠 Características Especiais do Fabricio

### 1. Evolução e Aprendizado Autônomo (Skills & Memória)
* **Criação de Skills**: A cada ~10 interações ou após realizar tarefas complexas (+5 passos, superação de erros), o Fabricio automaticamente cria e salva uma nova **Skill** no diretório `skills/`.
* **Memória Persistente**: Ele atualiza os arquivos `MEMÓRIA.md` e `PERFIL.md` na pasta `memories/` para registrar preferências do Fabio, contexto de projetos e estilo de comunicação.
* **Recuperação por FTS5**: Utiliza busca full-text SQLite (FTS5) em `state.db` para indexar e resgatar sessões passadas de conversas quando um contexto familiar é detectado.

### 2. Comunicação Avançada no WhatsApp
* **Modo Bot Ativo**: Configurado no modo `bot` de forma fixa, pronto para responder a mensagens autorizadas da lista permitida (`allowlist.js`).
* **Logs de Conversa Simplificados**: Registra de forma limpa todas as entradas (IN) e saídas (OUT) no arquivo `whatsapp/conversations.log` para acompanhamento contínuo em tempo real.
* **Processamento de Mídia**: Transcreve áudios recebidos usando a API Groq Whisper e é capaz de enviar respostas sintetizadas por áudio (TTS).

---

## 🛠️ Configurações e Arquivos de Suporte

* **`.env`**: Armazena as chaves de API dos provedores de IA (todas no plano gratuito) e as diretivas do canal do WhatsApp.
* **`config.yaml`**: Define o modelo principal de execução (`groq/compound`, ideal para programação, execução de código local e buscas web) e a fila de fallback (`llama-3.3-70b`, NVIDIA, Gemini) para máxima estabilidade.
* **`kanban.db` & `state.db`**: Bancos de dados locais SQLite para controle das tarefas internas do Kanban e persistência dos estados/logs do agente.

---

## 🚀 Como Monitorar e Operar o Agente

Os processos do Fabricio estão configurados como serviços systemd a nível de usuário, garantindo reinicialização automática e persistência em segundo plano.

### 1. Verificar Status dos Serviços
```bash
# Verificar a ponte do WhatsApp (Node.js)
systemctl --user status fabricio-bridge

# Verificar o gateway do Hermes (Python)
systemctl --user status hermes-gateway
```

### 2. Reiniciar os Serviços
```bash
# Reiniciar a ponte do WhatsApp
systemctl --user restart fabricio-bridge

# Reiniciar o gateway
systemctl --user restart hermes-gateway
```

### 3. Acompanhar Conversas em Tempo Real
Para visualizar o chat humano ativo, basta rodar o comando abaixo em um terminal aberto:
```bash
tail -f ~/.hermes/whatsapp/conversations.log
```

---

*Fabricio é mais do que um assistente; é um sistema vivo, adaptativo e focado em facilitar o dia a dia do Fabio.*
