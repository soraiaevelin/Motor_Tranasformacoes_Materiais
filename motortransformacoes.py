# ============================================================
# MOTOR DE TRANSFORMAÇÕES E COMPOSIÇÕES DE MATERIAIS
# Arquivo: motortransformacoes.py
# Python 3.10 ou superior
# ============================================================

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Callable
from collections import deque
import heapq
import unittest


# ============================================================
# 1. EXCEÇÕES E VALIDAÇÕES
# ============================================================

class ErroDominio(Exception):
    """Representa erros previsíveis nas regras do sistema."""


def validar_inteiro(valor, nome, minimo=0):
    if type(valor) is not int or valor < minimo:
        raise ErroDominio(
            f"{nome} deve ser um número inteiro maior ou igual a {minimo}."
        )


# ============================================================
# 2. MODELO DE MATERIAIS
# ============================================================

@dataclass(frozen=True)
class Material:
    nome: str
    componentes: tuple[tuple[str, int], ...]
    estado: str

    def __post_init__(self):
        if not self.nome.strip():
            raise ErroDominio("O material precisa ter um nome.")

        if not self.estado.strip():
            raise ErroDominio("O material precisa ter um estado.")

        dados = dict(self.componentes)

        if not dados:
            raise ErroDominio("A composição não pode estar vazia.")

        for componente, quantidade in dados.items():
            if not componente.strip():
                raise ErroDominio("Componente inválido.")

            validar_inteiro(
                quantidade,
                f"Quantidade do componente {componente}",
                0
            )

        if sum(dados.values()) <= 0:
            raise ErroDominio("A composição precisa ser positiva.")

        object.__setattr__(
            self,
            "componentes",
            tuple(sorted(dados.items()))
        )

    @classmethod
    def criar(cls, nome, componentes, estado):
        return cls(
            nome,
            tuple(componentes.items()),
            estado
        )

    @staticmethod
    def nome_valido(nome):
        return isinstance(nome, str) and bool(nome.strip())

    @property
    def composicao(self):
        return dict(self.componentes)

    @property
    def total_fundamental(self):
        return sum(self.composicao.values())

    def __repr__(self):
        return (
            f"Material(nome={self.nome!r}, "
            f"composicao={self.composicao!r}, "
            f"estado={self.estado!r})"
        )

    def representacao_tecnica(self):
        return (
            f"Material: {self.nome}\n"
            f"Componentes: {self.composicao}\n"
            f"Estado: {self.estado}"
        )


# ============================================================
# 3. MODELO DE LOTES
# ============================================================

@dataclass(frozen=True, eq=False)
class Lote:
    id: int
    material: Material
    quantidade: int
    origem: tuple[int, ...] = ()

    def __post_init__(self):
        validar_inteiro(self.id, "Identificador", 1)
        validar_inteiro(self.quantidade, "Quantidade", 1)

    @property
    def componentes_totais(self):
        return {
            componente: quantidade * self.quantidade
            for componente, quantidade
            in self.material.composicao.items()
        }

    def equivalente(self, outro):
        """Compara composição e estado, ignorando ID e quantidade."""
        if not isinstance(outro, Lote):
            return False

        return (
            self.material.componentes == outro.material.componentes
            and self.material.estado == outro.material.estado
        )

    def __eq__(self, outro):
        if not isinstance(outro, Lote):
            return NotImplemented

        return self.id == outro.id

    def __hash__(self):
        return hash(self.id)

    def __lt__(self, outro):
        if not isinstance(outro, Lote):
            return NotImplemented

        chave_a = (
            self.material.nome,
            self.material.estado,
            self.quantidade,
            self.id
        )

        chave_b = (
            outro.material.nome,
            outro.material.estado,
            outro.quantidade,
            outro.id
        )

        return chave_a < chave_b

    def __repr__(self):
        return (
            f"Lote#{self.id}: {self.quantidade} unidade(s) "
            f"de {self.material.nome}"
        )

    def representacao_tecnica(self):
        return (
            f"Lote(id={self.id}, "
            f"material={self.material.nome}, "
            f"quantidade={self.quantidade}, "
            f"origem={self.origem})"
        )


# ============================================================
# 4. REGRAS DE TRANSFORMAÇÃO
# ============================================================

@dataclass(frozen=True)
class Regra:
    nome: str
    entradas: tuple[tuple[str, int], ...]
    saidas: tuple[tuple[str, int], ...]
    energia: int
    temperatura_min: int
    temperatura_max: int
    reversivel: bool = False
    inversa: str | None = None

    def __post_init__(self):
        if not self.nome.strip():
            raise ErroDominio("A regra precisa ter um nome.")

        if not self.entradas or not self.saidas:
            raise ErroDominio(
                "Toda regra precisa ter entradas e saídas."
            )

        for nome, quantidade in self.entradas + self.saidas:
            if not nome.strip():
                raise ErroDominio("Nome de material inválido.")

            validar_inteiro(quantidade, "Quantidade da regra", 1)

        validar_inteiro(self.energia, "Energia", 0)

        if (
            type(self.temperatura_min) is not int
            or type(self.temperatura_max) is not int
            or self.temperatura_min > self.temperatura_max
        ):
            raise ErroDominio("Intervalo de temperatura inválido.")

        if self.reversivel and not self.inversa:
            raise ErroDominio(
                "Uma regra reversível precisa indicar sua regra inversa."
            )

    @property
    def mapa_entradas(self):
        return dict(self.entradas)

    @property
    def mapa_saidas(self):
        return dict(self.saidas)

    def temperatura_permitida(self, temperatura):
        return (
            self.temperatura_min
            <= temperatura
            <= self.temperatura_max
        )


# ============================================================
# 5. HISTÓRICO E AMBIENTE
# ============================================================

@dataclass(frozen=True)
class Ambiente:
    temperatura: int = 35
    energia: int = 30

    def __post_init__(self):
        if type(self.temperatura) is not int:
            raise ErroDominio("Temperatura deve ser inteira.")

        validar_inteiro(self.energia, "Energia disponível", 0)


@dataclass(frozen=True)
class RegistroOperacao:
    regra: str
    entradas: tuple[tuple[int, int], ...]
    saidas: tuple[int, ...]
    energia_gasta: int
    temperatura: int
    mensagem: str


# ============================================================
# 6. ESTOQUE
# ============================================================

class Estoque:
    """Gerencia lotes e suas quantidades."""

    def __init__(self, materiais):
        self.materiais = dict(materiais)
        self._lotes = {}
        self._proximo_id = 1

    def __iter__(self):
        return iter(tuple(self._lotes.values()))

    def __len__(self):
        return len(self._lotes)

    def __contains__(self, lote_id):
        return lote_id in self._lotes

    def __getitem__(self, lote_id):
        return self.obter(lote_id)

    def adicionar(self, nome_material, quantidade, origem=()):
        if nome_material not in self.materiais:
            raise ErroDominio(
                f"Material {nome_material} não cadastrado."
            )

        lote = Lote(
            self._proximo_id,
            self.materiais[nome_material],
            quantidade,
            tuple(origem)
        )

        self._lotes[lote.id] = lote
        self._proximo_id += 1

        return lote

    def obter(self, lote_id):
        if lote_id not in self._lotes:
            raise ErroDominio(
                f"Lote {lote_id} não existe ou já foi consumido."
            )

        return self._lotes[lote_id]

    def consumir(self, lote_id, quantidade):
        lote = self.obter(lote_id)

        validar_inteiro(quantidade, "Quantidade a consumir", 1)

        if quantidade > lote.quantidade:
            raise ErroDominio("Quantidade insuficiente no lote.")

        if quantidade == lote.quantidade:
            del self._lotes[lote_id]
        else:
            self._lotes[lote_id] = replace(
                lote,
                quantidade=lote.quantidade - quantidade
            )

    def quantidade_material(self, nome):
        return sum(
            lote.quantidade
            for lote in self._lotes.values()
            if lote.material.nome == nome
        )

    def totais_fundamentais(self):
        totais = {}

        for lote in self._lotes.values():
            for componente, quantidade in (
                lote.componentes_totais.items()
            ):
                totais[componente] = (
                    totais.get(componente, 0) + quantidade
                )

        return dict(sorted(totais.items()))

    def clonar(self):
        novo = Estoque(self.materiais)

        # Lotes e materiais são imutáveis.
        # O dicionário é novo, evitando compartilhamento mutável.
        novo._lotes = dict(self._lotes)
        novo._proximo_id = self._proximo_id

        return novo

    def dividir(self, lote_id, quantidade_primeira):
        lote = self.obter(lote_id)

        validar_inteiro(
            quantidade_primeira,
            "Quantidade da primeira parte",
            1
        )

        if quantidade_primeira >= lote.quantidade:
            raise ErroDominio(
                "A divisão precisa deixar duas partes positivas."
            )

        quantidade_segunda = lote.quantidade - quantidade_primeira

        self.consumir(lote_id, lote.quantidade)

        parte_a = self.adicionar(
            lote.material.nome,
            quantidade_primeira,
            origem=(lote_id,)
        )

        parte_b = self.adicionar(
            lote.material.nome,
            quantidade_segunda,
            origem=(lote_id,)
        )

        return parte_a, parte_b

    def combinar(self, selecoes, material_destino):
        """
        Combina quantidades selecionadas de lotes compatíveis.
        A composição fundamental total deve corresponder
        exatamente ao material de destino.
        """

        if material_destino not in self.materiais:
            raise ErroDominio("Material de destino não cadastrado.")

        if len(selecoes) < 2:
            raise ErroDominio("Selecione pelo menos dois lotes.")

        ids = [item[0] for item in selecoes]

        if len(ids) != len(set(ids)):
            raise ErroDominio("Um lote não pode ser repetido.")

        componentes = {}
        origens = []

        for lote_id, quantidade in selecoes:
            lote = self.obter(lote_id)
            validar_inteiro(quantidade, "Quantidade selecionada", 1)

            if quantidade > lote.quantidade:
                raise ErroDominio("Quantidade insuficiente.")

            origens.append(lote_id)

            for comp, valor in lote.material.composicao.items():
                componentes[comp] = (
                    componentes.get(comp, 0) + valor * quantidade
                )

        destino = self.materiais[material_destino]
        unidade = destino.total_fundamental
        total = sum(componentes.values())

        if total % unidade != 0:
            raise ErroDominio(
                "A combinação não produz uma quantidade inteira."
            )

        quantidade_resultante = total // unidade

        esperado = {
            comp: valor * quantidade_resultante
            for comp, valor in destino.composicao.items()
        }

        if componentes != esperado:
            raise ErroDominio(
                "Composição incompatível com o material de destino."
            )

        # Consumo somente depois de todas as validações.
        for lote_id, quantidade in selecoes:
            self.consumir(lote_id, quantidade)

        return self.adicionar(
            material_destino,
            quantidade_resultante,
            origem=origens
        )


# ============================================================
# 7. EXPERIMENTO
# ============================================================

class Experimento:
    def __init__(
        self,
        nome,
        materiais,
        regras,
        ambiente=None
    ):
        self.nome = nome
        self.materiais = dict(materiais)
        self.regras = dict(regras)
        self.ambiente = ambiente or Ambiente()
        self.estoque = Estoque(self.materiais)
        self.historico = []
        self.etapa_bloqueada = None

        self._validar_catalogo_regras()

    def _validar_catalogo_regras(self):
        for regra in self.regras.values():
            for nome in (
                list(regra.mapa_entradas)
                + list(regra.mapa_saidas)
            ):
                if nome not in self.materiais:
                    raise ErroDominio(
                        f"Regra {regra.nome} usa material inexistente: {nome}"
                    )

            entrada = self._componentes_da_regra(
                regra.mapa_entradas
            )

            saida = self._componentes_da_regra(
                regra.mapa_saidas
            )

            if entrada != saida:
                raise ErroDominio(
                    f"A regra {regra.nome} viola a conservação "
                    "dos componentes fundamentais."
                )

            if regra.reversivel:
                inversa = self.regras.get(regra.inversa)

                if inversa is None:
                    raise ErroDominio(
                        f"Regra inversa {regra.inversa} não encontrada."
                    )

                if inversa.inversa != regra.nome:
                    raise ErroDominio(
                        "As regras inversas precisam apontar uma para a outra."
                    )

    def _componentes_da_regra(self, quantidades):
        totais = {}

        for nome, quantidade in quantidades.items():
            for componente, valor in (
                self.materiais[nome].composicao.items()
            ):
                totais[componente] = (
                    totais.get(componente, 0) + valor * quantidade
                )

        return dict(sorted(totais.items()))

    def definir_ambiente(self, temperatura=None, energia=None):
        self.ambiente = Ambiente(
            self.ambiente.temperatura
            if temperatura is None else temperatura,
            self.ambiente.energia
            if energia is None else energia
        )

    def clonar(self, novo_nome):
        """Cria experimento independente a partir do estado atual."""

        novo = Experimento(
            novo_nome,
            self.materiais,
            self.regras,
            self.ambiente
        )

        novo.estoque = self.estoque.clonar()
        novo.historico = list(self.historico)
        novo.etapa_bloqueada = self.etapa_bloqueada

        return novo

    def _selecionar_entradas(self, regra):
        restantes = regra.mapa_entradas.copy()
        selecao = []

        for lote in sorted(self.estoque, key=lambda x: x.id):
            nome = lote.material.nome

            if nome not in restantes:
                continue

            disponivel = restantes[nome]

            if disponivel <= 0:
                continue

            usar = min(lote.quantidade, disponivel)

            selecao.append((lote.id, usar))
            restantes[nome] -= usar

        if any(qtd > 0 for qtd in restantes.values()):
            raise ErroDominio(
                "Estoque insuficiente para executar a transformação."
            )

        return selecao

    def elegiveis(self):
        resultado = []

        for nome, regra in self.regras.items():
            try:
                self._validar_condicoes(regra)
                self._selecionar_entradas(regra)
                resultado.append(nome)
            except ErroDominio:
                pass

        return tuple(resultado)

    def _validar_condicoes(self, regra):
        if not regra.temperatura_permitida(
            self.ambiente.temperatura
        ):
            raise ErroDominio(
                f"Temperatura fora do intervalo da regra {regra.nome}."
            )

        if self.ambiente.energia < regra.energia:
            raise ErroDominio(
                f"Energia insuficiente para a regra {regra.nome}."
            )

    def aplicar(self, nome_regra):
        if nome_regra not in self.regras:
            raise ErroDominio("Regra não encontrada.")

        regra = self.regras[nome_regra]

        # Todas as verificações ocorrem antes de alterar o estoque.
        self._validar_condicoes(regra)
        selecao = self._selecionar_entradas(regra)

        # Confere conservação novamente antes da execução.
        if (
            self._componentes_da_regra(regra.mapa_entradas)
            != self._componentes_da_regra(regra.mapa_saidas)
        ):
            raise ErroDominio("Regra viola a conservação.")

        # A partir daqui a operação já foi validada.
        for lote_id, quantidade in selecao:
            self.estoque.consumir(lote_id, quantidade)

        saidas = []

        for nome, quantidade in regra.saidas:
            lote = self.estoque.adicionar(
                nome,
                quantidade,
                origem=tuple(lid for lid, _ in selecao)
            )
            saidas.append(lote.id)

        self.ambiente = Ambiente(
            self.ambiente.temperatura,
            self.ambiente.energia - regra.energia
        )

        registro = RegistroOperacao(
            regra=nome_regra,
            entradas=tuple(selecao),
            saidas=tuple(saidas),
            energia_gasta=regra.energia,
            temperatura=self.ambiente.temperatura,
            mensagem="Transformação executada com sucesso."
        )

        self.historico.append(registro)

        return tuple(saidas)

    def inverter(self, nome_regra):
        if nome_regra not in self.regras:
            raise ErroDominio("Regra não encontrada.")

        regra = self.regras[nome_regra]

        if not regra.reversivel or not regra.inversa:
            raise ErroDominio(
                "Essa transformação é irreversível."
            )

        return self.aplicar(regra.inversa)

    def executar_sequencia(self, etapas):
        resultados = []

        self.etapa_bloqueada = None

        for numero, nome_regra in enumerate(etapas, start=1):
            try:
                saidas = self.aplicar(nome_regra)
                resultados.append((numero, nome_regra, saidas))

            except ErroDominio as erro:
                self.etapa_bloqueada = (numero, str(erro))
                break

        return resultados

    def resumo(self):
        print("\n" + "=" * 58)
        print(f"EXPERIMENTO: {self.nome}")
        print("=" * 58)

        print(
            f"Temperatura: {self.ambiente.temperatura} °C"
        )

        print(
            f"Energia disponível: {self.ambiente.energia}"
        )

        print("\nESTOQUE:")

        if not len(self.estoque):
            print("Nenhum lote disponível.")

        for lote in sorted(self.estoque, key=lambda x: x.id):
            print(
                f"ID {lote.id} | "
                f"{lote.material.nome} | "
                f"Quantidade: {lote.quantidade} | "
                f"Estado: {lote.material.estado}"
            )

        print(
            "\nComponentes fundamentais:",
            self.estoque.totais_fundamentais()
        )

        print("=" * 58)

    def mostrar_historico(self):
        print("\nHISTÓRICO DE OPERAÇÕES")

        if not self.historico:
            print("Nenhuma operação realizada.")
            return

        for numero, registro in enumerate(self.historico, start=1):
            print(f"\nOperação {numero}")
            print(f"Regra: {registro.regra}")
            print(f"Entradas: {registro.entradas}")
            print(f"Saídas: {registro.saidas}")
            print(f"Energia gasta: {registro.energia_gasta}")
            print(f"Temperatura: {registro.temperatura}")
            print(registro.mensagem)

        if self.etapa_bloqueada:
            etapa, motivo = self.etapa_bloqueada
            print(
                f"\nSequência interrompida na etapa {etapa}: {motivo}"
            )
# ============================================================
# 8. POLÍTICAS DE ESCOLHA DE ROTAS
# ============================================================

class MenorNumeroEtapas:
    """Prioriza a rota com menos transformações."""

    def __call__(self, energia, etapas, caminho):
        return (etapas, energia, caminho)


class MenorEnergia:
    """Prioriza a rota que consome menos energia."""

    def __call__(self, energia, etapas, caminho):
        return (energia, etapas, caminho)


class BuscadorRotas:
    def __init__(self, experimento):
        self.experimento = experimento

    def buscar(
        self,
        material_alvo,
        quantidade_alvo,
        limite_etapas,
        politica: Callable
    ):
        """
        Procura uma sequência sem modificar o experimento original.
        A política pode ser substituída por qualquer função chamável.
        """

        validar_inteiro(quantidade_alvo, "Quantidade desejada", 1)
        validar_inteiro(limite_etapas, "Limite de etapas", 0)

        if material_alvo not in self.experimento.materiais:
            raise ErroDominio("Material-alvo não cadastrado.")

        nomes = tuple(sorted(self.experimento.materiais))

        inicial = tuple(
            self.experimento.estoque.quantidade_material(nome)
            for nome in nomes
        )

        indice = {
            nome: posicao
            for posicao, nome in enumerate(nomes)
        }

        energia_inicial = self.experimento.ambiente.energia
        temperatura = self.experimento.ambiente.temperatura

        regras = tuple(
            sorted(
                self.experimento.regras.values(),
                key=lambda regra: regra.nome
            )
        )

        # Fila de prioridade: a política determina a prioridade.
        fila = []
        contador = 0

        heapq.heappush(
            fila,
            (
                politica(0, 0, ()),
                contador,
                inicial,
                0,
                0,
                ()
            )
        )

        # Guarda o menor gasto para cada estado e número de etapas.
        melhores = {
            (inicial, 0): 0
        }

        while fila:
            (
                prioridade,
                _,
                estado,
                energia_gasta,
                etapas,
                caminho
            ) = heapq.heappop(fila)

            quantidade_atual = estado[indice[material_alvo]]

            if quantidade_atual >= quantidade_alvo:
                return {
                    "encontrada": True,
                    "caminho": caminho,
                    "energia": energia_gasta,
                    "etapas": etapas,
                    "estoque_final": {
                        nome: estado[indice[nome]]
                        for nome in nomes
                    }
                }

            if etapas >= limite_etapas:
                continue

            for regra in regras:
                if not regra.temperatura_permitida(temperatura):
                    continue

                novo_gasto = energia_gasta + regra.energia

                if novo_gasto > energia_inicial:
                    continue

                novo_estado = list(estado)
                possivel = True

                for nome, quantidade in regra.entradas:
                    posicao = indice[nome]

                    if novo_estado[posicao] < quantidade:
                        possivel = False
                        break

                    novo_estado[posicao] -= quantidade

                if not possivel:
                    continue

                for nome, quantidade in regra.saidas:
                    novo_estado[indice[nome]] += quantidade

                novo_estado = tuple(novo_estado)
                novas_etapas = etapas + 1
                novo_caminho = caminho + (regra.nome,)

                chave = (novo_estado, novas_etapas)

                if (
                    chave in melhores
                    and melhores[chave] <= novo_gasto
                ):
                    continue

                melhores[chave] = novo_gasto

                contador += 1

                heapq.heappush(
                    fila,
                    (
                        politica(
                            novo_gasto,
                            novas_etapas,
                            novo_caminho
                        ),
                        contador,
                        novo_estado,
                        novo_gasto,
                        novas_etapas,
                        novo_caminho
                    )
                )

        return {
            "encontrada": False,
            "caminho": (),
            "energia": 0,
            "etapas": 0,
            "estoque_final": None
        }


# ============================================================
# 9. CATÁLOGO E CENÁRIO OBRIGATÓRIO
# ============================================================

def criar_materiais():
    return {
        "A": Material.criar(
            "A",
            {"X": 1},
            "base"
        ),

        "B": Material.criar(
            "B",
            {"Y": 1},
            "base"
        ),

        "C": Material.criar(
            "C",
            {"X": 1, "Y": 1},
            "compactado"
        ),

        "D": Material.criar(
            "D",
            {"X": 1, "Y": 1},
            "refinado"
        ),

        "E": Material.criar(
            "E",
            {"X": 1, "Y": 1},
            "estabilizado"
        )
    }


def criar_regras():
    return {
        "R1": Regra(
            "R1",
            (("A", 2), ("B", 2)),
            (("C", 2),),
            5,
            20,
            40,
            True,
            "R2"
        ),

        "R2": Regra(
            "R2",
            (("C", 2),),
            (("A", 2), ("B", 2)),
            3,
            20,
            40,
            True,
            "R1"
        ),

        "R3": Regra(
            "R3",
            (("C", 2),),
            (("D", 2),),
            7,
            30,
            60
        ),

        "R4": Regra(
            "R4",
            (("D", 2),),
            (("E", 2),),
            2,
            30,
            60
        ),

        "R5": Regra(
            "R5",
            (("C", 2),),
            (("E", 2),),
            12,
            30,
            60
        )
    }


def criar_experimento_padrao():
    materiais = criar_materiais()
    regras = criar_regras()

    experimento = Experimento(
        "Experimento Principal",
        materiais,
        regras,
        Ambiente(35, 30)
    )

    experimento.estoque.adicionar("A", 10)
    experimento.estoque.adicionar("B", 8)

    return experimento


def criar_experimento_personalizado():
    print("\nCRIAR NOVO EXPERIMENTO")

    try:
        temperatura = int(
            input("Temperatura inicial: ")
        )

        energia = int(
            input("Energia disponível: ")
        )

        quantidades = {}

        for material in ("A", "B", "C", "D", "E"):
            quantidade = int(
                input(f"Quantidade inicial de {material}: ")
            )

            validar_inteiro(
                quantidade,
                f"Quantidade de {material}",
                0
            )

            quantidades[material] = quantidade

        experimento = Experimento(
            "Experimento Personalizado",
            criar_materiais(),
            criar_regras(),
            Ambiente(temperatura, energia)
        )

        for material, quantidade in quantidades.items():
            if quantidade > 0:
                experimento.estoque.adicionar(
                    material,
                    quantidade
                )

        print("\nExperimento criado com sucesso!")
        return experimento

    except (ValueError, ErroDominio) as erro:
        print(f"\nNão foi possível criar o experimento: {erro}")
        return None


# ============================================================
# 10. DEMONSTRAÇÃO DO CENÁRIO DO PROFESSOR
# ============================================================

def demonstrar_cenario():
    original = criar_experimento_padrao()

    print("\nCENÁRIO OBRIGATÓRIO")
    print("Estoque inicial: A=10, B=8")
    print("Energia inicial: 30")
    print("Temperatura: 35 °C")

    print("\nExecutando R1 três vezes...")

    for numero in range(1, 4):
        original.aplicar("R1")
        print(f"R1 executada {numero} vez(es).")

    print("\nRESULTADO APÓS TRÊS EXECUÇÕES DE R1")
    original.resumo()

    print("\nRESULTADOS ESPERADOS:")
    print("A = 4")
    print("B = 2")
    print("C = 6")
    print("Energia = 15")
    print("Componentes fundamentais = X: 10, Y: 8")

    # Experimento derivado 1: aplicação de R2.
    experimento_r2 = original.clonar("Experimento com R2")
    experimento_r2.aplicar("R2")

    # Experimento derivado 2: aplicação de R3.
    experimento_r3 = original.clonar("Experimento com R3")
    experimento_r3.aplicar("R3")

    print("\nEXPERIMENTO DERIVADO 1: R2")
    experimento_r2.resumo()

    print("\nEXPERIMENTO DERIVADO 2: R3")
    experimento_r3.resumo()

    print("\nEXPERIMENTO ORIGINAL PRESERVADO")
    original.resumo()

    # Comparação de caminhos.
    buscador = BuscadorRotas(original)

    rota_etapas = buscador.buscar(
        "E",
        2,
        2,
        MenorNumeroEtapas()
    )

    rota_energia = buscador.buscar(
        "E",
        2,
        2,
        MenorEnergia()
    )

    print("\nCOMPARAÇÃO DE ROTAS PARA PRODUZIR 2 UNIDADES DE E")

    print("\nPOLÍTICA: MENOR NÚMERO DE TRANSFORMAÇÕES")

    if rota_etapas["encontrada"]:
        print("Sequência:", " -> ".join(rota_etapas["caminho"]))
        print("Etapas:", rota_etapas["etapas"])
        print("Energia:", rota_etapas["energia"])

    print("\nPOLÍTICA: MENOR CONSUMO DE ENERGIA")

    if rota_energia["encontrada"]:
        print("Sequência:", " -> ".join(rota_energia["caminho"]))
        print("Etapas:", rota_energia["etapas"])
        print("Energia:", rota_energia["energia"])

    print("\nA demonstração foi concluída.")


# ============================================================
# 11. TESTES AUTOMATIZADOS
# ============================================================

class TestesMotorMateriais(unittest.TestCase):

    def setUp(self):
        self.exp = criar_experimento_padrao()

    def preparar_tres_r1(self):
        for _ in range(3):
            self.exp.aplicar("R1")

    def test_01_estoque_inicial(self):
        self.assertEqual(
            self.exp.estoque.quantidade_material("A"), 10
        )
        self.assertEqual(
            self.exp.estoque.quantidade_material("B"), 8
        )

    def test_02_conservacao_inicial(self):
        self.assertEqual(
            self.exp.estoque.totais_fundamentais(),
            {"X": 10, "Y": 8}
        )

    def test_03_resultado_tres_r1(self):
        self.preparar_tres_r1()

        self.assertEqual(
            self.exp.estoque.quantidade_material("A"), 4
        )
        self.assertEqual(
            self.exp.estoque.quantidade_material("B"), 2
        )
        self.assertEqual(
            self.exp.estoque.quantidade_material("C"), 6
        )
        self.assertEqual(self.exp.ambiente.energia, 15)

    def test_04_conservacao_apos_r1(self):
        self.preparar_tres_r1()

        self.assertEqual(
            self.exp.estoque.totais_fundamentais(),
            {"X": 10, "Y": 8}
        )

    def test_05_experimento_derivado_r2(self):
        self.preparar_tres_r1()

        derivado = self.exp.clonar("Derivado R2")
        derivado.aplicar("R2")

        self.assertEqual(
            derivado.estoque.quantidade_material("A"), 6
        )
        self.assertEqual(
            derivado.estoque.quantidade_material("B"), 4
        )
        self.assertEqual(
            derivado.estoque.quantidade_material("C"), 4
        )
        self.assertEqual(derivado.ambiente.energia, 12)

    def test_06_experimento_derivado_r3(self):
        self.preparar_tres_r1()

        derivado = self.exp.clonar("Derivado R3")
        derivado.aplicar("R3")

        self.assertEqual(
            derivado.estoque.quantidade_material("D"), 2
        )
        self.assertEqual(derivado.ambiente.energia, 8)

    def test_07_isolamento_de_experimentos(self):
        self.preparar_tres_r1()

        derivado = self.exp.clonar("Cópia")

        derivado.aplicar("R2")

        self.assertEqual(
            self.exp.estoque.quantidade_material("C"), 6
        )

        self.assertEqual(
            derivado.estoque.quantidade_material("C"), 4
        )

    def test_08_temperatura_fora_do_intervalo(self):
        self.exp.definir_ambiente(temperatura=19)

        estoque_antes = self.exp.estoque.totais_fundamentais()
        energia_antes = self.exp.ambiente.energia

        with self.assertRaises(ErroDominio):
            self.exp.aplicar("R1")

        self.assertEqual(
            estoque_antes,
            self.exp.estoque.totais_fundamentais()
        )

        self.assertEqual(
            energia_antes,
            self.exp.ambiente.energia
        )

    def test_09_limites_de_temperatura(self):
        self.exp.definir_ambiente(temperatura=20)
        self.assertIn("R1", self.exp.elegiveis())

        self.exp.definir_ambiente(temperatura=40)
        self.assertIn("R1", self.exp.elegiveis())

    def test_10_energia_insuficiente(self):
        self.exp.definir_ambiente(energia=4)

        estoque_antes = self.exp.estoque.totais_fundamentais()

        with self.assertRaises(ErroDominio):
            self.exp.aplicar("R1")

        self.assertEqual(
            estoque_antes,
            self.exp.estoque.totais_fundamentais()
        )

        self.assertEqual(self.exp.ambiente.energia, 4)

    def test_11_entrada_insuficiente(self):
        exp = Experimento(
            "Teste de estoque insuficiente",
            criar_materiais(),
            criar_regras(),
            Ambiente(35, 30)
        )

        exp.estoque.adicionar("A", 1)
        exp.estoque.adicionar("B", 1)

        antes = exp.estoque.totais_fundamentais()

        with self.assertRaises(ErroDominio):
            exp.aplicar("R1")

        self.assertEqual(antes, exp.estoque.totais_fundamentais())
        self.assertEqual(exp.ambiente.energia, 30)

    def test_12_regra_que_viola_conservacao(self):
        materiais = criar_materiais()

        regra_invalida = Regra(
            "INVALIDA",
            (("A", 1),),
            (("B", 1),),
            1,
            0,
            100
        )

        with self.assertRaises(ErroDominio):
            Experimento(
                "Teste",
                materiais,
                {"INVALIDA": regra_invalida}
            )

    def test_13_divisao_invalida(self):
        lote = self.exp.estoque.adicionar("A", 2)
        antes = self.exp.estoque.quantidade_material("A")

        with self.assertRaises(ErroDominio):
            self.exp.estoque.dividir(lote.id, 2)

        self.assertEqual(
            self.exp.estoque.quantidade_material("A"),
            antes
        )

    def test_14_lote_totalmente_consumido(self):
        lote = self.exp.estoque.adicionar("A", 1)

        self.exp.estoque.consumir(lote.id, 1)

        with self.assertRaises(ErroDominio):
            self.exp.estoque.obter(lote.id)

    def test_15_regra_irreversivel(self):
        self.preparar_tres_r1()
        self.exp.aplicar("R3")

        historico_antes = tuple(self.exp.historico)
        estoque_antes = self.exp.estoque.totais_fundamentais()

        with self.assertRaises(ErroDominio):
            self.exp.inverter("R3")

        self.assertEqual(
            tuple(self.exp.historico),
            historico_antes
        )

        self.assertEqual(
            self.exp.estoque.totais_fundamentais(),
            estoque_antes
        )

    def test_16_equivalencia_sem_identidade(self):
        material = criar_materiais()["A"]

        lote_a = Lote(100, material, 2)
        lote_b = Lote(101, material, 7)

        self.assertNotEqual(lote_a, lote_b)
        self.assertTrue(lote_a.equivalente(lote_b))

    def test_17_rota_menor_numero_etapas(self):
        self.preparar_tres_r1()

        buscador = BuscadorRotas(self.exp)

        resultado = buscador.buscar(
            "E",
            2,
            2,
            MenorNumeroEtapas()
        )

        self.assertTrue(resultado["encontrada"])
        self.assertEqual(resultado["caminho"], ("R5",))
        self.assertEqual(resultado["energia"], 12)

    def test_18_rota_menor_energia(self):
        self.preparar_tres_r1()

        buscador = BuscadorRotas(self.exp)

        resultado = buscador.buscar(
            "E",
            2,
            2,
            MenorEnergia()
        )

        self.assertTrue(resultado["encontrada"])
        self.assertEqual(
            resultado["caminho"],
            ("R3", "R4")
        )
        self.assertEqual(resultado["energia"], 9)

    def test_19_rota_inalcancavel(self):
        self.preparar_tres_r1()

        antes = self.exp.estoque.totais_fundamentais()
        energia_antes = self.exp.ambiente.energia

        buscador = BuscadorRotas(self.exp)

        resultado = buscador.buscar(
            "E",
            2,
            0,
            MenorEnergia()
        )

        self.assertFalse(resultado["encontrada"])

        self.assertEqual(
            antes,
            self.exp.estoque.totais_fundamentais()
        )

        self.assertEqual(
            energia_antes,
            self.exp.ambiente.energia
        )

    def test_20_divisao_preserva_quantidade(self):
        lote = self.exp.estoque.adicionar("A", 5)

        parte_a, parte_b = self.exp.estoque.dividir(
            lote.id,
            2
        )

        self.assertEqual(parte_a.quantidade, 2)
        self.assertEqual(parte_b.quantidade, 3)

    def test_21_sequencia_interrompida(self):
        self.preparar_tres_r1()

        resultado = self.exp.executar_sequencia(
            ["R3", "R3", "R3", "R3"]
        )

        self.assertEqual(len(resultado), 2)
        self.assertIsNotNone(self.exp.etapa_bloqueada)
        self.assertEqual(
    self.exp.etapa_bloqueada,
    (3, "Energia insuficiente para a regra R3.")
)

    def test_22_protocolos_da_colecao(self):
        colecao = self.exp.estoque

        self.assertTrue(len(colecao) > 0)
        self.assertTrue(1 in colecao)
        self.assertEqual(colecao[1].id, 1)

    def test_23_combinacao_incompativel(self):
        lote_a = self.exp.estoque.adicionar("A", 1)
        lote_b = self.exp.estoque.adicionar("B", 1)

        antes = self.exp.estoque.totais_fundamentais()

        with self.assertRaises(ErroDominio):
            self.exp.estoque.combinar(
                [
                    (lote_a.id, 1),
                    (lote_b.id, 1)
                ],
                "A"
            )

        self.assertEqual(
            antes,
            self.exp.estoque.totais_fundamentais()
        )

    def test_24_historico_preservado_na_copia(self):
        self.preparar_tres_r1()

        derivado = self.exp.clonar("Cópia histórica")

        self.assertEqual(
            len(derivado.historico),
            len(self.exp.historico)
        )

        derivado.aplicar("R2")

        self.assertEqual(len(self.exp.historico), 3)
        self.assertEqual(len(derivado.historico), 4)


def executar_testes():
    print("\nEXECUTANDO TESTES AUTOMATIZADOS...\n")

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        TestesMotorMateriais
    )

    resultado = unittest.TextTestRunner(
        verbosity=2
    ).run(suite)

    if resultado.wasSuccessful():
        print("\nTodos os testes foram aprovados!")
    else:
        print("\nAlguns testes falharam.")

    return resultado.wasSuccessful()


# ============================================================
# 12. INTERFACE DE LINHA DE COMANDO
# ============================================================

def mostrar_menu():
    print("\n" + "=" * 58)
    print(" MOTOR DE TRANSFORMAÇÕES E COMPOSIÇÕES DE MATERIAIS")
    print("=" * 58)

    print("1  - Visualizar estoque e ambiente")
    print("2  - Aplicar uma transformação")
    print("3  - Alterar temperatura ou energia")
    print("4  - Dividir um lote")
    print("5  - Combinar lotes")
    print("6  - Consultar transformações elegíveis")
    print("7  - Criar experimento derivado")
    print("8  - Comparar rotas para um material-alvo")
    print("9  - Consultar histórico")
    print("10 - Executar sequência de transformações")
    print("11 - Executar demonstração obrigatória")
    print("12 - Executar testes automatizados")
    print("13 - Criar cenário personalizado")
    print("0  - Sair")

    print("=" * 58)


def interface():
    experimento = criar_experimento_padrao()
    experimentos = [experimento]

    while True:
        mostrar_menu()

        opcao = input("\nEscolha uma opção: ").strip()

        try:
            if opcao == "0":
                print("\nEncerrando o motor de transformações.")
                break

            elif opcao == "1":
                experimento.resumo()

            elif opcao == "2":
                print("\nRegras disponíveis:")

                for nome, regra in experimento.regras.items():
                    print(
                        f"{nome}: "
                        f"{dict(regra.mapa_entradas)} -> "
                        f"{dict(regra.mapa_saidas)} | "
                        f"Energia: {regra.energia} | "
                        f"Temperatura: "
                        f"{regra.temperatura_min} a "
                        f"{regra.temperatura_max} °C"
                    )

                nome = input(
                    "\nDigite a regra que deseja aplicar: "
                ).strip().upper()

                saidas = experimento.aplicar(nome)

                print("\nTransformação realizada!")
                print("IDs dos lotes produzidos:", saidas)

            elif opcao == "3":
                print("\nAMBIENTE ATUAL")
                print(
                    "Temperatura:",
                    experimento.ambiente.temperatura
                )
                print(
                    "Energia:",
                    experimento.ambiente.energia
                )

                temperatura = input(
                    "Nova temperatura (Enter para manter): "
                ).strip()

                energia = input(
                    "Nova energia (Enter para manter): "
                ).strip()

                experimento.definir_ambiente(
                    temperatura=(
                        int(temperatura)
                        if temperatura else None
                    ),
                    energia=(
                        int(energia)
                        if energia else None
                    )
                )

                print("Ambiente atualizado.")

            elif opcao == "4":
                experimento.resumo()

                lote_id = int(
                    input("\nID do lote que deseja dividir: ")
                )

                quantidade = int(
                    input("Quantidade da primeira parte: ")
                )

                parte_a, parte_b = experimento.estoque.dividir(
                    lote_id,
                    quantidade
                )

                print("\nDivisão realizada!")
                print(parte_a)
                print(parte_b)

            elif opcao == "5":
                experimento.resumo()

                quantidade_selecoes = int(
                    input("Quantos lotes deseja combinar? ")
                )

                if quantidade_selecoes < 2:
                    raise ErroDominio(
                        "Selecione pelo menos dois lotes."
                    )

                selecoes = []

                for numero in range(1, quantidade_selecoes + 1):
                    print(f"\nLote {numero}")

                    lote_id = int(
                        input("ID: ")
                    )

                    quantidade = int(
                        input("Quantidade a utilizar: ")
                    )

                    selecoes.append((lote_id, quantidade))

                destino = input(
                    "Material resultante (A, B, C, D ou E): "
                ).strip().upper()

                novo_lote = experimento.estoque.combinar(
                    selecoes,
                    destino
                )

                print("\nCombinação realizada!")
                print(novo_lote)

            elif opcao == "6":
                elegiveis = experimento.elegiveis()

                print("\nTRANSFORMAÇÕES ELEGÍVEIS")

                if elegiveis:
                    for nome in elegiveis:
                        print("-", nome)
                else:
                    print(
                        "Nenhuma transformação pode ser executada "
                        "nas condições atuais."
                    )

            elif opcao == "7":
                nome = input(
                    "Nome do novo experimento: "
                ).strip()

                if not nome:
                    raise ErroDominio(
                        "O experimento precisa ter um nome."
                    )

                novo = experimento.clonar(nome)

                experimentos.append(novo)
                experimento = novo

                print(
                    "\nExperimento derivado criado e selecionado."
                )

            elif opcao == "8":
                material = input(
                    "Material que deseja produzir: "
                ).strip().upper()

                quantidade = int(
                    input("Quantidade desejada: ")
                )

                limite = int(
                    input("Número máximo de transformações: ")
                )

                buscador = BuscadorRotas(experimento)

                print("\n1 - Menor número de etapas")
                print("2 - Menor consumo de energia")

                politica_escolhida = input(
                    "Escolha a política: "
                ).strip()

                if politica_escolhida == "1":
                    politica = MenorNumeroEtapas()

                elif politica_escolhida == "2":
                    politica = MenorEnergia()

                else:
                    raise ErroDominio("Política inválida.")

                resultado = buscador.buscar(
                    material,
                    quantidade,
                    limite,
                    politica
                )

                if resultado["encontrada"]:
                    print("\nROTA ENCONTRADA")

                    print(
                        "Sequência:",
                        " -> ".join(resultado["caminho"])
                    )

                    print(
                        "Quantidade de etapas:",
                        resultado["etapas"]
                    )

                    print(
                        "Energia necessária:",
                        resultado["energia"]
                    )

                    print(
                        "Estoque final previsto:",
                        resultado["estoque_final"]
                    )

                    print(
                        "\nA busca não alterou o experimento."
                    )

                else:
                    print(
                        "\nNão existe rota possível dentro "
                        "do limite informado."
                    )

            elif opcao == "9":
                experimento.mostrar_historico()

            elif opcao == "10":
                print(
                    "\nDigite as regras na ordem desejada."
                )

                entrada = input(
                    "Exemplo: R1,R1,R3,R4: "
                ).strip().upper()

                etapas = [
                    item.strip()
                    for item in entrada.split(",")
                    if item.strip()
                ]

                resultados = experimento.executar_sequencia(
                    etapas
                )

                print("\nRESULTADO DA SEQUÊNCIA")

                for numero, regra, saidas in resultados:
                    print(
                        f"Etapa {numero}: {regra} executada. "
                        f"Saídas: {saidas}"
                    )

                if experimento.etapa_bloqueada:
                    etapa, motivo = experimento.etapa_bloqueada

                    print(
                        f"\nSequência interrompida na etapa {etapa}."
                    )

                    print("Motivo:", motivo)

                else:
                    print("\nSequência concluída.")

            elif opcao == "11":
                demonstrar_cenario()

            elif opcao == "12":
                executar_testes()

            elif opcao == "13":
                novo = criar_experimento_personalizado()

                if novo is not None:
                    experimentos.append(novo)
                    experimento = novo

            else:
                print("Opção inválida. Escolha uma opção do menu.")

        except ValueError:
            print(
                "\nEntrada inválida. Digite números onde forem solicitados."
            )

        except ErroDominio as erro:
            print(f"\nOperação não realizada: {erro}")

        except KeyboardInterrupt:
            print("\nOperação interrompida pelo usuário.")

        input("\nPressione Enter para voltar ao menu...")


# ============================================================
# 13. EXECUÇÃO DO PROGRAMA
# ============================================================

if __name__ == "__main__":
    interface()