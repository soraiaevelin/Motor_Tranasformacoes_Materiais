MOTOR DE TRANSFORMAÇÕES E COMPOSIÇÕES DE MATERIAIS

Integrantes do grupo 5:

1. [Soraia Evelin]
2. [Laiane Dantas]
3. [Rayssa Maria]
4. [Kamyla Vithória]
5. [Mayara Luísa]

1. Descrição do projeto

O Motor de Transformações e Composições de Materiais é um sistema desenvolvido em Python que simula operações de transformação e composição de materiais fictícios.

O sistema permite controlar estoques, executar regras de transformação, gerenciar lotes, acompanhar o consumo de energia, controlar a temperatura e analisar diferentes possibilidades de produção.

O projeto foi desenvolvido com o objetivo de aplicar conceitos de programação orientada a objetos, estruturas de dados, tratamento de exceções, manipulação de objetos e testes automatizados.

2. Objetivos

- Desenvolver um sistema de simulação de transformações de materiais.
- Aplicar conceitos de programação orientada a objetos.
- Implementar regras de transformação com condições específicas.
- Controlar estoques, energia e temperatura.
- Garantir a conservação dos componentes fundamentais.
- Desenvolver mecanismos de validação e tratamento de erros.
- Aplicar testes automatizados para verificar o funcionamento do sistema.

3. Funcionalidades

O sistema apresenta as seguintes funcionalidades:

1. Visualizar estoque e ambiente.
2. Aplicar uma transformação.
3. Alterar temperatura ou energia.
4. Dividir lote.
5. Combinar lotes.
6. Consultar transformações elegíveis.
7. Criar experimento derivado.
8. Comparar rotas para um material-alvo.
9. Consultar histórico.
10. Executar sequência de transformações.
11. Executar demonstração obrigatória.
12. Executar testes automatizados.
13. Criar cenário personalizado.

4. Regras de transformação

O sistema utiliza cinco regras principais:

- R1: transformação dos materiais A e B em C.
- R2: transformação inversa de C em A e B.
- R3: transformação de C em D.
- R4: transformação de D em E.
- R5: transformação direta de C em E.

Cada regra apresenta requisitos próprios de energia, temperatura e disponibilidade dos materiais necessários.

5. Tecnologias utilizadas

- Python 3.10 ou superior.
- Biblioteca unittest para testes automatizados.
- Bibliotecas nativas do Python, como dataclasses, typing, collections e heapq.

6. Estrutura do projeto

O projeto está organizado da seguinte maneira:

Motor_Transformacoes_Materiais/
│
├── motortransformacoes.py
│
└── README.md

O arquivo "motortransformacoes.py" contém a implementação do sistema, incluindo classes, métodos, regras de transformação, funcionalidades do menu e testes automatizados.

O arquivo "README.md" apresenta as informações gerais e as instruções de utilização do projeto.

7. Como executar o projeto

Para executar o sistema, é necessário possuir o Python 3.10 ou superior instalado no computador.

Passos para execução:

1. Abrir a pasta "Motor_Transformacoes_Materiais" no Visual Studio Code.
2. Abrir o terminal integrado.
3. Verificar se o Python está instalado.
4. Executar o seguinte comando:

python motortransformacoes.py

5. Após a execução, o menu principal será apresentado no terminal.
6. Escolher a funcionalidade desejada digitando o número correspondente.

8. Testes automatizados

O projeto possui 24 testes automatizados desenvolvidos com a biblioteca unittest.

Os testes verificam diferentes aspectos do funcionamento do sistema, incluindo:

- Inicialização do estoque.
- Aplicação das regras de transformação.
- Consumo de energia.
- Controle de temperatura.
- Divisão e combinação de lotes.
- Criação de experimentos derivados.
- Comparação de rotas.
- Registro de histórico.
- Execução de sequências.
- Tratamento de exceções.
- Integridade das composições.

Na última execução registrada, 23 dos 24 testes foram aprovados. Um teste apresentou falha relacionada à verificação da interrupção de uma sequência de transformações.

9. Considerações finais

O desenvolvimento deste projeto possibilitou a aplicação prática de diferentes conceitos da linguagem Python, especialmente programação orientada a objetos, organização de classes, manipulação de dados, tratamento de exceções e testes automatizados.

O sistema foi estruturado para permitir a simulação de diferentes operações envolvendo materiais fictícios, oferecendo recursos de gerenciamento, validação e análise de transformações.

O projeto também demonstra a importância da organização do código, da validação das regras de negócio e da realização de testes durante o desenvolvimento de software.
