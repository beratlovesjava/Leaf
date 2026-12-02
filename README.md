cd ~/Masaüstü/Leaf_Theproject
cat << 'EOF' > README.md
# Leaf — No Bloat Leftover & Cache Cleaner

> **"I hate CCleaner. It became a 150 MB bloated, closed-source, untrustworthy, ad-filled paywall that breaks systems just to clean 50 KB. Leaf exists because I was tired of that garbage."**

**Leaf** is a fast, transparent, cross-platform (**Windows, macOS, Linux**) cleaner built with the **7-Zip** philosophy: **zero bloat, open source, and free forever.**

When you uninstall a game or application, standard uninstallers quietly leave behind gigabytes of orphaned folders, configs, and dead caches. **Leaf** hunts down those leftovers within your chosen timeframe (**1–24 hours**) without touching your active apps or system files.

---

## Why I Built Leaf (And Why CCleaner Sucks)
* **CCleaner is Bloatware:** It installs background services, nags you with "Upgrade to Pro" popups, tracks users, and weighs over 150 MB. **Leaf** has zero background services, zero ads, and zero tracking.
* **CCleaner is Closed-Source & Untrustworthy:** You have no idea what closed-source cleaners are actually deleting—and blindly wiping Windows Registry keys breaks systems. **Leaf** is 100% open-source; every single line of code is right here for anyone to inspect.
* **CCleaner is Paywalled:** Basic features are locked behind subscriptions. **Leaf** is completely free forever.
* **Smart 3-Layer Protection Shield:** Leaf automatically detects running processes, installed programs, and critical OS folders so your active apps and system files are never harmed.

---

## Upcoming Updates & Roadmap

### v0.9 (Current Release)
* Cross-platform scan engine (**Windows / macOS / Linux**) with multi-threaded folder size calculation.
* **1–24 Hour Time Filter** to catch leftovers from recently uninstalled apps.
* **3-Layer Safety Shield** (System safe-list + installed app detection + live process check).
* Selective **Kill Bloat** removal and `.txt` report export (`Save Results`).

### v1.0 (Next Major Update)
* **Dedicated Cache Cleaner:** Safe, user-controlled cache cleaning mode to wipe heavy accumulated cache files on demand without touching critical system data.
* **Expanded Main Menu:** Cleaner layout and wider workspace for new tools.
* **`Files` Manager Tab:** Browse, open, and search inside your saved scan logs.
* **Drag & Drop Hunter:** Drop any `.exe` or app file onto Leaf to find and wipe all hidden leftovers tied to that program.

### v2.7 — *"Leaf with a knife"* (Final Vision)
* **Java + Rust Hybrid Core:** Rebuilding the heavy scanning and memory engine in **Rust** to shrink binary size down to **~1.5 MB** (7-Zip weight class) with near-instant scanning speed.

---

## Run from Source
```bash
pip install pillow
python3 leaf_gui.py
```
EOF
git add README.md && git commit -m "Add cache cleaner update to README roadmap" && git push
