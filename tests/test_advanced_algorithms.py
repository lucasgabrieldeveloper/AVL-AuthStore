"""
Testes unitários para os Algoritmos Avançados e Telemetria da Árvore AVL:
1. Range Query (Busca por Intervalo) O(log n + k)
2. Order-Statistics (Select k-ésimo e Rank) O(log n)
3. Navegação Sucessor e Antecessor In-Order O(log n)
4. Telemetria e Microbenchmark
"""

import pytest
from avl_authstore.models import ClientePayload
from avl_authstore.avl_tree import AVLTree
from services.user_service import UserDictionaryService


def payload(chave: str) -> ClientePayload:
    return ClientePayload(
        nome=f"Cliente {chave}",
        email=f"c{chave}@authstore.io",
        senha_hash="hash_teste",
    )


class TestAlgoritmosAvancadosAVL:

    @pytest.fixture
    def arvore_populada(self) -> AVLTree:
        arvore = AVLTree()
        # Inserção desordenada que formará uma árvore balanceada
        cpfs = ["50", "20", "70", "10", "30", "60", "80", "25", "35"]
        for c in cpfs:
            arvore.inserir(c, payload(c))
        return arvore

    def test_range_query_busca_por_intervalo(self, arvore_populada: AVLTree):
        """Valida que buscar_intervalo retorna apenas os CPFs dentro da faixa em ordem crescente."""
        # Faixa de 25 a 70
        resultado = arvore_populada.buscar_intervalo("25", "70")
        cpfs = [cpf for cpf, _ in resultado]
        assert cpfs == ["25", "30", "35", "50", "60", "70"]

        # Faixa restrita a um único elemento
        res_unico = arvore_populada.buscar_intervalo("30", "30")
        assert [cpf for cpf, _ in res_unico] == ["30"]

        # Faixa sem nenhum elemento
        res_vazio = arvore_populada.buscar_intervalo("40", "49")
        assert len(res_vazio) == 0

        # Inversão de limites (deve tratar graciosamente)
        res_invertido = arvore_populada.buscar_intervalo("70", "25")
        assert [cpf for cpf, _ in res_invertido] == ["25", "30", "35", "50", "60", "70"]

    def test_order_statistics_select_k_esimo(self, arvore_populada: AVLTree):
        """Valida que obter_k_esimo(k) retorna o k-ésimo menor elemento em O(log n)."""
        todos_ordenados = ["10", "20", "25", "30", "35", "50", "60", "70", "80"]

        for idx, cpf_esperado in enumerate(todos_ordenados, start=1):
            par = arvore_populada.obter_k_esimo(idx)
            assert par is not None
            assert par[0] == cpf_esperado

        # Limites inválidos
        assert arvore_populada.obter_k_esimo(0) is None
        assert arvore_populada.obter_k_esimo(len(todos_ordenados) + 1) is None

    def test_order_statistics_rank(self, arvore_populada: AVLTree):
        """Valida que obter_rank(cpf) retorna a posição ordinal exata de 1 a N."""
        todos_ordenados = ["10", "20", "25", "30", "35", "50", "60", "70", "80"]

        for idx, cpf in enumerate(todos_ordenados, start=1):
            rank = arvore_populada.obter_rank(cpf)
            assert rank == idx

        # Chave inexistente deve retornar None
        assert arvore_populada.obter_rank("999") is None

    def test_sucessor_e_antecessor(self, arvore_populada: AVLTree):
        """Valida a navegação imediata in-order O(log n)."""
        todos_ordenados = ["10", "20", "25", "30", "35", "50", "60", "70", "80"]

        for i in range(len(todos_ordenados) - 1):
            atual = todos_ordenados[i]
            esperado_sucessor = todos_ordenados[i + 1]
            sucessor = arvore_populada.obter_sucessor(atual)
            assert sucessor is not None
            assert sucessor[0] == esperado_sucessor

        # Maior elemento não tem sucessor
        assert arvore_populada.obter_sucessor("80") is None

        for i in range(1, len(todos_ordenados)):
            atual = todos_ordenados[i]
            esperado_antecessor = todos_ordenados[i - 1]
            antecessor = arvore_populada.obter_antecessor(atual)
            assert antecessor is not None
            assert antecessor[0] == esperado_antecessor

        # Menor elemento não tem antecessor
        assert arvore_populada.obter_antecessor("10") is None

    def test_telemetria_e_microbenchmark_service(self):
        """Valida que executar_benchmark gera estatísticas comparativas válidas."""
        servico = UserDictionaryService()
        bench = servico.executar_benchmark(qtd_elementos=500)

        assert bench["total_elementos"] == 500
        assert bench["comparacoes_media_avl"] < bench["comparacoes_media_linear"]
        assert bench["speedup_comparacoes"] > 1.0
        assert bench["memoria_pico_kb"] > 0
