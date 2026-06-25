if __name__ == "__main__":
    email = input("E-Mail: ").strip()
    password = input("Passwort: ").strip()

    session = login(email, password)

    round_id = input("Round-ID: ").strip()
    data = fetch_round(session, round_id)

    print(json.dumps(data, indent=2))
