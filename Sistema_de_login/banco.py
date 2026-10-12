import sqlite3 as sql
from contextlib import closing
import hashlib as hs
import logging 
logging.basicConfig(level=logging.DEBUG, format=' %(asctime)s - %(levelname)s -  %(message)s')      
class BancodeDados:
    def __init__(self, nome_tabelas, nome_do_banco):
        self.nome_tabelas = nome_tabelas
        self.nome_do_banco = nome_do_banco
    def tabela(self):
        with sql.connect(self.nome_do_banco) as conexao:
            with closing(conexao.cursor()) as cursor:
                cursor.execute(f"""
            create table if not exists {self.nome_tabelas}(id integer primary key autoincrement, nome text unique, senha text)
            """)         
# Transforma a senha digitada num hash irreversível antes de salvar no banco.
# 1. senha.encode()        -> converte o texto (str) em bytes, formato exigido pelo hashlib
# 2. hs.sha256(...)        -> aplica o algoritmo SHA-256, gerando uma "impressão digital" da senha
# 3. .hexdigest()          -> converte o resultado em texto legível (hexadecimal) para salvar como TEXT no SQLite
# IMPORTANTE: isso NÃO é criptografia (não dá pra reverter). A mesma senha SEMPRE gera o mesmo hash,
# e é assim que o login compara: gera o hash de novo e verifica se bate com o que está salvo.
# hs.sha256(senha.encode()).hexdigest()            
    def povoartabela(self, nome, senha):
        with sql.connect(self.nome_do_banco) as conexao:
            with closing(conexao.cursor()) as cursor:
                try:
                    cursor.execute(f"""
                    insert into {self.nome_tabelas}(nome, senha)values(?, ?) 
                    """,(nome, hs.sha256(senha.encode()).hexdigest())) # aqui ----
                    logging.info(f"usuário {nome} cadastrado com sucesso") 
                    conexao.commit()
                except sql.IntegrityError:
                    senha_hash = hs.sha256(senha.encode()).hexdigest()
                    cursor.execute("""UPDATE dados set senha = ? where nome = ?""",(senha_hash, nome,))
                    conexao.commit()
                    logging.info(f"senha alterada: para usuario {nome}")
DADOS = BancodeDados('dados', 'teste.db')


