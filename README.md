PDF to Structured JSON Parser
Overview
This project parses a PDF file and converts it into a structured JSON format. The JSON output
preserves page-level hierarchy, detects sections and sub-sections, and classifies content into
paragraphs, tables, and charts.
Requirements
• Python 3.8 or higher
• Virtual environment recommended
Installation
1. Clone or download this repository and navigate into the project folder.
2. Create a virtual environment:
 python -m venv venv
3. Activate the virtual environment:
 On Windows:
 venv\Scripts\activate
 On Mac/Linux:
 source venv/bin/activate
4. Install dependencies:
 pip install -r requirements.txt
Usage
1. Place your input PDF file (e.g., sample.pdf) in the project folder.
2. Run the program:
 python main.py
3. The output will be saved as parsed_output.json in the same folder.
Output Structure
The JSON file contains page number, content blocks with type (paragraph, table, chart), section
and sub-section names, and extracted text or table/chart data.
{
 "page_number": 2,
 "content": [
 {
 "type": "paragraph",
 "section": "MONTHLY MARKET UPDATE",
 "sub_section": "Macro Economy & Event Update",
 "text": "Macro-Economic Indicators May-25 Apr-25 ..."
 },
 {
 "type": "table",
 "section": "MONTHLY MARKET UPDATE",
 "sub_section": "Consumption",
 "description": "Extracted table on page 2",
 "table_data": [
 ["Indicator", "May-25", "Apr-25", "Mar-25"],
 ["Two-wheeler sales (%YoY)", "-16.7", "11.4", "-9.0"]
 ]
 }
 ]
}