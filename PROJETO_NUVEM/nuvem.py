from SENHA import senha
import mysql.connector as mysql
from contextlib import closing
from pathlib import Path as path
import logging as log
log.basicConfig(level=log.INFO, format=' %(asctime)s - %(levelname)s -  %(message)s')
from fastapi import FastAPI
class Conecta:
    def __init__(self, nome_do_banco, usuario, senha, host):
        self.usuario = usuario
        self.senha = senha
        self.host = host
        self.nome_do_banco = nome_do_banco
    
    def conectar(self):
        conexao = mysql.connect(host=self.host, user=self.usuario, password=self.senha, database=self.nome_do_banco) 
        return conexao
    
    # AVISO, NÃO USAR NOVAMENTE!!!!
    def tabelas(self):
        with self.conectar() as conexao:
            with closing(conexao.cursor()) as caneta:
                caneta.execute("ALTER TABLE arquivo ADD UNIQUE(nome_arquivo)")
                print("tabela alterada com sucesso 0_0")

    def criando_tabela_azure(self):
        with self.conectar() as conexao:
            with closing(conexao.cursor()) as coneta:
                coneta.execute("create table arquivo(id INTEGER PRIMARY KEY AUTO_INCREMENT, nome_arquivo varchar(255) UNIQUE, conteudo varchar(255))")            

class Arquivos(Conecta):
    def __init__(self, name_file, conteudo, nome_do_banco, usuario, senha, host):
        super().__init__(nome_do_banco, usuario, senha, host)
        self.name_file = name_file
        self.conteudo = conteudo  
    def arquivoTXT(self):
        if path(self.name_file).exists():
            log.info(f"o arquivo ja existe e nao pode ser gravado com o mesmo nome {self.name_file}")
        else:
            with open(self.name_file, 'w', encoding='utf-8') as TXT:
               TXT.write(self.conteudo)            
    
    def salvar_arquivos(self):
        try:    
            with self.conectar() as conexao:
                with closing(conexao.cursor()) as cursor:
                    cursor.execute("insert into arquivo(nome_arquivo, conteudo) values (%s, %s)",(self.name_file, self.conteudo))
                    cursor.execute("select * from arquivo")
                    testes = cursor.fetchall()
                    conexao.commit()
                    print(testes)
        except mysql.IntegrityError as my:
                print(f"ERRO de duplicidade de dados {my}")
class Consulta(Conecta):
    def __init__(self, nome_do_banco, usuario, senha, host):
        super().__init__(nome_do_banco, usuario, senha, host)
    def tabela_arquivo(self):
        with self.conectar() as conexao:
            with closing(conexao.cursor()) as cursor:
                cursor.execute("select * from arquivo")
                teste = cursor.fetchall()
                return teste
    def consultar_dados(self, nome):
        with self.conectar() as conexao:
            with closing(conexao.cursor()) as cursor:
                cursor.execute("select * from arquivo where nome_arquivo = %s",(nome,))    
                teste = cursor.fetchone()
                return teste     
arquivo = Arquivos('bruno.txt','flavio perdeu', 'DOMINGO22', 'brunodev', senha, 'python.mysql.database.azure.com') 
# arquivo.delete_dados_tabela()
# arquivo.salvar_arquivos()
# consulta = Consulta('DOMINGO22', 'brunodev', senha, 'python.mysql.database.azure.com')
# print(consulta.tabela_arquivo())
# arquivo.criando_tabela_azure()
# arquivo.tabelas()
