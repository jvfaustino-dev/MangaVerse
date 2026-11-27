print("INICIANDO TESTE DOS CADASTROS DE CLIENTES...")

conn = None
try:
    from db import connect
    import clientes

    conn = connect()
    cur = conn.cursor()

    cur.execute("SHOW COLUMNS FROM usuario LIKE 'STATUS'")
    if not cur.fetchone():
        print("A coluna STATUS não existe. Rode o migracao_clientes.sql no phpMyAdmin.")
        raise SystemExit(1)
    print("Coluna STATUS encontrada!")

    cur.execute("DELETE FROM usuario WHERE USUARIO = '__teste_cli__'")
    # simula o cadastro do site: sem informar STATUS
    cur.execute(
        "INSERT INTO usuario (USUARIO, EMAIL, SENHA) VALUES ('__teste_cli__', 'teste_cli@teste.com', 'teste123')"
    )
    conn.commit()
    id_teste = cur.lastrowid

    def status_atual():
        cur.execute("SELECT STATUS FROM usuario WHERE ID_USUARIO = %s", (id_teste,))
        return cur.fetchone()[0]

    try:
        print("Cadastro novo entra como P:", "OK" if status_atual() == 'P' else f"FALHOU ({status_atual()})")

        pend = [l for l in clientes.listar('P') if l[0] == id_teste]
        print("Aparece no filtro Ps:", "OK" if pend else "FALHOU")

        clientes.alterar_status(id_teste, 'A')
        print("Aprovar:", "OK" if status_atual() == 'A' else "FALHOU")

        clientes.alterar_status(id_teste, 'B')
        print("Bloquear:", "OK" if status_atual() == 'B' else "FALHOU")

        try:
            clientes.alterar_status(id_teste, 'QUALQUER')
            print("Bloqueio de situação inválida: FALHOU")
        except ValueError:
            print("Bloqueio de situação inválida: OK")

        print("Totais:", clientes.contar())
    finally:
        cur.execute("DELETE FROM usuario WHERE ID_USUARIO = %s", (id_teste,))
        conn.commit()
        print("Dados de teste removidos.")

except SystemExit:
    pass
except Exception as erro:
    print("ERRO ENCONTRADO:")
    print(erro)
finally:
    if conn is not None and conn.is_connected():
        conn.close()
