# Melhorias necessárias na documentação do EduPortal

Após comparar o README.md atual com o código principal do projeto (app.py), identifiquei algumas informações que precisam ser corrigidas, atualizadas ou adicionadas para que a documentação represente corretamente o funcionamento do sistema.

**1. Atualização das tecnologias utilizadas**

O README menciona Tkinter, mas essa biblioteca não está sendo utilizada na versão atual. É necessário atualizar essa informação e incluir HTML, CSS e JavaScript, utilizados na interface web, além da biblioteca http.server, responsável pelo servidor HTTP.

**2. Correção da estrutura do banco de dados**

A documentação apresenta os campos situacao e classe como colunas da tabela alunos. Entretanto, no código atual, essas informações são calculadas pelo Python e enviadas à interface. Portanto, precisam ser retiradas da descrição das colunas do banco de dados.

**3. Documentação das operações CRUD**

É necessário explicar as quatro operações implementadas:
- Create: cadastro de alunos.
- Read: consulta dos alunos cadastrados.
- Update: atualização dos dados.
- Delete: exclusão de alunos.

**4. Explicação das regras de classificação**

Adicionar as regras utilizadas para determinar a situação escolar:
- Média igual ou superior a 7: aprovado.
- Média igual ou superior a 5 e inferior a 7: recuperação.
- Média inferior a 5: reprovado.

**5. Organização da estrutura de pastas**

Adicionar a estrutura de diretórios do projeto, identificando a localização do arquivo app.py, da interface e do banco de dados SQLite.

**6. Instruções de execução**

Adicionar um passo a passo explicando como iniciar o sistema pelo terminal, utilizando o comando python codigo/app.py, e informar o endereço local de acesso.

**7. Documentação das rotas HTTP**

Adicionar uma tabela explicando as rotas da API, seus métodos HTTP e suas respectivas funções, facilitando o entendimento da comunicação entre a interface e o servidor.

**8. Explicação da validação e segurança**

Documentar as validações implementadas para nomes e notas, a prevenção de nomes duplicados, o uso de consultas parametrizadas no SQLite e o tratamento de erros.

**9. Atualização da conclusão**

Revisar a conclusão para apresentar corretamente a arquitetura atual do projeto, destacando a integração entre Python, SQLite e a interface web.

**Conclusão**

O README.md precisa passar por uma atualização para acompanhar a evolução do EduPortal. O objetivo não é modificar as funcionalidades do sistema, mas garantir que qualquer pessoa que acessar o repositório consiga entender o propósito do projeto, suas tecnologias, sua organização, seu funcionamento e como executá-lo.