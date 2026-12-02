import os
import json

from dotenv import load_dotenv

from databricks.sdk import WorkspaceClient
from databricks_mcp import DatabricksMCPClient

load_dotenv()

# Authenticate using the Databricks CLI profile
workspace = WorkspaceClient(
    profile=os.environ["DATABRICKS_CONFIG_PROFILE"]
)

# Construct the Genie MCP endpoint
host = workspace.config.host.rstrip("/")

space_id = os.environ["GENIE_SPACE_ID"]

server_url = (
    f"{host}/api/2.0/mcp/genie/{space_id}"
)

print("Connecting to:", server_url)

# Initialize MCP client
mcp_client = DatabricksMCPClient(
    server_url=server_url,
    workspace_client=workspace
)

# MCP tools/list
tools = mcp_client.list_tools()

print("\nAvailable MCP Tools:", len(tools))

for tool in tools:

    print("\n" + "=" * 60)

    print("Tool Name:", tool.name)

    print("Description:", tool.description)

    print("Input Schema:")

    print(
        json.dumps(
            tool.inputSchema,
            indent=4
        )
    )