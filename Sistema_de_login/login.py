import sqlite3 as sql
from contextlib import closing
import hashlib as hs
import logging 
from banco import BancodeDados
logging.basicConfig(level=logging.DEBUG, format=' %(asctime)s - %(levelname)s -  %(message)s')
# criando a estrutura de login
class Login(BancodeDados):
    def __init__(self, nome_tabelas, nome_do_banco):
        super().__init__(nome_tabelas, nome_do_banco)
    def verifica_usuario(self, nome, senha):
            with sql.connect(self.nome_do_banco) as conexao:
                with closing(conexao.cursor()) as caneta:
                    caneta.execute("select senha from dados where nome = ?", (nome,)) 
                    resultado = caneta.fetchone()
                    if resultado is None:
                       return "acesso negado"  
                    else:
                        hash_do_banco = resultado[0]
                        hash_digitado = hs.sha256(senha.encode()).hexdigest()
                        if hash_do_banco == hash_digitado:
                            return "login efetivado com sucesso"
                        else:
                            return "senha invalida!"
def logar_OPCAO1():
    entrada = input("digite seu nome")
    senha = input("digite sua senha")
    classe = Login('dados', 'teste.db')
    v = classe.verifica_usuario(entrada, senha)
    logging.info(f"tentativa: log {v}")
    
def salvardados_opcao2():
    classe = Login('dados', 'teste.db')
    nome = input("nome: ")
    senha = input("senha: ")
    classe.povoartabela(nome, senha) 

dados = {'1':logar_OPCAO1,
         '2': salvardados_opcao2} 
def MENU():
    print("MENU DO SISTEMA")
    print("OPÇÃO 1 LOGAR")
    print("OPÇÃO 2 CRIAR CONTA")
    while True:
        opcao = input("DIGITE UMA OPÇÃO: ")
        if opcao == '':
            break
        if opcao in dados:
           dados[opcao]()          
MENU()       




