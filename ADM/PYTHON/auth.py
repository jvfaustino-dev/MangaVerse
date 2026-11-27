# Regras de cadastro e login - CLIENTE e ADM

from PyQt6.QtWidgets import QMessageBox
from db import connect, conferir_senha, eh_hash, gerar_hash

CLIENTE = 'CLIENTE'
ADM = 'ADM'


def _msg(titulo, texto, icone):
    m = QMessageBox()
    m.setWindowTitle(titulo)
    m.setText(texto)
    m.setIcon(icone)
    m.setStandardButtons(QMessageBox.StandardButton.Ok)
    m.exec()


def _tabela(tipo):
    if tipo == ADM:
        return 'administrador'
    return 'usuario'


def _coluna_id(tipo):
    if tipo == ADM:
        return 'ID_ADMINISTRADOR'
    return 'ID_USUARIO'


def cadastrar_conta(tela, tipo=CLIENTE):
    titulo = 'CADASTRO DE CONTAS'

    usuario = tela.txt_usuario.text().strip()
    email = tela.txt_email.text().strip()
    senha = tela.txt_senha.text()

    rsenha = (
        tela.txt_rsenha.text()
        if hasattr(tela, 'txt_rsenha')
        else senha
    )

    if not usuario or not email or not senha:
        _msg(titulo, 'Preencha todos os campos.', QMessageBox.Icon.Warning)
        return False

    if '@' not in email or '.' not in email.split('@')[-1]:
        _msg(titulo, 'Digite um e-mail válido.', QMessageBox.Icon.Warning)
        return False

    if len(senha) < 6:
        _msg(titulo, 'A senha precisa ter pelo menos 6 caracteres.', QMessageBox.Icon.Warning)
        return False

    if senha != rsenha:
        _msg(titulo, 'As senhas não conferem.', QMessageBox.Icon.Warning)
        return False

    if len(usuario) > 30 or len(email) > 100:
        _msg(titulo, 'Usuário ou e-mail muito longo.', QMessageBox.Icon.Warning)
        return False

    conn = None

    try:
        conn = connect()
        cur = conn.cursor()

        tabela = _tabela(tipo)

        cur.execute(
            f"SELECT 1 FROM {tabela} WHERE USUARIO = %s OR EMAIL = %s LIMIT 1",
            (usuario, email)
        )

        if cur.fetchone():
            _msg(titulo, 'Usuário ou e-mail já cadastrado.', QMessageBox.Icon.Warning)
            return False

        cur.execute(
            f"INSERT INTO {tabela} (USUARIO, EMAIL, SENHA) VALUES (%s, %s, %s)",
            (usuario, email, gerar_hash(senha))
        )

        conn.commit()

        _msg(titulo, 'Conta criada com sucesso!', QMessageBox.Icon.Information)

        for campo in ('txt_usuario', 'txt_email', 'txt_senha', 'txt_rsenha'):
            if hasattr(tela, campo):
                getattr(tela, campo).clear()

        tela.txt_usuario.setFocus()
        return True

    except Exception as erro:
        _msg(titulo, f'Erro ao gravar: {erro}', QMessageBox.Icon.Critical)
        return False

    finally:
        if conn is not None and conn.is_connected():
            conn.close()


def verificar_conta(tela, tipo=CLIENTE):
    titulo = 'LOGIN'

    entrada = tela.txt_usuario_email.text().strip()
    senha = tela.txt_senha.text()

    if not entrada or not senha:
        _msg(titulo, 'Informe usuário/e-mail e senha.', QMessageBox.Icon.Warning)
        return None

    conn = None

    try:
        conn = connect()
        cur = conn.cursor()

        tabela = _tabela(tipo)
        coluna_id = _coluna_id(tipo)

        cur.execute(
            f"SELECT {coluna_id}, USUARIO, SENHA FROM {tabela} "
            "WHERE USUARIO = %s OR EMAIL = %s LIMIT 1",
            (entrada, entrada)
        )

        linha = cur.fetchone()

        if not linha or not conferir_senha(senha, linha[2]):
            _msg(titulo, 'Usuário ou senha incorretos.', QMessageBox.Icon.Warning)
            return None

        # Migração de senha antiga para hash
        if not eh_hash(linha[2]):
            cur.execute(
                f"UPDATE {tabela} SET SENHA = %s WHERE {coluna_id} = %s",
                (gerar_hash(senha), linha[0])
            )
            conn.commit()

        _msg(titulo, f'Bem-vindo(a), {linha[1]}!', QMessageBox.Icon.Information)

        tela.txt_usuario_email.clear()
        tela.txt_senha.clear()
        tela.txt_usuario_email.setFocus()

        return linha[1]

    except Exception as erro:
        _msg('ERRO NO LOGIN', f'Ocorreu um erro: {erro}', QMessageBox.Icon.Critical)
        return None

    finally:
        if conn is not None and conn.is_connected():
            conn.close()
