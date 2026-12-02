# Supply Chain MCP POC

## Project objective

Demonstrate interoperability between different
AI clients and a single Databricks Genie Agent
through Model Context Protocol.

## Databricks resources

Catalog: main
Schema: mcp_poc
View: inventory_risk

## Instructions

- Use Python for local scripts.
- Use uv for Python dependency management.
- Never hardcode authentication credentials.
- Use the configured Genie MCP server for
  supply-chain business questions.
- Do not generate inventory values.
- Do not modify Databricks data.
- Verify results using the MCP tool response.
- Save generated reports under results/.