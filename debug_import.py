try:
    from mcp_manager import MCPManager
    print("Successfully imported MCPManager")
except ImportError as e:
    print(f"Failed to import MCPManager: {e}")
