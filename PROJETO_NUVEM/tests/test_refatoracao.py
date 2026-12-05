import unittest
from unittest.mock import patch

import mysql.connector as mysql
from fastapi import HTTPException
from pydantic import ValidationError

import API
from nuvem import Consulta, Criacao_de_tabela


class ConsultaFalsa:
    def __init__(self, linhas):
        self.linhas = linhas

    def todos_os_dados_da_tabela(self):
        return list(self.linhas)

    def consultar_dados(self, nome):
        for linha in self.linhas:
            if linha[1] == nome:
                return linha
        return None


LINHAS = [(1, "a.txt", "ola"), (2, "b.txt", "mundo")]


class TestAPI(unittest.TestCase):
    def setUp(self):
        self.original = API.consulta
        API.consulta = ConsultaFalsa(LINHAS)

    def tearDown(self):
        API.consulta = self.original

    def test_listar_retorna_campos_nomeados(self):
        self.assertEqual(
            API.listar_arquivos(),
            [
                {"id": 1, "nome_arquivo": "a.txt", "conteudo": "ola"},
                {"id": 2, "nome_arquivo": "b.txt", "conteudo": "mundo"},
            ],
        )

    def test_buscar_existente(self):
        self.assertEqual(
            API.buscar_arquivo("a.txt"),
            {"id": 1, "nome_arquivo": "a.txt", "conteudo": "ola"},
        )

    def test_buscar_inexistente_da_404(self):
        with self.assertRaises(HTTPException) as ctx:
            API.buscar_arquivo("nao-existe.txt")
        self.assertEqual(ctx.exception.status_code, 404)

    def test_criar_arquivo(self):
        class ArquivosFake:
            def __init__(self, nome, conteudo, *args):
                self.nome = nome

            def salvar_arquivos(self):
                pass

        with patch.object(API, "Arquivos", ArquivosFake):
            resultado = API.criar_arquivo(API.ArquivoEntrada(nome_arquivo="a.txt", conteudo="ola"))
        self.assertEqual(resultado["nome_arquivo"], "a.txt")

    def test_criar_duplicado_da_409(self):
        class ArquivosFake:
            def __init__(self, *args):
                pass

            def salvar_arquivos(self):
                raise mysql.IntegrityError("duplicado")

        with patch.object(API, "Arquivos", ArquivosFake):
            with self.assertRaises(HTTPException) as ctx:
                API.criar_arquivo(API.ArquivoEntrada(nome_arquivo="a.txt", conteudo="ola"))
        self.assertEqual(ctx.exception.status_code, 409)

    def test_nome_vazio_e_rejeitado(self):
        with self.assertRaises(ValidationError):
            API.ArquivoEntrada(nome_arquivo="   ", conteudo="x")

    def test_nome_com_barra_e_rejeitado(self):
        with self.assertRaises(ValidationError):
            API.ArquivoEntrada(nome_arquivo="../a.txt", conteudo="x")


class TestNuvem(unittest.TestCase):
    def test_sem_senha_erro_claro(self):
        consulta = Consulta("DOMINGO22", "brunodev", None, "host")
        with self.assertRaises(RuntimeError):
            consulta.conectar()

    def test_nome_tabela_invalido(self):
        tabela = Criacao_de_tabela("arquivo; DROP TABLE arquivo", "DOMINGO22", "brunodev", "x", "host")
        with self.assertRaises(ValueError):
            tabela.nova_tabela()


if __name__ == "__main__":
    unittest.main()
