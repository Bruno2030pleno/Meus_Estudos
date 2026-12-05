# Nuvem

Nuvem pessoal de arquivos de texto: enviar, listar, buscar e baixar arquivos
guardados em um banco MySQL (Azure).

## Estrutura

| Arquivo | Papel |
|---|---|
| `nuvem.py` | Camada de banco: `Conecta`, `Criacao_de_tabela`, `Arquivos`, `Consulta` |
| `API.py` | API FastAPI (`/arquivos`) |
| `front.html` / `script.js` / `style.css` | Interface web |
| `tests/` | Testes (`unittest`, sem banco real) |

## Como rodar

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

export SENHA_BANCO='sua-senha'
uvicorn API:app --port 8000
```

Depois abra `front.html` no navegador (ou sirva com
`python -m http.server 5500` e acesse `http://127.0.0.1:5500/front.html`).

A senha é lida da variável de ambiente `SENHA_BANCO`; sem ela a API sobe,
mas as rotas retornam `503` com a explicação. Host, usuário e banco podem
ser trocados por `DB_HOST`, `DB_USER` e `DB_NAME` (veja `.env.example`).

## Endpoints

| Método | Rota | Descrição |
|---|---|---|
| GET | `/arquivos` | Lista arquivos: `id`, `nome_arquivo`, `conteudo` |
| GET | `/arquivos/{nome}` | Um arquivo (404 se não existir) |
| POST | `/arquivos` | Cria arquivo `{"nome_arquivo": "...", "conteudo": "..."}` (201; 409 se já existir; 422 se o nome for inválido) |

Erros de banco ou senha ausente retornam `503`.

## Testes

```bash
python -m unittest discover -s tests -v
```
