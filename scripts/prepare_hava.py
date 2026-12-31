"""Londra günlük hava verisini Open-Meteo'dan indirir (dış kaynak)."""
import csv
import json
import urllib.request

URL = ("https://archive-api.open-meteo.com/v1/archive?latitude=51.51&longitude=-0.13"
       "&start_date=2009-12-01&end_date=2011-12-09"
       "&daily=temperature_2m_mean,precipitation_sum&timezone=Europe%2FLondon")

with urllib.request.urlopen(URL, timeout=60) as yanit:
    gunluk = json.load(yanit)["daily"]

with open("data/uk_hava.csv", "w", newline="", encoding="utf-8") as f:
    yaz = csv.writer(f)
    yaz.writerow(["tarih", "sicaklik", "yagis_mm"])
    yaz.writerows(zip(gunluk["time"], gunluk["temperature_2m_mean"], gunluk["precipitation_sum"]))

print("Yazildi: data/uk_hava.csv,", len(gunluk["time"]), "gun")
