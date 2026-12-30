# Threadlight

## For Hack-mas judges

Threadlight is a personal research agent that runs on a Fly.io Sprite: ask a question, keep source excerpts and trace the connections behind an answer.

**How it meets the rules**
- Runs on a Sprite as a private HTTP service (`python3 app.py`, stdlib only, SQLite).
- Uses Sprites connectors through the gateway: GitHub (README import), Box (text import), Pinecone (embeddings) and Deepgram (voice search). Provider keys are never stored on the Sprite or in this repo.
- Answers are drafted by a local Qwen2.5-0.5B-Instruct model on the same Sprite, with no external inference API. A word-overlap check flags drafts that are not supported by the kept excerpts.

**Architecture**
- `app.py`: HTTP server, SQLite notes, graph and search, summarize action.
- `connectors.py`: Sprites gateway client for the four connectors.
- `synthesize.mjs`: local GGUF inference through node-llama-cpp.
- `index.html`: private app. `build_demo.py` builds the read-only public demo in `docs/`.
- `test_engine.py`: offline tests with mocked providers.

**Links:** [live demo](https://ishitark.github.io/threadlight/) · [demo video](docs/demo.mp4)

[Explore the sample atlas](https://ishitark.github.io/threadlight/) · [Watch the walkthrough](https://github.com/ishitark/threadlight/blob/main/docs/demo.mp4)

Threadlight is a personal research agent for Fly.io Sprites. Ask a question, collect source excerpts and trace the connections behind an answer. The public demo uses 25 fictional example notes, local matching and no live credentials. The private app supports imports, voice search, semantic links and saved notes.

![Threadlight atlas](docs/preview.png)

## A 30-second experiment

Open **Research agent** and choose “How do graphs connect ideas across documents?” Keep the first source, Graph databases. The next pick is Knowledge graphs. To let the agent decide instead, choose **Let the agent research** (or **Watch the agent research an example**). It keeps a source when it covers question terms not yet found in the kept excerpts, or when it is linked to a kept source with a strong score, and skips it otherwise. It states a reason for each choice, pulses the star on the map, and stops by the same rules. Choose **Stop** to take over manually. A dismissible **Start here** card on first visit points to these flows. Restart the experiment by selecting the same question again and skip the first source instead. Threadlight chooses Search indexes. Export the finished reading list to inspect the excerpts, skipped sources and uncovered terms.

The agent uses a local Rocchio relevance-feedback model. It builds TF-IDF vectors, moves the question vector toward accepted notes and away from skipped ones, then ranks again using missing terms and neighbors in the graph. It stops after three accepted notes, six reviews or no remaining candidates. Ranking and extraction run in the browser. On a configured private Sprite, choose **Draft answer on this Sprite** to ask Qwen to synthesize only the kept excerpts. Ratings stay in the current tab. The public build removes write handlers, microphone access and provider calls. Choose **Replay a private Sprite run** to inspect recorded results. The separate GitHub test imported networkx/networkx. Deepgram Nova-3 transcribed a synthetic voice question, Box supplied a 132-byte astronomy note, and Pinecone returned a 1,024-dimensional embedding for it. Qwen ran on that text and the transcript. The replay contains no live requests or private file IDs.

## Optional local inference

Install Node and the CPU runtime on the same Sprite as the app. From the project directory run

```sh
mkdir -p ~/threadlight-model
(cd ~/threadlight-model && npm install node-llama-cpp@3.22.5 && node --input-type=module -e 'import {getLlama} from "node-llama-cpp"; await getLlama({gpu:false})')
curl -fL https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf -o ~/threadlight-model/model.gguf
```

To use a larger model, download another GGUF and set `THREADLIGHT_MODEL` to its path for the app process. The default stays `~/threadlight-model/model.gguf`. For example, Qwen2.5-1.5B-Instruct:

```sh
curl -fL https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf -o ~/threadlight-model/qwen2.5-1.5b.gguf
export THREADLIGHT_MODEL=~/threadlight-model/qwen2.5-1.5b.gguf
```

A larger model is slower on CPU and may hit the 45-second timeout. Drafts are checked for word overlap with the kept excerpts, and the app labels a draft as unsupported when most of its content words are missing from them. This does not verify facts.

Keep synthesize.mjs beside app.py and make node available on the service PATH. The model runs on CPU, one request at a time, with a 45-second timeout. Sprite compute and storage can incur costs. There is no external inference API. Compare the draft with the original excerpts because the small model can make mistakes. The reading list remains usable without the model.

## Run locally

 Run with Python 3.10+ using `python3 app.py` and open http://127.0.0.1:8080. No third-party Python packages are required. On a Sprite, register a private HTTP service running python3 app.py in the source directory with MG_HOST=0.0.0.0 on port 8080. Keep Sprite authentication enabled. All authorized visitors share the same database and connector access. Do not expose this service publicly.

## Try it

Drag to rotate the 3D projection, use the wheel or buttons to zoom, and click a star for its note and links. The central light opens the daily reflection. Trace path finds a shortest route through the undirected union of the four strongest links per note. A shared topic alone may connect notes. Links are suggestions, not factual claims. Export saves excerpts and source references locally.

## Storage and providers

On first run, samples.txt seeds 25 illustrative notes in memory.sqlite3. Set MG_DB to choose another file. Keep the database outside version control. Back up before deleting notes. The removal action affects only the local record. An empty database is reseeded on restart.

Inside the Sprite, run python3 connectors.py to check the gateway. Add memory imports a single GitHub README or a Box TXT/Markdown file by numeric ID. Source content is stored as plain text, up to 100,000 characters. No Box Sign calls are made. Search ranks lexical matches locally. Tools can optionally send up to 32 excerpts at a time to Pinecone for multilingual-e5-large embeddings, stored in SQLite. Provider charges may apply. Deepgram voice search requires HTTPS or localhost, microphone access and WebM support. The app sends only the recorded clip after confirmation. No provider credentials belong in source.

## Design background

The knowledge-star-map idea was inspired by [Bits2Brain](https://github.com/Xenixxxxx/bits-to-brain), a Microsoft AI Agents Hackathon winner. Threadlight uses an independent Python/SQLite implementation and a custom Canvas 3D projection, with path explanations and export. No upstream code or assets are bundled.

## Evidence brief

Ask a question in the search bar, then choose Build evidence brief. The agent ranks matching memories, selects complementary source sentences, reports unmatched keywords, and lets you save a draft with references. This is extractive retrieval. It does not independently fact-check claims. For a walkthrough, try “How can I practice memory retrieval?” and then trace Knowledge graphs to Data pipelines.

Run `python3 -B test_engine.py` for isolated, offline checks. Box and Deepgram use mocked responses in these tests.

Rebuild the public read-only sample with `python3 build_demo.py`. It uses a new temporary database and does not access your personal atlas.

### Follow the evidence

Search for “memory retrieval” and build a brief. Select an excerpt to see it highlighted in its original note, then return to the brief. **Trace sources** connects the top two results in the atlas. **Export brief** saves the excerpts, source references and missing query terms as a text file. Term coverage measures word overlap, not factual confidence.
