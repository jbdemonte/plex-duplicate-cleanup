#!/usr/bin/env python3

import argparse
import os
import shlex
from plexapi.server import PlexServer


def normalize_codec(codec: str) -> str:
    c = (codec or "").lower()
    if c in ("hevc", "h265"):
        return "hevc"
    if c in ("avc", "h264"):
        return "h264"
    return c or "unknown"


def score_media(media, duration):
    """Score a media item using media-level attributes."""
    height = getattr(media, "height", 0) or 0
    codec = normalize_codec(getattr(media, "videoCodec", ""))
    bitrate = getattr(media, "bitrate", 0) or 0

    codec_bonus = 1 if codec == "hevc" else 0

    return (
        height,        # priorité résolution
        codec_bonus,   # hevc > h264
        bitrate        # meilleur débit = meilleure qualité
    )


def media_info(media):
    """Return a short string describing a media item's quality."""
    height = getattr(media, "height", 0) or 0
    codec = getattr(media, "videoCodec", "?") or "?"
    bitrate = getattr(media, "bitrate", 0) or 0
    total_size = sum(getattr(p, "size", 0) or 0 for p in media.parts)
    size_gb = total_size / (1024 ** 3)
    return f"{height}p {codec} {bitrate}kbps {size_gb:.1f}GB"


def find_move_target(keep, deletes):
    """Find a directory to move the kept file into.

    Only triggers when the kept file is outside /Video/ (e.g. in Download)
    and a deleted file is inside /Video/. Moves the kept file to the
    deleted file's /Video/ directory.
    """
    keep_file = keep.parts[0].file
    if "/Video/" in keep_file:
        return None
    for m in deletes:
        for p in m.parts:
            if "/Video/" in p.file:
                return os.path.dirname(p.file)
    return None


def main():

    parser = argparse.ArgumentParser(description="Generate Plex duplicate cleanup script")
    parser.add_argument("--token", required=True, help="Plex token")
    parser.add_argument("--url", default="http://localhost:32400", help="Plex URL")
    parser.add_argument("--library", default="Films", help="Library name")
    parser.add_argument("--output", default="cleanup.sh", help="Output script")
    parser.add_argument("--dry-run", action="store_true", help="Preview actions without writing the script")

    args = parser.parse_args()

    plex = PlexServer(args.url, args.token)
    library = plex.library.section(args.library)

    duplicates = []

    for movie in library.all():

        if len(movie.media) <= 1:
            continue

        duration = getattr(movie, "duration", 0)

        scored = sorted(
            movie.media,
            key=lambda m: score_media(m, duration),
            reverse=True
        )

        keep = scored[0]
        deletes = scored[1:]

        duplicates.append((movie, keep, deletes))

    total_deleted = sum(len(d) for _, _, d in duplicates)
    saved_bytes = sum(
        getattr(p, "size", 0) or 0
        for _, _, deletes in duplicates
        for m in deletes
        for p in m.parts
    )
    saved_gb = saved_bytes / (1024 ** 3)

    if args.dry_run:
        for movie, keep, deletes in duplicates:
            move_dir = find_move_target(keep, deletes)
            print(f"\n{movie.title} ({movie.year})")
            print(f"  keep:   [{media_info(keep)}] {keep.parts[0].file}")
            for m in deletes:
                for p in m.parts:
                    print(f"  delete: [{media_info(m)}] {p.file}")
            if move_dir:
                print(f"  move:   -> {move_dir}/")
        print(f"\nTotal files to delete: {total_deleted}")
        print(f"Space saved: {saved_gb:.1f} GB")
    else:
        lines = []
        for movie, keep, deletes in duplicates:
            move_dir = find_move_target(keep, deletes)
            lines.append(f"echo {shlex.quote(f'{movie.title} ({movie.year})')}")
            for p in keep.parts:
                lines.append(f'# keep: {shlex.quote(p.file)}')
            for m in deletes:
                for p in m.parts:
                    lines.append(f'rm {shlex.quote(p.file)}')
            if move_dir:
                for p in keep.parts:
                    lines.append(f'mv {shlex.quote(p.file)} {shlex.quote(move_dir)}/')
            lines.append("")

        with open(args.output, "w") as f:
            f.write("#!/bin/bash\nset -e\n\n")
            f.write("\n".join(lines))

        print(f"Script generated: {args.output}")
        print(f"Files to delete: {total_deleted}")
        print(f"Space saved: {saved_gb:.1f} GB")


if __name__ == "__main__":
    main()

