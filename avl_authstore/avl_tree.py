"""
Garante que todas as operações de busca, inserção e remoção ocorram em tempo O(log n)
no pior caso, mantendo a invariante de que para todo nó v, |FB(v)| <= 1.

Convenção adotada rigorosamente:
    FB(nó) = altura(esquerda) - altura(direita)

Regras de Rotação:
    - FB > 1 e filho_esquerdo.FB >= 0: Rotação Simples à Direita (LL)
    - FB < -1 e filho_direito.FB <= 0: Rotação Simples à Esquerda (RR)
    - FB > 1 e filho_esquerdo.FB < 0: Rotação Dupla à Direita (LR) -> RR no filho esquerdo, depois LL no nó
    - FB < -1 e filho_direito.FB > 0: Rotação Dupla à Esquerda (RL) -> LL no filho direito, depois RR no nó
"""

from typing import Optional, List, Tuple
from .models import AVLNode, ClientePayload


class CPFDuplicadoError(Exception):
    """Exceção lançada ao tentar inserir um CPF que já existe na árvore."""
    pass


class CPFNotFoundError(Exception):
    """Exceção lançada ao tentar buscar, atualizar ou remover um CPF inexistente."""
    pass


class AVLTree:
    """
    Árvore AVL (Adelson-Velsky e Landis) implementada manualmente como Dicionário.
    """

    def __init__(self) -> None:
        """
        Inicializa um dicionário AVL vazio.
        """
        self.raiz: Optional[AVLNode] = None
        self.total_nodes: int = 0

    # Métodos Auxiliares de Altura, Tamanho e Fator de Balanceamento (FB)

    def _altura(self, no: Optional[AVLNode]) -> int:
        """
        Etapa: Retorna a altura de um nó específico de forma segura.
        - Se o nó for nulo, a altura é considerada 0.
        - Se o nó existir, retorna seu atributo de altura previamente calculado.
        Complexidade: O(1).
        """
        if no is None:
            return 0
        return no.altura

    def _tamanho(self, no: Optional[AVLNode]) -> int:
        """
        Retorna o tamanho da subárvore do nó (Order-Statistic Tree).
        - Se o nó for nulo, o tamanho é 0.
        - Se o nó existir, retorna no.tamanho.
        Complexidade: O(1).
        """
        if no is None:
            return 0
        return no.tamanho

    def _atualizar_altura(self, no: AVLNode) -> None:
        """
        Etapa: Recalcula a altura e o tamanho de subárvore de um nó não-nulo a partir de seus filhos diretos.
        Fórmulas:
            altura(nó) = 1 + max(altura(esquerda), altura(direita))
            tamanho(nó) = 1 + tamanho(esquerda) + tamanho(direita)
        Complexidade: O(1).
        """
        altura_esq = self._altura(no.esquerda)
        altura_dir = self._altura(no.direita)
        no.altura = 1 + max(altura_esq, altura_dir)
        no.tamanho = 1 + self._tamanho(no.esquerda) + self._tamanho(no.direita)

    def obter_fb(self, no: Optional[AVLNode]) -> int:
        """
        Etapa: Calcula o Fator de Balanceamento (FB) de um nó.
        Convenção unificada adotada:
            FB = altura(subárvore esquerda) - altura(subárvore direita)
        Complexidade: O(1).
        """
        if no is None:
            return 0
        return self._altura(no.esquerda) - self._altura(no.direita)

    # Métodos de Rotação Manual

    def rotacaoLL(self, no: AVLNode) -> AVLNode:
        r"""
        Rotação Simples à Direita (Caso Left-Left / LL).
        Aplicada quando o nó está desbalanceado para a esquerda (FB > 1) e a inserção
        ou o desequilíbrio ocorreu na subárvore esquerda do filho esquerdo (FB_filho >= 0).
        """
        # Passo 1: Salva referência para a nova raiz
        nova_raiz = no.esquerda
        assert nova_raiz is not None, "rotacaoLL chamada em nó com filho esquerdo nulo"

        # Passo 2: Salva a subárvore que será reposicionada
        subarvore_t2 = nova_raiz.direita

        # Passo 3 e 4: Reorganiza os ponteiros
        nova_raiz.direita = no
        no.esquerda = subarvore_t2

        # Passo 5: Recalcula altura do nó antigo primeiro (filho agora)
        self._atualizar_altura(no)

        # Passo 6: Recalcula altura da nova raiz em seguida
        self._atualizar_altura(nova_raiz)

        # Passo 7: Retorna a nova raiz balanceada
        return nova_raiz

    def rotacaoRR(self, no: AVLNode) -> AVLNode:
        r"""
        Rotação Simples à Esquerda (Caso Right-Right / RR).
        Aplicada quando o nó está desbalanceado para a direita (FB < -1) e a inserção
        ou o desequilíbrio ocorreu na subárvore direita do filho direito (FB_filho <= 0).
        """
        # Passo 1: Salva referência para a nova raiz
        nova_raiz = no.direita
        assert nova_raiz is not None, "rotacaoRR chamada em nó com filho direito nulo"

        # Passo 2: Salva a subárvore que será reposicionada
        subarvore_t2 = nova_raiz.esquerda

        # Passo 3 e 4: Reorganiza os ponteiros
        nova_raiz.esquerda = no
        no.direita = subarvore_t2

        # Passo 5: Recalcula altura do nó antigo primeiro (filho agora)
        self._atualizar_altura(no)

        # Passo 6: Recalcula altura da nova raiz em seguida
        self._atualizar_altura(nova_raiz)

        # Passo 7: Retorna a nova raiz balanceada
        return nova_raiz

    def rotacaoLR(self, no: AVLNode) -> AVLNode:
        """
        Rotação Dupla à Direita (Caso Left-Right / LR).
        Aplicada quando o nó está pesado à esquerda (FB > 1), porém seu filho esquerdo
        está pesado à direita (FB < 0) em formato de 'joelho' ou 'ziguezague'.
        """
        assert no.esquerda is not None, "rotacaoLR chamada em nó com filho esquerdo nulo"
        # Passo 1 e 2: Rotação simples à esquerda no filho esquerdo
        no.esquerda = self.rotacaoRR(no.esquerda)

        # Passo 3 e 4: Rotação simples à direita no nó desbalanceado
        return self.rotacaoLL(no)

    def rotacaoRL(self, no: AVLNode) -> AVLNode:
        """
        Rotação Dupla à Esquerda (Caso Right-Left / RL).
        Aplicada quando o nó está pesado à direita (FB < -1), porém seu filho direito
        está pesado à esquerda (FB > 0) em formato de 'joelho' ou 'ziguezague'.
        """
        assert no.direita is not None, "rotacaoRL chamada em nó com filho direito nulo"
        # Passo 1 e 2: Rotação simples à direita no filho direito
        no.direita = self.rotacaoLL(no.direita)

        # Passo 3 e 4: Rotação simples à esquerda no nó desbalanceado
        return self.rotacaoRR(no)

    def balancear(self, no: AVLNode) -> AVLNode:
        """
        Método Geral de Rebalanceamento AVL.
        Avalia a invariante de balanceamento (|FB| <= 1). Caso violada, escolhe
        e executa a rotação exata requerida, retornando a nova subárvore balanceada.
        """
        # Passo 1: Atualiza a altura do nó
        self._atualizar_altura(no)

        # Passo 2: Obtém o fator de balanceamento
        fb = self.obter_fb(no)

        # Passo 3: Caso desbalanceado à esquerda
        if fb > 1:
            fb_filho_esq = self.obter_fb(no.esquerda)
            if fb_filho_esq >= 0:
                # Caso LL: Rotação Simples à Direita
                return self.rotacaoLL(no)
            else:
                # Caso LR: Rotação Dupla à Direita
                return self.rotacaoLR(no)

        # Passo 4: Caso desbalanceado à direita
        if fb < -1:
            fb_filho_dir = self.obter_fb(no.direita)
            if fb_filho_dir <= 0:
                # Caso RR: Rotação Simples à Esquerda
                return self.rotacaoRR(no)
            else:
                # Caso RL: Rotação Dupla à Esquerda
                return self.rotacaoRL(no)

        # Passo 5: Já equilibrado
        return no

    # =========================================================================
    # 3. Operações Core: Inserção e Busca (Recursivas, O(log n))
    # =========================================================================

    def inserir(self, cpf: str, payload: ClientePayload) -> None:
        """
        Insere um novo cliente na árvore AVL.
        Garante que a chave (CPF) seja única e mantém a árvore estritamente balanceada.

        Complexidade de Tempo: O(log n) no pior caso.
        """
        # A inserção recursiva atualiza a raiz da árvore e incrementa a contagem de nós
        self.raiz = self._inserir_recursivo(self.raiz, cpf, payload)

    def _inserir_recursivo(
        self, no: Optional[AVLNode], cpf: str, payload: ClientePayload
    ) -> AVLNode:
        """
        Passo a passo da inserção recursiva AVL:
        1. Caso Base: Nó nulo encontrado. Cria um novo nó folha com altura 1,
           incrementa o contador de nós e retorna o novo nó.
        2. Navegação BST:
           - Se cpf < no.cpf: desce pela subárvore esquerda.
           - Se cpf > no.cpf: desce pela subárvore direita.
           - Se cpf == no.cpf: detecta chave duplicada e lança CPFDuplicadoError.
        3. Ao desempilhar a recursão (subindo até a raiz):
           - Chama balancear(no), que recalcula a altura e aplica rotações se |FB| > 1.
        4. Retorna a subárvore rebalanceada para o nó pai.
        """
        # Etapa 1: Ponto de inserção da nova folha
        if no is None:
            self.total_nodes += 1
            return AVLNode(cpf=cpf, payload=payload)

        # Etapa 2: Navegação comparativa BST
        if cpf < no.cpf:
            no.esquerda = self._inserir_recursivo(no.esquerda, cpf, payload)
        elif cpf > no.cpf:
            no.direita = self._inserir_recursivo(no.direita, cpf, payload)
        else:
            # CPF já existente: rejeita duplicações
            raise CPFDuplicadoError(f"O CPF '{cpf}' já se encontra cadastrado no sistema.")

        # Etapa 3 e 4: Recálculo de altura e rebalanceamento automático
        return self.balancear(no)

    def buscar(self, cpf: str) -> Optional[ClientePayload]:
        """
        Busca o payload de um cliente pelo CPF em tempo O(log n).

        Retorna:
            ClientePayload se o CPF for encontrado, ou None caso contrário.
        """
        no = self._buscar_no_recursivo(self.raiz, cpf)
        return no.payload if no is not None else None

    def _buscar_no_recursivo(self, no: Optional[AVLNode], cpf: str) -> Optional[AVLNode]:
        """
        Passo a passo da busca recursiva em BST balanceada:
        1. Se o nó for nulo, a chave não existe na árvore; retorna None.
        2. Se a chave for exatamente igual a no.cpf, o nó foi localizado; retorna o nó.
        3. Se cpf < no.cpf, a busca é direcionada recursivamente à esquerda.
        4. Se cpf > no.cpf, a busca é direcionada recursivamente à direita.
        Complexidade: Exatamente proporcional à altura da árvore: O(log n).
        """
        if no is None:
            return None
        if cpf == no.cpf:
            return no
        if cpf < no.cpf:
            return self._buscar_no_recursivo(no.esquerda, cpf)
        return self._buscar_no_recursivo(no.direita, cpf)

    def contem(self, cpf: str) -> bool:
        """
        Verifica se um CPF existe na árvore em tempo O(log n).
        """
        return self._buscar_no_recursivo(self.raiz, cpf) is not None

    # Operações Complexas: Remoção (3 Casos de BST + Rebalanceamento) e Atualização

    def _encontrar_minimo(self, no: AVLNode) -> AVLNode:
        """
        Etapa auxiliar: Localiza o nó com menor chave a partir de uma dada subárvore
        (o nó mais à esquerda). Utilizado para encontrar o Sucessor In-Order.
        """
        atual = no
        while atual.esquerda is not None:
            atual = atual.esquerda
        return atual

    def remover(self, cpf: str) -> bool:
        """
        Remove o cliente associado ao CPF informado.

        Passos de alto nível:
        1. Executa busca para verificar se o nó existe. Se não existir, lança CPFNotFoundError.
        2. Aciona a remoção recursiva a partir da raiz.
        3. Retorna True confirmando o sucesso da remoção.
        Complexidade de Tempo: O(log n) no pior caso.
        """
        if not self.contem(cpf):
            raise CPFNotFoundError(f"Não foi possível remover: CPF '{cpf}' não cadastrado.")

        self.raiz = self._remover_recursivo(self.raiz, cpf)
        return True

    def _remover_recursivo(self, no: Optional[AVLNode], cpf: str) -> Optional[AVLNode]:
        
        if no is None:
            return None

        # Etapa 2: Localização do nó por comparação
        if cpf < no.cpf:
            no.esquerda = self._remover_recursivo(no.esquerda, cpf)
        elif cpf > no.cpf:
            no.direita = self._remover_recursivo(no.direita, cpf)
        else:
            # Etapa 3: Nó encontrado!

            # Caso 1: Nó folha
            if no.esquerda is None and no.direita is None:
                self.total_nodes -= 1
                return None

            # Caso 2a: Apenas filho direito
            if no.esquerda is None:
                self.total_nodes -= 1
                return no.direita

            # Caso 2b: Apenas filho esquerdo
            if no.direita is None:
                self.total_nodes -= 1
                return no.esquerda

            # Caso 3: Dois filhos presentes
            # a. Localiza o sucessor in-order (menor elemento da subárvore direita)
            sucessor = self._encontrar_minimo(no.direita)

            # b. Copia os dados do sucessor para o nó corrente
            no.cpf = sucessor.cpf
            no.payload = sucessor.payload

            # c. Remove o nó sucessor da subárvore direita (que terá 0 ou 1 filho)
            no.direita = self._remover_recursivo(no.direita, sucessor.cpf)

        # Se o nó corrente não existe mais, encerra
        if no is None:
            return None

        # Etapa 5 e 6: Rebalanceamento obrigatório na subida da pilha
        return self.balancear(no)

    def atualizar(self, cpf: str, novo_payload: ClientePayload) -> bool:
        """
        Atualiza os dados de um cliente existente na árvore.
        Nota: O CPF é a chave primária imutável; apenas o payload é atualizado.

        Complexidade: O(log n).
        """
        no = self._buscar_no_recursivo(self.raiz, cpf)
        if no is None:
            raise CPFNotFoundError(f"Não foi possível atualizar: CPF '{cpf}' não cadastrado.")

        # Substitui o payload em memória mantendo a chave e a estrutura da árvore intactas
        no.payload = novo_payload
        return True

    # Travessias e Diagnósticos

    def em_ordem(self) -> List[Tuple[str, ClientePayload]]:
        """
        Realiza a travessia In-Order (Em-Ordem) na árvore AVL.
        Como se trata de uma BST balanceada, os elementos são retornados
        estritamente em ordem crescente de CPF.

        Retorna:
            Lista de tuplas (cpf, payload) ordenadas crescentemente.
        Complexidade: O(n), visitando cada nó exatamente uma vez.
        """
        resultado: List[Tuple[str, ClientePayload]] = []
        self._em_ordem_recursivo(self.raiz, resultado)
        return resultado

    def _em_ordem_recursivo(
        self, no: Optional[AVLNode], acumulador: List[Tuple[str, ClientePayload]]
    ) -> None:
        """
        Travessia recursiva em três tempos:
        1. Visita recursivamente a subárvore esquerda (valores menores).
        2. Processa o nó corrente.
        3. Visita recursivamente a subárvore direita (valores maiores).
        """
        if no is not None:
            self._em_ordem_recursivo(no.esquerda, acumulador)
            acumulador.append((no.cpf, no.payload))
            self._em_ordem_recursivo(no.direita, acumulador)

    def altura_total(self) -> int:
        """Retorna a altura máxima atual da árvore a partir da raiz."""
        return self._altura(self.raiz)

    def obter_fb_por_cpf(self, cpf: str) -> int:
        """
        Retorna o Fator de Balanceamento do nó correspondente ao CPF informado.
        Lança CPFNotFoundError caso o nó não exista.
        """
        no = self._buscar_no_recursivo(self.raiz, cpf)
        if no is None:
            raise CPFNotFoundError(f"CPF '{cpf}' não localizado na árvore.")
        return self.obter_fb(no)

    def validar_invariantes(self) -> Tuple[bool, str]:
        """
        Função de diagnóstico e auditoria interna.
        Valida recursivamente em toda a árvore:
        1. A propriedade de ordenação BST (esquerda < nó < direita).
        2. A integridade do cálculo de altura (altura == 1 + max(h_esq, h_dir)).
        3. A invariante estrita da AVL: |FB| <= 1 para todos os nós.

        Retorna:
            (True, "OK") se todas as invariantes forem satisfeitas, ou (False, erro).
        """
        return self._validar_recursivo(self.raiz, None, None)

    def _validar_recursivo(
        self,
        no: Optional[AVLNode],
        limite_inferior: Optional[str],
        limite_superior: Optional[str],
    ) -> Tuple[bool, str]:
        """Validação profunda nó a nó de todas as invariantes de BST e AVL."""
        if no is None:
            return True, "OK"

        # 1. Validação de ordenação BST
        if limite_inferior is not None and no.cpf <= limite_inferior:
            return False, f"Violação de BST: nó {no.cpf} menor ou igual ao limite {limite_inferior}"
        if limite_superior is not None and no.cpf >= limite_superior:
            return False, f"Violação de BST: nó {no.cpf} maior ou igual ao limite {limite_superior}"

        # 2. Validação da altura e tamanho (Order-Statistic)
        altura_calculada = 1 + max(self._altura(no.esquerda), self._altura(no.direita))
        if no.altura != altura_calculada:
            return (
                False,
                f"Violação de Altura no nó {no.cpf}: armazenada={no.altura}, calculada={altura_calculada}",
            )

        tamanho_calculado = 1 + self._tamanho(no.esquerda) + self._tamanho(no.direita)
        if no.tamanho != tamanho_calculado:
            return (
                False,
                f"Violação de Tamanho no nó {no.cpf}: armazenado={no.tamanho}, calculado={tamanho_calculado}",
            )

        # 3. Validação do Fator de Balanceamento (|FB| <= 1)
        fb = self.obter_fb(no)
        if abs(fb) > 1:
            return False, f"Violação da Invariante AVL no nó {no.cpf}: FB={fb} (|FB| > 1)"

        # Valida subárvore esquerda
        valida_esq, msg_esq = self._validar_recursivo(no.esquerda, limite_inferior, no.cpf)
        if not valida_esq:
            return False, msg_esq

        # Valida subárvore direita
        valida_dir, msg_dir = self._validar_recursivo(no.direita, no.cpf, limite_superior)
        if not valida_dir:
            return False, msg_dir

        return True, "OK"

    # =========================================================================
    # 6. Algoritmos Avançados: Range Query, Order-Statistics e Navegação O(log n)
    # =========================================================================

    def buscar_intervalo(
        self, cpf_inicio: str, cpf_fim: str
    ) -> List[Tuple[str, ClientePayload]]:
        """
        Realiza Busca por Intervalo (Range Query) em tempo O(log n + k),
        onde k é o número de chaves presentes no intervalo [cpf_inicio, cpf_fim].
        Aproveita a propriedade de ordenação da BST para podar ramos irrelevantes.
        """
        if cpf_inicio > cpf_fim:
            cpf_inicio, cpf_fim = cpf_fim, cpf_inicio

        resultado: List[Tuple[str, ClientePayload]] = []
        self._buscar_intervalo_recursivo(self.raiz, cpf_inicio, cpf_fim, resultado)
        return resultado

    def _buscar_intervalo_recursivo(
        self,
        no: Optional[AVLNode],
        inicio: str,
        fim: str,
        acumulador: List[Tuple[str, ClientePayload]],
    ) -> None:
        """Poda da subárvore esquerda ou direita com base nos limites."""
        if no is None:
            return

        # Se no.cpf > inicio, podem haver elementos válidos na subárvore esquerda
        if no.cpf > inicio:
            self._buscar_intervalo_recursivo(no.esquerda, inicio, fim, acumulador)

        # Se o nó corrente estiver no intervalo [inicio, fim], inclui
        if inicio <= no.cpf <= fim:
            acumulador.append((no.cpf, no.payload))

        # Se no.cpf < fim, podem haver elementos válidos na subárvore direita
        if no.cpf < fim:
            self._buscar_intervalo_recursivo(no.direita, inicio, fim, acumulador)

    def obter_k_esimo(self, k: int) -> Optional[Tuple[str, ClientePayload]]:
        """
        Order-Statistic Select: Retorna o k-ésimo menor elemento (1-based index) em tempo O(log n).
        Por exemplo, k=1 retorna o cliente com menor CPF; k=total_nodes retorna o maior.
        """
        if k < 1 or k > self.total_nodes or self.raiz is None:
            return None
        return self._obter_k_esimo_recursivo(self.raiz, k)

    def _obter_k_esimo_recursivo(
        self, no: Optional[AVLNode], k: int
    ) -> Optional[Tuple[str, ClientePayload]]:
        if no is None:
            return None

        tamanho_esq = self._tamanho(no.esquerda)
        rank_no = tamanho_esq + 1

        if k == rank_no:
            return (no.cpf, no.payload)
        elif k < rank_no:
            return self._obter_k_esimo_recursivo(no.esquerda, k)
        else:
            return self._obter_k_esimo_recursivo(no.direita, k - rank_no)

    def obter_rank(self, cpf: str) -> Optional[int]:
        """
        Order-Statistic Rank: Retorna a posição ordinal (1 a N) do cliente na árvore em tempo O(log n).
        Retorna None se o CPF não existir na árvore.
        """
        rank_acumulado = 0
        atual = self.raiz

        while atual is not None:
            if cpf == atual.cpf:
                return rank_acumulado + self._tamanho(atual.esquerda) + 1
            elif cpf < atual.cpf:
                atual = atual.esquerda
            else:
                rank_acumulado += self._tamanho(atual.esquerda) + 1
                atual = atual.direita

        return None

    def obter_sucessor(self, cpf: str) -> Optional[Tuple[str, ClientePayload]]:
        """
        Localiza o Sucessor In-Order (o menor CPF estritamente maior que o CPF informado)
        em tempo estrito O(log n).
        """
        sucessor: Optional[AVLNode] = None
        atual = self.raiz

        while atual is not None:
            if cpf < atual.cpf:
                sucessor = atual
                atual = atual.esquerda
            else:
                atual = atual.direita

        if sucessor is not None:
            return (sucessor.cpf, sucessor.payload)
        return None

    def obter_antecessor(self, cpf: str) -> Optional[Tuple[str, ClientePayload]]:
        """
        Localiza o Antecessor In-Order (o maior CPF estritamente menor que o CPF informado)
        em tempo estrito O(log n).
        """
        antecessor: Optional[AVLNode] = None
        atual = self.raiz

        while atual is not None:
            if cpf > atual.cpf:
                antecessor = atual
                atual = atual.direita
            else:
                atual = atual.esquerda

        if antecessor is not None:
            return (antecessor.cpf, antecessor.payload)
        return None

    def buscar_com_telemetria(
        self, cpf: str
    ) -> Tuple[Optional[ClientePayload], int, float]:
        """
        Busca O(log n) instrumentada com telemetria para benchmark em tempo real.
        Retorna:
            (payload, comparacoes_de_chave, tempo_em_nanosegundos)
        """
        import time
        inicio_t = time.perf_counter_ns()
        comparacoes = 0
        atual = self.raiz
        encontrado: Optional[ClientePayload] = None

        while atual is not None:
            comparacoes += 1
            if cpf == atual.cpf:
                encontrado = atual.payload
                break
            elif cpf < atual.cpf:
                atual = atual.esquerda
            else:
                atual = atual.direita

        tempo_ns = time.perf_counter_ns() - inicio_t
        return encontrado, comparacoes, float(tempo_ns)


# Alias para conformidade com a nomenclatura especificada no documento
AVLDictionary = AVLTree
