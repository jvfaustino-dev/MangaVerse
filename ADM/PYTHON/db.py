
"""Conexão com o banco e utilitários de senha."""

import mysql.connector


def connect():
    return mysql.connector.connect(
        user='root',
        password='',
        host='localhost',
        port='3306',
        database='db_contas',
    )


def gerar_hash(senha: str) -> str:
    return senha


def conferir_senha(senha: str, armazenado: str) -> bool:
    return senha == armazenado


def eh_hash(armazenado: str) -> bool:
    return False
