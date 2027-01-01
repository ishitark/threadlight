# Threadlight

**Engineering reports 210 ms. QA reports 320 ms. The launch limit is 250 ms. Which number made it into your release brief?**

[Live sample on a Fly Sprite](https://threadlight-demo-carh6.sprites.app/) · Runs from an isolated copy of docs/ while free credit lasts. The private connector service stays authenticated.

[Try the interactive atlas](https://ishitark.github.io/threadlight/) · [Watch the 60-second demo](https://ishitark.github.io/threadlight/demo.mp4) · [Transcript](Threadlight-narration.txt)

[![Watch Threadlight investigate two conflicting checkout reports](docs/demo-cover.jpg)](https://ishitark.github.io/threadlight/demo.mp4)

The video shows a recorded GitHub connector import, a live file verification, and a simulated Box gateway. No comment was sent.

Threadlight compares documents, connects conflicting measurements to the original lines, and recommends what to check before making a decision. The public app runs the comparison in your browser. The private Fly.io Sprite adds connector access and local Qwen drafting for research packets.

## Follow a release decision

Open **Investigate files → Investigation timeline** on the public Sprite. The private Sprite retrieved three [launch files](examples/launch) using the GitHub connector. [The receipt](docs/receipt.json) records their pinned revision and SHA-256 fingerprints. **Verify against GitHub** downloads those three public files directly from GitHub and compares the bytes in your browser. It sends no personal documents. This checks file integrity. It cannot independently attest where the receipt was produced.

**Inspect conflicts** shows why the recommendation changed. Engineering reports 210 ms, QA reports 320 ms, and the requirement is 250 ms. Check the cited lines and compare the [retest](examples/retest/QA.md). The public timeline replays a captured import and a report generated at build time. Visitors have no access to the private connector gateway.

## Watch a Box folder on the private Sprite

Open **Investigate files → Box monitor**. Choose a dedicated non-root folder with at most 100 entries and up to eight UTF-8 TXT, CSV or Markdown documents of at most 100 KB each. Confirm your provider allowance before starting. **Check once** replaces the current schedule with one check. **Watch folder** checks immediately and five more times at 15-minute intervals while the service runs. Sleeping Sprites resume on their next wake. **Stop** prevents further polling and retains the last review.

The monitor stores the latest source snapshot, report, schedule and up to 30 events in the shared private SQLite database. It compares pinned versions and checks literal metric names, numeric values, limits and units. Unparsed lines require review. The browser investigation offers additional text analysis. The automated report covers numeric findings only.

The report stays a draft until someone selects a source file and confirms the exact comment. Everyone who can read that file may see evidence from other files. Threadlight rechecks the manifest first. It blocks stale reviews and reports over 1,000 characters. Box must permit comments. If delivery is uncertain, check Box manually. The worker never retries a write automatically. No Box Sign is involved.

### Reproduce the checks

Run `python3 -B test_watch.py` for the labeled examples and mocked gateway tests. On the 20 hand-written numeric cases in [test_watch.py](test_watch.py), the engine flagged all 10 positives and left all 10 negatives unflagged. This is a regression check on a small, fixed set. It does not estimate accuracy on unseen documents.

With Playwright Chromium installed, run `node test_approval.cjs` for the private workflow against a fake gateway and `node test_timeline.cjs` for the public replay. Set `VERIFY=1` for the live GitHub comparison. To regenerate the receipt, run `python3 -B capture.py` on a GitHub-connected Sprite with the pinned revision and review its JSON before replacing docs/receipt.json. Then rebuild with `python3 -B build_demo.py`.

## Check a delivery against an invoice

Open **Investigate files → Check invoice & QR**. The sample invoice is $2 over its calculated total. Print the [sample delivery label](docs/invoice-label.png) and photograph it with the file control, or choose the PNG directly. Correct the total to 50.00. Change the invoice ID to see a mismatch.

The receiving policy requires one supplier, purchase order, invoice ID, tax and total, plus at least one item. Use the displayed USD format, one field per line, up to 100 lines. QR codes contain only the invoice ID. This checks completeness and arithmetic, without authenticating suppliers or certifying regulatory compliance.

Every edit compiles a reconciliation program using validated integer cents and quantities. A new browser worker runs it automatically. Expand **Executed JavaScript** to inspect it. No uploaded code runs. Photos stay local and use [jsQR 1.4.0](docs/vendor/jsQR-LICENSE.txt). Run `node test_receiving.cjs` with Playwright installed. Private deployments need build_sprite.py and the scanner assets alongside the source, or use `python3 build_sprite.py` to produce a bundled index for an existing single-file service.

## Run the AI investigation

Choose **Investigate files → Try local AI** on the [public demo](https://ishitark.github.io/threadlight/). The first run downloads about 34 MB of static assets. MiniLM runs inside a browser worker. No login, API key or document upload is required.

**Why are buyers waiting so long?** The model finds the incident note describing database retries, even though the question and passage use different words. Click the citation to open the note. Select **Simulate a fix** to change the synthetic incident report, run the same question again, and see the updated evidence. The model scores are computed live. Both document versions are examples.

![Local MiniLM search and a separate evidence check](docs/local-ai.png)

### Keep investigating as files change

In a supported desktop browser, select **Investigate files → Watch selected files**. Pick only the files you want to monitor. Threadlight rereads those handles every five seconds, rechecks changed contents and keeps up to 30 run summaries. On the public demo, type a question and choose **Pin question** to repeat semantic search automatically after an edit. Download a report while monitoring to include the activity log. Stop with **Stop watching**, edit the case or close the investigation. This is tab-based monitoring. Background tabs may be throttled or suspended. A failed read stops monitoring.

### How answers are ranked

MiniLM embeds the query and up to 64 short passages, sampled round-robin across documents with up to 128 tokens per input. The search ranks by cosine similarity. For causal questions the rank of numeric fields is reduced by 0.12 to favor explanatory prose. The interface displays the original similarity. Results are excerpts, not generated answers or proof of causation. Explicit target checks determine the decision independently. The private Sprite retains local Qwen drafting. Browser MiniLM is bundled with the hosted public build only.

To run the public model locally, serve the files with `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs` and visit http://127.0.0.1:8000. Opening the HTML via file:// supports the standard review without the worker.

The [quantized MiniLM model and vocabulary](https://huggingface.co/Xenova/all-MiniLM-L6-v2) are distributed under [Apache 2.0](docs/ai/MODEL-LICENSE.txt). [ONNX Runtime Web 1.20.1](https://github.com/microsoft/onnxruntime/tree/v1.20.1) is distributed under the [MIT license](docs/ai/RUNTIME-LICENSE.txt) with [third-party notices](docs/ai/ThirdPartyNotices.txt). Runtime files and weights are unmodified. The worker implements English WordPiece tokenization and mean pooling.

![Threadlight flags a latency conflict and missing payment data](docs/investigation.png)

## Investigate documents in 30 seconds

1. Open [Threadlight](https://ishitark.github.io/threadlight/) → **Investigate files → Try launch example**. The red links show a breached latency target. Select QA to see the original text. Select payment success to find the missing reading.
2. Choose **Try a simulated QA retest** or **Edit & recheck** and replace QA with the [synthetic retest](examples/retest/QA.md). The graph changes to green. Open **Changes from previous review** and download the report to inspect both sets of readings.
3. To start from files, select all three files in [examples/launch](examples/launch). Try your own UTF-8 TXT, Markdown or simple two-column CSV files. Selecting files starts analysis immediately. You can also paste text directly.
4. Ask about a metric, “missing”, “conflicts”, “summary”, or a term from the source text. Passage search gives the highest-overlap sentence per source, with line references. **Voice** uses browser speech recognition after confirmation. That service may receive audio. **Read aloud** requires a local English voice. Typed queries work offline.
5. **Save locally** remembers one review and its previous run, including raw text, in this browser's local storage. Use **New review → Forget saved review** to clear it. Avoid saving sensitive data on shared computers.

### Scope and boundaries

- Up to eight files of 100 KB each, 4,000 nonempty lines total, 100 metrics and 100 readings per metric. Use one numeric reading per line, such as `Latency: 210 ms`, `Latency was 210 ms.`, `Latency,210 ms`, or `Latency <= 250 ms`. No PDF, image OCR or general CSV parser.
- The deterministic comparison matches normalized metric names, checks literal units and reports missing readings. Time periods and scope can differ. A discrepancy requires investigation. Unparsed text is listed for human review. Reports can include sensitive source lines.
- With two files, **Compare text** lists lines unique to each version, ignoring surrounding whitespace, order and repeated copies. On the private Sprite, **Compare Box versions** reads the current and first available prior version of one selected file. This requires accessible version history. It makes read-only gateway requests on demand. No Box Sign. Tests use simulated Box history and voice input.
- The ordinary file chooser runs once. Watching requires separate opt-in and never deploys a release. The browser does not upload local documents for analysis.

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
| [Public atlas](docs/index.html) | 25 illustrative notes, interactive research, citations and local downloads. Optional public GitHub verification. No private connector access. |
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
node test_documents.cjs
node test_live.cjs
```

The browser suite uses the standalone demo and a local HTTP server. The live-model test edits a browser-local test file, waits for automatic reranking and checks that requests stay on the local server. It checks the three questions, mobile layout, citation round trips, downloaded evidence, missing terms and removal of private controls.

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
