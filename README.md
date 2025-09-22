# Enhanced Python-Based Command Terminal

A simple, cross-platform terminal-like CLI with natural language shortcuts, history, and basic file operations — all in a single Python file (`main.PY`).

## Requirements
- Python 3.8+
- Recommended on Windows (optional for Tab-completion):
  - `pyreadline3` for better readline support

Install optional dependency (Windows only):
```bash
pip install pyreadline3
```

## Run
From the project directory:
```bash
python main.py
```
You should see a prompt like:
```
Welcome to the Enhanced Python-Based Command Terminal.
Supports standard commands, natural language, history (up/down), and auto-completion (Tab).
AI-Terminal:<folder>$
```

## Built-in Commands
- `ls [-l]` — list directory contents
- `cd <dir>` — change directory
- `pwd` — print working directory
- `mkdir <dir>` — create directory
- `rm <path>` — remove file or directory
- `system` — show system info (CPU, memory)
- `history` — show command history
- `exit` — quit

## Natural Language Examples
You can type plain English; the app interprets and runs the appropriate command.

- Create folders
  - `create a folder named images`
  - `create project`
  - `make new folder "my project"` (quotes allow multi-word names)

- List directory
  - `list`
  - `list the files`
  - `show all contents`

- Navigate
  - `enter downloads`
  - `go inside "my project"`
  - `go back` / `go up` / `parent directory`

- Delete
  - `delete the folder images`
  - `remove file notes.txt`
  - `delete "my project"`

- System & info
  - `show system status`
  - `cpu usage`
  - `memory usage`

- Misc
  - `where am I`
  - `tell me the history`

## Notes
- On Windows, Python’s built-in `readline` is unavailable. The app gracefully disables Tab-completion unless `pyreadline3` is installed.
- The app only manipulates files within the current working directory and subdirectories when using its commands.

## Project Structure
```
HacKATHON/
  ├─ main.PY        # CLI app
  └─ README.md      # This file
```

## License
MIT


