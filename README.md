# Pixeltable Podcast Search

A multimodal podcast search engine in **~15 lines of Pixeltable**.

Drop `.mp3` files into `~/podcasts/`. The script:

1. Transcribes each episode with Whisper
2. Summarizes each transcript with Claude
3. Embeds the summaries
4. Lets you query in natural language

Re-running only re-processes **new** files — already-transcribed episodes stay cached. Cost stays linear in new data, not total data.

## Install

```bash
git clone <this repo>
cd pixeltable-podcast-search
uv sync
```

## Configure API keys

```bash
export OPENAI_API_KEY="sk-..."        # for Whisper transcription
export ANTHROPIC_API_KEY="sk-ant-..." # for Claude summaries
```

## Run

```bash
mkdir -p ~/podcasts
# drop some .mp3 files in there
uv run python main.py
```

Output looks like:

```
Query: 'discussion of AI safety with skepticism'

📻 lex_friedman_ep_447.mp3
- Argues current alignment research is over-confident about deceptive AI risks
- Strongest argument: most interpretability claims don't replicate at scale
- Contrarian take: "RLHF is mostly cosmetics, not safety"
------------------------------------------------------------
📻 dwarkesh_patel_dario.mp3
- ...
```

## Try other queries

Edit the `QUERY` constant in `main.py`:

```python
QUERY = "episodes that mention NVIDIA's competitive moat"
QUERY = "founders who say their first hire was wrong"
QUERY = "predictions about open-source models in 2027"
```

## How the pipeline actually works

```
audio (MP3)                          ← inserted by you
  ↓ Whisper API call (cached)
transcript (text)                    ← computed column
  ↓ Claude API call (cached)
summary (3 bullets)                  ← computed column
  ↓ sentence-transformer (cached)
embedding (1024-d vector)            ← embedding index
  ↓
.similarity(query) → top-k results   ← query time
```

Each arrow is a Pixeltable `add_computed_column` or `add_embedding_index` call. When you `insert()` a new MP3, only the missing cells get computed. When you ask a different question, only the similarity step runs.

## Extending it

- **Add chapter timestamps:** another `add_computed_column` calling Claude on the transcript with the prompt *"emit chapter markers as `{start, end, title}` JSON"*
- **Add speaker diarization:** swap `whisper-1` for `pyannote/speaker-diarization` via the Hugging Face integration
- **Add full-text + vector hybrid search:** Pixeltable supports both, just chain them in `.where(...)`

## License

MIT. Built on [Pixeltable](https://github.com/pixeltable/pixeltable) (Apache 2.0).
