"""
CodeMate Hackathon - Problem Statement 1
Enhanced AI Powered Python-Based Command Terminal
Includes all mandatory and optional features.
"""
import os
import shutil
import platform
import psutil
from datetime import datetime
import stat
try:    
    import readline
except ImportError:
    readline = None

class EnhancedPythonTerminal:
    def __init__(self):
        self.current_directory = os.getcwd()
        self.command_history = []
        self.known_commands = [
            "ls", "cd", "pwd", "mkdir", "rm", "system", 
            "help", "history", "exit", "ai"
        ]
        self.setup_readline()

    def setup_readline(self):
        """Configures the readline library for history and auto-completion."""
        if readline is None:
            return
        try:
            # Set up the completer function
            readline.set_completer(self.completer)
            # Enable Tab for auto-completion
            readline.parse_and_bind("tab: complete")
        except Exception:
            pass

    def completer(self, text, state):
        """Auto-completer for commands and file paths."""
        # Completes commands
        line = readline.get_line_buffer()
        if not line or line.isspace():
            options = [cmd for cmd in self.known_commands if cmd.startswith(text)]
        else:
            # Completes file/directory paths
            basedir = os.path.dirname(line.split()[-1])
            if basedir == '':
                basedir = '.'
            
            options = []
            try:
                for item in os.listdir(basedir):
                    if item.startswith(text):
                        item_path = os.path.join(basedir, item)
                        if os.path.isdir(item_path):
                            options.append(item + '/')
                        else:
                            options.append(item)
            except (FileNotFoundError, PermissionError):
                pass

        if state < len(options):
            return options[state]
        else:
            return None

    def execute_command(self, command):
        """Processes and executes a given command."""
        self.command_history.append(command)
        parts = command.strip().split()
        if not parts:
            return ""

        cmd = parts[0].lower()
        args = parts[1:]

        # Route to the correct command handler
        if cmd == "ls":
            return self.cmd_ls(args)
        elif cmd == "cd":
            return self.cmd_cd(args)
        elif cmd == "pwd":
            return self.cmd_pwd(args)
        elif cmd == "mkdir":
            return self.cmd_mkdir(args)
        elif cmd == "rm":
            return self.cmd_rm(args)
        elif cmd == "system":
            return self.cmd_system(args)
        elif cmd == "help":
            return self.cmd_help(args)
        elif cmd == "history":
            return self.cmd_history(args)
        elif cmd == "exit":
            return "Goodbye!"
        else:
            # If it's not a known command, treat it as a natural language query
            return self.handle_natural_language(command)

    def handle_natural_language(self, query):
        """
        Simulates an AI model interpreting natural language.
        In a real application, this would call an external AI service.
        """
        query_lc = query.lower().strip()
        words = query_lc.split()

        # Helper: extract quoted name if present (supports "name" or 'name')
        def extract_quoted_name(text):
            in_double = '"' in text
            in_single = "'" in text
            if in_double:
                try:
                    start = text.index('"') + 1
                    end = text.index('"', start)
                    return text[start:end]
                except ValueError:
                    return None
            if in_single:
                try:
                    start = text.index("'") + 1
                    end = text.index("'", start)
                    return text[start:end]
                except ValueError:
                    return None
            return None

        def token_after(anchors):
            for anchor in anchors:
                if anchor in words:
                    idx = words.index(anchor)
                    if idx + 1 < len(words):
                        return words[idx + 1]
            return None

        def phrase_after(anchors):
            # Returns joined phrase after the first occurrence of any anchor
            for anchor in anchors:
                if anchor in words:
                    idx = words.index(anchor)
                    if idx + 1 < len(words):
                        return " ".join(words[idx + 1:]).strip()
            return None

        def sanitize_name(name):
            if not name:
                return None
            fillers = {"the", "a", "an", "folder", "directory", "file", "files", "called", "named"}
            tokens = [t for t in name.split() if t not in fillers]
            if not tokens:
                return None
            candidate = " ".join(tokens)
            return candidate

        def name_from_named_or_tail():
            # 1) quoted name
            quoted = extract_quoted_name(query)
            if quoted:
                return quoted.strip()
            # 2) after "named" phrase
            named_phrase = phrase_after(["named"]) or token_after(["named"])
            named_phrase = sanitize_name(named_phrase) if named_phrase else None
            if named_phrase:
                return named_phrase
            # 3) last non-stopword token (fallback)
            stopwords = {"the", "a", "an", "folder", "directory", "file", "files", "into", "inside", "to", "called"}
            for w in reversed(words):
                if w not in stopwords:
                    return w
            return None

        try:
            # Create directory (supports: create/make/new [folder|directory] NAME, or create NAME)
            if "create" in words or "make" in words or "new" in words:
                name = None
                if "folder" in words or "directory" in words:
                    name = phrase_after(["folder", "directory"]) or token_after(["folder", "directory"]) or name_from_named_or_tail()
                else:
                    # assume a directory when object not provided
                    name = phrase_after(["create", "make", "new"]) or token_after(["create", "make", "new"]) or name_from_named_or_tail()
                name = sanitize_name(name)
                if name:
                    return self.cmd_mkdir([name])
                else:
                    return self.cmd_mkdir([])

            # List files / contents (supports: list/show files/contents/items)
            if "list" in words or "show" in words or "display" in words:
                if ("files" in words or "contents" in words or "content" in words or "items" in words or "everything" in words or "all" in words):
                    return self.cmd_ls([])
                # If user just says "list" with no object, default to files
                if "list" in words and len(words) == 1:
                    return self.cmd_ls([])

            # Delete/remove file or folder (supports multi-word names)
            if "delete" in words or "remove" in words or "rm" in words:
                name = extract_quoted_name(query) or phrase_after(["folder", "directory", "file"]) or phrase_after(["delete", "remove", "rm"]) or name_from_named_or_tail()
                name = sanitize_name(name)
                if name:
                    return self.cmd_rm([name])

            # Change directory
            if ("go" in words and ("inside" in words or "into" in words or "to" in words)) or ("enter" in words) or ("open" in words) or ("cd" in words) or ("change" in words and "directory" in words):
                # Back/up/parent
                if ("back" in words) or ("up" in words) or ("parent" in words) or (".." in words):
                    return self.cmd_cd([".."])
                name = extract_quoted_name(query) or phrase_after(["inside", "into", "to", "enter", "open", "cd"]) or token_after(["inside", "into", "to", "enter", "open", "cd"]) or name_from_named_or_tail()
                name = sanitize_name(name)
                if name:
                    return self.cmd_cd([name])

            # Current directory question
            if ("what" in words and "current" in words and "directory" in words) or ("where" in words and "am" in words) or ("where" in words and "are" in words and "we" in words):
                return self.cmd_pwd([])

            # History
            if ("history" in words) or ("tell" in words and "history" in words) or ("show" in words and "history" in words):
                return self.cmd_history([])

            # System information
            if ("system" in words and ("info" in words or "information" in words or "status" in words)) or ("cpu" in words) or ("memory" in words) or ("usage" in words) or ("resources" in words):
                return self.cmd_system([])
        except Exception:
            pass

        return "AI: Command not understood. Please try a standard command or rephrase your request. Type 'help' for a list of commands."

    # --- Standard Command Implementations ---
    def cmd_ls(self, args):
        if '-l' in args:
            try:
                path = self.current_directory
                files = os.listdir(path)
                output_lines = []
                for filename in sorted(files):
                    filepath = os.path.join(path, filename)
                    try:
                        file_stats = os.stat(filepath)
                        permissions = stat.filemode(file_stats.st_mode)
                        links = file_stats.st_nlink
                        owner = 'user'
                        group = 'group'
                        size = file_stats.st_size
                        mod_time = datetime.fromtimestamp(file_stats.st_mtime).strftime('%b %d %H:%M')
                        line = f"{permissions} {links:>2} {owner:<8} {group:<8} {size:>8} {mod_time} {filename}"
                        output_lines.append(line)
                    except FileNotFoundError:
                        continue
                return "\n".join(output_lines)
            except Exception as e:
                return f"ls: error: {e}"
        else:
            try:
                items = os.listdir(self.current_directory)
                return "  ".join(sorted(items))
            except Exception as e:
                return f"ls: error: {e}"

    def cmd_cd(self, args):
        if not args:
            return "cd: missing operand"
        new_dir = os.path.join(self.current_directory, args[0])
        if not os.path.isdir(new_dir):
            return f"cd: {args[0]}: No such file or directory"
        os.chdir(new_dir)
        self.current_directory = os.getcwd()
        return ""

    def cmd_pwd(self, args):
        return self.current_directory

    def cmd_mkdir(self, args):
        if not args:
            return "mkdir: missing operand"
        dir_path = os.path.join(self.current_directory, args[0])
        try:
            os.makedirs(dir_path, exist_ok=True)
            return f"Directory '{args[0]}' created."
        except Exception as e:
            return f"mkdir: error creating directory: {e}"

    def cmd_rm(self, args):
        if not args:
            return "rm: missing operand"
        item_path = os.path.join(self.current_directory, args[0])
        if not os.path.exists(item_path):
            return f"rm: cannot remove '{args[0]}': No such file or directory"
        try:
            if os.path.isdir(item_path):
                shutil.rmtree(item_path)
                return f"Removed directory: {args[0]}"
            else:
                os.remove(item_path)
                return f"Removed file: {args[0]}"
        except Exception as e:
            return f"rm: error removing '{args[0]}': {e}"

    def cmd_system(self, args):
        info = [
            f"System: {platform.system()} {platform.release()}",
            f"CPU Usage: {psutil.cpu_percent()}%",
            f"Memory Usage: {psutil.virtual_memory().percent}%"
        ]
        return "\n".join(info)

    def cmd_help(self, args):
        return """
Available Commands:
  ls [-l]          - List directory contents
  cd <dir>         - Change directory
  pwd              - Print working directory
  mkdir <dir>      - Create directory
  rm <path>        - Remove file or directory
  system           - Show system information
  history          - Show command history
  exit             - Exit the terminal

Natural Language (examples you can type):
  Create folders
    - create a folder named images
    - create project
    - make new folder "my project"    (quotes allow multi-word names)

  List directory
    - list
    - list the files
    - show all contents

  Navigate
    - enter downloads
    - go inside "my project"
    - go back / go up / parent directory

  Delete files/folders
    - delete the folder images
    - remove file notes.txt
    - delete "my project"

  System & info
    - show system status
    - cpu usage
    - memory usage

  Misc
    - where am I
    - tell me the history
        """

    def cmd_history(self, args):
        return "\n".join(f"{i+1}  {cmd}" for i, cmd in enumerate(self.command_history[:-1]))

def main():
    """Main function to run the enhanced terminal."""
    terminal = EnhancedPythonTerminal()
    print("Welcome to the Enhanced Python-Based Command Terminal.", flush=True)
    print("Supports standard commands, natural language, history (up/down), and auto-completion (Tab).", flush=True)
    while True:
        try:
            prompt_text = f"AI-Terminal:{os.path.basename(terminal.current_directory)}$ "
            command = input(prompt_text)
            output = terminal.execute_command(command)
            
            if command.lower() == 'exit':
                if output:
                    print(output, flush=True)
                break
            
            if output:
                print(output, flush=True)
                
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!", flush=True)
            break

if __name__ == "__main__":
    main()
