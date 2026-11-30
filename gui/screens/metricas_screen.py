"""
Tela E: Painel Avançado de Métricas, Visualização 2D e Telemetria em Tempo Real.

Estrutura em 4 Abas:
1. Listagem In-Order & Diagnóstico da Árvore AVL (RF05 e RF06).
2. Visualizador Gráfico 2D Interativo (Canvas) e Simulador Didático das 4 Rotações.
3. Algoritmos Avançados: Range Query O(log n + k), Order-Statistics (Rank/Select) e Vizinhos In-Order.
4. Telemetria e Microbenchmark Comparativo em Tempo Real: AVL O(log n) vs Lista Linear O(n).
"""

import math
import customtkinter as ctk
from CTkMessagebox import CTkMessagebox
from gui.components import MetricCard, CPFEntry
from gui.tree_canvas import TreeCanvas
from avl_authstore.models import AVLNode, ClientePayload
from avl_authstore.avl_tree import AVLTree
from avl_authstore.utils import formatar_cpf, sanitizar_cpf
from gui.theme import (
    COLOR_BG_DARK,
    COLOR_SURFACE_DARK,
    COLOR_SURFACE_LIGHT,
    COLOR_PRIMARY,
    COLOR_PRIMARY_HOVER,
    COLOR_SECONDARY,
    COLOR_SECONDARY_HOVER,
    COLOR_SUCCESS,
    COLOR_SUCCESS_HOVER,
    COLOR_WARNING,
    COLOR_DANGER,
    COLOR_DANGER_HOVER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_BORDER,
    FONT_TITLE,
    FONT_SUBTITLE,
    FONT_SECTION,
    FONT_LABEL,
    FONT_BODY,
    FONT_BUTTON,
    FONT_SMALL,
    FONT_CARD_TITLE,
)


class MetricasScreen(ctk.CTkFrame):
    """
    Painel Central de Inteligência Estrutural da Árvore AVL.
    """

    def __init__(self, master, app) -> None:
        super().__init__(master, fg_color="transparent")
        self.app = app

        # Cache dos clientes para suporte a filtro
        self._todos_clientes = []

        self._construir_interface()
        self._carregar_dados()

    def _construir_interface(self) -> None:
        self.pack_propagate(False)

        # 1. Barra Superior com Título e Botão de Voltar
        topo = ctk.CTkFrame(self, fg_color="transparent")
        topo.pack(fill="x", padx=30, pady=(20, 10))

        titulo_box = ctk.CTkFrame(topo, fg_color="transparent")
        titulo_box.pack(side="left")

        lbl_titulo = ctk.CTkLabel(
            titulo_box,
            text="Painel de Desempenho e Clientes",
            font=FONT_TITLE,
            text_color=COLOR_TEXT_PRIMARY,
        )
        lbl_titulo.pack(anchor="w")

        lbl_sub = ctk.CTkLabel(
            titulo_box,
            text="Acompanhe a organização dos clientes, métricas de saúde e a velocidade da base de dados",
            font=FONT_SUBTITLE,
            text_color=COLOR_TEXT_SECONDARY,
        )
        lbl_sub.pack(anchor="w")

        btn_voltar = ctk.CTkButton(
            topo,
            text="Voltar ao Menu",
            font=FONT_BUTTON,
            fg_color=COLOR_SURFACE_DARK,
            hover_color=COLOR_SURFACE_LIGHT,
            border_width=1,
            border_color=COLOR_BORDER,
            text_color=COLOR_TEXT_PRIMARY,
            width=150,
            height=40,
            corner_radius=8,
            command=lambda: self.app.show_screen("dashboard"),
        )
        btn_voltar.pack(side="right")

        # 2. Navegação em Abas (TabView)
        self.tabview = ctk.CTkTabview(
            self,
            fg_color=COLOR_SURFACE_DARK,
            segmented_button_fg_color=COLOR_BG_DARK,
            segmented_button_selected_color=COLOR_PRIMARY,
            segmented_button_selected_hover_color=COLOR_PRIMARY_HOVER,
            corner_radius=12,
        )
        self.tabview.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        self.tab_listagem = self.tabview.add("Clientes e Indicadores")
        self.tab_canvas = self.tabview.add("Mapa Visual dos Clientes")
        self.tab_avancados = self.tabview.add("Consultas Avançadas")
        self.tab_benchmark = self.tabview.add("Comparativo de Velocidade")

        # Constrói cada aba
        self._construir_aba_listagem()
        self._construir_aba_canvas()
        self._construir_aba_avancados()
        self._construir_aba_benchmark()

    # =========================================================================
    # ABA 1: Listagem In-Order & Métricas Básicas
    # =========================================================================

    def _construir_aba_listagem(self) -> None:
        aba = self.tab_listagem

        # Grid de Cards de Métricas da Árvore AVL
        grid_metricas = ctk.CTkFrame(aba, fg_color="transparent")
        grid_metricas.pack(fill="x", padx=10, pady=(10, 12))
        grid_metricas.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.card_total = MetricCard(
            grid_metricas, titulo="Total de Registros", valor_inicial="0",
            subtitulo="Clientes ativos no sistema", cor_destaque=COLOR_PRIMARY
        )
        self.card_total.grid(row=0, column=0, padx=(0, 6), sticky="ew")

        self.card_altura = MetricCard(
            grid_metricas, titulo="Camadas de Busca", valor_inicial="0",
            subtitulo="Níveis de profundidade", cor_destaque=COLOR_SUCCESS
        )
        self.card_altura.grid(row=0, column=1, padx=4, sticky="ew")

        self.card_fb_raiz = MetricCard(
            grid_metricas, titulo="Simetria da Base", valor_inicial="0",
            subtitulo="Diferença entre lados", cor_destaque=COLOR_SECONDARY
        )
        self.card_fb_raiz.grid(row=0, column=2, padx=4, sticky="ew")

        self.card_invariante = MetricCard(
            grid_metricas, titulo="Saúde do Sistema", valor_inicial="EXCELENTE",
            subtitulo="Estrutura 100% calibrada", cor_destaque=COLOR_SUCCESS
        )
        self.card_invariante.grid(row=0, column=3, padx=(6, 0), sticky="ew")

        # Barra de Busca e Filtro
        barra_busca = ctk.CTkFrame(aba, fg_color="transparent")
        barra_busca.pack(fill="x", padx=10, pady=(0, 8))

        lbl_lista = ctk.CTkLabel(
            barra_busca,
            text="Clientes Cadastrados (Ordem Crescente de Documento)",
            font=FONT_LABEL, text_color=COLOR_TEXT_PRIMARY
        )
        lbl_lista.pack(side="left")

        self.entry_busca = ctk.CTkEntry(
            barra_busca, placeholder_text="Filtrar por nome ou CPF...",
            width=280, height=34, corner_radius=8, font=FONT_BODY
        )
        self.entry_busca.pack(side="right")
        self.entry_busca.bind("<KeyRelease>", lambda e: self._aplicar_filtro())

        # Cabeçalho da Tabela
        cabecalho = ctk.CTkFrame(aba, fg_color=COLOR_BG_DARK, corner_radius=8, height=36, border_width=1, border_color=COLOR_BORDER)
        cabecalho.pack(fill="x", padx=10, pady=(0, 4))
        cabecalho.pack_propagate(False)

        ctk.CTkLabel(cabecalho, text="CPF (DOCUMENTO)", font=FONT_LABEL, text_color=COLOR_TEXT_SECONDARY, width=170, anchor="w").pack(side="left", padx=(16, 10))
        ctk.CTkLabel(cabecalho, text="NOME COMPLETO", font=FONT_LABEL, text_color=COLOR_TEXT_SECONDARY, width=220, anchor="w").pack(side="left", padx=10)
        ctk.CTkLabel(cabecalho, text="E-MAIL", font=FONT_LABEL, text_color=COLOR_TEXT_SECONDARY, width=240, anchor="w").pack(side="left", padx=10)
        ctk.CTkLabel(cabecalho, text="DATA CADASTRO (UTC)", font=FONT_LABEL, text_color=COLOR_TEXT_SECONDARY, anchor="w").pack(side="left", padx=10, fill="x", expand=True)

        # Área Rolável com as Linhas da Tabela
        self.scroll_tabela = ctk.CTkScrollableFrame(aba, fg_color=COLOR_BG_DARK, corner_radius=8, border_width=1, border_color=COLOR_BORDER)
        self.scroll_tabela.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # =========================================================================
    # ABA 2: Visualizador Gráfico 2D Interativo & Simulador de Rotações
    # =========================================================================

    def _construir_aba_canvas(self) -> None:
        aba = self.tab_canvas
        aba.grid_columnconfigure(0, weight=3)
        aba.grid_columnconfigure(1, weight=1)
        aba.grid_rowconfigure(0, weight=1)

        # Coluna 0: Componente Canvas com a Árvore
        painel_esquerdo = ctk.CTkFrame(aba, fg_color="transparent")
        painel_esquerdo.grid(row=0, column=0, padx=(10, 6), pady=10, sticky="nsew")

        # Barra de Controles do Canvas
        controles = ctk.CTkFrame(painel_esquerdo, fg_color=COLOR_BG_DARK, corner_radius=8, height=44)
        controles.pack(fill="x", pady=(0, 8))

        lbl_modo = ctk.CTkLabel(controles, text="Modo de Exibição:", font=FONT_LABEL, text_color=COLOR_TEXT_SECONDARY)
        lbl_modo.pack(side="left", padx=(14, 8), pady=8)

        btn_ver_arvore_real = ctk.CTkButton(
            controles, text="Base Real da Aplicação", font=FONT_SMALL, fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER, width=180, height=30, corner_radius=6,
            command=self._exibir_arvore_real_canvas
        )
        btn_ver_arvore_real.pack(side="left", padx=4)

        # Botão para atualizar desenho
        btn_atualizar = ctk.CTkButton(
            controles, text="Redesenhar Mapa", font=FONT_SMALL, fg_color=COLOR_SURFACE_LIGHT,
            hover_color=COLOR_BORDER, width=120, height=30, corner_radius=6,
            command=lambda: self.tree_canvas.redesenhar()
        )
        btn_atualizar.pack(side="right", padx=10)

        # Canvas Interativo
        self.tree_canvas = TreeCanvas(painel_esquerdo, on_node_selected=self._ao_selecionar_no_canvas)
        self.tree_canvas.pack(fill="both", expand=True)

        # Coluna 1: Painel Lateral com Inspetor de Nós e Simulador Didático
        painel_lateral = ctk.CTkScrollableFrame(aba, fg_color=COLOR_BG_DARK, corner_radius=10, border_width=1, border_color=COLOR_BORDER)
        painel_lateral.grid(row=0, column=1, padx=(6, 10), pady=10, sticky="nsew")

        # Card 1: Detalhes do Nó Inspecionado
        ctk.CTkLabel(painel_lateral, text="Cliente Inspecionado", font=FONT_SECTION, text_color=COLOR_TEXT_PRIMARY).pack(anchor="w", padx=10, pady=(10, 4))
        ctk.CTkLabel(painel_lateral, text="Clique em qualquer círculo no mapa para ver os detalhes.", font=FONT_SMALL, text_color=COLOR_TEXT_MUTED, wraplength=220, justify="left").pack(anchor="w", padx=10, pady=(0, 10))

        self.card_inspecao = ctk.CTkFrame(painel_lateral, fg_color=COLOR_SURFACE_DARK, corner_radius=8, border_width=1, border_color=COLOR_BORDER)
        self.card_inspecao.pack(fill="x", padx=10, pady=(0, 16))

        self.lbl_insp_cpf = ctk.CTkLabel(self.card_inspecao, text="CPF: Selecione um registro", font=FONT_LABEL, text_color=COLOR_PRIMARY, anchor="w")
        self.lbl_insp_cpf.pack(anchor="w", padx=12, pady=(10, 2))

        self.lbl_insp_nome = ctk.CTkLabel(self.card_inspecao, text="Nome: -", font=FONT_SMALL, text_color=COLOR_TEXT_PRIMARY, anchor="w")
        self.lbl_insp_nome.pack(anchor="w", padx=12, pady=2)

        self.lbl_insp_h_fb = ctk.CTkLabel(self.card_inspecao, text="Nível: -  |  Equilíbrio: -", font=FONT_SMALL, text_color=COLOR_TEXT_SECONDARY, anchor="w")
        self.lbl_insp_h_fb.pack(anchor="w", padx=12, pady=2)

        self.lbl_insp_tamanho = ctk.CTkLabel(self.card_inspecao, text="Ramificação: -", font=FONT_SMALL, text_color=COLOR_TEXT_MUTED, anchor="w")
        self.lbl_insp_tamanho.pack(anchor="w", padx=12, pady=2)

        self.lbl_insp_rank = ctk.CTkLabel(self.card_inspecao, text="Posição na Fila: -", font=FONT_SMALL, text_color=COLOR_SUCCESS, anchor="w")
        self.lbl_insp_rank.pack(anchor="w", padx=12, pady=(2, 10))

        # Divisor
        ctk.CTkFrame(painel_lateral, height=1, fg_color=COLOR_BORDER).pack(fill="x", padx=10, pady=(0, 14))

        # Card 2: Simulador Didático de Rotações
        ctk.CTkLabel(painel_lateral, text="Demonstração de Auto-Organização", font=FONT_SECTION, text_color=COLOR_TEXT_PRIMARY).pack(anchor="w", padx=10, pady=(0, 4))
        ctk.CTkLabel(painel_lateral, text="Veja como o sistema se reorganiza sozinho ao receber dados:", font=FONT_SMALL, text_color=COLOR_TEXT_MUTED, wraplength=220, justify="left").pack(anchor="w", padx=10, pady=(0, 10))

        simulacoes = [
            ("Simular Ajuste à Direita (Caso LL)", "LL"),
            ("Simular Ajuste à Esquerda (Caso RR)", "RR"),
            ("Simular Ajuste Duplo à Direita (Caso LR)", "LR"),
            ("Simular Ajuste Duplo à Esquerda (Caso RL)", "RL"),
        ]
        for texto, tipo in simulacoes:
            btn = ctk.CTkButton(
                painel_lateral, text=texto, font=FONT_SMALL, fg_color=COLOR_SURFACE_LIGHT,
                hover_color=COLOR_PRIMARY, height=32, corner_radius=6,
                command=lambda t=tipo: self._executar_simulacao_rotacao(t)
            )
            btn.pack(fill="x", padx=10, pady=4)

        self.lbl_explicacao_rotacao = ctk.CTkLabel(
            painel_lateral, text="", font=FONT_SMALL, text_color=COLOR_TEXT_SECONDARY,
            wraplength=220, justify="left"
        )
        self.lbl_explicacao_rotacao.pack(fill="x", padx=10, pady=(10, 10))

    def _ao_selecionar_no_canvas(self, cpf: str, no: AVLNode) -> None:
        """Atualiza o painel lateral com as informações do nó selecionado no Canvas."""
        h_esq = no.esquerda.altura if no.esquerda else 0
        h_dir = no.direita.altura if no.direita else 0
        fb = h_esq - h_dir
        rank = self.app.servico.obter_rank_cliente(cpf)

        self.lbl_insp_cpf.configure(text=f"CPF: {formatar_cpf(cpf)}")
        self.lbl_insp_nome.configure(text=f"Nome: {no.payload.nome}")
        self.lbl_insp_h_fb.configure(text=f"Nível: {no.altura}  |  Equilíbrio: {fb:+d}")
        self.lbl_insp_tamanho.configure(text=f"Ramificação: {no.tamanho} cliente(s)")
        self.lbl_insp_rank.configure(text=f"Posição na Fila: {rank}º lugar de {self.app.servico.obter_total_clientes()} cadastros")

    def _exibir_arvore_real_canvas(self) -> None:
        self.lbl_explicacao_rotacao.configure(text="")
        self.tree_canvas.set_arvore(self.app.servico._core._tree.raiz)

    def _executar_simulacao_rotacao(self, tipo: str) -> None:
        """Gera uma mini-árvore didática demonstrando a rotação solicitada."""
        arv = AVLTree()

        if tipo == "LL":
            arv.inserir("30", ClientePayload("Raiz 30", "r@teste.io", "h"))
            arv.inserir("20", ClientePayload("Filho 20", "f@teste.io", "h"))
            arv.inserir("10", ClientePayload("Novo 10", "n@teste.io", "h"))
            explicacao = "Ajuste à Direita: Ao receber novos cadastros em sequência decrescente, o sistema redistribui o cliente intermediário para o topo, mantendo a busca instantânea."

        elif tipo == "RR":
            arv.inserir("10", ClientePayload("Raiz 10", "r@teste.io", "h"))
            arv.inserir("20", ClientePayload("Filho 20", "f@teste.io", "h"))
            arv.inserir("30", ClientePayload("Novo 30", "n@teste.io", "h"))
            explicacao = "Ajuste à Esquerda: Ao receber novos cadastros em sequência crescente, o sistema eleva o cliente central para equilibrar ambos os lados da base."

        elif tipo == "LR":
            arv.inserir("30", ClientePayload("Raiz 30", "r@teste.io", "h"))
            arv.inserir("10", ClientePayload("Filho 10", "f@teste.io", "h"))
            arv.inserir("20", ClientePayload("Joelho 20", "j@teste.io", "h"))
            explicacao = "Ajuste Duplo à Direita: Ao detectar uma sequência em ziguezague, o sistema alinha os registros e equilibra a estrutura perfeitamente."

        else: # RL
            arv.inserir("10", ClientePayload("Raiz 10", "r@teste.io", "h"))
            arv.inserir("30", ClientePayload("Filho 30", "f@teste.io", "h"))
            arv.inserir("20", ClientePayload("Joelho 20", "j@teste.io", "h"))
            explicacao = "Ajuste Duplo à Esquerda: Identifica uma curvatura nos cadastros e realiza uma dupla compensação para restabelecer o equilíbrio ideal."

        self.tree_canvas.set_arvore(arv.raiz)
        self.lbl_explicacao_rotacao.configure(text=f"[OK] {explicacao}")

    # =========================================================================
    # ABA 3: Algoritmos Avançados (Range Query, Order-Statistics e Navegação)
    # =========================================================================

    def _construir_aba_avancados(self) -> None:
        aba = self.tab_avancados
        scroll_avancados = ctk.CTkScrollableFrame(aba, fg_color="transparent")
        scroll_avancados.pack(fill="both", expand=True, padx=10, pady=10)

        # Seção 1: Range Query (Busca por Faixa)
        card_range = ctk.CTkFrame(scroll_avancados, fg_color=COLOR_BG_DARK, corner_radius=10, border_width=1, border_color=COLOR_BORDER)
        card_range.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(card_range, text="Busca por Faixa de CPF", font=FONT_SECTION, text_color=COLOR_TEXT_PRIMARY).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(card_range, text="Localize rapidamente todos os clientes dentro de um intervalo específico de documentos.", font=FONT_SMALL, text_color=COLOR_TEXT_MUTED).pack(anchor="w", padx=16, pady=(0, 10))

        linha_range = ctk.CTkFrame(card_range, fg_color="transparent")
        linha_range.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(linha_range, text="De:", font=FONT_LABEL).pack(side="left", padx=(0, 6))
        self.entry_range_inicio = CPFEntry(linha_range, placeholder_text="CPF Inicial", width=160, height=36)
        self.entry_range_inicio.pack(side="left", padx=(0, 14))

        ctk.CTkLabel(linha_range, text="Até:", font=FONT_LABEL).pack(side="left", padx=(0, 6))
        self.entry_range_fim = CPFEntry(linha_range, placeholder_text="CPF Final", width=160, height=36)
        self.entry_range_fim.pack(side="left", padx=(0, 14))

        btn_exec_range = ctk.CTkButton(
            linha_range, text="Filtrar Faixa", font=FONT_BUTTON, fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER, width=130, height=36, corner_radius=6,
            command=self._executar_busca_faixa
        )
        btn_exec_range.pack(side="left")

        self.lbl_resultado_faixa = ctk.CTkLabel(card_range, text="Nenhuma consulta de faixa executada ainda.", font=FONT_SMALL, text_color=COLOR_TEXT_SECONDARY, justify="left")
        self.lbl_resultado_faixa.pack(anchor="w", padx=16, pady=(0, 14))

        # Seção 2: Order-Statistics (Rank & K-ésimo Menor)
        card_os = ctk.CTkFrame(scroll_avancados, fg_color=COLOR_BG_DARK, corner_radius=10, border_width=1, border_color=COLOR_BORDER)
        card_os.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(card_os, text="Localização por Ordem de Cadastro", font=FONT_SECTION, text_color=COLOR_TEXT_PRIMARY).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(card_os, text="Identifique a posição exata de um cliente ou consulte quem ocupa determinada posição na base.", font=FONT_SMALL, text_color=COLOR_TEXT_MUTED).pack(anchor="w", padx=16, pady=(0, 10))

        grid_os = ctk.CTkFrame(card_os, fg_color="transparent")
        grid_os.pack(fill="x", padx=16, pady=(0, 14))
        grid_os.grid_columnconfigure((0, 1), weight=1)

        # Consulta de Posição (Rank)
        bloco_rank = ctk.CTkFrame(grid_os, fg_color=COLOR_SURFACE_DARK, corner_radius=8, border_width=1, border_color=COLOR_BORDER)
        bloco_rank.grid(row=0, column=0, padx=(0, 8), sticky="nsew")

        ctk.CTkLabel(bloco_rank, text="Descobrir Posição do Cliente", font=FONT_LABEL, text_color=COLOR_PRIMARY).pack(anchor="w", padx=12, pady=(10, 4))
        self.entry_rank_cpf = CPFEntry(bloco_rank, placeholder_text="Digite o CPF", height=34)
        self.entry_rank_cpf.pack(fill="x", padx=12, pady=(0, 8))

        btn_calcular_rank = ctk.CTkButton(bloco_rank, text="Calcular Posição", font=FONT_SMALL, fg_color=COLOR_PRIMARY, height=32, corner_radius=6, command=self._executar_consulta_rank)
        btn_calcular_rank.pack(fill="x", padx=12, pady=(0, 8))

        self.lbl_saida_rank = ctk.CTkLabel(bloco_rank, text="Posição: -", font=FONT_SMALL, text_color=COLOR_TEXT_SECONDARY)
        self.lbl_saida_rank.pack(anchor="w", padx=12, pady=(0, 10))

        # Consulta do K-ésimo Menor (Select)
        bloco_select = ctk.CTkFrame(grid_os, fg_color=COLOR_SURFACE_DARK, corner_radius=8, border_width=1, border_color=COLOR_BORDER)
        bloco_select.grid(row=0, column=1, padx=(8, 0), sticky="nsew")

        ctk.CTkLabel(bloco_select, text="Localizar Cliente por Posição", font=FONT_LABEL, text_color=COLOR_SECONDARY).pack(anchor="w", padx=12, pady=(10, 4))
        self.entry_k_esimo = ctk.CTkEntry(bloco_select, placeholder_text="Ex: 1 (Menor) ou 5", height=34)
        self.entry_k_esimo.pack(fill="x", padx=12, pady=(0, 8))

        btn_calcular_k = ctk.CTkButton(bloco_select, text="Buscar por Posição", font=FONT_SMALL, fg_color=COLOR_SECONDARY, height=32, corner_radius=6, command=self._executar_consulta_k_esimo)
        btn_calcular_k.pack(fill="x", padx=12, pady=(0, 8))

        self.lbl_saida_k = ctk.CTkLabel(bloco_select, text="Cliente: -", font=FONT_SMALL, text_color=COLOR_TEXT_SECONDARY)
        self.lbl_saida_k.pack(anchor="w", padx=12, pady=(0, 10))

        # Seção 3: Navegação In-Order (Antecessor e Sucessor)
        card_vizinhos = ctk.CTkFrame(scroll_avancados, fg_color=COLOR_BG_DARK, corner_radius=10, border_width=1, border_color=COLOR_BORDER)
        card_vizinhos.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(card_vizinhos, text="Navegação Direta entre Clientes", font=FONT_SECTION, text_color=COLOR_TEXT_PRIMARY).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(card_vizinhos, text="Navegue para o cliente imediatamente anterior ou posterior na ordem de cadastros.", font=FONT_SMALL, text_color=COLOR_TEXT_MUTED).pack(anchor="w", padx=16, pady=(0, 10))

        linha_viz = ctk.CTkFrame(card_vizinhos, fg_color="transparent")
        linha_viz.pack(fill="x", padx=16, pady=(0, 12))

        self.entry_vizinho_cpf = CPFEntry(linha_viz, placeholder_text="CPF de Referência", width=220, height=36)
        self.entry_vizinho_cpf.pack(side="left", padx=(0, 12))

        btn_ver_vizinhos = ctk.CTkButton(
            linha_viz, text="Localizar Clientes Vizinhos", font=FONT_BUTTON, fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER, width=200, height=36, corner_radius=6,
            command=self._executar_consulta_vizinhos
        )
        btn_ver_vizinhos.pack(side="left")

        self.lbl_saida_vizinhos = ctk.CTkLabel(card_vizinhos, text="Cliente Anterior: -   |   Próximo Cliente: -", font=FONT_SMALL, text_color=COLOR_TEXT_SECONDARY)
        self.lbl_saida_vizinhos.pack(anchor="w", padx=16, pady=(0, 14))

    def _executar_busca_faixa(self) -> None:
        ini = self.entry_range_inicio.get_raw()
        fim = self.entry_range_fim.get_raw()

        if not ini or not fim:
            CTkMessagebox(title="Atenção", message="Informe o CPF inicial e o CPF final da faixa.", icon="warning")
            return

        registros = self.app.servico.buscar_por_intervalo(ini, fim)
        qtd = len(registros)
        if qtd == 0:
            self.lbl_resultado_faixa.configure(text=f"Nenhum cliente encontrado na faixa entre {formatar_cpf(ini)} e {formatar_cpf(fim)}.")
        else:
            linhas_texto = [f"[Resultado] Encontrados {qtd} cliente(s) no intervalo:"]
            for r in registros[:8]:
                linhas_texto.append(f"  • {r['cpf_formatado']} - {r['nome']} ({r['email']})")
            if qtd > 8:
                linhas_texto.append(f"  ... e mais {qtd - 8} clientes.")
            self.lbl_resultado_faixa.configure(text="\n".join(linhas_texto))

    def _executar_consulta_rank(self) -> None:
        cpf = self.entry_rank_cpf.get_raw()
        if not cpf:
            return
        rank = self.app.servico.obter_rank_cliente(cpf)
        total = self.app.servico.obter_total_clientes()
        if rank is None:
            self.lbl_saida_rank.configure(text="CPF não localizado na base.")
        else:
            self.lbl_saida_rank.configure(text=f"[Resultado] Posição: {rank}º lugar de {total} clientes cadastrados.")

    def _executar_consulta_k_esimo(self) -> None:
        k_str = self.entry_k_esimo.get().strip()
        if not k_str.isdigit():
            return
        k = int(k_str)
        cliente = self.app.servico.obter_k_esimo_cliente(k)
        if cliente is None:
            self.lbl_saida_k.configure(text=f"Posição {k} fora dos limites da base.")
        else:
            self.lbl_saida_k.configure(text=f"[Resultado] {k}º Cliente: {cliente['cpf_formatado']} ({cliente['nome']})")

    def _executar_consulta_vizinhos(self) -> None:
        cpf = self.entry_vizinho_cpf.get_raw()
        if not cpf:
            return
        ant = self.app.servico.obter_antecessor(cpf)
        suc = self.app.servico.obter_sucessor(cpf)

        txt_ant = f"{ant['cpf_formatado']} ({ant['nome']})" if ant else "(Início da Base)"
        txt_suc = f"{suc['cpf_formatado']} ({suc['nome']})" if suc else "(Fim da Base)"

        self.lbl_saida_vizinhos.configure(
            text=f"Cliente Anterior: {txt_ant}\nPróximo Cliente:  {txt_suc}"
        )

    # =========================================================================
    # ABA 4: Telemetria & Microbenchmark em Tempo Real
    # =========================================================================

    def _construir_aba_benchmark(self) -> None:
        aba = self.tab_benchmark

        topo_bench = ctk.CTkFrame(aba, fg_color=COLOR_BG_DARK, corner_radius=10, border_width=1, border_color=COLOR_BORDER)
        topo_bench.pack(fill="x", padx=10, pady=(10, 12))

        ctk.CTkLabel(topo_bench, text="Comparativo de Velocidade em Tempo Real", font=FONT_SECTION, text_color=COLOR_TEXT_PRIMARY).pack(anchor="w", padx=16, pady=(12, 4))
        ctk.CTkLabel(
            topo_bench,
            text="Demonstração prática da rapidez do nosso sistema inteligente em comparação com uma busca comum registro por registro.",
            font=FONT_SMALL, text_color=COLOR_TEXT_MUTED
        ).pack(anchor="w", padx=16, pady=(0, 12))

        linha_controles = ctk.CTkFrame(topo_bench, fg_color="transparent")
        linha_controles.pack(fill="x", padx=16, pady=(0, 16))

        ctk.CTkLabel(linha_controles, text="Volume de Teste (Cadastros):", font=FONT_LABEL).pack(side="left", padx=(0, 10))

        self.seg_tamanho = ctk.CTkSegmentedButton(
            linha_controles,
            values=["1.000", "2.500", "5.000", "10.000"],
            selected_color=COLOR_PRIMARY,
            selected_hover_color=COLOR_PRIMARY_HOVER,
        )
        self.seg_tamanho.set("5.000")
        self.seg_tamanho.pack(side="left", padx=(0, 16))

        self.btn_rodar_benchmark = ctk.CTkButton(
            linha_controles,
            text="Iniciar Teste de Velocidade",
            font=FONT_BUTTON,
            fg_color=COLOR_SUCCESS,
            hover_color=COLOR_SUCCESS_HOVER,
            height=38,
            corner_radius=8,
            command=self._disparar_benchmark,
        )
        self.btn_rodar_benchmark.pack(side="left")

        self.painel_resultados = ctk.CTkFrame(aba, fg_color="transparent")
        self.painel_resultados.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.painel_resultados.grid_columnconfigure((0, 1), weight=1)

        # Card AVL O(log n)
        self.card_bench_avl = ctk.CTkFrame(self.painel_resultados, fg_color=COLOR_BG_DARK, corner_radius=10, border_width=1, border_color=COLOR_SUCCESS)
        self.card_bench_avl.grid(row=0, column=0, padx=(0, 6), pady=6, sticky="nsew")

        ctk.CTkLabel(self.card_bench_avl, text="Nosso Sistema Otimizado (Busca Direta)", font=FONT_SECTION, text_color=COLOR_SUCCESS).pack(anchor="w", padx=16, pady=(16, 6))
        self.lbl_avl_comp = ctk.CTkLabel(self.card_bench_avl, text="Verificações Médias: -", font=FONT_LABEL, text_color=COLOR_TEXT_PRIMARY, anchor="w")
        self.lbl_avl_comp.pack(anchor="w", padx=16, pady=4)

        self.lbl_avl_tempo = ctk.CTkLabel(self.card_bench_avl, text="Tempo Médio por Busca: -", font=FONT_LABEL, text_color=COLOR_TEXT_PRIMARY, anchor="w")
        self.lbl_avl_tempo.pack(anchor="w", padx=16, pady=4)

        self.lbl_avl_altura = ctk.CTkLabel(self.card_bench_avl, text="Camadas Percorridas: -  |  Níveis Previstos: -", font=FONT_SMALL, text_color=COLOR_TEXT_MUTED, anchor="w")
        self.lbl_avl_altura.pack(anchor="w", padx=16, pady=(4, 16))

        # Card Lista Linear O(n)
        self.card_bench_linear = ctk.CTkFrame(self.painel_resultados, fg_color=COLOR_BG_DARK, corner_radius=10, border_width=1, border_color=COLOR_DANGER)
        self.card_bench_linear.grid(row=0, column=1, padx=(6, 0), pady=6, sticky="nsew")

        ctk.CTkLabel(self.card_bench_linear, text="Método Convencional (Busca Registro por Registro)", font=FONT_SECTION, text_color=COLOR_DANGER).pack(anchor="w", padx=16, pady=(16, 6))
        self.lbl_linear_comp = ctk.CTkLabel(self.card_bench_linear, text="Verificações Médias: -", font=FONT_LABEL, text_color=COLOR_TEXT_PRIMARY, anchor="w")
        self.lbl_linear_comp.pack(anchor="w", padx=16, pady=4)

        self.lbl_linear_tempo = ctk.CTkLabel(self.card_bench_linear, text="Tempo Médio por Busca: -", font=FONT_LABEL, text_color=COLOR_TEXT_PRIMARY, anchor="w")
        self.lbl_linear_tempo.pack(anchor="w", padx=16, pady=4)

        self.lbl_speedup = ctk.CTkLabel(self.card_bench_linear, text="Eficiência Comprovada: -", font=FONT_LABEL, text_color=COLOR_WARNING, anchor="w")
        self.lbl_speedup.pack(anchor="w", padx=16, pady=(4, 16))

        # Barra Resumo Inferior
        self.card_resumo_bench = ctk.CTkFrame(aba, fg_color=COLOR_BG_DARK, corner_radius=10, border_width=1, border_color=COLOR_BORDER)
        self.card_resumo_bench.pack(fill="x", padx=10, pady=(0, 6))

        self.lbl_conclusao_bench = ctk.CTkLabel(
            self.card_resumo_bench,
            text="Selecione a quantidade de cadastros e clique em 'Iniciar Teste de Velocidade' para conferir o resultado.",
            font=FONT_LABEL,
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.lbl_conclusao_bench.pack(padx=16, pady=12)

    def _disparar_benchmark(self) -> None:
        mapa_qtd = {"1.000": 1000, "2.500": 2500, "5.000": 5000, "10.000": 10000}
        escolha = self.seg_tamanho.get()
        qtd = mapa_qtd.get(escolha, 5000)

        self.lbl_conclusao_bench.configure(text=f"Executando teste comparativo com {qtd:,} cadastros... Aguarde alguns instantes.")
        self.update_idletasks()

        res = self.app.servico.executar_benchmark(qtd_elementos=qtd)

        # Atualiza Card AVL
        self.lbl_avl_comp.configure(text=f"Verificações Médias: {res['comparacoes_media_avl']} etapas")
        self.lbl_avl_tempo.configure(text=f"Tempo Médio por Busca: {res['tempo_medio_avl_us']:.3f} µs")
        self.lbl_avl_altura.configure(text=f"Camadas Percorridas: {res['altura_avl']} níveis  |  Níveis Previstos: {res['altura_max_teorica']} níveis")

        # Atualiza Card Linear
        self.lbl_linear_comp.configure(text=f"Verificações Médias: {res['comparacoes_media_linear']} etapas")
        self.lbl_linear_tempo.configure(text=f"Tempo Médio por Busca: {res['tempo_medio_linear_us']:.3f} µs")
        self.lbl_speedup.configure(text=f"Eficiência: Nosso sistema é {res['speedup_comparacoes']}x mais rápido!")

        conclusao = (
            f"[RESULTADO COM {qtd:,} CADASTROS] Enquanto o método convencional precisou examinar em média {res['comparacoes_media_linear']:.0f} registros, "
            f"o nosso sistema encontrou o cliente em apenas {res['comparacoes_media_avl']:.0f} etapas diretas! "
            f"Consumo de memória RAM: {res['memoria_pico_kb']} KB."
        )
        self.lbl_conclusao_bench.configure(text=conclusao)

    # =========================================================================
    # Helpers de Carga e Filtro
    # =========================================================================

    def _carregar_dados(self) -> None:
        diag = self.app.servico.diagnostico_arvore()
        total_nos = diag["total_nos"]
        altura = diag["altura"]
        fb_raiz = self.app.servico.obter_fator_balanceamento_raiz()
        invariante_valida = diag["invariante_valida"]

        if total_nos > 0:
            h_max_teorica = math.ceil(1.4404 * math.log2(total_nos + 2))
            sub_altura = f"Limite máximo previsto: {h_max_teorica} níveis"
        else:
            sub_altura = "Base vazia"

        self.card_total.atualizar_valor(str(total_nos))
        self.card_altura.atualizar_valor(f"Nível {altura}", novo_subtitulo=sub_altura)
        self.card_fb_raiz.atualizar_valor(f"{fb_raiz:+d}" if fb_raiz != 0 else "0")

        if invariante_valida:
            self.card_invariante.atualizar_valor("EXCELENTE", novo_subtitulo="Estrutura 100% calibrada")
        else:
            self.card_invariante.atualizar_valor("ATENÇÃO", novo_subtitulo="Necessita calibragem")

        self._todos_clientes = self.app.servico.listar_ordenado()
        self._renderizar_linhas(self._todos_clientes)

        self.tree_canvas.set_arvore(self.app.servico._core._tree.raiz)

    def _renderizar_linhas(self, clientes: list) -> None:
        for widget in self.scroll_tabela.winfo_children():
            widget.destroy()

        if not clientes:
            lbl_vazio = ctk.CTkLabel(
                self.scroll_tabela, text="Nenhum cliente cadastrado no momento.",
                font=FONT_BODY, text_color=COLOR_TEXT_MUTED
            )
            lbl_vazio.pack(pady=40)
            return

        for idx, c in enumerate(clientes):
            cor_linha = COLOR_SURFACE_DARK if idx % 2 == 0 else COLOR_BG_DARK
            linha = ctk.CTkFrame(self.scroll_tabela, fg_color=cor_linha, corner_radius=6, height=40)
            linha.pack(fill="x", pady=2)
            linha.pack_propagate(False)

            lbl_cpf = ctk.CTkLabel(linha, text=c.get("cpf_formatado", c.get("cpf")), font=FONT_LABEL, text_color=COLOR_PRIMARY, width=170, anchor="w")
            lbl_cpf.pack(side="left", padx=(16, 10))

            lbl_nome = ctk.CTkLabel(linha, text=c.get("nome", ""), font=FONT_BODY, text_color=COLOR_TEXT_PRIMARY, width=220, anchor="w")
            lbl_nome.pack(side="left", padx=10)

            lbl_email = ctk.CTkLabel(linha, text=c.get("email", ""), font=FONT_SMALL, text_color=COLOR_TEXT_SECONDARY, width=240, anchor="w")
            lbl_email.pack(side="left", padx=10)

            data_raw = c.get("data_cadastro", "")
            data_exibicao = data_raw[:19].replace("T", " ") if data_raw else "-"
            lbl_data = ctk.CTkLabel(linha, text=data_exibicao, font=FONT_SMALL, text_color=COLOR_TEXT_MUTED, anchor="w")
            lbl_data.pack(side="left", padx=10, fill="x", expand=True)

    def _aplicar_filtro(self) -> None:
        termo = self.entry_busca.get().strip().lower()
        if not termo:
            self._renderizar_linhas(self._todos_clientes)
            return

        filtrados = [
            c for c in self._todos_clientes
            if termo in c.get("nome", "").lower()
            or termo in c.get("cpf", "")
            or termo in c.get("cpf_formatado", "")
            or termo in c.get("email", "").lower()
        ]
        self._renderizar_linhas(filtrados)
