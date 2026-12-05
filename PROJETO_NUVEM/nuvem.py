import os
import re
import mysql.connector as mysql
from contextlib import closing, contextmanager
from pathlib import Path as path
import logging as log

log.basicConfig(level=log.INFO, format=' %(asctime)s - %(levelname)s -  %(message)s', filename='arquivo_nuvem.txt', filemode='w', encoding='utf-8')

COLUNAS_ARQUIVO = "id, nome_arquivo, conteudo"


# CLASSE QUE ABRE A CONEXÃO COM O BANCO DE DADOS
class Conecta:
    def __init__(self, nome_do_banco, usuario, senha, host):
        self.usuario = usuario
        self.senha = senha
        self.host = host
        self.nome_do_banco = nome_do_banco

    def conectar(self):
        if not self.senha:
            raise RuntimeError("Senha do banco nao definida: defina a variavel de ambiente SENHA_BANCO.")
        return mysql.connect(host=self.host, user=self.usuario, password=self.senha, database=self.nome_do_banco)

    @contextmanager
    def conexao_limpa(self):
        conexao = self.conectar()
        try:
            with closing(conexao.cursor()) as cursor:
                yield cursor
            conexao.commit()
        except Exception:
            conexao.rollback()
            raise
        finally:
            conexao.close()


class Criacao_de_tabela(Conecta):
    def __init__(self, nome_tabela, nome_do_banco, usuario, senha, host):
        super().__init__(nome_do_banco, usuario, senha, host)
        self.nome_tabela = nome_tabela

    def nova_tabela(self):
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", self.nome_tabela):
            raise ValueError(f"Nome de tabela invalido: {self.nome_tabela!r}")
        try:
            with self.conexao_limpa() as cursor:
                cursor.execute(
                    f"CREATE TABLE `{self.nome_tabela}`(id INTEGER PRIMARY KEY AUTO_INCREMENT,"
                    " nome_arquivo varchar(255) UNIQUE, conteudo text)"
                )
        except mysql.ProgrammingError as erro:
            if erro.errno != 1050:
                raise
            return "ERRO -- TABELA JÁ EXISTE!!!"


# CLASSE QUE CRIA ARQUIVOS TXT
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
        with self.conexao_limpa() as cursor:
            cursor.execute("insert into arquivo(nome_arquivo, conteudo) values (%s, %s)", (self.name_file, self.conteudo))


#  CLASSE DE CONSULTA
class Consulta(Conecta):
    def __init__(self, nome_do_banco, usuario, senha, host):
        super().__init__(nome_do_banco, usuario, senha, host)

    def todos_os_dados_da_tabela(self):
        with self.conexao_limpa() as cursor:
            cursor.execute(f"select {COLUNAS_ARQUIVO} from arquivo order by nome_arquivo")
            return cursor.fetchall()

    def consultar_dados(self, nome):
        with self.conexao_limpa() as cursor:
            cursor.execute(f"select {COLUNAS_ARQUIVO} from arquivo where nome_arquivo = %s", (nome,))
            return cursor.fetchone()


if __name__ == "__main__":
    azure = os.getenv('DB_HOST', "python.mysql.database.azure.com")
    consultando = Consulta('DOMINGO22', 'brunodev', os.getenv('SENHA_BANCO'), azure)
    print(consultando.todos_os_dados_da_tabela())
