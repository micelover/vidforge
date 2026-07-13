# VidForge 🎬

**A fully autonomous, end-to-end YouTube video production pipeline** — from picking a topic to publishing a finished, narrated, edited product-review video with an AI-judged thumbnail, in a single command.

VidForge researches trending product categories, sources real products, writes and voices a script, edits footage using computer vision, designs thumbnails, and uploads the final video to YouTube — with zero human input at any stage.

```
python main.py   →   a complete "Top 5" product video, live on YouTube
```

---

## What it does

Given nothing but a run command, VidForge:

1. **Picks a topic** — an LLM selects a product category worth covering
2. **Researches products** — searches Amazon via SerpAPI, verifies each product with an LLM, and generates affiliate links
3. **Writes the script** — GPT-4.1 drafts an intro, per-product segments, and spec callouts from a structured prompt library
4. **Voices the narration** — OpenAI TTS with per-section voice direction (energetic intro, informative body)
5. **Gathers footage** — downloads product videos and images from YouTube, TikTok, Instagram, and Dailymotion, plus Google Shopping imagery
6. **Edits with computer vision** — YOLOv8 detects products in candidate clips and CLIP semantically matches footage to what the narrator is saying at each moment
7. **Assembles the video** — MoviePy composites background, clips, animated spec overlays (synced to word-level Whisper timestamps), and sound effects
8. **Designs the thumbnail** — renders two thumbnail variants from separate image pools, then a GPT-4.1 vision judge picks the stronger one
9. **Generates metadata** — SEO-optimized title, description with chapter timestamps, and tags
10. **Publishes** — uploads to YouTube via the Data API v3 (OAuth 2.0) and sets the thumbnail

## Pipeline architecture

```mermaid
flowchart LR
    A[Topic Selection<br/>LLM] --> B[Product Research<br/>SerpAPI + LLM verify]
    B --> C{Parallel Prefetch}
    C --> D[Script + TTS<br/>GPT-4.1 + OpenAI TTS]
    C --> E[Media Sourcing<br/>yt-dlp, 4 platforms]
    D --> F[Visual Assembly<br/>YOLO + CLIP + MoviePy]
    E --> F
    F --> G{Parallel Finalize}
    G --> H[Video Concat]
    G --> I[Thumbnail A/B<br/>GPT-4.1 vision judge]
    H --> J[YouTube Upload<br/>Data API v3]
    I --> J
```

Audio generation and media downloads for **all products run concurrently** (`ThreadPoolExecutor`), and final video concatenation overlaps with thumbnail generation — cutting total runtime substantially versus a sequential pipeline.

## Technical highlights

**Computer-vision-driven editing.** Instead of placing footage randomly, the editor runs YOLOv8 object detection to confirm the product actually appears in a candidate clip, and CLIP embeddings to score how semantically relevant each clip is to the sentence being narrated at that timestamp. Footage follows the script, not the other way around.

**Word-level audio/visual sync.** Narration is transcribed locally with Whisper at word-level granularity, producing SRT tracks that drive when spec overlays appear and when sound effects fire — so on-screen callouts land on the exact word being spoken.

**LLM orchestration at every stage.** A structured prompt library (`utils/prompts/`) powers 15+ distinct LLM tasks across OpenAI and Groq: topic selection, product verification, script writing, spec extraction, title shortening, keyword generation, thumbnail cutout validation, and A/B thumbnail judging (vision).

**Self-judging thumbnails.** The thumbnail system deduplicates and splits its image pool into two non-overlapping sets, renders both variants in parallel, and submits them to a GPT-4.1 vision judge that returns the winner — an automated A/B test before the video is ever published.

**Production-hardened concurrency.** Whisper inference is guarded by a lock for thread safety, every MoviePy clip is explicitly closed and garbage-collected to keep memory flat across a multi-part render, and API calls retry with exponential backoff.

**Multi-platform media resilience.** A pluggable downloader/extractor architecture (YouTube, TikTok, Instagram, Dailymotion, Amazon, Best Buy) with configurable backoff, user-agent, and cookie handling keeps footage sourcing working when individual platforms rate-limit.

## Tech stack

| Layer | Technology |
|---|---|
| Language | Python 3.10 |
| LLMs | OpenAI GPT-4.1 (text + vision), Groq |
| Speech | OpenAI TTS, OpenAI Whisper (local, word-level) |
| Computer vision | YOLOv8 (Ultralytics), CLIP (HuggingFace Transformers), PyTorch |
| Video editing | MoviePy, FFmpeg |
| Image processing | Pillow (PIL) |
| Data sourcing | SerpAPI (Amazon), yt-dlp |
| Publishing | YouTube Data API v3 (OAuth 2.0) |
| Concurrency | ThreadPoolExecutor, asyncio |

## Project structure

```
top5-pipeline/
├── main.py                    # Orchestrator — full pipeline entry point
└── utils/
    ├── core/                  # Config, LLM/TTS/Whisper clients, shared models (YOLO, CLIP)
    ├── media/                 # Pipeline stages: products, audio, visuals, assembly, upload
    ├── media_fetcher/         # Platform downloaders (YouTube, TikTok, IG, Dailymotion)
    │   └── extractors/        # Product-page media extractors (Amazon, Best Buy)
    ├── visual/                # CV clip selection, intro/spec overlay animation
    ├── thumbnail/             # Thumbnail designs, image sourcing, cutout verification
    └── prompts/               # Structured prompt library (15+ LLM task prompts)
```

## Setup

Requires Python 3.10+ and [FFmpeg](https://ffmpeg.org/) on your PATH (`brew install ffmpeg` on macOS).

```bash
git clone https://github.com/micelover/vidforge.git
cd vidforge
python3.10 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file:

```
OPENAI_API_KEY=...
GROQ_API_KEY=...
SERPAPI_API_KEY=...
```

For YouTube publishing, add an OAuth `client_secrets.json` from a [Google Cloud project](https://console.cloud.google.com/) with the YouTube Data API v3 enabled. The first run opens a browser window to authorize; the token is cached afterward.

Then:

```bash
python main.py
```

The pipeline runs end to end and prints a checkpoint after each stage.

## Disclosure

Videos include Amazon affiliate links via the Amazon Associates program. Sourced footage is used for review/commentary purposes.
