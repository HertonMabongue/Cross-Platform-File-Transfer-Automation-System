# Android ↔ macOS File Transfer Automation

A lightweight local network tool for seamless file transfer between Android devices and macOS, eliminating the need for email, cloud storage, or messaging apps.

- One-tap file sharing from Android (Share menu)
- Instant local transfer over WiFi
- Automatic file handling on macOS
- No external services required

---

## Tech Stack

<div align="left">
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" height="45" />
  <img width="10" />
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/fastapi/fastapi-original.svg" height="45" />
  <img width="10" />
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/android/android-original.svg" height="45" />
</div>

- Python (Backend)
- FastAPI
- Android automation (Tasker / intents)
- HTTP (local network communication)

---

## Project Overview

Transferring files between Android and macOS lacks a native, fast solution comparable to AirDrop. This project introduces a simple, extensible system that enables direct device-to-device file transfer over a shared network.

The system consists of:

- A lightweight server running on macOS
- An Android-side sender integrated into the native share menu

---

## Features

- Share files directly from any Android app
- Automatic file saving on macOS
- Timestamp-based file naming
- Works fully offline (local network)
- Minimal setup and low resource usage

---

## How It Works

1. macOS runs a local HTTP server
2. Android sends files via POST request
3. Server receives and stores files instantly

---

## Getting Started

### 1. Start the server (macOS)

```bash
pip install fastapi uvicorn python-multipart
./start-server
```

Alternative (manual uvicorn command):

```bash
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```

If you are already inside the `backend` folder, use:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Connect from Android

#### Find your Mac's local IP address

On macOS, open Terminal and run:

```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

Look for your local network IP (usually starts with `192.168.x.x` or `10.0.x.x`). Example: `192.168.3.100`

#### Test connection from Android

Open a browser on your Android phone and visit:

```
http://<YOUR_MAC_IP>:8000
```

Example: `http://192.168.3.100:8000`

#### Verify received files on Mac

Files are automatically saved to `~/Downloads/FromPhone`. You can also check via the API:

```bash
curl http://192.168.3.100:8000/files
```

### Contact Me

**Herton Cabral Mabongue**

[![Email](https://img.shields.io/badge/Email-contactherton@gmail.com-blue?style=flat&logo=gmail)](mailto:contactherton@gmail.com)  
[![GitHub](https://img.shields.io/badge/GitHub-HertonMabongue-black?style=flat&logo=github)](https://github.com/HertonMabongue)
