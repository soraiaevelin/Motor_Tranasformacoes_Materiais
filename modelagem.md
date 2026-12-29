MODELAGEM E DECISÕES TÉCNICAS

Motor de Transformações e Composições de Materiais

1. Descrição do sistema

O projeto consiste no desenvolvimento de um motor de transformações e composições de materiais fictícios, desenvolvido em Python. O sistema permite controlar estoques, realizar operações entre materiais, aplicar regras de transformação, acompanhar o consumo de energia e consultar o histórico das operações.

O objetivo é simular um ambiente de transformação de materiais, aplicando conceitos de programação orientada a objetos, estruturas de dados, validações, exceções e testes automatizados.

2. Modelagem do sistema

O sistema foi estruturado por meio de classes responsáveis por representar os materiais, os lotes, as composições, as regras de transformação e os experimentos.

Cada material possui uma composição fundamental, permitindo acompanhar os componentes existentes antes e depois das transformações.

Os experimentos mantêm informações próprias sobre estoque, energia, temperatura, histórico e operações realizadas.

3. Regras de transformação

Foram implementadas cinco regras principais:

- R1: transformação de A e B em C.
- R2: transformação inversa de C em A e B.
- R3: transformação de C em D.
- R4: transformação de D em E.
- R5: transformação direta de C em E.

Cada regra possui requisitos específicos de energia e temperatura, além de condições de entrada e saída.

4. Decisões técnicas

O desenvolvimento utilizou os seguintes recursos da linguagem Python:

- Classes e objetos para representar os elementos do sistema.
- Construtores para inicialização dos objetos.
- Métodos e atributos para organizar os comportamentos.
- Estruturas de dados para armazenamento de materiais e históricos.
- Exceções personalizadas para tratar erros de execução.
- Métodos de comparação e representação de objetos.
- Cópias e referências para controlar experimentos independentes.
- Funções e políticas de execução para representar comportamentos configuráveis.
- Testes automatizados utilizando o módulo unittest.

5. Validações e integridade

O sistema realiza verificações para impedir operações inválidas, como quantidades inadequadas, falta de materiais, energia insuficiente e temperatura fora dos limites permitidos.

Também acompanha a conservação dos componentes fundamentais durante as transformações, garantindo a consistência das composições.

6. Testes e validação

Foram desenvolvidos 24 testes automatizados para verificar diferentes funcionalidades e regras de negócio do sistema.

Na execução registrada durante o desenvolvimento, 23 testes foram aprovados e 1 apresentou falha, relacionada à verificação da interrupção de uma sequência de transformações.

Além dos testes automatizados, foram realizadas verificações manuais das funcionalidades disponíveis no menu principal, incluindo estoque, transformações, divisão e combinação de lotes, experimentos derivados, rotas, histórico, sequências e criação de cenários personalizados.

7. Considerações finais

O projeto demonstra a aplicação prática de conceitos de programação orientada a objetos e organização de sistemas em Python. A implementação permite simular transformações de materiais, controlar recursos e validar operações, apresentando uma estrutura extensível para futuras melhorias.
