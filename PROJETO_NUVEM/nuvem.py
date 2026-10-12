import mysql.connector as mysql
from contextlib import closing
from pathlib import Path as path
import logging as log
log.basicConfig(level=log.DEBUG, format=' %(asctime)s - %(levelname)s -  %(message)s')
class Conecta:
    def __init__(self, nome_do_banco, usuario, senha, host):
        self.usuario = usuario
        self.senha = senha
        self.host = host
        self.nome_do_banco = nome_do_banco
    def conectar(self):
        with mysql.connect(host=self.host, user=self.usuario, password=self.senha, database=self.nome_do_banco) as conexao:
            with closing(conexao.cursor()) as cursor:
                cursor.execute("insert into arquivo(nome_arquivo, conteudo) values (%s, %s)",(self.name_file, self.conteudo))
                cursor.execute("select * from arquivo")
                testes = cursor.fetchall()
                conexao.commit()
                print(testes)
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

arquivo = Arquivos('teste.txt','vamos testar hoje', 'teste', 'root', '182182', '127.0.0.1') 
arquivo.arquivoTXT()
arquivo.conectar()