"""Acesso ao banco para o administrador analisar os cadastros de clientes (tabela `usuario`)."""
from db import connect

P = 'P'
A = 'A'
B = 'B'
STATUS = (P, A, B)


def listar(filtro=None):
    """Retorna [(id, usuario, email, status)], Ps primeiro e mais novos antes."""
    sql = "SELECT ID_USUARIO, USUARIO, EMAIL, STATUS FROM usuario"
    params = ()
    if filtro is not None:
        if filtro not in STATUS:
            raise ValueError('Filtro inválido.')
        sql += " WHERE STATUS = %s"
        params = (filtro,)
    sql += " ORDER BY FIELD(STATUS, 'P', 'A', 'B'), ID_USUARIO DESC"

    conn = None
    try:
        conn = connect()
        cur = conn.cursor()
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        if conn is not None and conn.is_connected():
            conn.close()


def contar():
    """Retorna {'P': n, 'A': n, 'B': n}."""
    conn = None
    try:
        conn = connect()
        cur = conn.cursor()
        cur.execute("SELECT STATUS, COUNT(*) FROM usuario GROUP BY STATUS")
        totais = {s: 0 for s in STATUS}
        for status, n in cur.fetchall():
            totais[status] = n
        return totais
    finally:
        if conn is not None and conn.is_connected():
            conn.close()


def alterar_status(id_usuario, novo_status):
    """Aprova ou bloqueia um cliente. Retorna True se alguma linha foi alterada."""
    if novo_status not in STATUS:
        raise ValueError('Situação inválida.')
    conn = None
    try:
        conn = connect()
        cur = conn.cursor()
        cur.execute("UPDATE usuario SET STATUS = %s WHERE ID_USUARIO = %s", (novo_status, id_usuario))
        conn.commit()
        return cur.rowcount > 0
    finally:
        if conn is not None and conn.is_connected():
            conn.close()
