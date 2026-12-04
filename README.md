# EduPortal

## Sobre o Projeto

O **EduPortal** é um sistema de gerenciamento escolar desenvolvido em Python, criado com o propósito de facilitar a organização e o acompanhamento do desempenho dos alunos.

O sistema permite registrar informações dos estudantes, armazenar suas notas, calcular suas médias e apresentar suas respectivas situações escolares. A proposta é transformar tarefas que normalmente seriam realizadas manualmente em processos mais rápidos, organizados e automatizados.

O projeto também conta com integração com o banco de dados SQLite, responsável por armazenar as informações cadastradas, permitindo que os dados continuem disponíveis mesmo depois que o programa for encerrado.

## Objetivo do Sistema

O principal objetivo do EduPortal é oferecer uma ferramenta que facilite o gerenciamento das informações escolares, ajudando a organizar os registros dos alunos e tornando o acompanhamento das notas mais simples.

Além disso, o projeto busca aplicar conhecimentos de programação na criação de uma solução para uma necessidade real do ambiente escolar.

## Como o Sistema Funciona

O funcionamento do EduPortal é baseado no cadastro e gerenciamento das informações dos alunos.

Primeiramente, são registrados os dados dos estudantes. Em seguida, o sistema permite inserir três notas para cada aluno e realizar o cálculo automático da média.

Depois do cálculo, o programa identifica a situação escolar do estudante, utilizando as regras de aprovação e reprovação definidas no sistema.

As informações são armazenadas no banco de dados SQLite, permitindo consultar os registros posteriormente sem precisar cadastrar tudo novamente.

## Principais Funcionalidades

- **Cadastro de alunos:** organização dos dados dos estudantes.
- **Registro de notas:** armazenamento de três avaliações por aluno.
- **Cálculo de médias:** automatização dos cálculos escolares.
- **Situação escolar:** identificação do resultado de cada estudante.
- **Armazenamento de dados:** salvamento das informações utilizando SQLite.
- **Consulta de informações:** recuperação dos dados armazenados no banco.
- **Organização dos registros:** manutenção das informações dos alunos em uma estrutura organizada.

## Tecnologias Utilizadas

### Python
Utilizado para desenvolver a lógica do sistema, controlar as funcionalidades, realizar cálculos e conectar o programa ao banco de dados.

### SQLite
Utilizado para armazenar permanentemente os dados dos alunos, suas notas, médias e situações escolares.

### SQL
Utilizado para executar comandos de criação de tabelas, inserção, consulta e recuperação de informações no banco de dados.

### Tkinter
Utilizado para a construção da interface gráfica, caso aplicável à versão atual do sistema.

## Estrutura do Banco de Dados

O EduPortal utiliza um banco de dados SQLite com uma tabela chamada `alunos`.

Essa tabela possui os seguintes campos:

| Campo | Descrição |
|---|---|
| id | Identificador único do aluno. |
| nome | Nome do estudante. |
| nota1 | Primeira nota. |
| nota2 | Segunda nota. |
| nota3 | Terceira nota. |
| media | Média calculada. |
| situacao | Resultado escolar. |
| classe | Identificação visual da situação. |

A utilização do banco de dados permite manter as informações organizadas e facilita sua recuperação quando necessário.

## Integração entre Python e SQLite

Uma das partes importantes do projeto é a comunicação entre Python e SQLite.

O Python é responsável por executar as operações do sistema, enquanto o SQLite guarda os dados em um arquivo de banco de dados.

Essa integração permite que o programa envie informações para o banco, consulte os alunos cadastrados e recupere suas notas e resultados.

Dessa maneira, o EduPortal não depende apenas das informações que estão temporariamente na memória do programa.

## Benefícios do Projeto

- Facilita a organização dos dados escolares.
- Reduz a necessidade de cálculos manuais.
- Ajuda a evitar erros no cálculo das médias.
- Permite armazenar informações de maneira permanente.
- Facilita o acompanhamento do desempenho dos estudantes.
- Demonstra a aplicação prática da programação na educação.

## Conhecimentos Aplicados

Durante o desenvolvimento do EduPortal, são aplicados conhecimentos de:

- Lógica de programação.
- Linguagem Python.
- Funções e estruturas de dados.
- Manipulação de informações.
- Banco de dados relacionais.
- Comandos SQL.
- Integração entre aplicações e bancos de dados.

## Conclusão

O EduPortal representa uma aplicação prática da tecnologia no ambiente educacional. Por meio dele, é possível demonstrar como a programação pode facilitar atividades escolares, automatizar processos e melhorar a organização das informações.

Além de cumprir sua finalidade de gerenciamento de alunos e notas, o projeto proporciona experiência no desenvolvimento de sistemas e na integração entre diferentes tecnologias.

O objetivo é continuar aprimorando o sistema, adicionando melhorias e novas funcionalidades para torná-lo cada vez mais completo e eficiente.

---

**Desenvolvido como projeto escolar da Unidade Curricular Programação de Aplicativos.**
