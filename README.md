# Bird Monitor

Bird Monitor is a simple experimental app for monitoring birds with an IP camera and real-time audio analysis.

It connects to an `RTSP` stream, generates a live browser preview, listens to the audio track, detects bird-like activity, enhances short clips, and tries to identify the species locally with `BirdNET`.

The project also includes:

- a lightweight marketing landing page in [product-site](product-site)
- a Windows desktop packaging flow for building `BirdMonitor.exe`
- a Windows installer pipeline based on `PyInstaller` and `Inno Setup`

## What It Does

- connect to an IP camera using only the `RTSP` URL
- show a live preview in the browser using `HLS`
- analyze audio in near real time
- detect bird-like sound activity from short audio chunks
- enhance detected clips before classification
- identify species locally with `BirdNET`
- archive detections in `SQLite` and on disk
- show the latest detection with a richer species card in the UI

## Tech Stack

- Python 3.11+
- FastAPI
- Uvicorn
- NumPy / SciPy
- BirdNET
- imageio-ffmpeg
- SQLite
- plain HTML / CSS / JavaScript for the frontend

## Repository Layout

- [app](app) - FastAPI app, templates, static assets, detection pipeline
- [product-site](product-site) - standalone static landing page
- [start.ps1](start.ps1) - local Windows bootstrap for the app
- [start-product-site.ps1](start-product-site.ps1) - local preview server for the landing page
- [build-windows-installer.ps1](build-windows-installer.ps1) - build pipeline for the Windows app and installer
- [prepare-webd-product-site.ps1](prepare-webd-product-site.ps1) - static deployment package builder for WEBD.pl

## Quick Start

### Local development

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open [http://127.0.0.1:8000](http://127.0.0.1:8000).

### Windows shortcut flow

If you just want to run the app locally on Windows:

```powershell
.\start.ps1
```

That script will:

- create `.venv` if needed
- install dependencies
- find a free local port
- start the FastAPI app

## How It Works

1. The user provides an `RTSP` stream URL.
2. The app starts two parallel flows:
   - live preview generation for `HLS`
   - raw audio extraction for analysis
3. The audio pipeline reads chunks, detects bird-like activity, and stores only interesting fragments.
4. Matching clips are enhanced and classified with `BirdNET`.
5. Confirmed detections are saved to `SQLite` and the local archive folder.

On first use, BirdNET downloads its model locally and then works offline.

## Windows Desktop Build

The project includes a Windows desktop launcher plus installer pipeline.

To build the Windows app:

```powershell
.\build-windows-installer.ps1
```

If `Inno Setup 6` is installed, this can produce:

- `dist-installer/BirdMonitor-Setup.exe`

If not, it still produces the bundled desktop app in:

- `dist/BirdMonitor/`

More details are in [INSTALLER-WINDOWS.md](INSTALLER-WINDOWS.md).

## Landing Page

The repository includes a separate static landing page in [product-site](product-site).

To preview it locally:

```powershell
.\start-product-site.ps1
```

That page is static. It does not need Node.js, npm, or any backend process.

## Shared Hosting Deployment

The landing page can be deployed as plain static files on shared hosting.

For the specific `WEBD.pl` flow, use:

```powershell
.\prepare-webd-product-site.ps1
```

This prepares a ready-to-upload package in `deploy/webd-product-site/` and `deploy/webd-product-site.zip`.

More details are in [DEPLOY-WEBD.md](DEPLOY-WEBD.md).

Important distinction:

- the landing page is static and suitable for shared hosting
- the main Bird Monitor application is not a static site and should run on a machine or server with Python, FFmpeg access, and network access to the RTSP source

## Requirements

- Python 3.11+
- Windows for the provided PowerShell helper scripts
- access to an IP camera or another valid media source
- enough disk space for BirdNET model download and local archives

## Notes

- the app is intentionally simple and optimized for quick iteration
- BirdNET model loading may take time on first launch
- first-run behavior depends on model download and local machine performance
- the current species card in the UI contains a small curated catalog plus fallback behavior for unknown birds
- packaging heavy Python dependencies such as BirdNET / TensorFlow may still require build-specific fixes depending on the machine

## Disclaimer

This repository is an experiment.

It was put together in the simplest practical way, with heavy AI assistance, to validate the idea quickly. It is not presented as a polished production system, and some parts are intentionally basic.
