import os
import json

from dotenv import load_dotenv
from databricks.sdk import WorkspaceClient
from databricks_mcp import DatabricksMCPClient

load_dotenv()

# 1. Authenticate
workspace = WorkspaceClient(
    profile=os.environ["DATABRICKS_CONFIG_PROFILE"]
)

# 2. Construct MCP endpoint
host = workspace.config.host.rstrip("/")
space_id = os.environ["GENIE_SPACE_ID"]

server_url = f"{host}/api/2.0/mcp/genie/{space_id}"

# 3. Initialize MCP client
mcp_client = DatabricksMCPClient(
    server_url=server_url,
    workspace_client=workspace
)

# 4. Discover available tools
tools = mcp_client.list_tools()

query_tool = next(
    tool for tool in tools
    if tool.name.startswith("query_space_")
)

poll_tool = next(
    tool for tool in tools
    if tool.name.startswith("poll_response_")
)

print("Query Tool:", query_tool.name)
print("Polling Tool:", poll_tool.name)

# 5. Accept natural-language query
question = input("\nAsk Genie: ")

# 6. Invoke the Genie MCP tool
result = mcp_client.call_tool(
    query_tool.name,
    arguments={"query": question}
)

# 7. Validate response
if result.isError:
    raise RuntimeError(str(result.content))

response = result.model_dump(
    mode="json",
    exclude_none=True
)

# 8. Display response
print("\nGenie MCP Response:\n")

print(json.dumps(response, indent=4))

# 9. Save response
os.makedirs("results", exist_ok=True)

with open(
    "results/genie_mcp_response.json",
    "w"
) as file:
    json.dump(response, file, indent=4)