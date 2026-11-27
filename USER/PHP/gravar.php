<?php
require_once __DIR__ . '/conexao.php';

function responder($mensagem, $linkTexto = 'Voltar ao cadastro', $link = '../HTML/cadastro.html', $codigo = 200) {
    http_response_code($codigo);
    $mensagem = htmlspecialchars($mensagem, ENT_QUOTES, 'UTF-8');
    $linkTexto = htmlspecialchars($linkTexto, ENT_QUOTES, 'UTF-8');
    $link = htmlspecialchars($link, ENT_QUOTES, 'UTF-8');

    echo "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='UTF-8'>";
    echo "<meta name='viewport' content='width=device-width, initial-scale=1.0'>";
    echo "<title>MangaVerse - Cadastro</title></head><body>";
    echo "<main style='font-family:Arial,sans-serif;max-width:600px;margin:60px auto;text-align:center'>";
    echo "<h2>$mensagem</h2><p><a href='$link'>$linkTexto</a></p></main></body></html>";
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
    responder('Preencha todos os campos.', 'Voltar ao cadastro');
}

if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
    responder('Digite um endereço de e-mail válido.', 'Voltar ao cadastro');
}

if ($senha !== $rsenha) {
    responder('As senhas não conferem.', 'Tentar novamente');
}

if (strlen($senha) < 8) {
    responder('Sua senha precisa ter pelo menos 8 caracteres.', 'Voltar ao cadastro');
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
        responder('Este usuário ou e-mail já está cadastrado.', 'Voltar ao cadastro');
    }

    // Nunca salvamos a senha original no banco.
    $senhaHash = password_hash($senha, PASSWORD_DEFAULT);

    // STATUS A significa conta ativa. Assim o usuário pode entrar logo após cadastrar.
    $inserir = $pdo->prepare(
        'INSERT INTO usuario (USUARIO, EMAIL, SENHA, STATUS)
         VALUES (:usuario, :email, :senha, :status)'
    );
    $inserir->execute([
        'usuario' => $usuario,
        'email' => $email,
        'senha' => $senha,
        'status' => 'p'
    ]);

    responder('Conta criada com sucesso! Agora você já pode fazer login.', 'Ir para o login', '../HTML/login.html');
} catch (PDOException $e) {
    error_log('Erro ao cadastrar usuário: ' . $e->getMessage());
    responder('Não foi possível concluir o cadastro. Verifique o banco de dados e tente novamente.', 'Voltar ao cadastro', '../HTML/cadastro.html', 500);
}
?>
