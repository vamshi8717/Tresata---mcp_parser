from mcp.server.fastmcp import FastMCP
import pandas as pd
import sys
import os

# Import our logic
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from classifier import classify_column
from parser import process_csv

mcp = FastMCP("SemanticColumnParser")

@mcp.tool()
def classify_file(file_path: str) -> str:
    """
    Classifies the columns of a CSV file into semantic types.
    Returns a JSON string mapping column names to types.
    """
    try:
        if not os.path.exists(file_path):
            return f"Error: File not found at {file_path}"
            
        df = pd.read_csv(file_path)
        results = {}
        for col in df.columns:
            results[col] = classify_column(df[col])
        return str(results)
    except Exception as e:
        return f"Error: {e}"

@mcp.tool()
def parse_file(file_path: str) -> str:
    """
    Parses a CSV file based on semantic types.
    Returns the path to the generated output file.
    """
    try:
        if not os.path.exists(file_path):
            return f"Error: File not found at {file_path}"
            
        # Generate output path
        base, ext = os.path.splitext(file_path)
        output_path = f"{base}_parsed{ext}"
        
        result_path = process_csv(file_path, output_path)
        if result_path:
            return f"Successfully parsed file. Output saved to: {result_path}"
        else:
            return "Failed to parse file."
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    mcp.run()
