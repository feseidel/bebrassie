#!/usr/bin/env python3
import os
import subprocess
from rich.console import Console

console = Console(force_terminal=True)

def section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

# ------------------------------------------------------------
section("1. TERM-Variable")
print(f"TERM = {os.environ.get('TERM')}")

# ------------------------------------------------------------
section("2. tput colors")
try:
    colors = subprocess.check_output(["tput", "colors"]).decode().strip()
    print(f"tput colors = {colors}")
except Exception as e:
    print(f"Fehler bei tput: {e}")

# ------------------------------------------------------------
section("3. ANSI-Farben (direkt)")
print("\033[31mROT\033[0m")
print("\033[32mGRUEN\033[0m")
print("\033[34mBLAU\033[0m")
print("\033[35mMAGENTA\033[0m")
print("\033[36mCYAN\033[0m")

# ------------------------------------------------------------
section("4. Python: Rich Farben (force_terminal=True)")
console.print("[red]ROT[/red]")
console.print("[green]GRUEN[/green]")
console.print("[blue]BLAU[/blue]")
console.print("[magenta]MAGENTA[/magenta]")
console.print("[cyan]CYAN[/cyan]")

# ------------------------------------------------------------
section("5. Zusammenfassung")
print("Wenn du oben Farben siehst, ist dein Terminal korrekt konfiguriert.")
print("Wenn nicht, stimmt TERM oder SSH/TMUX nicht.")

