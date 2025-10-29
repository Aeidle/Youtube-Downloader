# YouTube Downloader (yt-dlp)

A simple, Windows-friendly CLI wrapper around `yt-dlp` to download videos or audio from YouTube (and many other sites).

## Setup

- **Python 3.8+** is required.
- Optional but recommended: **FFmpeg** on PATH for merging video+audio and audio conversions.

### 1) Create a virtual environment (recommended)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies
```powershell
pip install -r requirements.txt
```

### 3) Install FFmpeg (if not already installed)
Choose one method:
- Winget: `winget install --id=Gyan.FFmpeg --source=winget`
- Chocolatey: `choco install ffmpeg`
- Scoop: `scoop install ffmpeg`
- Or download builds: https://www.gyan.dev/ffmpeg/builds/

After install, open a new terminal and verify:
```powershell
ffmpeg -version
```

## Usage
Run the script from the project folder:
```powershell
python downloader.py <URL or Playlist> [more URLs] [options]
```
Downloads are saved to the `downloads/` directory by default.

### Common examples
- **Best available video** (merges best video+audio; needs FFmpeg):
```powershell
python downloader.py https://www.youtube.com/watch?v=dQw4w9WgXcQ
```

- **Cap resolution (e.g., 720p)**:
```powershell
python downloader.py https://youtu.be/ID --max-height 720
```

- **Audio only to MP3**:
```powershell
python downloader.py https://youtu.be/ID --audio-only --audio-format mp3
```

- **Download a playlist as audio only**:
```powershell
python downloader.py https://www.youtube.com/playlist?list=PL123 --audio-only --audio-format m4a
```

- **Subtitles (English), embed when possible**:
```powershell
python downloader.py https://youtu.be/ID --subs --subs-lang "en.*,en" --embed-subs
```

- **Rate limit to 2 MB/s**:
```powershell
python downloader.py https://youtu.be/ID --rate-limit 2M
```

- **Use cookies (age-restricted/private)**:
```powershell
python downloader.py https://youtu.be/ID --cookies path\to\cookies.txt
```

- **Save to a custom folder and filename template**:
```powershell
python downloader.py https://youtu.be/ID --out D:\Videos --filename-template "%(title)s-%(uploader)s.%(ext)s"
```

### All options
```text
positional:
  urls                         One or more video/playlist URLs

optional:
  -o, --out                    Output directory (default: downloads)
  --filename-template          yt-dlp filename template (default: %(title)s [%(id)s].%(ext)s)
  --audio-only                 Download audio only
  --audio-format {mp3,m4a,opus,wav,flac,aac}
  --max-height INT             Cap video height (e.g., 720, 1080)
  --best                       Prefer best available quality
  --no-playlist                Do not download playlists
  --subs                       Download subtitles if available
  --subs-lang TEXT             Subtitles languages (comma-separated, regex allowed)
  --embed-subs                 Embed subtitles when possible
  --rate-limit TEXT            Max download rate, e.g. 2M or 500K
  --cookies PATH               Path to cookies.txt
  --proxy URL                  HTTP/HTTPS proxy URL
  --verbose                    Enable verbose logs
```

## Notes
- Without FFmpeg, yt-dlp may fall back to a single-file format and skip merges or audio conversion.
- This script is a thin wrapper; you can also pass advanced flags by directly editing `downloader.py` to suit your workflow.

## Troubleshooting
- If downloads hang: try `--proxy`, a different network, or `--rate-limit 2M`.
- Age-restricted videos: export cookies from your browser as `cookies.txt` and use `--cookies`.
- If filenames look odd on Windows, adjust `--filename-template`.
