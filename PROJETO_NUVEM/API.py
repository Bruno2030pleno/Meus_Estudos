import os

import mysql.connector as mysql
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator

from nuvem import Arquivos, Consulta

DB_HOST = os.getenv("DB_HOST", "python.mysql.database.azure.com")
DB_USER = os.getenv("DB_USER", "brunodev")
DB_NAME = os.getenv("DB_NAME", "DOMINGO22")
SENHA_BANCO = os.getenv("SENHA_BANCO")

app = FastAPI(title="Nuvem")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

consulta = Consulta(DB_NAME, DB_USER, SENHA_BANCO, DB_HOST)


class ArquivoEntrada(BaseModel):
    nome_arquivo: str
    conteudo: str = ""

    @field_validator("nome_arquivo")
    @classmethod
    def validar_nome(cls, valor):
        valor = valor.strip()
        if not valor:
            raise ValueError("nome_arquivo nao pode ser vazio")
        if "/" in valor or "\\" in valor:
            raise ValueError("nome_arquivo nao pode conter / ou \\")
        return valor


class ArquivoSaida(BaseModel):
    id: int
    nome_arquivo: str
    conteudo: str


def _para_dict(linha):
    return {"id": linha[0], "nome_arquivo": linha[1], "conteudo": linha[2]}


def _tratar_erro_banco(erro):
    raise HTTPException(status_code=503, detail=f"Banco indisponivel: {erro}")


@app.get("/arquivos", response_model=list[ArquivoSaida])
def listar_arquivos():
    try:
        return [_para_dict(linha) for linha in consulta.todos_os_dados_da_tabela()]
    except (RuntimeError, mysql.Error) as erro:
        _tratar_erro_banco(erro)


@app.get("/arquivos/{nome}", response_model=ArquivoSaida)
def buscar_arquivo(nome: str):
    try:
        linha = consulta.consultar_dados(nome)
    except (RuntimeError, mysql.Error) as erro:
        _tratar_erro_banco(erro)
    if linha is None:
        raise HTTPException(status_code=404, detail="Arquivo não encontrado")
    return _para_dict(linha)


@app.post("/arquivos", response_model=ArquivoSaida, status_code=201)
def criar_arquivo(dados: ArquivoEntrada):
    arquivo = Arquivos(dados.nome_arquivo, dados.conteudo, DB_NAME, DB_USER, SENHA_BANCO, DB_HOST)
    try:
        arquivo.salvar_arquivos()
        linha = consulta.consultar_dados(dados.nome_arquivo)
    except mysql.IntegrityError:
        raise HTTPException(status_code=409, detail="Arquivo já existe")
    except (RuntimeError, mysql.Error) as erro:
        _tratar_erro_banco(erro)
    return _para_dict(linha)
