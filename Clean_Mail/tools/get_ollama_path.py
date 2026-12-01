import os
import sys
import platform
import shutil
import subprocess

def get_ollama_path() -> str:
    #Check system path
    if shutil.which("ollama"):
        return "ollama"

    #  Check platform-specific default paths (including Homebrew for Mac)
    system = platform.system()
    if system == "Darwin":
        mac_paths = [
            "/opt/homebrew/bin/ollama",  # Apple Silicon Homebrew path
            "/usr/local/bin/ollama",  # Intel Mac Homebrew path
        ]
        for path in mac_paths:
            if os.path.exists(path):
                return path
    elif system == "Windows":
        local_app_data = os.environ.get("LOCALAPPDATA", "")
        path = os.path.join(local_app_data, "Programs", "Ollama", "ollama.exe")
        if os.path.exists(path):
            return path
    elif system == "Linux":
        linux_paths = [
            os.path.expanduser("~/.local/bin/ollama"),
            "/usr/local/bin/ollama"
        ]
        for path in linux_paths:
            if os.path.exists(path):
                return path

    return None