import subprocess
import time

def get_body():
    """Grabs the current text from Outlook's body field via clipboard copy."""
    old_clipboard = subprocess.run(['pbpaste'], capture_output=True, text=True).stdout

    applescript = '''
    tell application "System Events"
        tell process "Microsoft Outlook"
            set frontmost to true
            try
                keystroke "a" using {command down}
                delay 0.05
                keystroke "c" using {command down}
                delay 0.05
            end try
        end tell
    end tell
    '''
    subprocess.run(['osascript', '-e', applescript])
    time.sleep(0.1)

    body_text = subprocess.run(['pbpaste'], capture_output=True, text=True).stdout.strip()

    # Restore original clipboard
    copy_proc = subprocess.Popen(['pbcopy'], stdin=subprocess.PIPE)
    copy_proc.communicate(old_clipboard.encode('utf-8'))

    return body_text, old_clipboard