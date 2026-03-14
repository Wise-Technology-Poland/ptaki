# Bird Monitor

Aplikacja do podłączenia kamery IP, analizy dźwięku ptaków w czasie rzeczywistym, wzmacniania wykrytych fragmentów i archiwizacji nagrań z identyfikacją gatunku.

## Funkcje

- konfiguracja tylko przez adres RTSP kamery
- równoległy podgląd live w HLS
- analiza dźwięku w czasie rzeczywistym
- wstępna detekcja aktywności ptaków na podstawie energii i pasma częstotliwości
- wzmacnianie wykrytych fragmentów audio
- lokalna identyfikacja gatunku przez BirdNET działający offline
- archiwum nagrań w SQLite i na dysku

## Wymagania

- Python 3.11+

## Uruchomienie

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Następnie otwórz [http://127.0.0.1:8000](http://127.0.0.1:8000).

Alternatywnie w Windows:

```powershell
.\start.ps1
```

## Jak to działa

Po pierwszym uruchomieniu BirdNET pobiera lokalnie model akustyczny o rozmiarze około 77 MB i zapisuje go w katalogu użytkownika. Potem identyfikacja działa już lokalnie, bez żadnych zewnętrznych API.

W interfejsie użytkownik podaje tylko RTSP kamery. Pozostałe parametry mają stałe wartości dobrane do pracy z BirdNET.
