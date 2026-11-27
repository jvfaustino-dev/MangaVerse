print("INICIANDO TESTE DO MANGAVERSE...")

try:
    from db import connect

    print("Arquivo db.py encontrado!")

    conexao = connect()

    print("Conexão com MySQL realizada!")

    cursor = conexao.cursor()
    cursor.execute("SELECT DATABASE(), COUNT(*) FROM usuario")

    resultado = cursor.fetchone()

    print("Banco:", resultado[0])
    print("Quantidade de contas:", resultado[1])

    cursor.close()
    conexao.close()

except Exception as erro:
    print("ERRO ENCONTRADO:")
    print(erro)