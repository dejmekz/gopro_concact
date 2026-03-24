# Cloned from (Original)
[GoPro-Concat-Automation](https://github.com/scuc/GoPro-Concat-Automation)

[GoPro Naming Convention](https://community.gopro.com/s/article/GoPro-Camera-File-Naming-Convention?language=en_US)


# GoPro Concat with Python and FFMPEG

A Python script to stitch together large batches of segmented GoPro files,
with an optional downconvert step to reduce output file size.

## Project Description

GoPro records .MP4 video files that are segmented based on a 4 GB file size limit.
This script goes through a large batch of segmented GoPro files and merges them
based on their recording number and chapter order.

### GoPro File Naming Convention

<pre>
GX<span style="color:#FFA07A">CC</span><span style="color:#32CD32">NNNN</span>.MP4

<span style="color:#FFA07A">CC</span>   - Chapter number (01, 02, ... — increments when a recording hits 4 GB)
<span style="color:#32CD32">NNNN</span> - Recording number (increments each time you press Record)
</pre>

**Example — recording 1234 split into 3 chapters:**

```
GX011234.MP4  →  chapter 01 of recording 1234  (first ~4 GB)
GX021234.MP4  →  chapter 02 of recording 1234  (next  ~4 GB)
GX031234.MP4  →  chapter 03 of recording 1234  (remainder)
```

**Supported camera prefixes:** `GX` (Hero 9+ HEVC), `GH` (Hero AVC), `GS` (MAX), `GP` (older models).

> **Note:** Files are sorted by recording number first, then chapter — not
> alphabetically — so that all chapters of one recording stay together in the
> correct playback order.


## Prerequisites

[Python 3.6 or later](https://www.python.org/downloads/)

[pymediainfo](https://pymediainfo.readthedocs.io/en/stable/)

[FFMPEG 4.1 or later](https://www.ffmpeg.org/download.html)

Runs on **Mac OS X 10.11+**, **Linux**, and **Windows (WSL)**.


## Files Included

| File | Description |
|------|-------------|
| `gopro_main.py` | Entry point — parse arguments and orchestrate the run |
| `gopro_concat.py` | Core logic: grouping, sorting, concat and downconvert |
| `get_mediainfo.py` | Reads video metadata via pymediainfo |
| `requirements.txt` | Python dependencies (`pymediainfo`) |
| `Makefile` | Shortcuts for installing dependencies (`make install`, `make install-wsl`, …) |
| `setup.py` | Cross-platform setup script (Windows / WSL / Linux) |
| `setup_wsl.sh` | WSL/Linux shell setup script — installs system packages and Python dependencies |


## Getting Started

### Install dependencies

**Option A — make (recommended):**
```bash
make install         # pip install -r requirements.txt  (all platforms)
make install-script  # python3 setup.py                 (auto-detects OS)
make install-wsl     # bash setup_wsl.sh                (WSL / Linux only)
```

**Option B — pip directly (all platforms):**
```bash
pip install -r requirements.txt
```
> On Windows, ffmpeg must be installed separately: https://www.ffmpeg.org/download.html

**Option C — Python setup script (detects Windows / WSL / Linux automatically):**
```bash
python3 setup.py
```

**Option D — WSL/Linux shell script:**
```bash
bash setup_wsl.sh
```
Installs `python3`, `pip`, `ffmpeg`, `libmediainfo-dev` via `apt`, then `pymediainfo` via pip.

### Run the script

```bash
python3 gopro_main.py -s <source_path> -o <output_path> [options]
```


## Command-Line Arguments

| Flag | Long form | Description |
|------|-----------|-------------|
| `-s` | `--source` | Path to the folder containing GoPro source files |
| `-o` | `--output` | Path to the folder where output files will be written |
| `-a` | `--all` | Merge all recordings into a single output file |
| `-c` | `--downconvert` | Re-encode the output to reduce file size |
| `-q` | `--quality` | Quality level for downconvert: `LOW`, `MID`, `HIGH` (default: `MID`) |
| `-d` | `--debug` | Print debug information during processing |
| `-v` | `--version` | Print version and exit |
| | `--ffmpeg` | Path to ffmpeg executable (default: `ffmpeg` from `PATH`) |


## Downconvert Quality Levels

When using `-c`, the original GoPro HEVC stream (~45 Mbps) is re-encoded to
H.264 using libx264. The `-q` flag controls the target bitrate:

| Quality | Video bitrate | Approx. size (6 h) | Use case |
|---------|--------------|-------------------|----------|
| `LOW`   | 5 Mbps       | ~14 GB            | Sharing / archiving |
| `MID`   | 10 Mbps      | ~27 GB            | General use (default) |
| `HIGH`  | 15 Mbps      | ~41 GB            | Best quality H.264 |

Output files are named with the quality level included, e.g.:
`all_in_one_MID_20260121082421.MP4`


## Usage Examples

**Merge each recording into its own file (lossless copy):**
```bash
python3 gopro_main.py -s /mnt/e/_GOPRO_/ -o /mnt/e/_GOPRO_final/
```

**Merge all recordings into one file (lossless copy):**
```bash
python3 gopro_main.py -s /mnt/e/_GOPRO_/ -o /mnt/e/_GOPRO_final/ -a
```

**Merge all into one file + downconvert at MID quality:**
```bash
python3 gopro_main.py -s /mnt/e/_GOPRO_/ -o /mnt/e/_GOPRO_final/ -a -c
```

**Merge all into one file + downconvert at HIGH quality:**
```bash
python3 gopro_main.py -s /mnt/e/_GOPRO_/ -o /mnt/e/_GOPRO_final/ -a -c -q HIGH
```

**Per-file downconvert at LOW quality with debug output:**
```bash
python3 gopro_main.py -s /mnt/e/_GOPRO_/ -o /mnt/e/_GOPRO_final/ -c -q LOW -d
```

**Use ffmpeg from a custom path (e.g. not on PATH):**
```bash
python3 gopro_main.py -s /mnt/e/_GOPRO_/ -o /mnt/e/_GOPRO_final/ --ffmpeg /opt/ffmpeg/bin/ffmpeg
```

On Windows:
```bash
python3 gopro_main.py -s D:\GoPro -o D:\Output --ffmpeg C:\tools\ffmpeg\bin\ffmpeg.exe
```


## Steps in the Script

1. List all GoPro `.MP4` files in the source directory matching the naming pattern.
2. Group files by recording number (`NNNN`); sort chapters within each group.
3. Read mediainfo (codec, resolution, frame rate, creation date) from the first file.
4. Write a `.txt` file with the ordered list of source paths for ffmpeg.
5. Run ffmpeg to concatenate (and optionally re-encode) into the output `.MP4`.
6. Check `all_in_one_output.log` (or `<NNNN>_output.log`) in the output folder for progress and errors.
