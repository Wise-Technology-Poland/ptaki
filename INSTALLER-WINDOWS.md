# Instalator Windows

## Co powstaje

Projekt ma teraz pipeline do zbudowania:

- aplikacji desktopowej `BirdMonitor.exe`,
- pelnego instalatora `BirdMonitor-Setup.exe` dla Windows.

## Jak to dziala

Desktopowy launcher:

- uruchamia lokalny serwer FastAPI,
- wybiera wolny port na `127.0.0.1`,
- otwiera aplikacje w domyslnej przegladarce,
- zapisuje dane uzytkownika w `%APPDATA%\BirdMonitor\data`.

To oznacza, ze po instalacji uzytkownik odpala normalny program z menu Start, a nie skrypt PowerShell.

## Budowanie

1. Zainstaluj Python 3.11+.
2. Opcjonalnie zainstaluj Inno Setup 6, jesli chcesz pelny instalator `.exe`.
3. Uruchom:

```powershell
.\build-windows-installer.ps1
```

## Wyniki

Jesli Inno Setup jest zainstalowane:

- `dist-installer/BirdMonitor-Setup.exe`

Jesli Inno Setup nie jest zainstalowane:

- `dist/BirdMonitor/` z gotowa aplikacja po PyInstallerze

## Uwagi praktyczne

- BirdNET przy pierwszym uruchomieniu nadal pobierze model lokalnie.
- `FFmpeg` jest obslugiwany przez `imageio-ffmpeg`, wiec nie trzeba go recznie instalowac na komputerze uzytkownika, o ile bundling przejdzie poprawnie.
- Aplikacja nadal potrzebuje dostepu do sieci lokalnej i streamu `RTSP`.
