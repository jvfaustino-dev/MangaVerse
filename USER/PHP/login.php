<?php
session_start();
require_once __DIR__ . '/conexao.php';

function falhaLogin($mensagem) {
    $mensagem = htmlspecialchars($mensagem, ENT_QUOTES, 'UTF-8');
    echo "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='UTF-8'>";
    echo "<meta name='viewport' content='width=device-width, initial-scale=1.0'>";
    echo "<title>MangaVerse - Login</title></head><body>";
    echo "<main style='font-family:Arial,sans-serif;max-width:600px;margin:60px auto;text-align:center'>";
    echo "<h2>$mensagem</h2><p><a href='../HTML/login.html'>Voltar ao login</a></p></main></body></html>";
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: ../HTML/login.html');
    exit;
}

$identificador = trim($_POST['txt_usuario'] ?? '');
$senhaDigitada = $_POST['txt_senha'] ?? '';

if ($identificador === '' || $senhaDigitada === '') {
    falhaLogin('Informe seu usuário/e-mail e sua senha.');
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

    if (!$usuario || $usuario['STATUS'] !== 'A') {
        falhaLogin('Usuário/e-mail ou senha inválidos.');
    }

    $senhaBanco = $usuario['SENHA'];
    $infoHash = password_get_info($senhaBanco);
    $senhaValida = false;

    if (!empty($infoHash['algo'])) {
        $senhaValida = password_verify($senhaDigitada, $senhaBanco);
    } else {
        // Compatibilidade com contas antigas que ainda tinham senha em texto puro.
        // Se o login funcionar, a senha antiga é convertida para hash imediatamente.
        $senhaValida = hash_equals($senhaBanco, $senhaDigitada);

        if ($senhaValida) {
            $novoHash = password_hash($senhaDigitada, PASSWORD_DEFAULT);
            $atualizar = $pdo->prepare(
                'UPDATE usuario SET SENHA = :senha WHERE ID_USUARIO = :id'
            );
            $atualizar->execute([
                'senha' => $novoHash,
                'id' => $usuario['ID_USUARIO']
            ]);
        }
    }

    if (!$senhaValida) {
        falhaLogin('Usuário/e-mail ou senha inválidos.');
    }

    session_regenerate_id(true);

    // Estes dados identificam a conta conectada durante a navegação.
    $_SESSION['usuario_id'] = (int) $usuario['ID_USUARIO'];
    $_SESSION['usuario_nome'] = $usuario['USUARIO'];
    $_SESSION['usuario_email'] = $usuario['EMAIL'];

    header('Location: ../HTML/MangaVerse_Loja.html');
    exit;

} catch (PDOException $e) {
    error_log('Erro no login: ' . $e->getMessage());
    falhaLogin('Não foi possível realizar o login agora. Tente novamente.');
}
?>
