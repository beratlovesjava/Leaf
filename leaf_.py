import os
import shutil
import platform
from pathlib import Path
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor

SYSTEM_SAFE_LIST = {
    "google-chrome", "chromium", "mozilla", "firefox", "systemd",
    "pulse", "pipewire", "dbus", "fontconfig", "gtk-3.0", "gtk-4.0",
    "dconf", "gnome-session", "gnome", "kde", "ibus", "mesa_shader_cache",
    "microsoft", "windows", "apple", "python", "jetbrains", "temp",
    "packages", "programs", "connecteddevicesplatform", "squirreltemp",
    "d3dscache", "pip", "uv", "npm-cache", "google", "edge", "nvidia", "amd", "intel"
}


def format_size(size_bytes):
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def get_folder_size(folder_path, depth=0):
    if depth > 4:
        return 0
    total = 0
    try:
        for entry in os.scandir(folder_path):
            try:
                if entry.is_file(follow_symlinks=False):
                    total += entry.stat(follow_symlinks=False).st_size
                elif entry.is_dir(follow_symlinks=False):
                    total += get_folder_size(entry.path, depth + 1)
            except (PermissionError, OSError):
                continue
    except (PermissionError, OSError):
        pass
    return total


def is_app_running(parts):
    proc_dir = Path("/proc")
    if not proc_dir.exists():
        return False
    for pid in proc_dir.iterdir():
        if pid.name.isdigit():
            try:
                comm = (pid / "comm").read_text().strip().lower()
                if any(p in comm for p in parts):
                    return True
            except OSError:
                continue
    return False


def is_app_installed(folder_name, os_name):
    clean = folder_name.lower().strip()
    parts = [p for p in clean.replace("_", "-").split("-") if len(p) > 3]

    if os_name == "Linux":
        if is_app_running(parts or [clean]):
            return True
        if shutil.which(clean) or any(shutil.which(p) for p in parts):
            return True
        desktop_dirs = [
            Path("/usr/share/applications"),
            Path.home() / ".local" / "share" / "applications",
            Path("/var/lib/flatpak/exports/share/applications"),
            Path.home() / ".local" / "share" / "flatpak" / "exports" / "share" / "applications",
            Path("/var/lib/snapd/desktop/applications"),
        ]
        for folder in desktop_dirs:
            if folder.exists():
                for item in folder.iterdir():
                    item_lower = item.name.lower()
                    if clean in item_lower or any(p in item_lower for p in parts):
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


def inspect_candidate(item_path, os_name):
    if not is_safe_to_scan(item_path.name, os_name):
        return None
    size_bytes = get_folder_size(item_path)
    return (str(item_path), format_size(size_bytes), size_bytes)


def scan_bloats(os_name, hours):
    cutoff = datetime.now() - timedelta(hours=hours)
    candidates = []

    for root_dir in get_target_dirs(os_name):
        if not root_dir.exists():
            continue
        try:
            for item in root_dir.iterdir():
                if not item.is_dir():
                    continue
                try:
                    mod_time = datetime.fromtimestamp(item.stat().st_mtime)
                    if mod_time >= cutoff:
                        candidates.append(item)
                except OSError:
                    continue
        except (PermissionError, OSError):
            continue

    results = []
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(inspect_candidate, path, os_name) for path in candidates]
        for future in futures:
            res = future.result()
            if res is not None:
                results.append(res)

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
