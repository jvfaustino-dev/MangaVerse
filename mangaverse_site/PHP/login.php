<?php
session_start();
require_once __DIR__ . '/conexao.php';

// Em vez de mostrar uma página do PHP, volta para o login com um código de erro.
// A mensagem é exibida pelo próprio login.html.
function voltar($codigo) {
    header('Location: ../HTML/login.html?erro=' . urlencode($codigo));
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: ../HTML/login.html');
    exit;
}

$identificador = trim($_POST['txt_usuario'] ?? '');
$senhaDigitada = $_POST['txt_senha'] ?? '';

if ($identificador === '' || $senhaDigitada === '') {
    voltar('vazio');
}

try {
    $consulta = $pdo->prepare(
        'SELECT ID_USUARIO, USUARIO, EMAIL, SENHA, STATUS
         FROM usuario
         WHERE USUARIO = :usuario OR EMAIL = :email
         LIMIT 1'
    );
    $consulta->execute([
        'usuario' => $identificador,
        'email' => $identificador
    ]);

    $usuario = $consulta->fetch();

    if (!$usuario) {
        voltar('usuario');
    }

    $senhaBanco = $usuario['SENHA'];

    // Contas antigas com hash continuam funcionando; as novas são em texto puro.
    if (!empty(password_get_info($senhaBanco)['algo'])) {
        $senhaValida = password_verify($senhaDigitada, $senhaBanco);
    } else {
        $senhaValida = hash_equals($senhaBanco, $senhaDigitada);
    }

    if (!$senhaValida) {
        voltar('senha');
    }

    // Senha correta, mas ainda sem permissão do administrador.
    if ($usuario['STATUS'] === 'P') {
        header('Location: ../HTML/aguardando.html');
        exit;
    }

    // Conta recusada ou bloqueada.
    if ($usuario['STATUS'] !== 'A') {
        voltar('bloqueada');
    }

    session_regenerate_id(true);

    // Estes dados identificam a conta conectada durante a navegação.
    $_SESSION['usuario_id'] = (int) $usuario['ID_USUARIO'];
    $_SESSION['usuario_nome'] = $usuario['USUARIO'];
    $_SESSION['usuario_email'] = $usuario['EMAIL'];

    header('Location: /mangaverse/HTML/MangaVerse_Loja.html');
    exit;

} catch (PDOException $e) {
    error_log('Erro no login: ' . $e->getMessage());
    voltar('banco');
}
?>
