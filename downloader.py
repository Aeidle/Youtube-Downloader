import argparse
import os
import sys
import shutil
from typing import List, Optional

import yt_dlp


def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None or shutil.which("ffmpeg.exe") is not None


def build_format_string(max_height: Optional[int], prefer_best: bool, audio_only: bool) -> str:
    if audio_only:
        # We'll let yt-dlp pick best audio; conversion handled via postprocessor
        return "bestaudio/best"
    if prefer_best and max_height is None:
        return "bv*+ba/b"
    if max_height is not None:
        return f"bv*[height<={max_height}]+ba/b[height<={max_height}]"
    return "bv*+ba/b"


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Download videos or audio from YouTube (and many other sites) using yt-dlp.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("urls", nargs="+", help="One or more video/playlist URLs")
    p.add_argument("--out", "-o", default="downloads", help="Output directory")
    p.add_argument("--filename-template", default="%(title)s [%(id)s].%(ext)s", help="yt-dlp output filename template")

    # Video/audio selection
    p.add_argument("--audio-only", action="store_true", help="Download audio only and convert to chosen format")
    p.add_argument(
        "--audio-format",
        default="mp3",
        choices=["mp3", "m4a", "opus", "wav", "flac", "aac"],
        help="Audio format when using --audio-only",
    )
    p.add_argument("--max-height", type=int, default=None, help="Cap video height (e.g. 720, 1080)")
    p.add_argument("--best", action="store_true", help="Prefer best available quality")

    # Playlists & subtitles
    p.add_argument("--no-playlist", action="store_true", help="Do not download playlists, only the URL item")
    p.add_argument("--subs", action="store_true", help="Download subtitles if available")
    p.add_argument("--subs-lang", default="en.*,en", help="Subtitles languages (comma-separated, regex allowed)")
    p.add_argument("--embed-subs", action="store_true", help="Embed subtitles into the media file when possible")

    # Networking & misc
    p.add_argument("--rate-limit", default=None, help="Max download rate, e.g. 2M or 500K")
    p.add_argument("--cookies", default=None, help="Path to cookies.txt for age-restricted/private videos")
    p.add_argument("--proxy", default=None, help="HTTP/HTTPS proxy URL")
    p.add_argument("--verbose", action="store_true", help="Enable yt-dlp verbose logs")

    return p.parse_args(argv)


def make_ydl_opts(args: argparse.Namespace) -> dict:
    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)

    format_str = build_format_string(args.max_height, args.best, args.audio_only)

    ydl_opts = {
        "outtmpl": os.path.join(out_dir, args.filename_template),
        "format": format_str,
        "noplaylist": args.no_playlist,
        "quiet": not args.verbose,
        "noprogress": False,
        "ignoreerrors": True,
        "consoletitle": True,
    }

    if args.rate_limit:
        ydl_opts["ratelimit"] = args.rate_limit
    if args.cookies:
        ydl_opts["cookiefile"] = args.cookies
    if args.proxy:
        ydl_opts["proxy"] = args.proxy

    # Subtitles
    if args.subs:
        # Languages are comma-separated; yt-dlp expects a list or a comma string
        ydl_opts["writesubtitles"] = True
        ydl_opts["subtitleslangs"] = [s.strip() for s in args.subs_lang.split(",") if s.strip()]
        if args.embed_subs:
            ydl_opts["embedsubtitles"] = True

    # Post-processing for audio-only
    if args.audio_only:
        if not ffmpeg_available():
            print("[WARN] ffmpeg not found in PATH. Audio conversion may fail. Install FFmpeg and ensure it is on PATH.", file=sys.stderr)
        ydl_opts["postprocessors"] = [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": args.audio_format,
                # bitrate left default to let yt-dlp choose
            }
        ]

    # If merging bestvideo+bestaudio, yt-dlp will also need ffmpeg
    if not args.audio_only and "+" in format_str and not ffmpeg_available():
        print("[WARN] ffmpeg not found in PATH. Merging video+audio may fall back or fail.", file=sys.stderr)

    return ydl_opts


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)

    ydl_opts = make_ydl_opts(args)

    if args.verbose:
        print("[DEBUG] yt-dlp options:")
        for k, v in ydl_opts.items():
            print(f"  {k}: {v}")

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download(args.urls)
    except yt_dlp.utils.DownloadError as e:
        print(f"[ERROR] Download failed: {e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("[INFO] Aborted by user.")
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
