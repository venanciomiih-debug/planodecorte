"""
Otimizador de Corte Profissional - MadeiraMestre Pro
Sistema avançado de otimização de corte com algoritmo de bin packing
Desenvolvido com Streamlit
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Rectangle
import numpy as np
from dataclasses import dataclass
from typing import List, Tuple, Optional
import json

# Configuração da página
st.set_page_config(
    page_title="Otimizador de Corte - MadeiraMestre Pro",
    page_icon="✂️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS customizado
st.markdown("""
<style>
    .main {
        background-color: #FBF6EE;
    }
    .stButton>button {
        background-color: #C9A84C;
        color: #2C1A0E;
        font-weight: bold;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 4px;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #E8C97A;
        transform: translateY(-2px);
    }
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 8px;
        border-left: 4px solid #C9A84C;
        box-shadow: 0 2px 8px rgba(44, 26, 14, 0.1);
    }
    .efficiency-high {
        background: #1A5C2A;
        color: white;
        padding: 1rem;
        border-radius: 4px;
        margin: 1rem 0;
    }
    .efficiency-medium {
        background: #d97706;
        color: white;
        padding: 1rem;
        border-radius: 4px;
        margin: 1rem 0;
    }
    .efficiency-low {
        background: #8B2020;
        color: white;
        padding: 1rem;
        border-radius: 4px;
        margin: 1rem 0;
    }
    h1 {
        color: #2C1A0E;
        font-family: 'Georgia', serif;
    }
    h2, h3 {
        color: #5C3A1E;
    }
    .stDataFrame {
        border: 1px solid #D4A574;
    }
</style>
""", unsafe_allow_html=True)

# Classes de dados
@dataclass
class Piece:
    """Representa uma peça a ser cortada"""
    id: int
    name: str
    width: float
    height: float
    quantity: int
    allow_rotation: bool = True
    color: str = "#C4956A"

@dataclass
class PlacedPiece:
    """Representa uma peça posicionada em uma chapa"""
    piece: Piece
    x: float
    y: float
    width: float
    height: float
    rotated: bool = False
    instance_id: int = 0

@dataclass
class Board:
    """Representa uma chapa com peças posicionadas"""
    width: float
    height: float
    pieces: List[PlacedPiece]
    
    def get_efficiency(self) -> float:
        """Calcula eficiência de aproveitamento da chapa"""
        board_area = self.width * self.height
        used_area = sum(p.width * p.height for p in self.pieces)
        return (used_area / board_area * 100) if board_area > 0 else 0

class CutOptimizer:
    """Algoritmo de otimização de corte usando bin packing guilhotina"""
    
    def __init__(self, board_width: float, board_height: float, 
                 saw_kerf: float = 0.3, margin: float = 1.0):
        self.board_width = board_width
        self.board_height = board_height
        self.saw_kerf = saw_kerf
        self.margin = margin
        self.usable_width = board_width - 2 * margin
        self.usable_height = board_height - 2 * margin
        
    def optimize(self, pieces: List[Piece]) -> List[Board]:
        """Otimiza o corte das peças usando algoritmo guilhotina"""
        # Expande peças por quantidade
        all_pieces = []
        piece_id = 0
        for piece in pieces:
            for i in range(piece.quantity):
                all_pieces.append({
                    'piece': piece,
                    'instance_id': piece_id,
                    'width': piece.width,
                    'height': piece.height
                })
                piece_id += 1
        
        # Ordena por área (maior primeiro) para melhor empacotamento
        all_pieces.sort(key=lambda p: p['width'] * p['height'], reverse=True)
        
        boards = []
        unplaced = all_pieces.copy()
        
        # Empacota peças em chapas
        while unplaced:
            board = self._pack_board(unplaced)
            boards.append(board)
            
            # Remove peças já posicionadas
            placed_ids = {p.instance_id for p in board.pieces}
            unplaced = [p for p in unplaced if p['instance_id'] not in placed_ids]
        
        return boards
    
    def _pack_board(self, pieces: List[dict]) -> Board:
        """Empacota peças em uma única chapa usando algoritmo guilhotina"""
        placed = []
        free_rects = [{'x': 0, 'y': 0, 'width': self.usable_width, 'height': self.usable_height}]
        
        for piece_data in pieces:
            if any(p.instance_id == piece_data['instance_id'] for p in placed):
                continue
            
            piece = piece_data['piece']
            best_fit = None
            best_rect = None
            best_rotated = False
            
            # Tenta encaixar em cada retângulo livre
            for rect in free_rects:
                # Orientação normal
                if piece.width <= rect['width'] and piece.height <= rect['height']:
                    waste = (rect['width'] * rect['height']) - (piece.width * piece.height)
                    if best_fit is None or waste < best_fit:
                        best_fit = waste
                        best_rect = rect
                        best_rotated = False
                
                # Orientação rotacionada (se permitido)
                if piece.allow_rotation and piece.height <= rect['width'] and piece.width <= rect['height']:
                    waste = (rect['width'] * rect['height']) - (piece.width * piece.height)
                    if best_fit is None or waste < best_fit:
                        best_fit = waste
                        best_rect = rect
                        best_rotated = True
            
            if best_rect is not None:
                w = piece.height if best_rotated else piece.width
                h = piece.width if best_rotated else piece.height
                
                placed.append(PlacedPiece(
                    piece=piece,
                    x=best_rect['x'],
                    y=best_rect['y'],
                    width=w,
                    height=h,
                    rotated=best_rotated,
                    instance_id=piece_data['instance_id']
                ))
                
                # Remove retângulo usado e adiciona novos retângulos livres
                free_rects.remove(best_rect)
                
                # Divisão guilhotina horizontal
                if best_rect['width'] > w + self.saw_kerf:
                    free_rects.append({
                        'x': best_rect['x'] + w + self.saw_kerf,
                        'y': best_rect['y'],
                        'width': best_rect['width'] - w - self.saw_kerf,
                        'height': h
                    })
                
                # Divisão guilhotina vertical
                if best_rect['height'] > h + self.saw_kerf:
                    free_rects.append({
                        'x': best_rect['x'],
                        'y': best_rect['y'] + h + self.saw_kerf,
                        'width': best_rect['width'],
                        'height': best_rect['height'] - h - self.saw_kerf
                    })
        
        return Board(width=self.usable_width, height=self.usable_height, pieces=placed)

def render_board(board: Board, board_number: int, margin: float = 1.0):
    """Renderiza uma chapa com matplotlib"""
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Fundo da chapa
    board_rect = Rectangle((0, 0), board.width, board.height, 
                           linewidth=2, edgecolor='#8B5E3C', 
                           facecolor='#F0DEC5', zorder=1)
    ax.add_patch(board_rect)
    
    # Grid de fundo
    for x in np.arange(0, board.width, 10):
        ax.axvline(x, color='#D4A574', alpha=0.3, linewidth=0.5, zorder=2)
    for y in np.arange(0, board.height, 10):
        ax.axhline(y, color='#D4A574', alpha=0.3, linewidth=0.5, zorder=2)
    
    # Renderiza cada peça
    colors = ['#C4956A', '#8B5E3C', '#C9A84C', '#D4A574', '#5C3A1E', 
              '#8B6914', '#A0724A', '#B8945F', '#7A5230', '#9C7A54']
    
    for i, piece in enumerate(board.pieces):
        color = colors[piece.piece.id % len(colors)]
        
        rect = Rectangle((piece.x, piece.y), piece.width, piece.height,
                         linewidth=1.5, edgecolor='#2C1A0E', 
                         facecolor=color, alpha=0.85, zorder=3)
        ax.add_patch(rect)
        
        # Label da peça
        center_x = piece.x + piece.width / 2
        center_y = piece.y + piece.height / 2
        
        # Nome
        ax.text(center_x, center_y + piece.height * 0.1, piece.piece.name[:15],
               ha='center', va='center', fontsize=9, fontweight='bold',
               color='white', zorder=4)
        
        # Dimensões
        dim_text = f"{piece.width:.0f}×{piece.height:.0f}cm"
        ax.text(center_x, center_y - piece.height * 0.15, dim_text,
               ha='center', va='center', fontsize=7,
               color='white', alpha=0.9, zorder=4)
        
        # Indicador de rotação
        if piece.rotated:
            ax.text(center_x, center_y - piece.height * 0.35, "↻",
                   ha='center', va='center', fontsize=12,
                   color='#FFD700', fontweight='bold', zorder=4)
    
    # Configurações do plot
    ax.set_xlim(-5, board.width + 5)
    ax.set_ylim(-5, board.height + 5)
    ax.set_aspect('equal')
    ax.set_xlabel('Largura (cm)', fontsize=10, fontweight='bold')
    ax.set_ylabel('Altura (cm)', fontsize=10, fontweight='bold')
    
    efficiency = board.get_efficiency()
    title = f"Chapa {board_number} — Aproveitamento: {efficiency:.1f}%"
    ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
    
    # Adiciona dimensões da chapa
    ax.text(board.width/2, -3, f"{board.width:.0f} cm",
           ha='center', va='top', fontsize=10, fontweight='bold', color='#5C3A1E')
    ax.text(-3, board.height/2, f"{board.height:.0f} cm",
           ha='right', va='center', fontsize=10, fontweight='bold', 
           color='#5C3A1E', rotation=90)
    
    ax.grid(False)
    ax.set_facecolor('#FBF6EE')
    fig.patch.set_facecolor('#FBF6EE')
    
    plt.tight_layout()
    return fig

# Inicialização do estado da sessão
if 'pieces' not in st.session_state:
    st.session_state.pieces = []
if 'optimized_boards' not in st.session_state:
    st.session_state.optimized_boards = None
if 'piece_counter' not in st.session_state:
    st.session_state.piece_counter = 0

# Header
st.title("✂️ Otimizador de Corte Profissional")
st.markdown("**Sistema Avançado de Otimização com Algoritmo de Bin Packing Guilhotina**")
st.markdown("---")

# Sidebar - Configurações
with st.sidebar:
    st.header("⚙️ Configurações da Chapa")
    
    board_width = st.number_input("Largura da Chapa (cm)", 
                                   min_value=50.0, max_value=500.0, 
                                   value=275.0, step=1.0)
    
    board_height = st.number_input("Altura da Chapa (cm)", 
                                    min_value=50.0, max_value=500.0, 
                                    value=185.0, step=1.0)
    
    saw_kerf = st.number_input("Espessura da Serra (mm)", 
                                min_value=0.0, max_value=10.0, 
                                value=3.0, step=0.1) / 10
    
    margin = st.number_input("Margem de Segurança (cm)", 
                             min_value=0.0, max_value=10.0, 
                             value=1.0, step=0.5)
    
    st.markdown("---")
    
    st.header("📊 Estatísticas")
    
    total_pieces = sum(p.quantity for p in st.session_state.pieces)
    total_area = sum(p.width * p.height * p.quantity / 10000 for p in st.session_state.pieces)
    
    st.metric("Total de Peças", f"{total_pieces}")
    st.metric("Área Total", f"{total_area:.2f} m²")
    
    board_area = (board_width * board_height) / 10000
    estimated_boards = int(np.ceil(total_area / board_area)) if board_area > 0 else 0
    st.metric("Chapas Estimadas", f"{estimated_boards}")
    
    st.markdown("---")
    
    # Botões de ação
    if st.button("📁 Carregar Exemplo", use_container_width=True):
        st.session_state.pieces = [
            Piece(0, "Tampa Superior", 160, 60, 2, True, "#C4956A"),
            Piece(1, "Lateral Esquerda", 60, 220, 2, True, "#8B5E3C"),
            Piece(2, "Lateral Direita", 60, 220, 2, True, "#C9A84C"),
            Piece(3, "Prateleira", 58, 30, 6, True, "#D4A574"),
            Piece(4, "Porta Superior", 70, 72, 4, True, "#5C3A1E"),
            Piece(5, "Porta Inferior", 70, 62, 4, True, "#8B6914"),
            Piece(6, "Divisória Central", 58, 220, 1, True, "#A0724A"),
            Piece(7, "Fundo", 155, 218, 1, True, "#B8945F"),
        ]
        st.session_state.piece_counter = 8
        st.session_state.optimized_boards = None
        st.rerun()
    
    if st.button("🗑️ Limpar Tudo", use_container_width=True):
        st.session_state.pieces = []
        st.session_state.optimized_boards = None
        st.session_state.piece_counter = 0
        st.rerun()

# Tabs principais
tab1, tab2, tab3 = st.tabs(["📋 Peças", "⚡ Otimização", "📊 Análise"])

with tab1:
    st.header("Lista de Peças")
    
    # Adicionar nova peça
    with st.expander("➕ Adicionar Nova Peça", expanded=len(st.session_state.pieces) == 0):
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            new_name = st.text_input("Nome da Peça", value="Nova Peça", key="new_piece_name")
        
        with col2:
            new_width = st.number_input("Largura (cm)", min_value=1.0, max_value=400.0, 
                                       value=60.0, step=1.0, key="new_piece_width")
        
        with col3:
            new_height = st.number_input("Altura (cm)", min_value=1.0, max_value=400.0, 
                                        value=40.0, step=1.0, key="new_piece_height")
        
        col4, col5, col6 = st.columns([1, 1, 2])
        
        with col4:
            new_qty = st.number_input("Quantidade", min_value=1, max_value=1000, 
                                     value=1, step=1, key="new_piece_qty")
        
        with col5:
            new_rotate = st.checkbox("Permitir Rotação", value=True, key="new_piece_rotate")
        
        with col6:
            if st.button("➕ Adicionar Peça", use_container_width=True):
                new_piece = Piece(
                    id=st.session_state.piece_counter,
                    name=new_name,
                    width=new_width,
                    height=new_height,
                    quantity=new_qty,
                    allow_rotation=new_rotate
                )
                st.session_state.pieces.append(new_piece)
                st.session_state.piece_counter += 1
                st.session_state.optimized_boards = None
                st.success(f"✓ Peça '{new_name}' adicionada!")
                st.rerun()
    
    # Tabela de peças
    if st.session_state.pieces:
        st.markdown("### Peças Cadastradas")
        
        pieces_data = []
        for i, piece in enumerate(st.session_state.pieces):
            area = (piece.width * piece.height * piece.quantity) / 10000
            pieces_data.append({
                "#": i + 1,
                "Nome": piece.name,
                "Largura (cm)": f"{piece.width:.0f}",
                "Altura (cm)": f"{piece.height:.0f}",
                "Quantidade": piece.quantity,
                "Área (m²)": f"{area:.3f}",
                "Rotação": "✓" if piece.allow_rotation else "✗"
            })
        
        df = pd.DataFrame(pieces_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Botões de ação para peças
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            piece_to_delete = st.selectbox("Selecionar peça para remover", 
                                          options=range(len(st.session_state.pieces)),
                                          format_func=lambda x: st.session_state.pieces[x].name)
        
        with col2:
            if st.button("🗑️ Remover Peça Selecionada"):
                st.session_state.pieces.pop(piece_to_delete)
                st.session_state.optimized_boards = None
                st.success("✓ Peça removida!")
                st.rerun()
    else:
        st.info("📝 Nenhuma peça cadastrada. Adicione peças ou carregue um exemplo.")

with tab2:
    st.header("Otimização de Corte")
    
    if st.session_state.pieces:
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col2:
            if st.button("⚡ CALCULAR OTIMIZAÇÃO", use_container_width=True, type="primary"):
                with st.spinner("Calculando plano de corte otimizado..."):
                    optimizer = CutOptimizer(board_width, board_height, saw_kerf, margin)
                    st.session_state.optimized_boards = optimizer.optimize(st.session_state.pieces)
                st.success("✓ Otimização concluída com sucesso!")
                st.rerun()
        
        st.markdown("---")
        
        # Mostrar resultados se já otimizado
        if st.session_state.optimized_boards:
            boards = st.session_state.optimized_boards
            
            # Métricas gerais
            total_boards = len(boards)
            board_area = (board_width * board_height) / 10000
            total_board_area = total_boards * board_area
            
            total_used = sum(
                sum(p.width * p.height for p in board.pieces) / 10000 
                for board in boards
            )
            total_waste = total_board_area - total_used
            avg_efficiency = (total_used / total_board_area * 100) if total_board_area > 0 else 0
            
            # Alerta de eficiência
            if avg_efficiency >= 85:
                st.markdown(f"""
                <div class="efficiency-high">
                    <strong>✓ Excelente aproveitamento!</strong><br>
                    Eficiência de {avg_efficiency:.1f}% — Otimização acima de 85%
                </div>
                """, unsafe_allow_html=True)
            elif avg_efficiency >= 70:
                st.markdown(f"""
                <div class="efficiency-medium">
                    <strong>⚠ Bom aproveitamento</strong><br>
                    Eficiência de {avg_efficiency:.1f}% — Considere ajustar dimensões para melhor eficiência
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="efficiency-low">
                    <strong>⚠ Baixo aproveitamento</strong><br>
                    Eficiência de {avg_efficiency:.1f}% — Revise as dimensões das peças
                </div>
                """, unsafe_allow_html=True)
            
            # Métricas em colunas
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Chapas Usadas", f"{total_boards}")
            
            with col2:
                st.metric("Aproveitamento Médio", f"{avg_efficiency:.1f}%")
            
            with col3:
                st.metric("Desperdício Total", f"{total_waste:.2f} m²")
            
            with col4:
                cost_per_m2 = 45.0  # R$ por m²
                savings = total_waste * cost_per_m2
                st.metric("Economia Estimada", f"R$ {savings:.2f}")
            
            st.markdown("---")
            
            # Renderizar cada chapa
            for i, board in enumerate(boards, 1):
                st.markdown(f"### 📋 Chapa {i}")
                
                col1, col2, col3 = st.columns(3)
                
                board_used = sum(p.width * p.height for p in board.pieces) / 10000
                board_waste = board_area - board_used
                board_eff = board.get_efficiency()
                
                with col1:
                    st.metric(f"Peças", f"{len(board.pieces)}")
                
                with col2:
                    st.metric(f"Área Usada", f"{board_used:.2f} m²")
                
                with col3:
                    st.metric(f"Sobra", f"{board_waste:.2f} m²")
                
                # Renderizar visualização
                fig = render_board(board, i, margin)
                st.pyplot(fig)
                plt.close(fig)
                
                st.markdown("---")
    else:
        st.info("📝 Adicione peças na aba 'Peças' antes de otimizar.")

with tab3:
    st.header("Análise Detalhada")
    
    if st.session_state.optimized_boards:
        boards = st.session_state.optimized_boards
        
        # Resumo por chapa
        st.markdown("### 📊 Resumo por Chapa")
        
        board_summary = []
        for i, board in enumerate(boards, 1):
            board_area = (board_width * board_height) / 10000
            board_used = sum(p.width * p.height for p in board.pieces) / 10000
            board_waste = board_area - board_used
            efficiency = board.get_efficiency()
            
            board_summary.append({
                "Chapa": f"Chapa {i}",
                "Peças": len(board.pieces),
                "Área Usada (m²)": f"{board_used:.3f}",
                "Sobra (m²)": f"{board_waste:.3f}",
                "Eficiência (%)": f"{efficiency:.1f}",
            })
        
        df_summary = pd.DataFrame(board_summary)
        st.dataframe(df_summary, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        
        # Lista detalhada de peças
        st.markdown("### 📋 Lista Detalhada de Corte")
        
        all_pieces_detail = []
        for board_num, board in enumerate(boards, 1):
            for piece in board.pieces:
                all_pieces_detail.append({
                    "Chapa": f"Chapa {board_num}",
                    "Peça": piece.piece.name,
                    "Largura (cm)": f"{piece.width:.1f}",
                    "Altura (cm)": f"{piece.height:.1f}",
                    "X (cm)": f"{piece.x:.1f}",
                    "Y (cm)": f"{piece.y:.1f}",
                    "Rotacionado": "Sim" if piece.rotated else "Não"
                })
        
        df_detail = pd.DataFrame(all_pieces_detail)
        st.dataframe(df_detail, use_container_width=True, hide_index=True)
        
        # Exportar CSV
        csv = df_detail.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Baixar CSV",
            data=csv,
            file_name="plano_de_corte.csv",
            mime="text/csv",
            use_container_width=True
        )
        
        st.markdown("---")
        
        # Análise de desperdício
        st.markdown("### 📉 Análise de Desperdício")
        
        total_pieces_cut = sum(len(board.pieces) for board in boards)
        board_area = (board_width * board_height) / 10000
        total_board_area = len(boards) * board_area
        total_used = sum(
            sum(p.width * p.height for p in board.pieces) / 10000 
            for board in boards
        )
        total_waste = total_board_area - total_used
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3 style="color: #C9A84C; margin: 0;">{total_pieces_cut}</h3>
                <p style="margin: 0; font-size: 0.9em;">Peças Cortadas</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h3 style="color: #1A5C2A; margin: 0;">{total_used:.2f} m²</h3>
                <p style="margin: 0; font-size: 0.9em;">Área Utilizada</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <h3 style="color: #8B2020; margin: 0;">{total_waste:.2f} m²</h3>
                <p style="margin: 0; font-size: 0.9em;">Área Desperdiçada</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            cost_per_m2 = 45.0
            total_cost = total_board_area * cost_per_m2
            st.markdown(f"""
            <div class="metric-card">
                <h3 style="color: #5C3A1E; margin: 0;">R$ {total_cost:.2f}</h3>
                <p style="margin: 0; font-size: 0.9em;">Custo Total Material</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Gráfico de eficiência
        st.markdown("### 📈 Eficiência por Chapa")
        
        efficiencies = [board.get_efficiency() for board in boards]
        board_labels = [f"Chapa {i+1}" for i in range(len(boards))]
        
        fig_eff, ax_eff = plt.subplots(figsize=(10, 5))
        bars = ax_eff.bar(board_labels, efficiencies, color='#C9A84C', alpha=0.8, edgecolor='#8B5E3C', linewidth=2)
        
        # Linha de referência 85%
        ax_eff.axhline(y=85, color='#1A5C2A', linestyle='--', linewidth=2, label='Meta 85%')
        
        ax_eff.set_ylabel('Aproveitamento (%)', fontsize=12, fontweight='bold')
        ax_eff.set_xlabel('Chapas', fontsize=12, fontweight='bold')
        ax_eff.set_title('Eficiência de Aproveitamento por Chapa', fontsize=14, fontweight='bold', pad=15)
        ax_eff.set_ylim(0, 100)
        ax_eff.legend()
        ax_eff.grid(axis='y', alpha=0.3)
        ax_eff.set_facecolor('#FBF6EE')
        fig_eff.patch.set_facecolor('#FBF6EE')
        
        # Adicionar valores nas barras
        for bar, eff in zip(bars, efficiencies):
            height = bar.get_height()
            ax_eff.text(bar.get_x() + bar.get_width()/2., height,
                       f'{eff:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        st.pyplot(fig_eff)
        plt.close(fig_eff)
        
    else:
        st.info("⚡ Execute a otimização na aba 'Otimização' para ver a análise detalhada.")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #8B5E3C; font-size: 0.9em;">
    <strong>MadeiraMestre Pro</strong> — Sistema Profissional de Otimização de Corte<br>
    Desenvolvido com algoritmo de Bin Packing Guilhotina
</div>
""", unsafe_allow_html=True)
