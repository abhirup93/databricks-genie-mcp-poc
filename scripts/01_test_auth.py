import os

from dotenv import load_dotenv
from databricks.sdk import WorkspaceClient

load_dotenv()

workspace = WorkspaceClient(
    profile=os.environ["DATABRICKS_CONFIG_PROFILE"]
)

# Validate the authenticated user
user = workspace.current_user.me()

print("Authentication successful")
print("Workspace:", workspace.config.host)
print("User:", user.user_name)

# List accessible catalogs
print("\nAvailable catalogs:")

for catalog in workspace.catalogs.list():
    print(catalog.name)