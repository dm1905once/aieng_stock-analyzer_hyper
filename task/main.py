import json

from charset_normalizer.md import annotations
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
    #{
    #    "type": "mcp",
    #    "server_label": "AlphaVantage",
    #    "server_description": "Enables LLMs to interact with real-time and historical stock market data.",
    #    "server_url": "https://mcp.alphavantage.co/mcp",
    #    "allowed_tools": ["TOOL_CALL", "TOOL_LIST"],
    #},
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
    input="Analyze the provided stock data for 'AAPL' (last 3 months) and produce a graphwith code_interpreter."
)

#output_content_as_json = json.loads(response.model_dump_json(indent=2))  # this is a dict

if hasattr(response, 'output') and isinstance(response.output, list):
    for output_item in response.output:
        if getattr(output_item, 'type') == 'message':
            message_content = output_item.content[0]
            break

    for annotation in message_content.annotations:
        file_id = annotation.file_id
        container_id = annotation.container_id

if file_id and container_id:
    chart = client.containers.files.content.retrieve(file_id, container_id=container_id)
    with open(" stock_image.png", "wb") as f:
        f.write(chart.read())
else:
    print("Unable to retrieve chart")


# saving full response to file
output_file_name = f"../salida_p4_{int(time.time())}.json"
with open(output_file_name, "w", encoding="utf-8") as f:
    f.write(response.model_dump_json(indent=2))