# util/weather.py
# BEBRASSIE-WEATHER-FINAL-FRANK

from datetime import datetime
import pytz


# ------------------------------------------------------------
# Deutsche Wochentage
# ------------------------------------------------------------
def weekday_de(dt: datetime) -> str:
    mapping = {
        "Monday": "Montag",
        "Tuesday": "Dienstag",
        "Wednesday": "Mittwoch",
        "Thursday": "Donnerstag",
        "Friday": "Freitag",
        "Saturday": "Samstag",
        "Sunday": "Sonntag",
    }
    return mapping[dt.strftime("%A")]


# ------------------------------------------------------------
# Deutsche Wetterbeschreibung
# ------------------------------------------------------------
def weather_description_de(desc: str) -> str:
    desc = desc.lower()

    mapping = {
        "clear": "klar",
        "clear sky": "klar",
        "few clouds": "leicht bewölkt",
        "scattered clouds": "aufgelockert bewölkt",
        "broken clouds": "stark bewölkt",
        "overcast clouds": "bedeckt",
        "clouds": "bewölkt",
        "rain": "Regen",
        "light rain": "leichter Regen",
        "moderate rain": "Regen",
        "heavy intensity rain": "starker Regen",
        "thunderstorm": "Gewitter",
        "snow": "Schnee",
        "mist": "Nebel",
    }

    return mapping.get(desc, desc)


# ------------------------------------------------------------
# Wetter-Icons
# ------------------------------------------------------------
def weather_icon(code: int) -> str:
    if 200 <= code < 300:
        return "⛈️"
    if 300 <= code < 400:
        return "🌦️"
    if 500 <= code < 600:
        return "🌧️"
    if 600 <= code < 700:
        return "❄️"
    if 700 <= code < 800:
        return "🌫️"
    if code == 800:
        return "☀️"
    if 801 <= code <= 804:
        return "☁️"
    return "⛅"


# ------------------------------------------------------------
# Windrichtung (Grad → Text + Pfeil)
# ------------------------------------------------------------
def wind_direction(deg: float) -> str:
    dirs = [
        ("N",   "↑"),
        ("NNO", "↗"),
        ("NO",  "↗"),
        ("ONO", "↗"),
        ("O",   "→"),
        ("OSO", "↘"),
        ("SO",  "↘"),
        ("SSO", "↘"),
        ("S",   "↓"),
        ("SSW", "↙"),
        ("SW",  "↙"),
        ("WSW", "↙"),
        ("W",   "←"),
        ("WNW", "↖"),
        ("NW",  "↖"),
        ("NNW", "↖"),
    ]
    idx = int((deg + 11.25) // 22.5) % 16
    return f"{dirs[idx][0]} {dirs[idx][1]}"


# ------------------------------------------------------------
# Wetterblock aus BeBrassie-Runde
# ------------------------------------------------------------
def extract_weather(round_data: dict) -> dict:
    w = round_data.get("weatherAtStart", {})

    # Temperatur
    temp = w.get("temperature")

    # Windgeschwindigkeit (m/s → km/h)
    wind_ms = w.get("windSpeed", 0.0)
    wind_kmh = round(wind_ms * 3.6, 1)

    # Windrichtung
    wind_deg = w.get("windDeg", 0.0)
    wind_dir = wind_direction(wind_deg)

    # Beschreibung + Icon
    desc = weather_description_de(w.get("description", ""))
    icon = weather_icon(w.get("icon", 800))

    return {
        "temperature": temp,
        "wind_kmh": wind_kmh,
        "wind_dir": wind_dir,
        "description": desc,
        "icon": icon,
    }


# ------------------------------------------------------------
# Zeitformatierung (UTC → Europe/Berlin)
# ------------------------------------------------------------
def format_datetime(dt_str: str) -> str:
    utc = pytz.timezone("UTC")
    berlin = pytz.timezone("Europe/Berlin")

    dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
    dt_local = dt.astimezone(berlin)

    tag = weekday_de(dt_local)
    datum = dt_local.strftime("%d.%m.%Y")
    zeit = dt_local.strftime("%H:%M")

    return f"{tag}, {datum} – {zeit}"

