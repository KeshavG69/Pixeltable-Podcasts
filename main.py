"""
podcast_search.py — multimodal podcast search engine in ~15 lines of Pixeltable.

Pipeline:
    MP3 files  →  Whisper transcript  →  Claude 3-bullet summary
              →  sentence-transformer embeddings  →  semantic search

Re-running only re-processes new files. Already-transcribed episodes are skipped.

Usage:
    1. Drop .mp3 files into ~/podcasts/
    2. export OPENAI_API_KEY=...
    3. export ANTHROPIC_API_KEY=...
    4. uv run python main.py
"""

import os
import glob

import pixeltable as pxt
from pixeltable.functions.openai import transcriptions
from pixeltable.functions.anthropic import messages
from pixeltable.functions.huggingface import sentence_transformer

# 1. Define the table — one row per audio file
pxt.create_dir("podcasts", if_exists="ignore")
t = pxt.create_table(
    "podcasts.episodes",
    {"audio": pxt.Audio, "title": pxt.String},
    if_exists="ignore",
)

# 2. Derived columns — Pixeltable runs each automatically on insert
t.add_computed_column(
    transcript=transcriptions(audio=t.audio, model="whisper-1").text,
    if_exists="ignore",
)
t.add_computed_column(
    summary=messages(
        model="claude-sonnet-4-6",
        max_tokens=400,
        messages=[
            {
                "role": "user",
                "content": "Summarize this podcast in 3 sharp bullets covering the main thesis, the strongest argument, and the most contrarian take:\n\n"
                + t.transcript,
            }
        ],
    ).content[0].text,
    if_exists="ignore",
)

# 3. Embedding index for semantic search over the summaries
t.add_embedding_index(
    column="summary",
    embedding=sentence_transformer.using(model_id="intfloat/e5-large-v2"),
    if_exists="ignore",
)

# 4. Ingest — only new files trigger the pipeline; existing rows stay cached
for path in glob.glob(os.path.expanduser("~/podcasts/*.mp3")):
    t.insert(audio=path, title=os.path.basename(path), if_exists="ignore")

# 5. Natural-language query
QUERY = "discussion of AI safety with skepticism"
results = (
    t.order_by(t.summary.similarity(QUERY), asc=False)
    .limit(5)
    .select(t.title, t.summary)
    .collect()
)

print(f"\nQuery: {QUERY!r}\n")
for row in results:
    print(f"📻 {row['title']}\n{row['summary']}\n{'-' * 60}")
