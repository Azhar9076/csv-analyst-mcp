from mcp.server import MCPServer
import analyzer 


# intialize the MCP Server
mcp = MCPServer('CSV analyzer')


@mcp.tool()
def load_data():
    """Loading the dataset"""
    return analyzer.load_data()

@mcp.tool()
def summary():
    """Get a summary of the CSV file"""
    return analyzer.summary()

@mcp.tool()
def get_columns():
    """Get columns information"""
    return analyzer.get_columns()

@mcp.tool()
def get_missing_values():
    """Get missing values information from dataset"""
    return analyzer.get_missing_values()

@mcp.tool()
def get_data_types():
    """Get data types information from the dataset"""
    return analyzer.get_data_types()

@mcp.tool()
def get_top_products():
    """Get top products information from the dataset"""
    return analyzer.get_top_products()

# MCP Server Running
if __name__ == '__main__':
    mcp.run()

