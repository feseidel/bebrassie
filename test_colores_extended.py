#!/usr/bin/env python3
import os
import subprocess
import socket
from rich.console import Console

# Force colors even if TERM falsch ist
console = Console(force_terminal=True)

def section(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

def warn(msg):
    console.print(f"[bold red]WARNUNG:[/bold red] {msg}")

def info(msg):
    console.print(f"[cyan]{msg}[/cyan]")

# ------------------------------------------------------------
section("1. TERM-Variable")
term = os.environ.get("TERM", "")
print(f"TERM = {term}")

if term in ("xterm", "vt100", "linux", "dumb", ""):
    warn(f"TERM '{term}' unterstützt KEINE 256 Farben.")
    print("→ Setze TERM automatisch auf xterm-256color für diesen Testlauf.")
    os.environ["TERM"] = "xterm-256color"
    term = "xterm-256color"

# ------------------------------------------------------------
section("2. tput colors")
try:
    colors = subprocess.check_output(["tput", "colors"]).decode().strip()
    print(f"tput colors = {colors}")
    if colors.isdigit() and int(colors) < 256:
        warn("Weniger als 256 Farben erkannt. Terminal falsch konfiguriert.")
except Exception as e:
    warn(f"tput nicht verfügbar oder Fehler: {e}")

# ------------------------------------------------------------
section("3. SSH-Erkennung")
ssh = any(k in os.environ for k in ("SSH_CONNECTION", "SSH_CLIENT", "SSH_TTY"))
print(f"SSH erkannt: {ssh}")

if ssh:
    info("Du bist per SSH verbunden.")
    # Prüfen, ob Forwarding Kitty-Integration kaputt macht
    if term != "xterm-kitty":
        warn("Kitty über SSH erkannt, aber TERM ist nicht xterm-kitty.")
        print("→ Empfehlung: Verbindung über 'kitty +kitten ssh host' herstellen.")

# ------------------------------------------------------------
section("4. tmux/screen-Erkennung")
inside_tmux = "TMUX" in os.environ
inside_screen = "STY" in os.environ

print(f"tmux erkannt: {inside_tmux}")
print(f"screen erkannt: {inside_screen}")

if inside_tmux:
    warn("Du bist in tmux. Prüfe ~/.tmux.conf:")
    print('  set -g default-terminal "tmux-256color"')

if inside_screen:
    warn("Du bist in screen. Prüfe ~/.screenrc:")
    print('  term screen-256color')

# ------------------------------------------------------------
section("5. ANSI-Farben (direkt)")
print("\033[31mROT\033[0m")
print("\033[32mGRUEN\033[0m")
print("\033[34mBLAU\033[0m")
print("\033[35mMAGENTA\033[0m")
print("\033[36mCYAN\033[0m")

# ------------------------------------------------------------
section("6. Python: Rich Farben (force_terminal=True)")
console.print("[red]ROT[/red]")
console.print("[green]GRUEN[/green]")
console.print("[blue]BLAU[/blue]")
console.print("[magenta]MAGENTA[/magenta]")
console.print("[cyan]CYAN[/cyan]")

# ------------------------------------------------------------
section("7. Zusammenfassung")

print("Wenn du oben Farben siehst, ist dein Terminal korrekt konfiguriert.")
print("Wenn nicht, liegt es an TERM, SSH, tmux oder PuTTY/Kitty-Einstellungen.")

