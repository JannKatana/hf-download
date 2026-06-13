# hf-download

A tiny, self-contained Hugging Face model downloader. One Python file, run via
[uv](https://docs.astral.sh/uv/) — dependencies (`httpx`, `tqdm`) are declared
inline ([PEP 723](https://peps.python.org/pep-0723/)) and installed automatically
on first run. No virtualenv to manage.

## Features

- Progress bar with speed and ETA
- Resume interrupted downloads (writes to a `.part` file, atomically renamed when complete)
- Skips files that already exist
- Multiple URLs in one command
- Gated/private repos via the `HF_TOKEN` environment variable
- Strips the trailing `?download=true` and derives the filename automatically

## Requirements

- [uv](https://docs.astral.sh/uv/) on your PATH (`winget install astral-sh.uv`)

## Install (global `hf_download` command)

From the repo folder, in PowerShell:

```powershell
.\install.ps1
```

This copies the script into `%USERPROFILE%\.local\bin`, creates a `hf_download.cmd`
shim, and adds that folder to your user PATH if needed. Open a **new** terminal
afterward, then run `hf_download` from anywhere.

Custom install location:

```powershell
.\install.ps1 -InstallDir "C:\tools\bin"
```

## Usage

```powershell
# Download into the current folder
hf_download "https://huggingface.co/MIUProject/VNCCS/resolve/main/models/controlnet/SDXL/AnytestV4.safetensors?download=true"

# Several files at once
hf_download "<url1>" "<url2>"

# Save into a specific folder
hf_download "<url>" -o "E:\models\controlnet"

# Rename the output file
hf_download "<url>" --name anytest_v4.safetensors
```

Gated or private repos:

```powershell
$env:HF_TOKEN = "hf_xxx"
hf_download "<url>"
```

## Run without installing

```powershell
uv run hf_download.py "<url>"
```

## Uninstall

Delete `hf_download.py` and `hf_download.cmd` from your install directory
(`%USERPROFILE%\.local\bin` by default), and remove that folder from your user
PATH if you no longer need it.
