import os
import json
import time
from datetime import datetime
import shutil

DATA_DIR = os.path.expanduser("~/.hermes/finance/data")
INDICE_FILE = os.path.join(DATA_DIR, "_index.json")
LOCK_DIR = os.path.expanduser("~/.hermes/finance/locks")

def garantir_diretorios():
    for d in [DATA_DIR, LOCK_DIR, os.path.expanduser("~/.hermes/finance/memory"), os.path.expanduser("~/.hermes/finance/charts")]:
        os.makedirs(d, exist_ok=True)

class FileLock:
    def __init__(self, key: str, timeout: float = 5.0):
        self.lock_file = os.path.join(LOCK_DIR, f"{key}.lock")
        self.timeout = timeout
        self.has_lock = False

    def acquire(self):
        start_time = time.time()
        while True:
            try:
                # Tentativa atômica de criar arquivo de lock exclusivo
                fd = os.open(self.lock_file, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                os.close(fd)
                self.has_lock = True
                return True
            except FileExistsError:
                # Verifica se o lock está órfão (stale) há mais de 30 segundos
                try:
                    mtime = os.path.getmtime(self.lock_file)
                    if time.time() - mtime > 30:
                        try:
                            os.unlink(self.lock_file)
                        except Exception:
                            pass
                except Exception:
                    pass
                if time.time() - start_time > self.timeout:
                    return False
                time.sleep(0.1)

    def release(self):
        if self.has_lock:
            try:
                os.unlink(self.lock_file)
            except Exception:
                pass
            self.has_lock = False

def carregar_empresa(ticker: str) -> dict:
    garantir_diretorios()
    ticker = ticker.upper().strip()
    path = os.path.join(DATA_DIR, f"{ticker}.json")
    
    lock = FileLock(ticker)
    lock.acquire()  # tenta adquirir o lock, prossegue mesmo se falhar (modo leitura tolerante)
    
    try:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            'schema_version': '3.0',
            'empresa': {'ticker': ticker, 'nome': None, 'setor': None},
            'metadata': {
                'unidade_padrao': 'R$ Milhões',
                'moeda': 'BRL',
                'wacc_usado': 0.12,
                'ultimo_grafico': []
            },
            'documentos': {},
            'historico_indicadores': {},
            'analises_anteriores': [],
            'insights_acumulados': []
        }
    finally:
        lock.release()

def salvar_empresa(ticker: str, dados: dict) -> bool:
    garantir_diretorios()
    ticker = ticker.upper().strip()
    path = os.path.join(DATA_DIR, f"{ticker}.json")
    tmp_path = f"{path}.tmp"
    
    # Validação do esquema básico
    if not isinstance(dados, dict):
        raise ValueError("Dados devem ser um dicionário")
    if 'schema_version' not in dados:
        dados['schema_version'] = '3.0'
    if 'empresa' not in dados:
        dados['empresa'] = {}
    dados['empresa']['ticker'] = ticker
        
    lock = FileLock(ticker)
    if not lock.acquire():
        raise TimeoutError(f"Não foi possível obter o lock para salvar {ticker}")
        
    try:
        # Atualiza timestamp
        dados['empresa']['ultima_atualizacao'] = datetime.now().isoformat()
        
        # Backup se já existe
        if os.path.exists(path):
            backup = f"{path}.bak.{datetime.now().strftime('%Y%m%d%H%M%S')}"
            shutil.copy2(path, backup)
            
            # Limpeza de backups antigos (manter últimos 5 backups)
            backups = sorted([os.path.join(DATA_DIR, f) for f in os.listdir(DATA_DIR) if f.startswith(f"{ticker}.json.bak.")])
            while len(backups) > 5:
                try:
                    os.unlink(backups.pop(0))
                except Exception:
                    pass

        # Escrita atômica (salva no temporário e renomeia)
        with open(tmp_path, 'w', encoding='utf-8') as f:
            json.dump(dados, f, indent=2, ensure_ascii=False)
            
        os.replace(tmp_path, path)
        
        # Atualiza o índice global _index.json
        atualizar_indice(dados)
        return True
    except Exception as e:
        if os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except Exception:
                pass
        raise e
    finally:
        lock.release()

def atualizar_indice(dados_empresa: dict):
    ticker = dados_empresa['empresa']['ticker']
    lock = FileLock("_index")
    lock.acquire()
    
    tmp_indice = f"{INDICE_FILE}.tmp"
    try:
        if os.path.exists(INDICE_FILE):
            with open(INDICE_FILE, 'r', encoding='utf-8') as f:
                indice = json.load(f)
        else:
            indice = {'schema_version': '3.0', 'empresas': [], 'total_empresas': 0}
            
        entrada = {
            'ticker': ticker,
            'nome': dados_empresa['empresa'].get('nome'),
            'setor': dados_empresa['empresa'].get('setor'),
            'periodos_disponiveis': list(dados_empresa['documentos'].keys()),
            'ultima_atualizacao': dados_empresa['empresa']['ultima_atualizacao']
        }
        indice['empresas'] = [e for e in indice['empresas'] if e['ticker'] != ticker]
        indice['empresas'].append(entrada)
        indice['total_empresas'] = len(indice['empresas'])
        indice['ultima_atualizacao'] = datetime.now().isoformat()
        
        with open(tmp_indice, 'w', encoding='utf-8') as f:
            json.dump(indice, f, indent=2, ensure_ascii=False)
            
        os.replace(tmp_indice, INDICE_FILE)
    except Exception as e:
        if os.path.exists(tmp_indice):
            try:
                os.unlink(tmp_indice)
            except Exception:
                pass
        raise e
    finally:
        lock.release()

def cruzar_empresas(tickers: list) -> dict:
    consolidado = {}
    for ticker in tickers:
        ticker = ticker.upper().strip()
        dados = carregar_empresa(ticker)
        if dados.get('empresa', {}).get('ticker') == ticker:
            consolidado[ticker] = {
                'nome': dados['empresa'].get('nome'),
                'setor': dados['empresa'].get('setor'),
                'documentos': dados.get('documentos', {}),
                'historico_indicadores': dados.get('historico_indicadores', {})
            }
    return consolidado
