# GenAI Resume Assistant

A command-line assistant for working with resumes stored in the project's `resumes/` folder. It uses an OpenAI-compatible chat completions API through RapidRouter and can read supported files, search for terms, list resumes, and write requested summaries to `summaries/`.

## Features

- Extract text from PDF, TXT, and DOCX resumes.
- List resumes and filter by file extension.
- Search resume text case-insensitively and return matching context.
- Create or update text files in the summaries folder when requested.
- Restrict file reads to `resumes/` and writes to `summaries/`.

## Requirements

- Python 3.10 or later
- A RapidRouter API key with access to a compatible model

## Setup

From the project root, create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux, activate it with `source .venv/bin/activate` instead.

Install dependencies:

```shell
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root and add your key:

```dotenv
RAPIDROUTER_API_KEY=your_api_key_here
```

The model is optional. If omitted, the application uses `google/gemma-4-31b-it:free`:

```dotenv
RAPIDROUTER_MODEL=google/gemma-4-31b-it:free
```

Keep `.env` private; it is excluded from version control.

## Run

```shell
python main.py
```

Enter a request at the prompt, for example:

- `List the resumes`
- `Find resumes that mention Python`
- `Search Aarav_Mehta_Resume.pdf for machine learning`
- `Summarize Ananya_Kapoor.txt and save it as Ananya_Kapoor_summary.txt`

Use `help` for the built-in command examples and `exit` or `quit` to close the program. The assistant makes API requests for natural-language tasks; the file utilities and integration workflow can also be used directly without the LLM.

## Run the integration workflow

```shell
python test_integration.py
```

This workflow lists and reads the local resumes, searches each for “Python”, and writes a report to `summaries/python_resume_report.txt`. It does not call the LLM API. Running it again overwrites that report.

## Project layout

```text
.
├── main.py                 # Interactive CLI
├── llm_file_assistant.py   # RapidRouter client and tool-calling loop
├── fs_tools.py             # Resume reading, listing, searching, and summary writing
├── requirements.txt
├── resumes/                # Input PDF, TXT, and DOCX resumes
└── summaries/              # Generated summary and report files
```

## Notes

- Resume paths are resolved relative to the project directory; reads are limited to `resumes/`.
- Summary destinations are limited to `summaries/`.
- `list_files` lists files directly inside the requested resume directory; it does not recurse into subdirectories.
- Scanned PDFs without extractable text may return little or no content.
- Resume content is sent to the configured model provider when the assistant reads it for an LLM task. Use only documents you are authorized to process.
