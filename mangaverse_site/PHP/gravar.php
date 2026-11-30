<?php
require_once __DIR__ . '/conexao.php';

// Em vez de mostrar uma página do PHP, volta para o cadastro com um código de erro.
// A mensagem é exibida pelo próprio cadastro.html.
function voltar($codigo) {
    header('Location: ../HTML/cadastro.html?erro=' . urlencode($codigo));
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Location: ../HTML/cadastro.html');
    exit;
}

$usuario = trim($_POST['txt_usuario'] ?? '');
$email = trim($_POST['txt_email'] ?? '');
$senha = $_POST['txt_senha'] ?? '';
$rsenha = $_POST['txt_rsenha'] ?? '';

if ($usuario === '' || $email === '' || $senha === '' || $rsenha === '') {
    voltar('vazio');
}

if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    voltar('email');
}

if (strlen($senha) < 8) {
    voltar('curta');
}

if ($senha !== $rsenha) {
    voltar('diferente');
}

try {
    $consulta = $pdo->prepare(
        'SELECT ID_USUARIO FROM usuario WHERE USUARIO = :usuario OR EMAIL = :email LIMIT 1'
    );
    $consulta->execute([
        'usuario' => $usuario,
        'email' => $email
    ]);

    if ($consulta->fetch()) {
        voltar('existe');
    }

    // Por enquanto a senha é salva SEM criptografia (texto puro).
    // STATUS P = pendente: a conta só funciona depois que um administrador mudar para A.
    $inserir = $pdo->prepare(
        'INSERT INTO usuario (USUARIO, EMAIL, SENHA, STATUS)
         VALUES (:usuario, :email, :senha, :status)'
    );
    $inserir->execute([
        'usuario' => $usuario,
        'email' => $email,
        'senha' => $senha,
        'status' => 'P'
    ]);

    header('Location: ../HTML/aguardando.html');
    exit;
} catch (PDOException $e) {
    error_log('Erro ao cadastrar usuário: ' . $e->getMessage());
    voltar('banco');
}
?>
