# 🪵 Otimizador de Corte Profissional - MadeiraMestre Pro

Sistema avançado de otimização de corte para marcenaria usando algoritmo de **Bin Packing Guilhotina** com Streamlit.

## ✨ Recursos

- ⚡ **Algoritmo Guilhotina Avançado** - Otimização real de bin packing com rotação automática
- 📊 **Visualização Gráfica Completa** - Renderização de cada chapa com peças posicionadas
- 🎯 **Eficiência em Tempo Real** - Cálculo de aproveitamento, desperdício e economia
- 📈 **Análise Detalhada** - Gráficos, tabelas e exportação CSV
- 🔄 **Rotação Inteligente** - Permite rotação de 90° para maximizar o encaixe
- 💾 **Exportação** - Baixe o plano de corte em CSV
- 🎲 **Exemplo Pronto** - Carrega automaticamente um projeto de cozinha com 8 tipos de peças

## 🚀 Instalação

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

ou instale manualmente:

```bash
pip install streamlit pandas matplotlib numpy
```

### 2. Executar o aplicativo

```bash
streamlit run otimizador_corte_streamlit.py
```

O aplicativo abrirá automaticamente no navegador em `http://localhost:8501`

## 📖 Como Usar

### Passo 1: Configurar a Chapa
No menu lateral, configure:
- Largura da chapa (ex: 275 cm)
- Altura da chapa (ex: 185 cm)
- Espessura da serra (ex: 3 mm)
- Margem de segurança (ex: 1 cm)

### Passo 2: Adicionar Peças
Na aba **"📋 Peças"**:
- Clique em "➕ Adicionar Nova Peça"
- Preencha nome, largura, altura e quantidade
- Marque "Permitir Rotação" se a peça pode ser girada 90°
- Ou clique em "📁 Carregar Exemplo" para testar com um projeto pronto

### Passo 3: Otimizar
Na aba **"⚡ Otimização"**:
- Clique no botão **"⚡ CALCULAR OTIMIZAÇÃO"**
- Veja o plano de corte otimizado com cada chapa renderizada
- Cada peça é mostrada com nome, dimensões e indicador de rotação

### Passo 4: Analisar
Na aba **"📊 Análise"**:
- Visualize resumo por chapa
- Veja lista detalhada de todas as peças com coordenadas X, Y
- Analise gráficos de eficiência
- Baixe o plano em CSV

## 🎨 Recursos Visuais

- **Cores por tipo de peça** - Cada peça tem cor única para fácil identificação
- **Grid de fundo** - Facilita visualização de medidas
- **Indicador de rotação (↻)** - Mostra quando a peça foi girada 90°
- **Dimensões na peça** - Largura × Altura em cada retângulo
- **Eficiência por chapa** - Porcentagem no cabeçalho de cada visualização

## 🧮 Algoritmo de Otimização

O sistema usa **Guillotine Bin Packing** com as seguintes características:

1. **Ordenação por área** - Peças maiores primeiro para melhor empacotamento
2. **Best Fit** - Escolhe o retângulo livre com menor desperdício
3. **Rotação opcional** - Testa ambas orientações (0° e 90°)
4. **Divisão guilhotina** - Cortes sempre em linha reta (horizontal ou vertical)
5. **Kerf (espessura da serra)** - Considera perda de material no corte
6. **Margem de segurança** - Espaço nas bordas da chapa

## 📊 Métricas Calculadas

- **Aproveitamento (%)** = (Área Usada / Área Total) × 100
- **Desperdício** = Área Total - Área Usada
- **Economia Estimada** = Desperdício × R$ 45/m²
- **Eficiência por Chapa** - Individualizada para cada chapa

## 🎯 Níveis de Eficiência

- ✅ **≥ 85%** - Excelente aproveitamento (verde)
- ⚠️ **70-85%** - Bom aproveitamento (laranja)
- ⚠️ **< 70%** - Baixo aproveitamento (vermelho)

## 📁 Exemplo Pré-Carregado

O projeto exemplo contém uma **cozinha completa** com:
- 2× Tampa Superior (160×60 cm)
- 4× Laterais (60×220 cm)
- 6× Prateleiras (58×30 cm)
- 8× Portas (70×72 e 70×62 cm)
- 1× Divisória Central (58×220 cm)
- 1× Fundo (155×218 cm)

**Total: 24 peças** em aproximadamente **3 chapas** com ~87% de aproveitamento

## 🛠️ Tecnologias Utilizadas

- **Streamlit** - Interface web interativa
- **Pandas** - Manipulação de dados tabulares
- **Matplotlib** - Visualização gráfica das chapas
- **NumPy** - Cálculos numéricos

## 📝 Estrutura do Código

```
otimizador_corte_streamlit.py
├── Classes de Dados
│   ├── Piece - Representa uma peça
│   ├── PlacedPiece - Peça com posição X,Y
│   └── Board - Chapa com peças posicionadas
├── CutOptimizer
│   ├── optimize() - Função principal
│   └── _pack_board() - Algoritmo guilhotina
├── render_board() - Renderização com matplotlib
└── Interface Streamlit (3 abas)
```

## 🔧 Personalização

Para ajustar cores, edite a lista `colors` na função `render_board()`:

```python
colors = ['#C4956A', '#8B5E3C', '#C9A84C', ...]
```

Para alterar o custo por m², edite:

```python
cost_per_m2 = 45.0  # R$ por m²
```

## 📞 Suporte

Para reportar bugs ou sugerir melhorias, abra uma issue no repositório.

## 📄 Licença

Este projeto é de código aberto e está disponível sob a licença MIT.

---

**Desenvolvido com 🪵 para marceneiros profissionais**
