#--Lógica da página inicial do administrador
#--Inclui a análise (aprovar/bloquear) dos cadastros de clientes

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush, QColor, QFont
from PyQt6.QtWidgets import QHeaderView, QMessageBox, QTableWidgetItem

import clientes

TITULO = 'CADASTROS DE CLIENTES'

# texto do combo -> filtro enviado ao banco (None = todos)
FILTROS = [
    ('Todos', None),
    ('Pendentes', clientes.P),
    ('Aprovados', clientes.A),
    ('Bloqueados', clientes.B),
]

# aparência de cada situação (só tons de cinza)
ROTULO = {
    clientes.P: ('Pendente', '#ffffff', True),
    clientes.A: ('Aprovado', '#bdbdbd', False),
    clientes.B: ('Bloqueado', '#6e6e6e', False),
}


def _msg(texto, icone=QMessageBox.Icon.Warning):
    m = QMessageBox()
    m.setWindowTitle(TITULO)
    m.setText(texto)
    m.setIcon(icone)
    m.setStandardButtons(QMessageBox.StandardButton.Ok)
    m.exec()


class AreaAdm:
    def __init__(self, tela, ao_sair, ao_voltar_login):
        self.tela = tela
        self.ao_sair = ao_sair
        self.ao_voltar_login = ao_voltar_login
        self.usuario = None

        self.tela.btn_sair.clicked.connect(self.sair)
        self.tela.btn_voltar_login.clicked.connect(self.voltar_login)

        # ---- cadastros de clientes ----
        for texto, _ in FILTROS:
            self.tela.cmb_filtro.addItem(texto)

        cab = self.tela.tbl_clientes.horizontalHeader()
        cab.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        cab.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        cab.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)

        self.tela.cmb_filtro.currentIndexChanged.connect(self.carregar_clientes)
        self.tela.btn_atualizar.clicked.connect(self.carregar_clientes)
        self.tela.btn_aprovar.clicked.connect(self.aprovar)
        self.tela.btn_bloquear.clicked.connect(self.bloquear)

    def entrar(self, usuario):
        self.usuario = usuario
        self.tela.lbl_ola.setText(f"Olá, {usuario}.")
        self.tela.lbl_adm_nome.setText(usuario)
        self.tela.cmb_filtro.blockSignals(True)
        self.tela.cmb_filtro.setCurrentIndex(0)
        self.tela.cmb_filtro.blockSignals(False)
        self.carregar_clientes()

    def _encerrar_sessao(self):
        self.usuario = None
        self.tela.lbl_ola.setText("Olá.")
        self.tela.lbl_adm_nome.setText("administrador")
        self.tela.tbl_clientes.setRowCount(0)
        self.tela.lbl_resumo.setText("")

    def sair(self, *args):
        self._encerrar_sessao()
        self.ao_sair()

    def voltar_login(self, *args):
        self._encerrar_sessao()
        self.ao_voltar_login()

    # ------------------------------------------------------------------
    # Cadastros de clientes (tabela `usuario`)
    # ------------------------------------------------------------------
    def carregar_clientes(self, *args):
        if not self.usuario:  # só com administrador conectado
            return
        filtro = FILTROS[self.tela.cmb_filtro.currentIndex()][1]
        try:
            linhas = clientes.listar(filtro)
            totais = clientes.contar()
        except Exception as erro:
            _msg(f'Erro ao carregar os clientes: {erro}', QMessageBox.Icon.Critical)
            return

        tbl = self.tela.tbl_clientes
        tbl.setRowCount(len(linhas))
        for i, (id_usuario, nome, email, status) in enumerate(linhas):
            rotulo, cor, negrito = ROTULO.get(status, (status, '#bdbdbd', False))
            for j, texto in enumerate((nome, email, rotulo)):
                cel = QTableWidgetItem(str(texto))
                if j == 0:
                    cel.setData(Qt.ItemDataRole.UserRole, id_usuario)  # guarda o ID
                    cel.setData(Qt.ItemDataRole.UserRole + 1, status)
                if j == 2:
                    cel.setForeground(QBrush(QColor(cor)))
                    fonte = QFont(cel.font())
                    fonte.setBold(negrito)
                    cel.setFont(fonte)
                tbl.setItem(i, j, cel)

        self.tela.lbl_resumo.setText(
            f"{totais[clientes.P]} pendente(s)  ·  "
            f"{totais[clientes.A]} aprovado(s)  ·  "
            f"{totais[clientes.B]} bloqueado(s)"
        )

    def _cliente_selecionado(self):
        """Retorna (id, nome, status) da linha escolhida, ou None."""
        tbl = self.tela.tbl_clientes
        linha = tbl.currentRow()
        if linha < 0 or tbl.item(linha, 0) is None:
            _msg('Selecione um cliente na tabela.')
            return None
        cel = tbl.item(linha, 0)
        return (cel.data(Qt.ItemDataRole.UserRole), cel.text(),
                cel.data(Qt.ItemDataRole.UserRole + 1))

    def _alterar(self, novo_status):
        if not self.usuario:
            return
        escolhido = self._cliente_selecionado()
        if escolhido is None:
            return
        id_usuario, nome, atual = escolhido
        if atual == novo_status:
            _msg(f'{nome} já está {ROTULO[novo_status][0].lower()}.', QMessageBox.Icon.Information)
            return
        try:
            clientes.alterar_status(id_usuario, novo_status)
        except Exception as erro:
            _msg(f'Erro ao atualizar o cadastro: {erro}', QMessageBox.Icon.Critical)
            return
        self.carregar_clientes()

    def aprovar(self, *args):
        self._alterar(clientes.A)

    def bloquear(self, *args):
        escolhido = self._cliente_selecionado()
        if escolhido is None:
            return
        caixa = QMessageBox()
        caixa.setWindowTitle(TITULO)
        caixa.setIcon(QMessageBox.Icon.Question)
        caixa.setText(f'Bloquear o cadastro de "{escolhido[1]}"?\nO cliente não conseguirá entrar na loja.')
        ok = caixa.addButton('Bloquear', QMessageBox.ButtonRole.AcceptRole)
        caixa.addButton('Cancelar', QMessageBox.ButtonRole.RejectRole)
        caixa.exec()
        if caixa.clickedButton() is ok:
            self._alterar(clientes.B)
