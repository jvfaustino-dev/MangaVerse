<?php
// Somente leitura: informa à loja qual conta está conectada.
// Usa a mesma sessão criada pelo login.php (não altera nada do login).
session_start();

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

if (isset($_SESSION['usuario_id'])) {
    echo json_encode([
        'logado'  => true,
        'usuario' => $_SESSION['usuario_nome'] ?? '',
        'email'   => $_SESSION['usuario_email'] ?? ''
    ], JSON_UNESCAPED_UNICODE);
} else {
    echo json_encode(['logado' => false]);
}
