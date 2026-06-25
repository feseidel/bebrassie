def print_block_header(title: str, date_str: str, round_id: str, width: int = 100):
    """
    Druckt einen Überschriftsblock mit Datum links und Round-ID rechts.
    width = Gesamtbreite der Box (ohne Rahmen)
    """

    inner = width  # Innenbreite zwischen ║ … ║

    # Platz für Titel zentriert zwischen Datum und ID
    middle_space = inner - len(date_str) - len(round_id) - 2
    if middle_space < 1:
        middle_space = 1

    line_content = f"{date_str} {title:^{middle_space}} {round_id}"

    print("╔" + "═" * inner + "╗")
    print("║" + line_content + "║")
    print("╚" + "═" * inner + "╝")
    print()

