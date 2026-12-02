-- CREATE (Inserir os 4 alunos da tela)
INSERT INTO alunos (id, nome, nota1, nota2, nota3, media_final, situacao) VALUES
    (1, 'Erick', 10.0, 8.0, 9.0, 9.00, 'Aprovado(a)'),
    (2, 'Diogo', 8.0, 8.0, 7.0, 7.67, 'Aprovado(a)'),
    (3, 'Kauã', 9.0, 9.0, 8.0, 8.67, 'Aprovado(a)'),
    (4, 'Lucas', 10.0, 8.0, 8.0, 8.67, 'Aprovado(a)');

-- READ
SELECT * FROM alunos ORDER BY id;

-- UPDATE
UPDATE alunos
SET nota1 = 10.0, nota2 = 8.0, nota3 = 9.0, media_final = 9.00, situacao = 'Aprovado(a)'
WHERE id = 1;

-- DELETE
DELETE FROM alunos WHERE id = 4;