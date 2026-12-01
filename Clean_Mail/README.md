# Clean Mail


---

## Description
Clean Mail is a local-first, privacy-focused desktop utility developed as a final project for CS50’s Introduction to Computer Science. Designed to streamline workplace communication, the application acts as an on-demand AI writing assistant directly inside Microsoft Outlook. Rather than relying on cloud-based AI services that send sensitive email drafts to external servers, Clean Mail runs entirely offline using a local Ollama instance and the Llama 3.2 language model. With a single global hotkey (`Ctrl + Space`), users can transform rough notes, fragmented bullet points, or casual drafts into polished, professional emails without leaving their inbox.

## Key Features and Design Decisions

### 1. Local-First AI Inference & Strict Prompt Engineering
Privacy and speed were the primary motivations behind running inference locally via Ollama rather than calling external cloud APIs. To ensure the rewritten emails are immediately usable without manual editing, Clean Mail wraps user drafts in a strict system prompt instructing Llama 3.2 to act as a professional email assistant—fixing grammar, spelling, and tone while preserving the core message and stripping out any conversational filler.

### 2. Pre-Flight Environment Validation
Before listening for hotkeys or attempting to process text, Clean Mail runs a sequence of automated environment checks to prevent runtime crashes and provide clear diagnostic feedback:
- **Toggle Control (`settings.txt`):** Reads a simple boolean configuration flag (`True`/`False`) so users can easily enable or disable the background listener without terminating or uninstalling the script.
- **Ollama & Model Verification:** Checks whether the Ollama executable is installed and accessible on the system, then verifies that the `llama3.2` model has been pulled locally.
- **Application State Detection:** Confirms that Microsoft Outlook is actively running so the global hotkey only triggers when the target email client is open.

### 3. Seamless Hotkey Workflow (`Ctrl + Space`)
Once all pre-flight checks pass, Clean Mail runs silently in the background. After typing a rough draft or bullet points inside an Outlook compose window, pressing `Ctrl + Space` automatically captures the draft body, passes it to the local Llama 3.2 model for rewriting, and replaces the rough text with the refined, professional version.

### 4. Modular File Structure and Implementation
To keep the codebase clean, readable, and easy to debug, I separated the pre-flight checks and Outlook interaction logic into dedicated modules inside a `tools/` package:

- `clean_mail.py`: The main entry point of the application. It coordinates startup validation checks, listens for the `Ctrl + Space` hotkey, isolates the user's draft from any quoted email history (if replying), sends the text to Llama 3.2 with the system prompt, and automatically replaces the Outlook body with the rewritten email while preserving any existing reply thread and clipboard contents.
- `tools/script_permission.py`: Reads `settings.txt` to check whether the script is currently enabled or disabled.
- `settings.txt`: A lightweight configuration file storing the enabled/disabled boolean state (`True` or `False`) for the script.
- `tools/get_ollama_path.py`: Locates the local Ollama binary on the system to confirm installation before execution.
- `tools/installed_model.py`: Queries Ollama to verify that `llama3.2` is downloaded and ready for inference.
- `tools/is_outlook_running.py`: Inspects active system processes to check whether Microsoft Outlook is currently open.
- `tools/get_body.py`: Handles extracting the user's rough draft text from the active Outlook window and returning the formatted output.

## Challenges and Reflections
The main technical challenge was coordinating interactions across separate desktop layers—capturing a global keyboard shortcut, reading text from an active Outlook window, and waiting for local LLM generation—without freezing the user interface or accidentally triggering outside of Outlook. Breaking each prerequisite check into its own small, single-responsibility module inside `tools/` made troubleshooting significantly easier and reinforced good software design practices.

