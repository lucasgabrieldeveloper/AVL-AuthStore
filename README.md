# AVL-AuthStore

Sistema de Cadastro e Autenticação de Clientes com Armazenamento em Memória (RAM), estruturado sobre uma **Árvore AVL (Adelson-Velsky e Landis)** atuando como **Dicionário Chave-Valor** de alta performance, acompanhado de uma **Interface Gráfica Moderna (GUI)** construída com `CustomTkinter` e `CTkMessagebox`.

Garante que todas as operações de busca, inserção e remoção ocorram em tempo **$O(\log n)$** no pior caso, com rebalanceamento imediato, suporte a alta concorrência, visualização geométrica 2D interativa, algoritmos avançados de consulta e telemetria comparativa em tempo real.

---

## 1. Arquitetura e Estrutura do Projeto

O projeto adota estrita separação de responsabilidades (MVC): a camada visual (View) consome a fachada de serviços (Controller) que opera a Árvore AVL em memória (Model).

```
AVL-AuthStore/
├── main.py                          # Ponto de entrada da aplicação Desktop GUI (CustomTkinter)
├── cli.py                           # Interface de Linha de Comando (CLI alternativa)
├── requirements.txt                 # Dependências (customtkinter, CTkMessagebox, pytest)
├── README.md                        # Documentação técnica completa
│
├── gui/                             # Camada de Interface Gráfica (View)
│   ├── __init__.py                  # Exportação da janela AppWindow
│   ├── app_window.py                # Janela mestre e orquestrador de navegação entre telas
│   ├── theme.py                     # Design System moderno Dark Mode (cores, tipografia, espaçamentos)
│   ├── components.py                # Componentes reutilizáveis (CPFEntry e MetricCard)
│   ├── tree_canvas.py               # Visualizador 2D interativo da árvore e simulador de rotações
│   └── screens/                     # Telas (Frames) da aplicação
│       ├── __init__.py
│       ├── login_screen.py          # Tela A: Login / Autenticação (RF02)
│       ├── cadastro_screen.py       # Tela B: Cadastro de Novo Cliente (RF01)
│       ├── dashboard_screen.py      # Tela C: Dashboard e Menu Principal (Pós-Login)
│       ├── atualizar_screen.py      # Tela D: Atualização de Dados Cadastrais (RF04)
│       └── metricas_screen.py       # Tela E: Métricas, Visualização 2D e Telemetria
│
├── services/                        # Camada de Integração para a Interface Gráfica
│   ├── __init__.py
│   └── user_service.py              # Fachada unificada UserDictionaryService
│
├── avl_authstore/                   # Núcleo da Estrutura de Dados e Lógica de Negócio (Model)
│   ├── __init__.py
│   ├── models.py                    # ClientePayload e AVLNode (Order-Statistic Tree)
│   ├── avl_tree.py                  # Árvore AVL com rotações, remoções, Range Query e Order-Statistics
│   ├── service.py                   # UserDictionaryService com sincronização RLock e Telemetria
│   ├── security.py                  # Hashing PBKDF2-HMAC-SHA256 e salts criptográficos
│   └── utils.py                     # Validações, sanitização de CPF e renderizador ASCII
│
└── tests/                           # Suíte de Testes Unitários e de Integração (Pytest)
    ├── __init__.py
    ├── test_rotations.py            # Validação das 4 rotações (LL, RR, LR, RL)
    ├── test_balancing.py            # Prova matemática de O(log n) sob inserção massiva
    ├── test_deletion.py             # Casos de remoção (folha, 1 filho, 2 filhos e rebalanceamento)
    ├── test_service.py              # Requisitos RF01-RF06 e teste multithread (50 threads)
    ├── test_gui_service_integration.py # Contratos de tipo da camada de serviço da GUI
    └── test_advanced_algorithms.py  # Testes de Range Query, Order-Statistics e Telemetria
```

---

## 2. Invariante e Regras de Balanceamento (Estritas)

### Convenção do Fator de Balanceamento (FB)
$$\text{FB}(\text{nó}) = \text{altura}(\text{subárvore esquerda}) - \text{altura}(\text{subárvore direita})$$

- $\text{FB} > 0$: Subárvore esquerda mais alta (pesada à esquerda).
- $\text{FB} < 0$: Subárvore direita mais alta (pesada à direita).
- $\text{FB} = 0$: Subárvores perfeitamente equilibradas.

### Invariante AVL
Para todo nó $v$ da árvore:
$$|\text{FB}(v)| \le 1$$
Se após uma inserção ou remoção $|\text{FB}(v)| > 1$, o rebalanceamento é disparado **imediatamente** na subida da pilha de recursão.

### As 4 Rotações Manuais
1. **Rotação Simples à Direita (LL)**: Disparada quando $\text{FB}(v) > 1$ e $\text{FB}(v.\text{esquerda}) \ge 0$.
2. **Rotação Simples à Esquerda (RR)**: Disparada quando $\text{FB}(v) < -1$ e $\text{FB}(v.\text{direita}) \le 0$.
3. **Rotação Dupla à Direita (LR)**: Disparada quando $\text{FB}(v) > 1$ e $\text{FB}(v.\text{esquerda}) < 0$.
4. **Rotação Dupla à Esquerda (RL)**: Disparada quando $\text{FB}(v) < -1$ e $\text{FB}(v.\text{direita}) > 0$.

---

## 3. Funcionalidades Avançadas Implementadas

### A. Algoritmos Avançados na Árvore AVL
1. **Busca por Intervalo (*Range Query*) em $O(\log n + k)$**:
   - `buscar_intervalo(cpf_inicio, cpf_fim)`: Poda subárvores que estão fora da faixa e retorna apenas os nós elegíveis em ordem crescente sem escanear a base completa.
2. **Order-Statistic Tree ($O(\log n)$)**:
   - `obter_k_esimo(k)` (*Select*): Localiza o $k$-ésimo menor cliente cadastrado na base em tempo puramente logarítmico.
   - `obter_rank(cpf)` (*Rank*): Determina a posição ordinal exata ($1$ a $N$) de um cliente na base.
3. **Navegação Imediata (*Antecessor e Sucessor In-Order*) em $O(\log n)$**:
   - `obter_sucessor(cpf)` e `obter_antecessor(cpf)`: Permite navegar para o registro imediatamente anterior ou posterior sem carregar toda a tabela.

### B. Visualização Gráfica Didática 2D e Simulador de Rotações
- **Canvas 2D Vetorial (`TreeCanvas`)**:
  - Posicionamento In-Order anti-colisão (as arestas e os nós nunca se cruzam).
  - Cores semânticas para identificação imediata:
    - **Verde (`#10B981`)**: Nó com $\text{FB} = 0$ (Equilíbrio ideal).
    - **Azul/Índigo (`#3B82F6`)**: Nó com $\text{FB} = \pm 1$ (Balanceado dentro da invariante).
    - **Vermelho (`#EF4444`)**: Violação de invariante ($|\text{FB}| > 1$).
  - **Interatividade Total**: Clique em qualquer nó no Canvas para inspecionar no painel lateral o CPF completo, nome, e-mail, altura, FB, tamanho da subárvore e posição ordinal (rank).
  - **Simulador Didático**: Botões interativos para simular os 4 casos canônicos de rotação (LL, RR, LR e RL) com explicações conceituais de como a estrutura foi rebalanceada.

### C. Telemetria e Benchmark em Tempo Real
- **Microbenchmark Empírico**:
  - Compara a busca na **Árvore AVL $O(\log n)$** contra a **Busca Linear em Lista $O(n)$**.
  - Permite escolher amostras de $1.000$, $2.500$, $5.000$ e $10.000$ nós.
  - Mede em tempo real:
    - Comparações médias de chaves por busca ($\approx 12$ comparações na AVL vs $\approx 2.500$ na lista linear).
    - Tempo médio de consulta em microssegundos ($\mu s$).
    - Fator de aceleração (*Speedup* de mais de $150\times$).
    - Consumo real de memória RAM rastreado via `tracemalloc`.

---

## 4. Instruções de Instalação e Execução

### Pré-requisitos
- Python 3.10 ou superior.

### 1. Criar e Ativar Ambiente Virtual
```powershell
python -m venv .venv

# No Windows:
.\.venv\Scripts\activate

# No Linux ou macOS:
source .venv/bin/activate
```

### 2. Instalar Dependências
```powershell
pip install -r requirements.txt
```

### 3. Executar a Aplicação Desktop com Interface Gráfica
```powershell
python main.py
```

Para já iniciar a aplicação com clientes cadastrados para teste imediato do visualizador e das métricas:
```powershell
python main.py --demo
```

### 4. Executar a Suíte Completa de Testes Pytest
```powershell
pytest -v
```
*(Executa 35 testes unitários e de integração cobrindo rotações, provas matemáticas de complexidade $O(\log n)$, remoções, concorrência com 50 threads, Range Queries, Order-Statistics e microbenchmarking).*
