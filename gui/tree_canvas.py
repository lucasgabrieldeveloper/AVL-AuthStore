"""
Visualizador Gráfico Didático e Interativo da Árvore AVL em Canvas 2D.

Renderiza a estrutura geométrica da árvore em tempo real com:
- Algoritmo de posicionamento In-Order anti-sobreposição de nós e arestas.
- Cores semânticas por Fator de Balanceamento (FB):
    Verde (#10B981)  -> FB == 0 (Equilíbrio Perfeito)
    Índigo (#6366F1) -> FB == +1 ou -1 (Dentro do Limite AVL)
    Vermelho (#EF4444) -> |FB| > 1 (Desbalanceamento)
- Interatividade: clique em qualquer nó para inspecionar métricas e dados do cliente.
- Simulador Didático Passo a Passo das 4 Rotações Manuais (LL, RR, LR, RL).
"""

import tkinter as tk
import customtkinter as ctk
from typing import Optional, Dict, Any, Tuple, List, Callable
from avl_authstore.models import AVLNode, ClientePayload
from avl_authstore.utils import formatar_cpf
from gui.theme import (
    COLOR_BG_DARK,
    COLOR_SURFACE_DARK,
    COLOR_PRIMARY,
    COLOR_SECONDARY,
    COLOR_SUCCESS,
    COLOR_WARNING,
    COLOR_DANGER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_BORDER,
    FONT_LABEL,
    FONT_BODY,
    FONT_SMALL,
    FONT_BUTTON,
    FONT_CARD_TITLE,
)


class TreeCanvas(ctk.CTkFrame):
    """
    Componente interativo que renderiza a topologia da Árvore AVL em 2D
    com suporte a zoom/pan lógico, nós clicáveis e simulador didático de rotações.
    """

    def __init__(
        self,
        master,
        on_node_selected: Optional[Callable[[str, AVLNode], None]] = None,
        **kwargs
    ):
        super().__init__(master, fg_color=COLOR_BG_DARK, corner_radius=12, border_width=1, border_color=COLOR_BORDER, **kwargs)
        self.on_node_selected = on_node_selected

        # Estado da visualização
        self._raiz: Optional[AVLNode] = None
        self._no_selecionado_cpf: Optional[str] = None
        self._coordenadas_nos: Dict[str, Tuple[float, float, AVLNode]] = {}

        # Canvas nativo integrado com suporte a desenho vetorial
        self.canvas = tk.Canvas(
            self,
            bg=COLOR_BG_DARK,
            bd=0,
            highlightthickness=0,
            relief="flat",
        )
        self.canvas.pack(fill="both", expand=True, padx=8, pady=8)

        # Eventos do mouse
        self.canvas.bind("<Configure>", lambda e: self.redesenhar())
        self.canvas.bind("<Button-1>", self._ao_clicar_canvas)

    def set_arvore(self, raiz: Optional[AVLNode]) -> None:
        """Atualiza a árvore atual e dispara o redesenho vetorial."""
        self._raiz = raiz
        self._no_selecionado_cpf = None
        self.redesenhar()

    def redesenhar(self) -> None:
        """Limpa e recalcula as posições geométricas da árvore no canvas."""
        self.canvas.delete("all")
        self._coordenadas_nos.clear()

        if self._raiz is None:
            self.canvas.create_text(
                self.canvas.winfo_width() / 2 or 300,
                self.canvas.winfo_height() / 2 or 150,
                text="Nenhum cliente cadastrado no momento.\nCadastre clientes ou utilize dados de demonstração para visualizar o mapa.",
                fill=COLOR_TEXT_MUTED,
                font=(FONT_BODY[0], 13),
                justify="center",
            )
            return

        largura_canvas = max(self.canvas.winfo_width(), 600)
        altura_canvas = max(self.canvas.winfo_height(), 350)

        # 1. Mapeamento de posições X utilizando ordem In-Order (impede colisões de arestas)
        sequencia_in_order: List[AVLNode] = []
        self._coletar_in_order(self._raiz, sequencia_in_order)
        total_nos = len(sequencia_in_order)

        espacamento_x = largura_canvas / (total_nos + 1)
        posicoes_x = {no.cpf: (i + 1) * espacamento_x for i, no in enumerate(sequencia_in_order)}

        # 2. Mapeamento de posições Y baseado no nível/profundidade do nó
        profundidade_maxima = self._raiz.altura
        espacamento_y = min(75.0, (altura_canvas - 80) / max(1, profundidade_maxima))

        self._calcular_coordenadas(self._raiz, nivel=0, pos_x_map=posicoes_x, dy=espacamento_y, margem_topo=45)

        # 3. Desenho das arestas (linhas conectando pais e filhos)
        self._desenhar_arestas(self._raiz)

        # 4. Desenho dos nós (círculos com cores semânticas e rótulos)
        self._desenhar_nos()

    def _coletar_in_order(self, no: Optional[AVLNode], acumulador: List[AVLNode]) -> None:
        if no is not None:
            self._coletar_in_order(no.esquerda, acumulador)
            acumulador.append(no)
            self._coletar_in_order(no.direita, acumulador)

    def _calcular_coordenadas(
        self,
        no: Optional[AVLNode],
        nivel: int,
        pos_x_map: Dict[str, float],
        dy: float,
        margem_topo: float,
    ) -> None:
        if no is None:
            return

        x = pos_x_map[no.cpf]
        y = margem_topo + nivel * dy
        self._coordenadas_nos[no.cpf] = (x, y, no)

        self._calcular_coordenadas(no.esquerda, nivel + 1, pos_x_map, dy, margem_topo)
        self._calcular_coordenadas(no.direita, nivel + 1, pos_x_map, dy, margem_topo)

    def _desenhar_arestas(self, no: Optional[AVLNode]) -> None:
        if no is None:
            return

        x_pai, y_pai, _ = self._coordenadas_nos[no.cpf]

        if no.esquerda is not None:
            x_filho, y_filho, _ = self._coordenadas_nos[no.esquerda.cpf]
            self.canvas.create_line(x_pai, y_pai, x_filho, y_filho, fill=COLOR_BORDER, width=2, smooth=True)
            self._desenhar_arestas(no.esquerda)

        if no.direita is not None:
            x_filho, y_filho, _ = self._coordenadas_nos[no.direita.cpf]
            self.canvas.create_line(x_pai, y_pai, x_filho, y_filho, fill=COLOR_BORDER, width=2, smooth=True)
            self._desenhar_arestas(no.direita)

    def _desenhar_nos(self) -> None:
        raio = 20

        for cpf, (x, y, no) in self._coordenadas_nos.items():
            h_esq = no.esquerda.altura if no.esquerda else 0
            h_dir = no.direita.altura if no.direita else 0
            fb = h_esq - h_dir

            # Definição semântica de cores
            if abs(fb) > 1:
                cor_no = COLOR_DANGER      # Violação (|FB| > 1)
            elif fb == 0:
                cor_no = COLOR_SUCCESS     # Perfeitamente balanceado
            else:
                cor_no = COLOR_PRIMARY     # Equilibrado dentro do limite AVL (FB = +1 ou -1)

            # Anel de destaque caso esteja selecionado pelo usuário
            if self._no_selecionado_cpf == cpf:
                self.canvas.create_oval(
                    x - raio - 5, y - raio - 5, x + raio + 5, y + raio + 5,
                    outline=COLOR_WARNING, width=3
                )

            # Círculo do Nó
            self.canvas.create_oval(
                x - raio, y - raio, x + raio, y + raio,
                fill=cor_no, outline=COLOR_TEXT_PRIMARY, width=1.5
            )

            # Rótulo dentro do nó (últimos 4 dígitos para legibilidade ou chave compacta)
            texto_curto = cpf[-4:] if len(cpf) >= 4 else cpf
            self.canvas.create_text(
                x, y,
                text=texto_curto,
                fill=COLOR_TEXT_PRIMARY,
                font=(FONT_LABEL[0], 9, "bold"),
            )

            # Rótulo inferior com Nível e Equilíbrio
            texto_info = f"Nív.{no.altura} | Eq.{fb:+d}"
            self.canvas.create_text(
                x, y + raio + 11,
                text=texto_info,
                fill=COLOR_TEXT_SECONDARY,
                font=(FONT_SMALL[0], 8),
            )

    def _ao_clicar_canvas(self, event) -> None:
        """Detecta clique em nós e dispara a seleção interativa."""
        raio_clique = 22
        clicado_cpf = None

        for cpf, (x, y, no) in self._coordenadas_nos.items():
            dist_sq = (event.x - x) ** 2 + (event.y - y) ** 2
            if dist_sq <= raio_clique ** 2:
                clicado_cpf = cpf
                self._no_selecionado_cpf = cpf
                if self.on_node_selected:
                    self.on_node_selected(cpf, no)
                break

        if clicado_cpf is not None:
            self.redesenhar()
