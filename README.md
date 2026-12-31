# Data Pilot

Painel de vendas em Python (Streamlit + Plotly) com chat em linguagem natural via OpenRouter e chamada de ferramentas (Tool Calling). O Python realiza todos os cálculos e a IA apenas interpreta a pergunta e explica o resultado.

# Diferencial - FEATURE ADICIONADA

O app tem um .exe

## Capturas de Tela

### Painel de Vendas

![Painel de Vendas do Data Pilot](sshoots/Data_Pilot_Painel.png)

### Chat com IA (Tool Calling)

![Chat com IA do Data Pilot](sshoots/Data_Pilot_Chat.png)

### Presença de executável

![Um executável é melhor que rodar script](sshoots/Data_Pilot_Nova_Feature_Executavel.png)

## Estrutura do Projeto

data-pilot/
|-- data
|   |-- processed
|   -- raw
|       -- sales.csv
|-- src
|   |-- agent.py
|   |-- app.py
|   |-- data_prep.py
|   |-- launcher.py
|   -- metrics.py
|-- sshoots
|   |-- Data_Pilot_Chat.png
|   |-- Data_Pilot_Nova_Feature_Executavel.png
|   -- Data_Pilot_Painel.png
|-- .env
|-- .env.example
|-- .gitignore
|-- README.md
-- requirements.txt

## Como Usar

### Opção 1: Executável (Windows — usuário final)
1. Baixe e extraia o `.zip` da aba **Releases** do repositório.
2. Crie um arquivo `.env` na mesma pasta do `DataPilot.exe` contendo:
   OPENROUTER_API_KEY=sua_chave_aqui
   OPENROUTER_MODEL=openrouter/free
3. Execute `DataPilot.exe` e aguarde o painel abrir automaticamente no navegador.

### Opção 2: A partir do Código-Fonte (desenvolvedores)
1. Crie e ative um ambiente virtual.
2. Instale as dependências:
   pip install -r requirements.txt
3. Copie `.env.example` para `.env` e preencha `OPENROUTER_API_KEY`.
4. Execute a limpeza dos dados (opcional, pois o app também gera automaticamente):
   python src/data_prep.py
5. Inicie a aplicação:
   streamlit run src/app.py

### Opção 3: Gerar o Executável `.exe` (Windows — PyInstaller)
1. Com o ambiente virtual ativado, instale as dependências (incluindo o PyInstaller):
   pip install -r requirements.txt
2. Certifique-se de que o arquivo `launcher.py` está na raiz do projeto e que o `src/data_prep.py` resolve o caminho dos dados com `sys._MEIPASS`.
3. No PowerShell, dentro da pasta `data-pilot`, execute:
   pyinstaller --noconfirm --onedir --name "DataPilot" --collect-all streamlit --collect-all plotly --collect-all pandas --collect-all openai --add-data "src;src" --add-data "data;data" --add-data ".env.example;." launcher.py
4. Copie o seu arquivo `.env` para dentro de `dist\DataPilot\` e execute `dist\DataPilot\DataPilot.exe`.

## Ferramentas Disponíveis para o Modelo

- `receita_total`
- `total_pedidos`
- `ticket_medio`
- `clientes_unicos`
- `receita_media_por_cliente` (melhoria adicionada)
- `taxa_cancelamento`
