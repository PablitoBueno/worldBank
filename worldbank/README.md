# World Bank Backend API

API para acesso a dados do World Bank, com endpoints para séries temporais, ranking, correlação e previsão VAR.

## Instalação

1. Clone o repositório.
2. Instale as dependências: `pip install -r requirements.txt`
3. Copie `.env.example` para `.env` e ajuste se necessário.
4. Execute: `python run.py`

## Endpoints

- `/health` - verificação de saúde
- `/api/v1/data/indicator` - obter série temporal para indicador e lista de países
- `/api/v1/ranking/` - obter ranking de países para um indicador
- `/api/v1/correlation/` - calcular correlação entre indicadores
- `/api/v1/forecast/` - previsão VAR para um indicador

Consulte a documentação automática em `/docs` após iniciar o servidor.