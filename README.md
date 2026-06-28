# VideoDock - Universal Video Downloader

Production-ready full stack video downloader built with React, Tailwind CSS, Flask, yt-dlp, and FFmpeg.

Users paste a supported video URL, fetch metadata, choose quality, start a server-side download, and watch real progress streamed from yt-dlp progress hooks over Server-Sent Events.

## Features

- Modern responsive dark SaaS UI with glassmorphism and loading states
- Supports all sites supported by yt-dlp, including YouTube, Instagram, Facebook, TikTok, X/Twitter, Reddit, Dailymotion, Vimeo, Pinterest, Threads, Twitch, and many more
- Fetches title, thumbnail, duration, uploader, formats, resolutions, and available file sizes
- Quality selector with highest, lowest, MP3 audio, and resolution-based MP4 options
- Async concurrent downloads with real progress
- SSE live progress: percentage, speed, downloaded size, total size, ETA, and status
- Secure download IDs, URL validation, max download size, and automatic cleanup
- Separate deployable frontend and backend

## Project Structure

```text
backend/
  app.py
  routes/
    download.py
    info.py
  utils/
    downloader.py
    progress.py
    validators.py
  downloads/
  requirements.txt
frontend/
  src/
    api/
    components/
    pages/
    styles/
  package.json
  tailwind.config.js
README.md
```

## Prerequisites

- Python 3.10+
- Node.js 18+
- FFmpeg installed and available on `PATH`

## FFmpeg Setup

### Windows

1. Download FFmpeg from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) or [ffmpeg.org](https://ffmpeg.org/download.html).
2. Extract it, for example to `C:\ffmpeg`.
3. Add `C:\ffmpeg\bin` to your system `PATH`.
4. Verify:

```powershell
ffmpeg -version
```

### macOS

```bash
brew install ffmpeg
ffmpeg -version
```

### Ubuntu/Debian

```bash
sudo apt update
sudo apt install -y ffmpeg
ffmpeg -version
```

## Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

On Windows PowerShell:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Backend runs on `http://localhost:5000`.

## Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

On Windows PowerShell:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Frontend runs on `http://localhost:5173`.

## Environment Variables

Backend:

| Variable | Default | Description |
| --- | --- | --- |
| `PORT` | `5000` | Flask server port |
| `FLASK_DEBUG` | `false` | Enables Flask debug mode |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated allowed frontend origins, or `*` |
| `DOWNLOAD_DIR` | `downloads` | Directory for temporary downloaded files |
| `MAX_CONCURRENT_DOWNLOADS` | `4` | Download worker pool size |
| `MAX_DOWNLOAD_BYTES` | `786432000` | Maximum allowed download size |
| `FILE_TTL_SECONDS` | `3600` | Cleanup timeout for completed/error downloads |

Frontend:

| Variable | Default | Description |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `http://localhost:5000/api` | Backend API base URL |

## API

### `POST /api/info`

Request:

```json
{
  "url": "https://example.com/video"
}
```

Response:

```json
{
  "title": "Video title",
  "thumbnail": "https://...",
  "duration": 123,
  "uploader": "Uploader",
  "formats": []
}
```

### `POST /api/download`

Request:

```json
{
  "url": "https://example.com/video",
  "format_id": "best"
}
```

Response:

```json
{
  "download_id": "uuid"
}
```

### `GET /api/progress/<download_id>`

Returns JSON progress.

### `GET /api/progress/<download_id>?stream=1`

Streams the same progress payloads as Server-Sent Events.

### `GET /api/file/<download_id>`

Downloads the completed file.

## Deployment

### Frontend on Vercel

1. Create a Vercel project from the repository.
2. Set root directory to `frontend`.
3. Build command: `npm run build`.
4. Output directory: `dist`.
5. Add `VITE_API_BASE_URL=https://your-backend.example.com/api`.

### Frontend on GitHub Pages

1. Install dependencies in `frontend`.
2. Build with `npm run build`.
3. Deploy `frontend/dist` with GitHub Pages or `gh-pages`.
4. Set `VITE_API_BASE_URL` during build to your backend URL.

### Backend on Render

1. Create a new Web Service from the repository.
2. Set root directory to `backend`.
3. Build command:

```bash
pip install -r requirements.txt
```

4. Start command:

```bash
gunicorn app:app --bind 0.0.0.0:$PORT --threads 4 --timeout 300
```

5. Add environment variables:

```text
CORS_ORIGINS=https://your-frontend.example.com
MAX_CONCURRENT_DOWNLOADS=4
MAX_DOWNLOAD_BYTES=786432000
FILE_TTL_SECONDS=3600
```

6. Add FFmpeg. On Render, use a Docker deploy or a buildpack that includes FFmpeg.

### Backend on Railway

1. Create a Railway service from the repository.
2. Set root directory to `backend`.
3. Set start command:

```bash
gunicorn app:app --bind 0.0.0.0:$PORT --threads 4 --timeout 300
```

4. Add the same backend environment variables.
5. Use a Nixpacks config or Dockerfile if your Railway environment does not include FFmpeg.

### Backend on Google Cloud Run

Create a Dockerfile in `backend` if deploying to Cloud Run:

```dockerfile
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

ENV PORT=8080
CMD exec gunicorn app:app --bind 0.0.0.0:${PORT} --threads 4 --timeout 300
```

Then deploy:

```bash
gcloud run deploy videodock-api \
  --source backend \
  --allow-unauthenticated \
  --set-env-vars CORS_ORIGINS=https://your-frontend.example.com,MAX_DOWNLOAD_BYTES=786432000
```

## Production Notes

- Keep yt-dlp updated because supported websites change frequently.
- Use persistent storage only if you want downloads to survive restarts. This app intentionally treats files as temporary.
- Respect copyright and platform terms. Only download content you have rights to download.
- Increase `MAX_CONCURRENT_DOWNLOADS` carefully; video downloads consume network, CPU, and disk.
- Put the backend behind HTTPS in production because browser download and SSE behavior is more reliable over secure origins.
