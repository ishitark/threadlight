# Threadlight

**Ask your notes a question. Watch the agent choose evidence, change direction, and show where it stopped.**

[Try the interactive atlas](https://ishitark.github.io/threadlight/) · [Watch the earlier walkthrough](docs/demo.mp4) · [Recording script](KIRO_VIDEO.md)

![Threadlight sample atlas](docs/preview.png)

## Can we ship?

Open **Research agent → Can we ship?** and click **Check release**. The synthetic checkout example has two problems. One report measures 320 ms against a 250 ms limit. It also omits the payment success rate. Threadlight points to the original lines and recommends a hold.

Try a simulated rerun. Select **Edit and recheck** and replace Report B with the following sample measurements.

```text
Checkout p95: 210 ms
Payment success: 99.8%
Open blockers: 0
```

The decision changes to **Targets met**. Inspect what changed and export both runs. The comparison runs in your browser and accepts your own structured reports. Each target takes one numeric threshold with `<=` or `>=`. Use matching units and one measurement per line. The check cannot establish whether measurements are genuine or comparable. It never deploys a release.

On a private Sprite, research a measurement such as **Latency** across notes containing `Latency: 210 ms` and `Latency: 320 ms`. Before offering a draft, the agent checks kept readings against other research notes, including skipped sources. A mismatch pauses drafting and links to the conflicting note. Choose **Compare the first pair against a target** to investigate. This checks explicit numeric fields, not arbitrary prose. The exported file includes the original inputs. Treat private exports accordingly.

The release review was inspired by the reproducibility and document-review themes of [ZeroTrust ReproLab](https://community.fly.io/t/zerotrust-reprolab-a-personal-research-airlock-hack-mas/29476) and [VaultSprite](https://github.com/NGrey9/vaultsprite-hackmas). The implementation is original.

## Try it in a minute

1. Open **Research agent** and choose **How does gravity shape galaxies?** Select **Let the agent take over**. It reads *Galaxy formation* and *Gravitational lensing*, then stops with two cited passages. Open a numbered sentence to check the source and return to the packet.
2. Try the graph question twice in manual mode. Keep *Graph databases* to reach *Knowledge graphs*. Skip it instead to reach *Search indexes*. The same question follows two different paths.
3. Try a missing term such as **quasarxyz**. The agent reports the gap. Download a successful packet to inspect the original passages, decisions and stopping reason.

## What makes the decisions?

The browser builds a TF-IDF vector for each note and updates the query with Rocchio relevance feedback. It ranks again after every decision. In automatic mode, it prioritizes missing terms after the first useful result. It checks the passage itself for new evidence, rejects near-duplicates, and can keep a linked passage when it shares at least two context terms and adds new material. It stops once two or more passages cover the terms, after three kept sources or six reviews, or when it runs out of candidates. **Stop** hands decisions back to you.

The numbered overview quotes source sentences. Term coverage does not establish truth. On a private Sprite, **Draft answer on this Sprite** runs local Qwen on the kept passages. The app withholds drafts that fail checks for content overlap, new numbers or inconsistent negation. These checks can miss errors or reject valid paraphrases. **Review and save to atlas** opens an editable note. You decide whether to save. Notes with the reserved “Research · ” prefix and source Note are excluded from future research to avoid citing generated packets as independent evidence.

## What runs where

| Component | Responsibility |
| --- | --- |
| [Public atlas](docs/index.html) | 25 illustrative notes, interactive research, citations and local downloads. No provider calls or personal data. |
| [Private Sprite](app.py) | Python HTTP service, SQLite, connector gateway requests and local draft checks. Keep Sprite authentication enabled. |
| [Local inference](synthesize.mjs) | Runs Qwen2.5-0.5B-Instruct on CPU. No external model API. |
| [Connector diagnostics](connectors.py) | Checks the configured gateway integrations. |

**Replay a private Sprite run** displays recorded results from separate synthetic tests. Deepgram Nova-3 transcribed a question. Box supplied a 132-byte Markdown note. Pinecone returned a 1,024-dimensional vector. Qwen drafted from the excerpt. A separate GitHub test imported the networkx/networkx README. The walkthrough predates the latest autonomous controls.

## Verify the build

Run these commands from the repository root. Browser tests require Node and Playwright with Chromium installed. The app itself uses Python’s standard library.

```sh
python3 -B test_engine.py
python3 -B build_demo.py
git diff --exit-code -- docs/index.html
npm install --no-save --package-lock=false playwright@1.66.1
npx playwright install chromium
node test_agent.cjs
node test_release.cjs
```

The browser suite runs offline against the standalone demo. It checks the three questions, mobile layout, citation round trips, downloaded evidence, missing terms and removal of private controls.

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

A larger model is slower on CPU and may hit the 45-second timeout. A failed model call leaves the original packet available.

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
