import os
import sys
import platform
import shutil
import subprocess
from .get_ollama_path import get_ollama_path

def installed_model(model_name="llama3.2:3b") -> bool:
    ollama_cmd = get_ollama_path()
    try:
        # Runs 'ollama list' via command line, works identically on Windows, Mac, and Linux
        result = subprocess.run(
        [ollama_cmd, "list"],
        capture_output=True,
        text=True,
        check=True
        )
        return model_name in result.stdout
    except (subprocess.SubprocessError, FileNotFoundError):
        return False