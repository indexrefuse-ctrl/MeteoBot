import json
import os
import smtplib
import urllib.request
from email.message import EmailMessage

# Città con le coordinate (latitudine, longitudine)
CITTA = {
    "Civitavecchia": (42.0930, 11.7970),
    "Marina di Cerveteri": (41.9810, 12.0900),
    "Ladispoli": (41.9530, 12.0750),
    "Bracciano": (42.1020, 12.1730),
}

# Descrizione dei codici meteo di Open-Meteo
CODICI = {
    0: "sereno ☀️",
    1: "quasi sereno 🌤️",
    2: "parzialmente nuvoloso ⛅",
    3: "coperto ☁️",
    45: "nebbia 🌫️",
    48: "nebbia 🌫️",
    51: "pioggerella 🌦️",
    53: "pioggerella 🌦️",
    55: "pioggerella 🌦️",
    61: "pioggia leggera 🌧️",
    63: "pioggia 🌧️",
    65: "pioggia forte 🌧️",
    71: "neve 🌨️",
    73: "neve 🌨️",
    75: "neve 🌨️",
    80: "rovesci 🌦️",
    81: "rovesci 🌦️",
    82: "rovesci forti ⛈️",
    95: "temporale ⛈️",
    96: "temporale con grandine ⛈️",
    99: "temporale con grandine ⛈️",
}


def meteo_citta(nome, lat, lon):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,weather_code"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&timezone=Europe%2FRome&forecast_days=1"
    )
    with urllib.request.urlopen(url, timeout=30) as risposta:
        dati = json.load(risposta)

    ora = dati["current"]
    giorno = dati["daily"]
    descrizione = CODICI.get(ora["weather_code"], "variabile")

    return (
        f"📍 {nome}: {descrizione}\n"
        f"Ora {ora['temperature_2m']:.0f}°C "
        f"(min {giorno['temperature_2m_min'][0]:.0f}° / max {giorno['temperature_2m_max'][0]:.0f}°)\n"
        f"Pioggia: {giorno['precipitation_probability_max'][0]}%"
    )


def invia_email(testo):
    mittente = os.environ["GMAIL_USER"]
    password = os.environ["GMAIL_APP_PASSWORD"]
    destinatario = os.environ.get("MAIL_TO") or mittente

    mail = EmailMessage()
    mail["Subject"] = "Meteo del momento"
    mail["From"] = mittente
    mail["To"] = destinatario
    mail.set_content(testo)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as server:
        server.login(mittente, password)
        server.send_message(mail)
    print("Email inviata a", destinatario)


def main():
    blocchi = []
    for nome, (lat, lon) in CITTA.items():
        try:
            blocchi.append(meteo_citta(nome, lat, lon))
        except Exception as errore:
            blocchi.append(f"📍 {nome}: dati non disponibili ({errore})")

    messaggio = "Meteo 🌍\n\n" + "\n\n".join(blocchi)
    print(messaggio)
    invia_email(messaggio)


if __name__ == "__main__":
    main()
