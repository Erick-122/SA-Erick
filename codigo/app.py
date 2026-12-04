"""Sistema Escolar - servidor HTTP + SQLite (CRUD de alunos).

Estrutura esperada do projeto:
    SA-Erick/
      banco_de_dados/   -> escola.db é criado aqui automaticamente
      codigo/app.py     -> este arquivo
      interface/        -> index.html, script.js, style.css

Rotas disponíveis:
    GET    /                 -> página principal (interface/index.html)
    GET    /script.js        -> JavaScript da página
    GET    /style.css        -> estilos da página
    GET    /api/alunos       -> lista todos os alunos
    POST   /api/alunos       -> cadastra um aluno     {"nome": str, "notas": [n1, n2, n3]}
    PUT    /api/alunos/<id>  -> atualiza um aluno     (mesmo formato do POST)
    DELETE /api/alunos/<id>  -> exclui um aluno
    DELETE /api/alunos       -> exclui todos os alunos

Como executar:  python codigo/app.py   (requer Python 3.7 ou superior)
"""
import http.server
import json
import math
import re
import sqlite3
import sys
import threading
import traceback
import webbrowser
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlparse

# ============================================================================
# CONFIGURAÇÃO
# ============================================================================
HOST = "127.0.0.1"  # só aceita conexões da própria máquina (mais seguro)
PORT = 8000

# Os caminhos são calculados a partir da localização deste arquivo, então o
# programa funciona de qualquer pasta em que for executado.
BASE_DIR = Path(__file__).resolve().parent
RAIZ_PROJETO = BASE_DIR.parent
INTERFACE_DIR = RAIZ_PROJETO / "interface"
DB_ARQUIVO = RAIZ_PROJETO / "banco_de_dados" / "escola.db"

TAMANHO_MAXIMO_CORPO = 10_000  # em bytes; protege contra requisições gigantes
TAMANHO_MAXIMO_NOME = 100

# Palavras que ficam em minúsculo no meio do nome ("Maria da Silva").
PREPOSICOES = {"da", "de", "do", "das", "dos", "e"}

# Aceita apenas letras (com acentos) e espaços. O trecho À-ÖØ-öø-ÿ evita
# os símbolos × e ÷, que ficam dentro do intervalo À-ÿ.
REGEX_NOME = re.compile(r"^[A-Za-zÀ-ÖØ-öø-ÿ ]+$")

# Lista fechada dos arquivos que o servidor pode entregar.
# Qualquer outro caminho (ex.: "/../app.py") retorna 404.
ARQUIVOS_ESTATICOS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/script.js": ("script.js", "application/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
}


class ErroApi(Exception):
    """Erro previsto pela aplicação, com mensagem amigável e status HTTP.

    É lançada nas validações e capturada em `_executar`, que a transforma
    em uma resposta JSON {"erro": mensagem} para o navegador.
    """

    def __init__(self, mensagem, status=400):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.status = status


# ============================================================================
# BANCO DE DADOS
# ============================================================================
@contextmanager
def conexao():
    """Abre uma conexão com o banco e a entrega para um bloco `with`.

    Ao sair do bloco:
      - sem erro  -> faz commit (salva as alterações);
      - com erro  -> faz rollback (desfaz tudo);
      - em ambos  -> fecha a conexão.

    O `with sqlite3.connect(...)` sozinho só cuida de commit/rollback e NÃO
    fecha a conexão, por isso este gerenciador existe.
    """
    conn = sqlite3.connect(DB_ARQUIVO, timeout=10)
    conn.row_factory = sqlite3.Row  # permite acessar colunas por nome: row["nome"]
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def inicializar_db():
    """Cria a pasta do banco e a tabela `alunos`, se ainda não existirem."""
    DB_ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
    with conexao() as conn:
        # UNIQUE impede dois alunos com o mesmo nome; CHECK garante notas 0..10
        # mesmo que alguém grave no banco sem passar pela API.
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS alunos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                nota1 REAL NOT NULL CHECK (nota1 >= 0 AND nota1 <= 10),
                nota2 REAL NOT NULL CHECK (nota2 >= 0 AND nota2 <= 10),
                nota3 REAL NOT NULL CHECK (nota3 >= 0 AND nota3 <= 10),
                media REAL NOT NULL
            )
            """
        )


# ============================================================================
# REGRAS DE NEGÓCIO
# ============================================================================
def formatar_nome(texto):
    """Padroniza o nome: "  mARIA   DA silva " -> "Maria da Silva".

    Remove espaços extras, coloca cada palavra com inicial maiúscula e mantém
    as preposições (da, de, do...) em minúsculo, exceto se forem a 1ª palavra.
    """
    partes = re.sub(r"\s+", " ", texto.strip()).lower().split(" ")
    return " ".join(
        p if (i > 0 and p in PREPOSICOES) else p.capitalize()
        for i, p in enumerate(partes)
    )


def calcular_situacao(media):
    """Converte a média na situação do aluno (texto + classe CSS da interface).

    Regras: média >= 7 aprovado; de 5 a 6,99 recuperação; abaixo de 5 reprovado.
    """
    if media >= 7.0:
        return {"texto": "Aprovado(a)", "classe": "aprovado"}
    if media >= 5.0:
        return {"texto": "Em Recuperação", "classe": "recuperacao"}
    return {"texto": "Reprovado(a)", "classe": "reprovado"}


def validar_dados(nome_bruto, notas):
    """Valida e padroniza nome e notas (usada tanto no cadastro quanto na edição).

    Retorna uma tupla (nome_formatado, (n1, n2, n3), media).
    Lança ErroApi (status 400) se qualquer dado for inválido.
    """
    # --- nome ---
    nome_limpo = re.sub(r"\s+", " ", str(nome_bruto).strip())
    if not nome_limpo or not REGEX_NOME.match(nome_limpo):
        raise ErroApi("Digite um nome válido contendo apenas letras.")
    if len(nome_limpo) > TAMANHO_MAXIMO_NOME:
        raise ErroApi(f"O nome pode ter no máximo {TAMANHO_MAXIMO_NOME} caracteres.")

    # --- notas ---
    if not isinstance(notas, list) or len(notas) != 3:
        raise ErroApi("Informe exatamente 3 notas.")

    valores = []
    for nota in notas:
        # Em Python, True/False são números (1/0); aqui isso seria um erro.
        if isinstance(nota, bool):
            raise ErroApi("As notas devem ser numéricas.")
        try:
            valor = float(nota)
        except (TypeError, ValueError):
            raise ErroApi("As notas devem ser numéricas.") from None
        # NaN e infinito passariam na checagem 0..10 (comparações dão False),
        # por isso precisam ser barrados antes.
        if not math.isfinite(valor):
            raise ErroApi("As notas devem ser numéricas.")
        if not 0 <= valor <= 10:
            raise ErroApi("Todas as notas devem estar entre 0 e 10.")
        valores.append(valor)

    media = round(sum(valores) / 3.0, 2)
    return formatar_nome(nome_limpo), tuple(valores), media


def serializar_aluno(row):
    """Transforma uma linha do banco no dicionário JSON enviado ao navegador."""
    media = round(float(row["media"]), 2)
    return {
        "id": row["id"],
        "nome": row["nome"],
        "notas": [float(row["nota1"]), float(row["nota2"]), float(row["nota3"])],
        "media": media,
        "situacao": calcular_situacao(media),
    }


# ============================================================================
# CRUD (Create, Read, Update, Delete)
# ============================================================================
COLUNAS = "id, nome, nota1, nota2, nota3, media"


def listar_alunos():
    """Retorna todos os alunos, do mais antigo para o mais recente."""
    with conexao() as conn:
        rows = conn.execute(f"SELECT {COLUNAS} FROM alunos ORDER BY id ASC").fetchall()
    return [serializar_aluno(r) for r in rows]


def criar_aluno(nome_bruto, notas):
    """Valida e cadastra um novo aluno. Retorna o aluno criado.

    Lança ErroApi 400 (dados inválidos) ou 409 (nome já cadastrado).
    """
    nome, (n1, n2, n3), media = validar_dados(nome_bruto, notas)
    try:
        with conexao() as conn:
            # Os "?" são preenchidos pelo SQLite, o que impede SQL injection.
            cursor = conn.execute(
                "INSERT INTO alunos (nome, nota1, nota2, nota3, media) VALUES (?, ?, ?, ?, ?)",
                (nome, n1, n2, n3, media),
            )
            row = conn.execute(
                f"SELECT {COLUNAS} FROM alunos WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
        return serializar_aluno(row)
    except sqlite3.IntegrityError:
        # Disparado pela restrição UNIQUE da coluna `nome`.
        raise ErroApi(f"O aluno(a) '{nome}' já está cadastrado(a).", 409) from None


def atualizar_aluno(aluno_id, nome_bruto, notas):
    """Valida e atualiza um aluno existente. Retorna o aluno atualizado.

    Lança ErroApi 400 (dados inválidos), 404 (id inexistente) ou
    409 (outro aluno já usa esse nome).
    """
    nome, (n1, n2, n3), media = validar_dados(nome_bruto, notas)
    try:
        with conexao() as conn:
            cursor = conn.execute(
                "UPDATE alunos SET nome=?, nota1=?, nota2=?, nota3=?, media=? WHERE id=?",
                (nome, n1, n2, n3, media, aluno_id),
            )
            # rowcount == 0 significa que nenhum aluno tem esse id.
            if cursor.rowcount == 0:
                raise ErroApi("Aluno não encontrado.", 404)
            row = conn.execute(
                f"SELECT {COLUNAS} FROM alunos WHERE id = ?", (aluno_id,)
            ).fetchone()
        return serializar_aluno(row)
    except sqlite3.IntegrityError:
        raise ErroApi(f"Já existe outro aluno(a) chamado(a) '{nome}'.", 409) from None


def excluir_aluno(aluno_id):
    """Exclui um aluno pelo id. Retorna True se existia, False se não."""
    with conexao() as conn:
        cursor = conn.execute("DELETE FROM alunos WHERE id = ?", (aluno_id,))
        return cursor.rowcount > 0


def limpar_alunos():
    """Remove todos os alunos da tabela."""
    with conexao() as conn:
        conn.execute("DELETE FROM alunos")


# ============================================================================
# SERVIDOR HTTP
# ============================================================================
class SistemaEscolarHandler(http.server.BaseHTTPRequestHandler):
    """Recebe cada requisição HTTP e a direciona para a função certa."""

    # ---- utilitários de resposta -------------------------------------------
    def _enviar(self, status, corpo, content_type):
        """Envia uma resposta HTTP completa (status, cabeçalhos e corpo em bytes)."""
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")  # sempre busca a versão mais nova
        self.end_headers()
        self.wfile.write(corpo)

    def _enviar_json(self, status, payload):
        """Envia `payload` (dict/list) como JSON em UTF-8, mantendo os acentos."""
        corpo = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._enviar(status, corpo, "application/json; charset=utf-8")

    def _ler_corpo_json(self):
        """Lê o corpo da requisição e o converte em dicionário.

        Lança ErroApi se o corpo estiver vazio, grande demais, não for um
        JSON válido ou não for um objeto ({...}).
        """
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
        except ValueError:
            raise ErroApi("Content-Length inválido.") from None
        if tamanho <= 0:
            raise ErroApi("Corpo da requisição vazio.")
        if tamanho > TAMANHO_MAXIMO_CORPO:
            raise ErroApi("Requisição grande demais.", 413)
        try:
            dados = json.loads(self.rfile.read(tamanho).decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise ErroApi("JSON inválido.") from None
        if not isinstance(dados, dict):
            raise ErroApi("Envie um objeto com 'nome' e 'notas'.")
        return dados

    def _caminho(self):
        """Retorna só o caminho da URL, sem a query string ("/?x=1" -> "/")."""
        return urlparse(self.path).path

    def _extrair_id(self):
        """Extrai o id de uma URL como /api/alunos/12. Retorna None se não casar."""
        match = re.fullmatch(r"/api/alunos/(\d+)", self._caminho())
        return int(match.group(1)) if match else None

    def _executar(self, funcao):
        """Roda uma rota e centraliza o tratamento de erros de todas elas."""
        try:
            funcao()
        except ErroApi as erro:
            # Erro previsto: devolve a mensagem amigável ao navegador.
            self._enviar_json(erro.status, {"erro": erro.mensagem})
        except (BrokenPipeError, ConnectionResetError):
            pass  # o navegador fechou a conexão antes da resposta; não há o que fazer
        except Exception:
            # Erro inesperado (bug): detalhes no terminal, mensagem genérica na tela.
            traceback.print_exc()
            self._enviar_json(500, {"erro": "Erro interno do servidor."})

    def _nao_encontrado(self):
        """Resposta padrão para rotas que não existem."""
        self._enviar_json(404, {"erro": "Rota não encontrada."})

    # ---- rotas -------------------------------------------------------------
    # Os métodos do_GET/do_POST/... são chamados automaticamente pela
    # biblioteca conforme o verbo HTTP; cada um delega para uma função
    # "_xxx" dentro de `_executar`, para o tratamento de erros ser único.
    def do_GET(self):
        self._executar(self._get)

    def _get(self):
        """GET: lista de alunos (API) ou arquivos da interface."""
        caminho = self._caminho()
        if caminho == "/api/alunos":
            self._enviar_json(200, listar_alunos())
        elif caminho in ARQUIVOS_ESTATICOS:
            nome_arquivo, tipo = ARQUIVOS_ESTATICOS[caminho]
            arquivo = INTERFACE_DIR / nome_arquivo
            if not arquivo.is_file():
                raise ErroApi(f"Arquivo '{nome_arquivo}' não encontrado em /interface.", 404)
            self._enviar(200, arquivo.read_bytes(), tipo)
        else:
            self._nao_encontrado()

    def do_POST(self):
        self._executar(self._post)

    def _post(self):
        """POST /api/alunos: cadastra um aluno (responde 201 Created)."""
        if self._caminho() != "/api/alunos":
            return self._nao_encontrado()
        dados = self._ler_corpo_json()
        self._enviar_json(201, criar_aluno(dados.get("nome", ""), dados.get("notas", [])))

    def do_PUT(self):
        self._executar(self._put)

    def _put(self):
        """PUT /api/alunos/<id>: atualiza os dados de um aluno."""
        aluno_id = self._extrair_id()
        if aluno_id is None:
            return self._nao_encontrado()
        dados = self._ler_corpo_json()
        self._enviar_json(
            200, atualizar_aluno(aluno_id, dados.get("nome", ""), dados.get("notas", []))
        )

    def do_DELETE(self):
        self._executar(self._delete)

    def _delete(self):
        """DELETE /api/alunos (todos) ou /api/alunos/<id> (um aluno)."""
        if self._caminho() == "/api/alunos":
            limpar_alunos()
            return self._enviar_json(200, {"mensagem": "Todos os alunos foram removidos."})
        aluno_id = self._extrair_id()
        if aluno_id is None:
            return self._nao_encontrado()
        if not excluir_aluno(aluno_id):
            raise ErroApi("Aluno não encontrado.", 404)
        self._enviar_json(200, {"mensagem": "Aluno excluído com sucesso."})

    def log_message(self, format, *args):
        """Silencia o log automático de cada requisição no terminal."""
        return


# ============================================================================
# INICIALIZAÇÃO
# ============================================================================
def main():
    """Prepara o banco, inicia o servidor e abre o navegador."""
    inicializar_db()
    try:
        # ThreadingHTTPServer atende cada requisição em uma thread própria
        # (já vem na biblioteca padrão a partir do Python 3.7).
        servidor = http.server.ThreadingHTTPServer((HOST, PORT), SistemaEscolarHandler)
    except OSError as erro:
        # Normalmente significa que a porta já está em uso.
        print(f"Não foi possível iniciar na porta {PORT}: {erro}")
        print("Feche o outro programa que usa essa porta ou mude PORT no topo do arquivo.")
        sys.exit(1)

    url = f"http://{HOST}:{PORT}"
    print(f"Servidor rodando em {url} | Banco SQLite: {DB_ARQUIVO}")
    # Espera 0,8 s para o servidor já estar de pé antes de abrir o navegador.
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:  # Ctrl+C no terminal
        print("\nServidor encerrado.")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
