<p align="center">
  <a href="https://github.com/NatsuFlatWhite/Raycipy-Emulator">한국어</a>
  |
  <b>English</b>
</p>

# Raycipy-Emulator

A Python-based server emulator for running the Raycity v1.325 client, released on February 8, 2007.<br>
This is not a complete game server. It only implements some packets and is intended for **non-commercial purposes, mainly for exploring the game world and recreating nostalgic memories**.<br>
There are still many bugs, and many systems are not functional yet.

## Introduction

<p align="center">
  <img src="./Raycity_20260523_1408_001.png" alt="스크린샷" width="100%">
  <br>
  <sup>Dogok-dong village before the major redesign</sup>
</p>

v1.325 is a client version from about two months after the game's official service began.  
It contains many systems that are different from the later versions of the game, and it is the last version before the optimization patch that reduced field texture quality and overall details.

This emulator was created for people who want to revisit or experience Raycity from that early period.

Due to the age of the client, some compatibility issues may occur on modern Windows environments.  
One currently known issue is that enabling the engine sound may cause distorted or crackling audio.

## How to Run

For a fresh clone of this repository, follow the [Windows testing guide](docs/windows-testing.md).

[Download Client](https://drive.google.com/file/d/1ZnlqomkJ58C7djYhDAkFgFsNB7RA_zRK/view?usp=sharing)

### 1. Run Database (Docker)
Start the MariaDB container:
```bash
# Start Docker DB in background
start_db_docker.bat
# or
docker compose up -d db
```
*(If Docker is not running, the server automatically falls back to local JSON `data/Raycity_db.json`.)*

### 2. Run Server
```bash
# Start Python server (Run as administrator recommended)
start_server.bat
# or
python main.py

# Or start both DB and Server together in Docker:
start_all_docker.bat
```

### 3. Launch Client
- Copy `stock.jmd` to the client folder (unlocks all vehicles/items in shop).
- Launch `Raycity.exe` in **Windows XP (Service Pack 3) Compatibility mode** and **as Administrator**.
- At login stage, enter any ID and password to auto-create an account.

## Configuration (.env)
You can configure IP and ports via `.env`:
- `RAYCITY_SERVER_IP`: IP for clients to connect (default: `127.0.0.1`)
- `RAYCITY_DB_ENGINE`: `auto` (default - tries Docker MySQL, falls back to JSON), `mysql`, `json`
- `RAYCITY_DB_HOST`: `127.0.0.1` (port: `3306`)
- `RAYCITY_DB_USER`: `raycity` / `RAYCITY_DB_PASSWORD`: `raycity123`

## Features

- HTTP
  - Serves `serverlist.xml`.
- Login
  - Login handling
  - Character creation/deletion/selection
  - Vehicle list and vehicle information retrieval
  - Inventory retrieval
  - Shop item purchase handling
  - Partial inventory item movement/equipment handling
- Game
  - Agent handling
  - Partial field entry/movement handling
  - Partial inventory/shop/item handling
  - TimeSync / KeepAlive
  - Account state updates
- UDP
  - UDP Echo
  - Field entry-related responses
  - Partial TimeSync handling
- DB
  - Default save path: `data/Raycity_db.json`
  - Stores characters, vehicles, inventory, items, and more
