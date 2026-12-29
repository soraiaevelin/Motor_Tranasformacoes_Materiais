MATRIZ DE RASTREABILIDADE

Motor de Transformações e Composições de Materiais

1. Representação de materiais

Implementação: classes responsáveis pela representação dos materiais e suas composições fundamentais.

Evidência: consulta do estoque e demonstração obrigatória.

2. Controle de lotes

Implementação: identificação, armazenamento e gerenciamento dos lotes de materiais.

Evidência: operações de divisão e combinação de lotes.

3. Controle de estoque

Implementação: gerenciamento das quantidades disponíveis de cada material.

Evidência: opção 1 do menu.

4. Regras de transformação

Implementação: regras R1, R2, R3, R4 e R5, com condições específicas de entrada e saída.

Evidência: opções 2 e 6.

5. Controle de energia

Implementação: gerenciamento do consumo de energia durante as transformações.

Evidência: opções 2 e 3.

6. Controle de temperatura

Implementação: validação dos limites de temperatura exigidos pelas regras.

Evidência: opções 3 e 6.

7. Conservação dos componentes fundamentais

Implementação: controle da composição fundamental dos materiais durante as transformações.

Evidência: demonstração obrigatória e testes automatizados.

8. Divisão de lotes

Implementação: separação de um lote em quantidades menores.

Evidência: opção 4.

9. Combinação de lotes

Implementação: união de lotes compatíveis, respeitando as regras de composição.

Evidência: opção 5.

10. Consulta de transformações elegíveis

Implementação: verificação das regras que podem ser executadas de acordo com o estoque e as condições ambientais.

Evidência: opção 6.

11. Experimentos derivados

Implementação: criação de experimentos independentes a partir de um experimento existente.

Evidência: opção 7.

12. Comparação de rotas

Implementação: busca de caminhos para alcançar materiais-alvo, considerando menor número de etapas e menor consumo de energia.

Evidência: opção 8.

13. Histórico de operações

Implementação: registro das operações realizadas durante os experimentos.

Evidência: opção 9.

14. Execução de sequências

Implementação: execução ordenada de múltiplas regras de transformação, com interrupção em caso de erro.

Evidência: opção 10 e teste automatizado de sequência interrompida.

15. Demonstração obrigatória

Implementação: execução do cenário padrão com os materiais, regras e condições estabelecidas.

Evidência: opção 11.

16. Testes automatizados

Implementação: utilização do módulo unittest para verificar as funcionalidades e regras de negócio.

Evidência: opção 12. Foram aprovados 23 dos 24 testes na última execução registrada.

17. Cenários personalizados

Implementação: criação de experimentos com estoques e condições ambientais definidos pelo usuário.

Evidência: opção 13.

18. Tratamento de exceções

Implementação: utilização de exceções personalizadas para tratar situações inválidas e erros de domínio.

Evidência: testes automatizados e verificações manuais.

19. Comparação e representação de objetos

Implementação: utilização de métodos específicos para comparação, equivalência e representação dos objetos.

Evidência: testes automatizados.

20. Gerenciamento de cópias e referências

Implementação: controle de objetos, cópias e referências para manter a independência dos experimentos.

Evidência: testes automatizados.
