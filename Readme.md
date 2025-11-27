# MCP Parser Project

This project processes CSV files using a custom parser and MCP server simulation.  
The code reads contact data, validates phone numbers, classifies them, and outputs a parsed dataset.

---

## 📂 Project Structure

project-root/
│
├── src/
│ ├── classifier.py # Classifies phone numbers or data entries
│ ├── mcp_server.py # MCP simulation server
│ ├── parser.py # Main CSV parser script
│ └── init.py
│
├── sample.csv # Input sample file
├── sample_parsed.csv # Example parsed output
├── output.csv # Actual generated output
├── test_mcp_simulation.py # Code for testing server behavior
├── requirements.txt # Project dependencies
└── README.md # Project documentation

---

## ▶️ How to Run

### 1️⃣ Create and activate a virtual environment

```sh
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python src/parser.py --input sample.csv --output output.csv
python src/mcp_server.py
python src/test_mcp_simulation.py



```
