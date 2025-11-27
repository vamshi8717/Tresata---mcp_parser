import sys
import os

# Add src to path
sys.path.append(os.path.join(os.getcwd(), 'src'))

from mcp_server import classify_file, parse_file

# Create a sample file if not exists
sample_path = os.path.abspath("sample.csv")
if not os.path.exists(sample_path):
    with open(sample_path, "w") as f:
        f.write("ph_nb,company_col\n+1 123-456-7890,Test Inc.")

print("Testing classify_file...")
try:
    # FastMCP tools might be async or wrapped. 
    # If wrapped, they might need to be called via 'run' or similar, 
    # but often they are just decorated functions.
    # Let's try calling directly.
    result = classify_file(sample_path)
    print(f"Result: {result}")
except Exception as e:
    print(f"Error calling classify_file: {e}")

print("\nTesting parse_file...")
try:
    result = parse_file(sample_path)
    print(f"Result: {result}")
except Exception as e:
    print(f"Error calling parse_file: {e}")
