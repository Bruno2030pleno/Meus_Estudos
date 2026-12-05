import mysql.connector as mysql
from contextlib import closing
import os
senha = os.getenv('SENHA_BANCO')
from nuvem import Conecta

try:
    with mysql.Connect(database='DOMINGO22',host='python.mysql.database.azure.com', user='brunodev', password=senha) as conexao:
        with closing(conexao.cursor()) as caneta:
            caneta.execute("SELECT * FROM arquivo")
            print("dados da consulta")    
            teste = caneta.fetchall()
            print(teste)
except Exception as e:
    print(e)
            