
import os
import sys

from PyQt6 import uic, QtCore, QtWidgets

import recursos_rc

from auth import cadastrar_conta, verificar_conta, ADM
from area_adm import AreaAdm


os.chdir(os.path.dirname(os.path.abspath(__file__)))


def trocar(origem, destino):
    destino.resize(origem.size())
    destino.move(origem.pos())
    origem.hide()
    destino.show()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    app.setStyleSheet("""
        QMessageBox { background-color: #111111; }
        QMessageBox QLabel {
            color: #f2f2f2;
            font-size: 13px;
        }
        QMessageBox QPushButton {
            background-color: #f2f2f2;
            color: #000000;
            border: none;
            border-radius: 4px;
            padding: 8px 22px;
            font-weight: bold;
            min-width: 70px;
        }
        QMessageBox QPushButton:hover {
            background-color: #bdbdbd;
        }
    """)

    # TELAS DO ADMINISTRADOR
    login_adm = uic.loadUi("login_contas.ui")
    cad_adm = uic.loadUi("cadastro_contas.ui")

    # PÁGINA INICIAL DO ADMINISTRADOR
    tela_adm = uic.loadUi("area_adm.ui")

    # CONTROLADOR DA PÁGINA ADM
    painel_adm = AreaAdm(
        tela_adm,
        ao_sair=lambda: trocar(tela_adm, login_adm),
        ao_voltar_login=lambda: trocar(tela_adm, login_adm)
    )

    # NAVEGAÇÃO DO ADMINISTRADOR
    login_adm.btn_cadastro.clicked.connect(
        lambda: trocar(login_adm, cad_adm)
    )

    cad_adm.btn_login.clicked.connect(
        lambda: trocar(cad_adm, login_adm)
    )

    # LOGIN DO ADMINISTRADOR
    def entrar_adm():
        usuario = verificar_conta(login_adm, ADM)

        if usuario:
            painel_adm.entrar(usuario)
            trocar(login_adm, tela_adm)

    login_adm.btn_entrar.clicked.connect(entrar_adm)

    # CADASTRO DO ADMINISTRADOR
    cad_adm.btn_criar.clicked.connect(
        lambda: cadastrar_conta(cad_adm, ADM)
    )

    # BOTÃO VOLTAR
    voltar = QtWidgets.QPushButton("← Voltar", login_adm)
    voltar.setObjectName("btn_voltar")
    voltar.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
    voltar.move(30, 30)

    voltar.clicked.connect(
        lambda: trocar(login_adm, cad_adm)
    )

    # ENTER NOS CAMPOS DE LOGIN
    for campo in (
        login_adm.txt_usuario_email,
        login_adm.txt_senha
    ):
        campo.returnPressed.connect(login_adm.btn_entrar.click)

    # ENTER NOS CAMPOS DE CADASTRO
    for campo in (
        cad_adm.txt_usuario,
        cad_adm.txt_email,
        cad_adm.txt_senha,
        cad_adm.txt_rsenha
    ):
        campo.returnPressed.connect(cad_adm.btn_criar.click)

    # INICIAR
    login_adm.show()

    sys.exit(app.exec())
