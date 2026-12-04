DOCS: ajustes.md
# Devolutiva formativa — B4 da SA

**Estudante:** Erick  
**Turma:** Rio Negrinho — Tarde  
**Unidade Curricular:** Programação de Aplicativos  
**Projeto:** Sistema escolar — Controle de notas  
**Atividade:** Banco de dados e operações CRUD  
**Referência da revisão:** 02/12/2026  
**Arquivo analisado:** `codigo/app.py`

## O que você já conseguiu desenvolver

Erick, na avaliação anterior, o sistema utilizava um arquivo JSON para manter os registros dos estudantes.

Nesta entrega, você substituiu essa estratégia por um banco SQLite, mantendo as funcionalidades do sistema escolar e acrescentando operações de manipulação dos registros.

Pontos positivos identificados:

- Criação da tabela `alunos`.
- Utilização da função `conectar_db()`.
- Cadastro de estudantes e suas notas.
- Consulta dos registros armazenados.
- Atualização de informações.
- Exclusão individual de alunos.
- Utilização de consultas parametrizadas.
- Tratamento de exceções de integridade.
- Integração com o servidor HTTP desenvolvido em Python.

A utilização de um servidor HTTP próprio, em vez de Flask, é válida para esta atividade.

## Comparação com a devolutiva anterior

### 1. Substituição do JSON por banco de dados — ATENDIDO

O sistema passou a utilizar SQLite como mecanismo de persistência.

### 2. Implementação do CRUD — ATENDIDO

As quatro operações estão presentes no código.

### 3. Separação da interface e do servidor — A COMPLEMENTAR

O arquivo principal ainda concentra uma quantidade extensa de código relacionada ao servidor e à interface.

## O que precisa ser corrigido

### 4. Garantir a consistência da média armazenada

A tabela possui campos para as notas e para a média.

Quando uma nota é alterada, a média precisa ser recalculada.

**Como melhorar:** centralizar o cálculo em uma função utilizada pelas operações de cadastro e atualização.

Outra possibilidade é calcular a média diretamente durante a consulta.

### 5. Proteger a exclusão de todos os registros

O código contém uma operação `DELETE FROM alunos` sem condição.

Esse comando remove todos os registros da tabela.

A funcionalidade deve exigir uma confirmação explícita, diferenciando a exclusão individual da limpeza completa da base.

### 6. Melhorar a organização do arquivo principal

O arquivo possui uma implementação extensa.

Sugestão de estrutura:

    codigo/
        app.py
        database.py
        regras.py
    interface/
        index.html
        style.css
        script.js

O objetivo não é aumentar a quantidade de arquivos sem necessidade, mas facilitar a localização das funcionalidades.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Cadastrar aluno com notas válidas | O registro é armazenado |
| Alterar uma das notas | A média é atualizada corretamente |
| Informar nota fora do intervalo | O registro não é alterado |
| Excluir um aluno | Os demais registros permanecem |
| Cancelar a limpeza da base | Nenhum aluno é excluído |
| Reiniciar o servidor | Os registros continuam disponíveis |

## Prioridades para a próxima versão

- [ ] Conferir o cálculo da média durante atualizações.
- [ ] Proteger a operação de exclusão geral.
- [ ] Separar gradualmente as responsabilidades.
- [ ] Documentar a criação do banco.
- [ ] Executar e registrar os testes.

## Mensagem final

Erick, a substituição do JSON pelo SQLite representa uma evolução concreta em relação à entrega anterior.

O sistema já possui as principais operações solicitadas. Agora, concentre-se na consistência dos resultados e na segurança das ações que modificam ou excluem registros.

Procure demonstrar que compreende como o servidor recebe uma solicitação e a transforma em uma operação SQL.  
