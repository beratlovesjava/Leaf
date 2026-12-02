import os
import shutil
import platform
from pathlib import Path

SYSTEM_SAFE_LIST = {
    "google-chrome", "chromium", "mozilla", "firefox", "systemd",
    "pulse", "pipewire", "dbus", "fontconfig", "gtk-3.0", "gtk-4.0",
    "dconf", "gnome-session", "gnome", "kde", "ibus", "mesa_shader_cache",
    "microsoft", "windows", "apple", "python", "jetbrains"
}


def format_size(size_bytes):
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def get_folder_size(folder_path):
    total = 0
    try:
        for entry in os.scandir(folder_path):
            try:
                if entry.is_file(follow_symlinks=False):
                    total += entry.stat(follow_symlinks=False).st_size
                elif entry.is_dir(follow_symlinks=False):
                    total += get_folder_size(entry.path)
            except (PermissionError, OSError):
                continue
    except (PermissionError, OSError):
        pass
    return total


def is_app_installed(folder_name, os_name):
    clean = folder_name.lower().strip()
    if shutil.which(clean):
        return True

    if os_name == "Linux":
        desktop_dirs = [
            Path("/usr/share/applications"),
            Path.home() / ".local" / "share" / "applications",
        ]
        for folder in desktop_dirs:
            if folder.exists():
                for item in folder.iterdir():
                    if clean in item.name.lower():
                        return True

    elif os_name == "macOS":
        app_dirs = [Path("/Applications"), Path.home() / "Applications"]
        for folder in app_dirs:
            if folder.exists():
                for item in folder.iterdir():
                    if clean in item.name.lower():
                        return True

    elif os_name == "Windows" and platform.system() == "Windows":
        import winreg
        reg_paths = [
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
            r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
        ]
        for reg_path in reg_paths:
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, reg_path)
                for i in range(winreg.QueryInfoKey(key)[0]):
                    sub_name = winreg.EnumKey(key, i)
                    sub_key = winreg.OpenKey(key, sub_name)
                    try:
                        display_name, _ = winreg.QueryValueEx(sub_key, "DisplayName")
                        if clean in display_name.lower():
                            return True
                    except OSError:
                        pass
            except OSError:
                pass

    return False


def is_safe_to_scan(folder_name, os_name):
    clean = folder_name.lower().strip()
    if clean.startswith(".") or clean in SYSTEM_SAFE_LIST:
        return False
    if is_app_installed(clean, os_name):
        return False
    return True


def get_target_dirs(os_name):
    home = Path.home()
    if os_name == "Windows":
        return [
            home / "AppData" / "Local",
            home / "AppData" / "Roaming",
            Path("C:/ProgramData"),
        ]
    elif os_name == "macOS":
        return [
            home / "Library" / "Application Support",
            home / "Library" / "Caches",
        ]
    else:
        return [
            home / ".config",
            home / ".local" / "share",
            home / ".cache",
        ]


def scan_bloats(os_name):
    results = []

    for root_dir in get_target_dirs(os_name):
        if not root_dir.exists():
            continue
        try:
            for item in root_dir.iterdir():
                if not item.is_dir():
                    continue
                if not is_safe_to_scan(item.name, os_name):
                    continue
                size_bytes = get_folder_size(item)
                results.append((str(item), format_size(size_bytes), size_bytes))
        except (PermissionError, OSError):
            continue

    return results


def kill_bloat_paths(paths):
    deleted_count = 0
    for path_str in paths:
        target = Path(path_str)
        try:
            if target.exists() and target.is_dir():
                shutil.rmtree(target)
                deleted_count += 1
        except (PermissionError, OSError):
            continue
    return deleted_count
