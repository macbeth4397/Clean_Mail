import subprocess
import sys


def _is_running_windows(process_name: str = "OUTLOOK.EXE") -> bool:
    """Check if a Windows process is running via PowerShell Get-Process."""
    # Strip .exe if passed with extension for Get-Process -Name
    proc_arg = process_name[:-4] if process_name.lower().endswith(".exe") else process_name
    cmd = [
        "powershell",
        "-NoProfile",
        "-Command",
        f"if (Get-Process -Name '{proc_arg}' -ErrorAction SilentlyContinue) {{ '1' }} else {{ '0' }}",
    ]
    output = subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT).strip()
    return output == "1"


def _is_running_macos(app: str = "Microsoft Outlook") -> bool:
    """Check if a macOS app process is running via AppleScript."""
    count = int(
        subprocess.check_output(
            [
                "osascript",
                "-e",
                'tell application "System Events"',
                "-e",
                f'count (every process whose name is "{app}")',
                "-e",
                "end tell",
            ],
            text=True,
        ).strip()
    )
    return count > 0


def is_outlook_running(
    mac_app: str = "Microsoft Outlook",
    windows_process: str = "OUTLOOK.EXE",
    linux_pattern: str = "outlook",
) -> bool:
    try:
        if sys.platform == "darwin":
            return _is_running_macos(mac_app)
        if sys.platform.startswith("win"):
            return _is_running_windows(windows_process)
        if sys.platform.startswith("linux"):
            return _is_running_linux(linux_pattern)

        print(f"Unsupported platform: {sys.platform}")
        return False
    except Exception as e:
        print(f"Error checking status: {e}")
        return False