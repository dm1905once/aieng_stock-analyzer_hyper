from openai import OpenAI
import dotenv
import os
import time

dotenv.load_dotenv()

# set up the openai client
client = OpenAI(
    api_key=os.getenv("LITELLM_API_KEY"),
    base_url=os.getenv("LITELLM_BASE_URL")
)

# set up tools
tools = [
    {
        "type": "mcp",
        "server_label": "AlphaVantage",
        "server_description": "Enables LLMs to interact with real-time and historical stock market data.",
        "server_url": "https://mcp.alphavantage.co/mcp",
        "require_approval": "never",
        "allowed_tools": ["TOOL_CALL", "TOOL_LIST"],
        "authorization": os.getenv("ALPHAVANTAGE_API_KEY")
    },
    {
              "type": "web_search"
              #"filters": { "allowed_domains": ["www.alphavantage.co"]}
    },
    {
            "type": "code_interpreter",
            "container": {"type": "auto", "memory_limit": "4g"}
    }
]

# instructions
with open("instructions", "r", encoding="utf-8") as f:
    instructions = f.read()

# request
response = client.responses.create(
    model="gpt-4o-mini",
    instructions=instructions,
    tools=tools,
    max_tool_calls=4,
    input="Retrieve monthly stock data for 'AAPL' (last 3 months), then analyze with code_interpreter."
)

print(response.output)

# saving full response to file
output_file_name = f"../salida_p3_{int(time.time())}.json"
with open(output_file_name, "w", encoding="utf-8") as f:
    f.write(response.model_dump_json(indent=2))