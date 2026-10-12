import sqlite3 as sql
with sql.connect("teste.db") as conexao:
    try:
        teste = conexao.execute("select * from dados")
        for dados in teste.fetchall():
            print(dados)
    except sql.OperationalError:
        print("usuario nao encontrado no banco")    