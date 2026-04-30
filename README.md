# Podcast Transcriber

Batch transcribe English podcast MP3 files to text using local OpenAI Whisper. Outputs both `.md` and `.pdf` files.

## Requirements

### System dependencies (macOS)

```bash
brew install ffmpeg pango
```

### Python dependencies

```bash
pip3 install -r requirements.txt
```

## Usage

Place your MP3 files in the `input/` directory, then run:

```bash
# Basic usage (medium model, txt output)
python3 transcribe.py

# Single file
python3 transcribe.py podcast.mp3

# Use large model (best accuracy)
python3 transcribe.py -m large

# Output both txt and srt subtitles
python3 transcribe.py -f both

# Full options
python3 transcribe.py input/ -o output/ -m large -f both
```

## Options

| Option | Description | Default |
|--------|-------------|---------|
| `input` | Input file or directory | `./input` |
| `-o / --output` | Output directory | `./output` |
| `-m / --model` | Model size | `medium` |
| `-f / --format` | Output format: `txt` / `srt` / `both` | `txt` |

## Model sizes

| Model | Speed | Accuracy | Memory |
|-------|-------|----------|--------|
| tiny | Fastest | Fair | ~1 GB |
| base | Fast | Good | ~1 GB |
| small | Medium | Better | ~2 GB |
| medium | Medium | Great | ~5 GB |
| large | Slow | Best | ~10 GB |

Models are downloaded automatically on first run to `~/.cache/whisper/`.

## Supported formats

`mp3`, `m4a`, `wav`, `flac`, `ogg`, `mp4`
