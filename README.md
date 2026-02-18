# Plex Duplicate Cleanup --- NAS Script Generator

This tool connects to your Plex server and generates a shell script to
remove duplicate movie files directly on your NAS.

The script does **not delete anything automatically**.\
It only produces a `cleanup.sh` file that you review and execute
manually on your NAS.

This makes the process safe and fully under your control.

------------------------------------------------------------------------

# Features

-   Detect duplicate versions of movies in Plex
-   Prefer higher quality automatically:
    -   Higher resolution (4K \> 1080p)
    -   Higher bitrate
    -   HEVC / H.265 preferred over H.264
    -   Larger file as fallback
-   Generate a NAS-compatible shell script
-   Safe: manual execution only
-   Works even if files are stored on a NAS or remote server

------------------------------------------------------------------------

# Requirements

-   Python 3.9+
-   Access to your Plex server
-   Plex API token

Python dependencies:

-   plexapi
-   requests

------------------------------------------------------------------------

# Installation (Recommended: Virtual Environment)

macOS with Homebrew Python blocks global installs, so use a virtual
environment.

``` bash
cd PlexDuplicate

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

------------------------------------------------------------------------

# Usage

Run the generator:

``` bash
python generate_cleanup_script.py \
  --token YOUR_PLEX_TOKEN \
  --url http://PLEX_IP:32400 \
  --library Films
```

Parameters:

  Option      Description                          Default
  ----------- ------------------------------------ ------------------------
  --token     Plex API token                       required
  --url       Plex server URL                      http://localhost:32400
  --library   Library name                         Films
  --output    Output script file                   cleanup.sh
  --dry-run   Preview actions without writing file

Examples:

``` bash
python generate_cleanup_script.py \
  --token abc123 \
  --url http://192.168.1.10:32400 \
  --library Movies
```

Preview what would be deleted without writing a file:

``` bash
python generate_cleanup_script.py \
  --token abc123 \
  --url http://192.168.1.10:32400 \
  --library Movies \
  --dry-run
```

------------------------------------------------------------------------

# Output

The tool generates:

    cleanup.sh

Example:

``` bash
#!/bin/bash
set -e

# The Matrix (1999)
# keep: '/volume1/Video/Films/The Matrix (1999).mkv'
rm '/volume1/Video/Films/The Matrix (1999)-1080p.mkv'
```

The file marked `keep` is preserved.\
All other versions are scheduled for deletion.

------------------------------------------------------------------------

# Running on the NAS

Copy the script to your NAS:

``` bash
scp cleanup.sh user@nas:/volume1/
```

SSH into your NAS:

``` bash
ssh user@nas
chmod +x cleanup.sh
./cleanup.sh
```

------------------------------------------------------------------------

# Safety Recommendations

Always review the script before running it.

For extra safety, you can replace `rm` with `mv` to move files to a
trash folder:

``` bash
mv "file.mkv" /volume1/trash/
```

------------------------------------------------------------------------

# How Quality Selection Works

Files are scored using the following priority:

1.  Resolution (4K preferred)
2.  Estimated bitrate (quality)
3.  Video codec (HEVC preferred over H.264)
4.  File size (fallback)

This avoids keeping low-bitrate 4K files over higher-quality HD
versions.

------------------------------------------------------------------------

# Getting Your Plex Token

Open Plex in your browser while logged in.

Then visit:

    http://YOUR_PLEX_IP:32400/?X-Plex-Token=XXXXXXXX

Copy the token value.

------------------------------------------------------------------------

# Troubleshooting

## ModuleNotFoundError: plexapi

You forgot to activate the virtual environment:

``` bash
source .venv/bin/activate
```

## Multiple Python versions

Always run with the virtual environment python:

``` bash
which python
```

It should point to `.venv`.

------------------------------------------------------------------------

# Notes

-   Plex must already recognize duplicates as multiple versions of the
    same movie.
-   If duplicates appear as separate entries, merge them inside Plex
    first.

------------------------------------------------------------------------

# License

Personal use script. No warranty.
