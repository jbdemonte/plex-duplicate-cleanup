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
    -   HEVC / H.265 preferred over H.264
    -   Higher bitrate
-   Auto-move kept files from Download into the Video library directory
-   Show space saved after generation
-   Echo progress (movie titles) when running the cleanup script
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

echo 'The Matrix (1999)'
# keep: '/volume1/Video/Films/The Matrix (1999).mkv'
rm '/volume1/Video/Films/The Matrix (1999)-1080p.mkv'

echo 'Léon (1994)'
# keep: '/volume1/Download/Films/Download/4K/Léon (1994) 4KLight x265.mkv'
rm '/volume1/Video/Films/Action/Léon (1994).mkv'
mv '/volume1/Download/Films/Download/4K/Léon (1994) 4KLight x265.mkv' '/volume1/Video/Films/Action'/
```

The file marked `keep` is preserved.\
All other versions are scheduled for deletion.\
When a kept file is in Download and the deleted one is in Video,
the kept file is automatically moved into the Video library directory.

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
2.  Video codec (HEVC preferred over H.264)
3.  Bitrate (higher is better)

------------------------------------------------------------------------

# Getting Your Plex Token

Using the Plex Web App:

1.  Sign in to Plex Web
2.  Open any item in your library (movie, show, etc.)
3.  Click the **...** menu
4.  Select **Get Info**
5.  Click **View XML** at the bottom of the info panel
6.  In the browser URL bar, find `X-Plex-Token=YOUR_TOKEN_HERE`
7.  Copy the value after `X-Plex-Token=`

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
