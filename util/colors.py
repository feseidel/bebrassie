#!/usr/bin/env python3
# -*- coding: utf-8 -*-

__version__ = "1.0.0"
__signature__ = "BEBRASSIE-FINAL-FRANK"

RESET = "\033[0m"
BOLD = "\033[1m"

RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"
WHITE = "\033[37m"

BRIGHT_RED = "\033[91m"
BRIGHT_GREEN = "\033[92m"
BRIGHT_YELLOW = "\033[93m"
BRIGHT_BLUE = "\033[94m"
BRIGHT_MAGENTA = "\033[95m"
BRIGHT_CYAN = "\033[96m"
BRIGHT_WHITE = "\033[97m"


def colorize(value: float) -> str:
    if value > 0:
        return f"{GREEN}{value:+.2f}{RESET}"
    elif value < 0:
        return f"{RED}{value:+.2f}{RESET}"
    return f"{WHITE}{value:+.2f}{RESET}"


def color_bool(symbol: str) -> str:
    if symbol == "✓":
        return f"{GREEN}{symbol}{RESET}"
    if symbol == "✗":
        return f"{RED}{symbol}{RESET}"
    return f"\033[90m{symbol}{RESET}"  # grau


# EOF — BEBRASSIE-FINAL-FRANK — do not edit below this line

