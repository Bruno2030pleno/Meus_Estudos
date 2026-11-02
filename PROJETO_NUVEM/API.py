from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from nuvem import Consulta
from SENHA import senha

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/arquivos")
def listar_arquivos():
    consulta = Consulta('DOMINGO22', 'brunodev', senha, 'python.mysql.database.azure.com')
    return consulta.tabela_arquivo()

@app.get("/arquivos/{nome}")
def nome(nome):
    consulta = Consulta('DOMINGO22', 'brunodev', senha, 'python.mysql.database.azure.com')
    linha = consulta.consultar_dados(nome)
    if linha is None:
        raise HTTPException(status_code=404, detail="Arquivo não encontrado")
    return {"nome_arquivo": linha[1], "conteudo": linha[2]}
   
       