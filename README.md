# Servidor MCP de Clima ☀️🌧️

Este é um servidor MCP (Model Context Protocol) que fornece previsões meteorológicas usando a API OpenWeatherMap.

## 🛠️ Configuração

### 1. Instalar Dependências

```powershell
# Ativar o ambiente virtual
.\venv\Scripts\Activate.ps1

# As dependências já devem estar instaladas, mas se necessário:
pip install mcp requests python-dotenv
```

### 2. Configurar a API Key

Cria um ficheiro `.env` na pasta do projeto com:

```
OPENWEATHER_API_KEY=a_tua_chave_aqui
```

### 3. Configurar no Claude Desktop

**IMPORTANTE**: Servidores MCP não são executados diretamente no terminal. Eles precisam ser configurados no Claude Desktop.

#### No Windows:

1. Abre o ficheiro de configuração do Claude Desktop:
   ```
   %APPDATA%\Claude\claude_desktop_config.json
   ```

2. Adiciona a seguinte configuração:

```json
{
  "mcpServers": {
    "servidor-clima": {
      "command": "C:\\Users\\marqu\\OneDrive\\Documentos\\MCP\\climate_forecast\\venv\\Scripts\\python.exe",
      "args": [
        "C:\\Users\\marqu\\OneDrive\\Documentos\\MCP\\climate_forecast\\servidor_clima.py"
      ],
      "env": {
        "OPENWEATHER_API_KEY": "SUBSTITUI_PELA_TUA_CHAVE_AQUI"
      }
    }
  }
}
```

3. **Substitui `SUBSTITUI_PELA_TUA_CHAVE_AQUI`** pela tua chave real da OpenWeatherMap

4. Reinicia o Claude Desktop completamente (fecha todas as janelas)

5. Abre o Claude Desktop novamente e verifica se o servidor aparece conectado

## 🚀 Como Usar

Depois de configurado no Claude Desktop, podes perguntar:

- "Como está o tempo em Lisboa agora?"
- "Qual é a previsão para Porto nos próximos dias?"
- "Vai chover em Faro amanhã?"

## 🔧 Ferramentas Disponíveis

1. **obter_tempo_atual**: Obtém o tempo atual para uma cidade
2. **obter_previsao_5dias**: Obtém a previsão dos próximos 5 dias

## ⚠️ Nota Importante

**Não tentes executar o servidor diretamente no terminal!** 

Os servidores MCP comunicam via JSON-RPC e só funcionam quando conectados a um cliente MCP como o Claude Desktop. Se executares `python servidor_clima.py` diretamente, ele ficará à espera de mensagens JSON-RPC formatadas corretamente, não de texto normal.

## 🐛 Resolução de Problemas

### O servidor não aparece no Claude Desktop?

1. Verifica que o caminho para o Python e o script estão corretos
2. Confirma que a API key está definida
3. Olha para os logs do Claude Desktop em: `%APPDATA%\Claude\logs`

### Erros de API?

- Verifica que a tua API key da OpenWeatherMap está ativa
- Confirma que tens créditos disponíveis na tua conta OpenWeather
