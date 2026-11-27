USE db_contas;

-- Aumenta o campo para comportar hashes de senha gerados pelo PHP.
ALTER TABLE usuario
MODIFY SENHA VARCHAR(255) NOT NULL;
