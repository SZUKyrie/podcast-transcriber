#!/usr/bin/env python3

import sys
import argparse
import time
from pathlib import Path

def check_dependencies():
    try:
        import whisper
    except ImportError:
        print("Error: openai-whisper is not installed.")
        print("Run: pip3 install openai-whisper")
        sys.exit(1)

def format_duration(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    if h > 0:
        return f"{h}h{m:02d}m{s:02d}s"
    return f"{m}m{s:02d}s"

def md_to_pdf(md_path: Path, pdf_path: Path):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.enums import TA_LEFT
    except ImportError:
        print("  [skip PDF] Run: pip3 install reportlab")
        return

    md_text = md_path.read_text(encoding="utf-8")
    lines = md_text.splitlines()

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "title", fontSize=18, leading=26, spaceAfter=16, fontName="Helvetica-Bold"
    )
    body_style = ParagraphStyle(
        "body", fontSize=11, leading=18, spaceAfter=8, fontName="Helvetica"
    )

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=2.5 * cm,
        rightMargin=2.5 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
    )

    story = []
    for line in lines:
        line = line.strip()
        if not line:
            story.append(Spacer(1, 6))
        elif line.startswith("# "):
            story.append(Paragraph(line[2:], title_style))
        else:
            safe = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Paragraph(safe, body_style))

    doc.build(story)
    print(f"  -> {pdf_path}")

def transcribe_file(model, audio_path: Path, output_dir: Path, output_format: str):
    print(f"\n[Processing] {audio_path.name}")
    start_time = time.time()

    result = model.transcribe(str(audio_path), language="en", verbose=False)

    elapsed = time.time() - start_time
    print(f"  Done in {format_duration(elapsed)}")

    stem = audio_path.stem
    if output_format in ("txt", "both"):
        md_path = output_dir / f"{stem}.md"
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(f"# {stem}\n\n")
            for seg in result["segments"]:
                f.write(seg["text"].strip() + "\n\n")
        print(f"  -> {md_path}")

        pdf_path = output_dir / f"{stem}.pdf"
        print(f"  [Converting to PDF] {pdf_path.name}")
        md_to_pdf(md_path, pdf_path)

    if output_format in ("srt", "both"):
        out_path = output_dir / f"{stem}.srt"
        with open(out_path, "w", encoding="utf-8") as f:
            for i, seg in enumerate(result["segments"], start=1):
                def fmt_ts(t):
                    h = int(t // 3600)
                    m = int((t % 3600) // 60)
                    s = int(t % 60)
                    ms = int((t - int(t)) * 1000)
                    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
                f.write(f"{i}\n")
                f.write(f"{fmt_ts(seg['start'])} --> {fmt_ts(seg['end'])}\n")
                f.write(f"{seg['text'].strip()}\n\n")
        print(f"  -> {out_path}")

def main():
    parser = argparse.ArgumentParser(description="Batch transcribe podcast MP3 files to text")
    parser.add_argument(
        "input",
        nargs="?",
        default="input",
        help="Input file or directory (default: ./input)",
    )
    parser.add_argument(
        "-o", "--output",
        default="output",
        help="Output directory (default: ./output)",
    )
    parser.add_argument(
        "-m", "--model",
        default="medium",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size (default: medium)",
    )
    parser.add_argument(
        "-f", "--format",
        default="txt",
        choices=["txt", "srt", "both"],
        help="Output format: txt / srt / both (default: txt)",
    )
    args = parser.parse_args()

    check_dependencies()
    import whisper

    input_path = Path(args.input)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    if input_path.is_file():
        audio_files = [input_path]
    elif input_path.is_dir():
        audio_files = sorted(
            p for p in input_path.iterdir()
            if p.suffix.lower() in (".mp3", ".m4a", ".wav", ".flac", ".ogg", ".mp4")
        )
    else:
        print(f"Error: path does not exist: {input_path}")
        sys.exit(1)

    if not audio_files:
        print(f"No audio files found in {input_path}")
        sys.exit(0)

    print(f"Loading model: {args.model} (will auto-download on first run)")
    model = whisper.load_model(args.model)
    print(f"Model loaded. {len(audio_files)} file(s) to process\n")

    total_start = time.time()
    for audio_path in audio_files:
        transcribe_file(model, audio_path, output_dir, args.format)

    total_elapsed = time.time() - total_start
    print(f"\nAll done! Total time: {format_duration(total_elapsed)}")
    print(f"Results saved to: {output_dir.resolve()}")

if __name__ == "__main__":
    main()
