# ╔═════════════════════════════════════════════════════════════╗
# ║                         Clean Mail                          ║
# ║                        Version: 1.0                         ║
# ║                     Created By : Shamik Bhadra              ║
# ╚═════════════════════════════════════════════════════════════╝

import sys
import time
import subprocess
from pynput import keyboard
from ollama import chat
from tools.get_ollama_path import get_ollama_path
from tools.installed_model import installed_model
from tools.get_body import get_body
from tools.script_permission import is_enabled



def main():
    #Checking if the script has permission to run
    if not is_enabled():
        print("Clean Mail is disabled.")
        return
    # Checking if Ollama is Installed
    ollama_cmd = get_ollama_path()
    if not ollama_cmd:
        print("Ollama software is not installed.")
        return

    target_model = "llama3.2:3b"
    if not installed_model(target_model):
        print(f"Model '{target_model}' was not found.")
        return

    print("==================================================")
    print(" Clean Mail (Safe Reply Rewriter) is Running!")
    print(" 1. Type your reply in Outlook.")
    print(" 2. Press [Ctrl + Space] to polish it safely.")
    print("==================================================")

    with keyboard.GlobalHotKeys({
        '<ctrl>+<space>': refine_email_text
    }) as listener:
        listener.join()

# Initialize the keyboard controller
keyboard_controller = keyboard.Controller()

# Function which refile the email
def refine_email_text():
    print("\n[Clean Mail] Triggered! Fetching draft...")

    full_body = get_body()
    if not full_body:
        print("-> No text found.")
        return

    # Separate your new draft from any quoted email history / trails
    markers = [
        "----- Original Message -----",
        "From:",
        "On ",
        "_________________"
    ]

    my_draft = full_body
    email_trail = ""

    for marker in markers:
        if marker in full_body:
            parts = full_body.split(marker, 1)
            my_draft = parts[0].strip()
            # keep exact boundary if possible
            marker_used = marker if marker != "From:" and marker != "On " else marker
            # Re-attach the marker so the thread is preserved
            email_trail = marker + parts[1]
            break

    print(f"-> Draft to Polish: '{my_draft[:50]}...'")

    if not my_draft:
        print("-> No active draft text found above the email trail.")
        return

    # Strict prompt to rewrite only your draft (can be changed according to User's demand
    system_prompt = (
        "You are an expert professional email assistant. "
        "Your task is to rewrite the user's rough draft or bullet points into a clean, polite, and professional email body.\n\n"
        "RULES:\n"
        "1. Fix grammar, spelling, and tone.\n"
        "2. Keep the core message and intent intact.\n"
        "3. Output ONLY the rewritten email text. Do not add conversational filler."
    )

    #User promt to Ollama
    user_prompt = f"Rewrite this draft professionally:\n\n{my_draft}"

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    try:
        response = chat(model="llama3.2:3b", messages=messages)
        polished_draft = response.message.content.strip().replace('```', '').strip()

        # Reconstruct the full message: Polished response + preserved email history trail
        if email_trail:
            final_email = f"{polished_draft}\n\n{email_trail}"
        else:
            final_email = polished_draft

        print("-> Polished rewrite complete, updating draft safely...")

        if final_email:
            # Put the safe combined text onto clipboard
            old_clipboard = subprocess.run(['pbpaste'], capture_output=True, text=True).stdout
            copy_proc = subprocess.Popen(['pbcopy'], stdin=subprocess.PIPE)
            copy_proc.communicate(final_email.encode('utf-8'))

            # Select all and paste the complete safe version back in
            applescript_paste = '''
            tell application "System Events"
                tell process "Microsoft Outlook"
                    set frontmost to true
                    try
                        keystroke "a" using {command down}
                        delay 0.05
                        keystroke "v" using {command down}
                    end try
                end tell
            end tell
            '''
            subprocess.run(['osascript', '-e', applescript_paste])

            # Restore original clipboard history briefly after cerain time
            time.sleep(0.2)
            copy_proc_restore = subprocess.Popen(['pbcopy'], stdin=subprocess.PIPE)
            copy_proc_restore.communicate(old_clipboard.encode('utf-8'))

    except Exception as e:
        print(f"-> Ollama error: {e}")

if __name__ == "__main__":
    main()
