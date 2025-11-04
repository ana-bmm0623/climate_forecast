import os
import requests
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from dotenv import load_dotenv
from datetime import datetime
import json 

# -----------------------------------------------------------------------------
# PASSO DE CONFIGURAÇÃO: Carregar variáveis do ficheiro .env
# -----------------------------------------------------------------------------
load_dotenv()
OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY")

if not OPENWEATHER_API_KEY:
    print("Erro: A variável de ambiente OPENWEATHER_API_KEY não foi encontrada.")
    print("Por favor, verifica se criaste um ficheiro .env e se definiste a chave lá.")
    exit()

# -----------------------------------------------------------------------------
# FERRAMENTA 1: Tempo Atual
# -----------------------------------------------------------------------------
def obter_tempo_atual(cidade: str) -> str:
    """
    Esta é a função Python que é chamada quando a IA usa a ferramenta.
    Ela contacta a API OpenWeatherMap e formata a resposta.
    """
    print(f"Recebido pedido MCP para a ferramenta: obter_tempo_atual(cidade='{cidade}')")
    
    base_url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": cidade,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric",
        "lang": "pt"
    }
    
    try:
        response = requests.get(base_url, params=params)
        
        if response.status_code == 200:
            data = response.json()
            nome_cidade = data["name"]
            descricao_tempo = data["weather"][0]["description"]
            temp_atual = data["main"]["temp"]
            temp_min = data["main"]["temp_min"]
            temp_max = data["main"]["temp_max"]
            
            resultado = f"O tempo em {nome_cidade} é: {descricao_tempo}, com temperatura atual de {temp_atual}°C (mín: {temp_min}°C, máx: {temp_max}°C)."
            print(f"Resposta enviada para a IA: {resultado}")
            return resultado
            
        elif response.status_code == 404:
            print("Erro: Cidade não encontrada.")
            return f"Erro: Não consegui encontrar a cidade '{cidade}'. Por favor, verifica o nome."
        elif response.status_code == 401:
            print("Erro: Chave de API inválida (401). Verifica o ficheiro .env")
            return "Erro do servidor: A chave da API OpenWeatherMap é inválida ou não foi ativada."
        else:
            print(f"Erro desconhecido da API: {response.status_code}")
            return f"Erro: A API de clima devolveu um erro inesperado ({response.status_code})."

    except requests.exceptions.RequestException as e:
        print(f"Erro de conexão: {e}")
        return f"Erro: Não foi possível ligar à API de previsão do tempo. ({e})"
    except Exception as e:
        print(f"Erro inesperado na função: {e}")
        return f"Erro: Ocorreu um erro inesperado no servidor ao processar o pedido. ({e})"


# -----------------------------------------------------------------------------
# FERRAMENTA 2: Previsão de 5 Dias (NOVA FERRAMENTA!)
# -----------------------------------------------------------------------------
def obter_previsao_5dias(cidade: str) -> str:
    """
    Contacta a API OpenWeatherMap (endpoint /forecast) e formata
    a resposta para ser um resumo legível dos próximos dias.
    """
    print(f"Recebido pedido MCP para a ferramenta: obter_previsao_5dias(cidade='{cidade}')")
    
    # Nota: O URL base mudou de /weather para /forecast
    base_url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q": cidade,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric",
        "lang": "pt"
    }
    
    try:
        response = requests.get(base_url, params=params)
        
        if response.status_code == 200:
            data = response.json()
            nome_cidade = data["city"]["name"]
            
            # A API devolve uma lista 'list' com 40 previsões (a cada 3 horas)
            # Vamos filtrar para obter apenas as previsões do meio-dia (12:00:00)
            
            previsoes_meio_dia = []
            for previsao in data["list"]:
                # "dt_txt" é uma string como "2025-11-05 12:00:00"
                if "12:00:00" in previsao["dt_txt"]:
                    previsoes_meio_dia.append(previsao)
                    
            if not previsoes_meio_dia:
                # Se falhar (ex: API mudou), devolvemos apenas o primeiro item
                previsoes_meio_dia = [data["list"][0]]

            # Formatar a resposta para a IA
            resultado_formatado = f"Previsão do tempo para {nome_cidade} (próximos dias, ao meio-dia):\n"
            
            for item in previsoes_meio_dia:
                # Converter a data (ex: "2025-11-05 12:00:00") para um formato mais legível
                data_obj = datetime.fromisoformat(item["dt_txt"])
                # Formato: "Quarta, 05/11" (depende da língua do sistema)
                dia_formatado = data_obj.strftime("%A, %d/%m")
                
                temp = item["main"]["temp"]
                descricao = item["weather"][0]["description"]
                
                # Adiciona uma linha ao resultado
                resultado_formatado += f"* **{dia_formatado}**: {descricao} com {temp}°C.\n"
                
            print(f"Resposta enviada para a IA: {resultado_formatado}")
            return resultado_formatado

        # O tratamento de erros é idêntico à outra função
        elif response.status_code == 404:
            print("Erro: Cidade não encontrada.")
            return f"Erro: Não consegui encontrar a cidade '{cidade}'. Por favor, verifica o nome."
        elif response.status_code == 401:
            print("Erro: Chave de API inválida (401). Verifica o ficheiro .env")
            return "Erro do servidor: A chave da API OpenWeatherMap é inválida ou não foi ativada."
        else:
            print(f"Erro desconhecido da API: {response.status_code}")
            return f"Erro: A API de clima devolveu um erro inesperado ({response.status_code})."
            
    except requests.exceptions.RequestException as e:
        print(f"Erro de conexão: {e}")
        return f"Erro: Não foi possível ligar à API de previsão do tempo. ({e})"
    except Exception as e:
        print(f"Erro inesperado na função: {e}")
        return f"Erro: Ocorreu um erro inesperado no servidor ao processar o pedido. ({e})"


# -----------------------------------------------------------------------------
# INICIAR O SERVIDOR MCP
# -----------------------------------------------------------------------------
async def main():
    print("A iniciar o Servidor MCP de Clima (Com 2 Ferramentas)...")
    
    # Criar o servidor MCP
    server = Server("servidor-clima")
    
    # Registar as ferramentas disponíveis
    @server.list_tools()
    async def list_tools() -> list[Tool]:
        return [
            Tool(
                name="obter_tempo_atual",
                description="Obtém a previsão do tempo atual para uma cidade específica. É a melhor ferramenta para quando o utilizador pergunta 'como está o tempo agora'.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "cidade": {
                            "type": "string",
                            "description": "Nome da cidade para obter o tempo atual"
                        }
                    },
                    "required": ["cidade"]
                }
            ),
            Tool(
                name="obter_previsao_5dias",
                description="Obtém a previsão do tempo para os próximos 5 dias para uma cidade específica. É a melhor ferramenta para pedidos futuros (ex: 'como vai estar o tempo amanhã' ou 'previsão para o fim de semana').",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "cidade": {
                            "type": "string",
                            "description": "Nome da cidade para obter a previsão dos próximos 5 dias"
                        }
                    },
                    "required": ["cidade"]
                }
            )
        ]
    
    # Tratar as chamadas das ferramentas
    @server.call_tool()
    async def call_tool(name: str, arguments: dict) -> list[TextContent]:
        if name == "obter_tempo_atual":
            cidade = arguments.get("cidade", "")
            resultado = obter_tempo_atual(cidade)
            return [TextContent(type="text", text=resultado)]
        
        elif name == "obter_previsao_5dias":
            cidade = arguments.get("cidade", "")
            resultado = obter_previsao_5dias(cidade)
            return [TextContent(type="text", text=resultado)]
        
        else:
            raise ValueError(f"Ferramenta desconhecida: {name}")
    
    print("Ferramentas disponíveis: obter_tempo_atual, obter_previsao_5dias")
    
    # Executar o servidor usando stdio
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())