import requests

BASE = "https://app.bebrassie.com/api/v1"

def login(email, password):
    session = requests.Session()

    payload = {
        "identifier": email,
        "password": password
    }

    url = f"{BASE}/auth/local"
    response = session.post(url, json=payload)

    # Fehlerbehandlung
    if response.status_code != 200:
        raise Exception(f"Login fehlgeschlagen: {response.status_code} {response.text}")

    print("Login erfolgreich.")

    # Session enthält jetzt automatisch das Cookie "beBrassieApp"
    return session
