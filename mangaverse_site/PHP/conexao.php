<?php
$host = "localhost";
$dbname = "db_contas";
$username = "root";
$password = "";

try {
    $pdo = new PDO(
        "mysql:host=$host;dbname=$dbname;charset=utf8mb4",
        $username,
        $password,
        [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false
        ]
    );
} catch (PDOException $e) {
    // Não exibimos detalhes internos da conexão para o visitante.
    http_response_code(500);
    exit("Não foi possível conectar ao banco de dados. Verifique a configuração do servidor.");
}
?>
