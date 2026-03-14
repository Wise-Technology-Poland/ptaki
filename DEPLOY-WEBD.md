# Deploy na WEBD.pl

## Co wrzucac

Landing page z katalogu `product-site` jest strona statyczna. Nie wymaga `Node.js`, `npm` ani uruchamiania procesu aplikacji.

To znaczy:

- na WEBD.pl wrzucasz zwykle same pliki `HTML`, `CSS` i `.htaccess`,
- nie odpalasz tam `uvicorn`,
- nie odpalasz tam backendu `FastAPI` z `BirdNET`, `FFmpeg` i `RTSP` na zwyklym hostingu wspoldzielonym.

## Dlaczego tak

Ten landing jest statyczny, ale sama aplikacja:

- potrzebuje stalego procesu Python,
- korzysta z `FastAPI`,
- uruchamia `FFmpeg`,
- robi analize audio i `BirdNET`,
- potrzebuje dostepu do streamu `RTSP`.

To jest profil pod VPS albo serwer, nie pod zwykly hosting WWW.

## Przygotowanie paczki

Uruchom:

```powershell
.\prepare-webd-product-site.ps1
```

Powstana:

- `deploy/webd-product-site/`
- `deploy/webd-product-site.zip`

## Wgranie na WEBD.pl

1. Zaloguj sie do `cPanel`.
2. Dodaj domene, jesli jeszcze nie jest podpieta.
3. Otworz `File Manager` albo polacz sie przez FTP.
4. Wejdz do katalogu domeny, zwykle `public_html/...`.
5. Wgraj zawartosc `deploy/webd-product-site/` albo rozpakuj `webd-product-site.zip`.
6. Upewnij sie, ze w katalogu docelowym jest `index.html`, `styles.css` i `.htaccess`.

## Co dalej

Jesli chcesz wystawic tez sama aplikacje Bird Monitor, zrob to osobno na VPS lub serwerze z Pythonem i podepnij np. pod subdomene:

- `www.twojadomena.pl` -> landing na WEBD.pl
- `app.twojadomena.pl` -> aplikacja FastAPI na VPS
