# LLM File Assistant

A Python project that combines **file system tools** (read, list, write, search) with an **LLM** via function calling. The assistant can read resumes (PDF, TXT, DOCX), list and filter files, search for keywords, and write summary or output files based on natural-language queries.

## Learning Objectives

- **LLM function calling / tool use**: The LLM decides when to call which tool and with what arguments.
- **Structured tool interfaces**: Each tool has a clear signature and returns a consistent structure (e.g. `dict` with `success`, `content`, `metadata`).
- **File I/O and parsing**: Reading PDF/TXT/DOCX, listing directories, writing files, and searching text with context.
- **Error handling**: Tools return structured errors instead of raising; the LLM can interpret and report them.

## Project Structure

```
llm-file-assistant/
├── fs_tools.py           # Part A: core file system tools
├── llm_file_assistant.py # Part B: LLM integration + tool calling
├── requirements.txt
├── README.md
├── resumes/              # Sample resume files (TXT, DOCX)
│   ├── resume_john_doe.txt
│   ├── resume_jane_smith.txt
│   ├── resume_alex_chen.txt
│   ├── resume_sam_wilson.txt
│   ├── resume_maria_garcia.txt
│   ├── resume_robin_kumar.txt
│   ├── resume_chris_lee.docx
│   └── resume_jordan_taylor.docx
└── scripts/
    └── create_sample_docx.py  # Optional: regenerate sample DOCX files
```

## Setup

1. **Clone or download** the repository.

2. **Create a virtual environment** (recommended):

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

4. **Set your OpenAI API key** (required for the LLM assistant):

   - Create a `.env` file in the project root with:
     ```env
     OPENAI_API_KEY=sk-your-key-here
     ```
   - Or set the environment variable `OPENAI_API_KEY` in your shell.

## Usage

### Interactive assistant

Run the LLM File Assistant from the project root (so that paths like `resumes/` resolve correctly):

```bash
python llm_file_assistant.py
```

Then try natural-language queries, for example:

- **"Read all resumes in the resumes folder"** — Lists files in `resumes/`, then reads each and returns content.
- **"Find resumes mentioning Python experience"** — Lists resumes, searches for "Python" (or similar) in them, and reports which files match.
- **"Create a summary file for resume_john_doe.pdf"** — Reads that file (or `resume_john_doe.txt` if you use the TXT sample), then writes a summary to a new file.

Type `quit` or `exit` to stop.

### Using the file tools directly

You can import and use the tools from `fs_tools` in your own scripts:

```python
from fs_tools import read_file, list_files, write_file, search_in_file

# Read a resume
result = read_file("resumes/resume_john_doe.txt")
print(result["content"], result["metadata"])

# List PDFs and TXTs in a directory
files = list_files("resumes", extension=".txt")
for f in files:
    print(f["name"], f["size_bytes"], f["modified_iso"])

# Search for a keyword
search_result = search_in_file("resumes/resume_jane_smith.txt", "Python")
print(search_result["total_count"], search_result["matches"])

# Write a file
write_result = write_file("output/summary.txt", "Summary content...")
print(write_result["success"], write_result.get("error"))
```

## Core Tools (Part A)

| Tool            | Description |
|-----------------|-------------|
| `read_file(filepath)` | Reads PDF, TXT, or DOCX; returns extracted text and metadata (path, size, modified). Handles errors gracefully. |
| `list_files(directory, extension=None)` | Lists files in a directory; optional filter by extension (e.g. `.pdf`, `.txt`). Returns name, path, size, modified date. |
| `write_file(filepath, content)` | Writes content to a file; creates parent directories if needed. Returns success/failure. |
| `search_in_file(filepath, keyword)` | Case-insensitive keyword search in file content; returns matches with surrounding context. |

## LLM Integration (Part B)

- **Provider**: OpenAI (model: `gpt-4o-mini` by default; configurable in code).
- **Mechanism**: OpenAI function calling. Tools are declared with names, descriptions, and parameters; the model requests tool calls; the app runs the corresponding function and returns results for the model to summarize.
- **Flow**: User query → LLM → optional tool calls → tool results → LLM → final answer (possibly after several rounds).

## Sample Data

The `resumes/` folder contains **8 dummy resumes** (6 TXT, 2 DOCX). You can add your own PDFs; the assistant supports `.pdf`, `.txt`, and `.docx`. To regenerate the DOCX samples:

```bash
python scripts/create_sample_docx.py
```

## Dependencies

- **openai** – OpenAI API client (for chat and tool calling).
- **python-dotenv** – Load `OPENAI_API_KEY` from `.env`.
- **pypdf** – PDF text extraction.
- **python-docx** – DOCX text extraction.

See `requirements.txt` for versions.

## Deliverables Checklist

- [x] Source code with documentation (`fs_tools.py`, `llm_file_assistant.py`)
- [x] `requirements.txt` with dependencies
- [x] Sample data: 5–10 dummy resume files in `resumes/`
- [x] README with setup and usage instructions
- [ ] Demo video (2–3 minutes) showing tool calling in action
- [ ] GitHub link (when you push the repo)

## License

Use this project for learning and assignment submission as permitted by your course.
