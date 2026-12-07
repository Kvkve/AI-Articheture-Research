# Files, images, documents, and files on the user's computer

Researcher 7, round 2. Access date of every web page: 2026-12-07 (US Eastern Time). Nothing was run or tried. Every SDK fact is "not tried".

## Method note

- Two readings by the main agent that this part rests on. "Local files" means files on the user's own computer, and the product runs on a server. ("Agent file" is not my part.)
- Read in full or in the needed part (READ). Pages were fetched through a tool that passes the page through a small model first. So quotes and numbers can be slightly off.
  - SDK notes: `docs/research/research_notes/知识库第二轮调研/sdk_2_0_1_from_its_source.md`, in full. I did not read the SDK source again.
  - Round 1 reports: the Chinese report on knowledge (sections 1 to 5.7 and 6) and the Chinese report on the Azure deployment (section 6).
  - Anthropic: vision, PDF support (the limits table and token section), Files API, models overview, Haiku 5.5 page, pricing, API overview (request size), Agent Skills overview.
  - Anthropic help pages: uploading files, create and edit files, artifacts. Claude Desktop admin page for extensions. Anthropic engineering post on desktop extensions.
  - Microsoft Learn: Container Apps ingress, quotas, billing, dynamic sessions, code interpreter sessions; Foundry code interpreter; Defender for Storage (overview and malware scanning); Blob lifecycle management; OneDrive permission scopes; Graph upload of small files; Entra consent overview; Office Add-ins overview; Document Intelligence overview (the page is large; I did not read its limits table).
  - MDN: File System API, `showDirectoryPicker`, `capture` attribute. caniuse page for the File System Access API.
  - Repositories (first page only): MarkItDown, Docling, Open WebUI, LibreChat. LibreChat `fileConfig` page. Open WebUI page on Azure Container Apps. OpenAI help page on file uploads.
  - Prices: Azure Retail Prices API, queried 2026-12-07, region East US, for Document Intelligence only.
- Seen only as a search result summary (SNIPPET): ChatGPT canvas launch (Oct 2024); Defender for Storage price per GB; ChatGPT Work with Apps on macOS; image prompt injection papers; EXIF stripping guidance; the OpenDataLoader benchmark of PDF to Markdown tools; OCR benchmark search.
- Could not read or open: the Open WebUI environment-variable page (the tool read only 200,000 of 558,000 characters, and the file settings were not in them); the Graph permissions reference (621,000 characters); the Retail API for Defender and dynamic sessions (empty or HTTP 429); ChatGPT help page for canvas (404). Any claim about these is marked.
- Labels. Kind of evidence: MEASURED, VENDOR CLAIM, ONE ACCOUNT. Source state: READ, SNIPPET, INFERENCE. "Older" means before 2025.
- Words used below, in plain terms (added by the main agent). OCR: reading the text in a picture or in a scanned page. EXIF: the data that a camera writes into a photo file, such as the place, the time and the device. SAS link: a signed address for one blob in Azure Blob Storage that works for a short time (shared access signature). CORS: the rule of the browser that decides whether a page from one address may call another address. BYOK: the application brings its own key of the model provider. MCPB: the file format of a desktop extension of Claude Desktop.
- Checked by the main agent on 2026-12-07. The main agent opened these pages itself and found the same figures as the notes give.
  - Anthropic pricing page (https://platform.claude.com/docs/en/about-claude/pricing). Haiku 5.5: 0.10 dollars for a million input tokens and 0.50 for output, for prompts up to 100,000 tokens; 0.50 and 2.50 above; cache hits 0.01 and 0.05. The code execution tool: 0.05 dollars an hour for each container after 1,550 free hours a month, a minimum of 5 minutes, and free when used with web search or web fetch.
  - Anthropic vision page. 10 MB for one image on the Claude API and 5 MB on Amazon Bedrock; 600 images in a request (100 for a model with a window of 200,000 tokens); 8000 x 8000 px; one visual token for each patch of 28 x 28 pixels; the two tiers of 1,568 and 4,784 tokens.
  - Anthropic API overview. 128 MB for a Messages request on the Claude API; 32 MB on Microsoft Foundry; 20 MB on Amazon Bedrock.
  - Anthropic PDF page. 600 pages (100 when the window is under 1,000,000 tokens); 128 MB; 1,500 to 3,000 text tokens for a page; no extra fee.
  - Learn page on malware scanning of Defender for Storage (updated 2026-12-05). No on-upload scanning for Azure Files; blobs up to 50 GB; index tags are not tamper-resistant; the Event Grid system topic and the `StorageDataScanner` identity.
  - Learn page on code interpreter sessions (date 2026-01-30). 220 seconds for one run; 128 MB for an upload; the two roles; the audience of the token; the session identifier as sensitive information.
  - Prices that the researcher could not read are added from the Azure Retail Prices API: Defender for Storage in 1.4, dynamic sessions in 3.3. The prices of Document Intelligence in 2.2 hold.
  - GitHub's public interface for data about repositories says: the repository of LibreChat has moved to `LibreChat-AI/LibreChat` (MIT; the old address forwards), and the license of Open WebUI is not a standard one.

## Takeaways

1. A photo is cheap for the model. With Haiku 5.5, one 1000x1000 image is about 1,296 visual tokens, about $0.00013 at $0.10 per million input tokens (my calculation from the vendor's formula). The cost is not the problem. The problem is everything around the image: storage, history, scanning, privacy.
2. Whether an image reaches the model through Copilot SDK 2.0.1 with the project's own key is not known. The SDK takes a blob (base64) or a file path, but the size limit and the provider path are inside the runtime. This is the first thing to try.
3. Do not make the browser send the image inside the chat message as a long-lived design. Use a separate upload endpoint that stores the file (Blob Storage), returns an id, and lets the chat message carry the id. The product's history today stores only text, so showing an old photo needs the product's own table and store.
4. For a file, the cheapest first step is: convert on the server to text, then give the text to the model. MarkItDown (MIT) is simple but weak on PDF tables and scans in the one benchmark I found (vendor-adjacent). Docling (MIT) is better there. Azure Document Intelligence costs about $1.50 per 1,000 pages for plain reading (Retail API, 2026-12-07).
5. Claude itself reads PDFs: up to 600 pages (100 when the context window is under 1M tokens) and 128 MB per request. Each page costs text tokens (1,500 to 3,000) plus image tokens (up to 1,568). A 100-page PDF is then over 100,000 tokens, and Haiku 5.5 charges 5 times more for a request whose prompt is above that line (for the whole request: see the main agent's note in 1.1).
   - Added by the main agent on 2026-12-07, which opened the models overview of Anthropic (https://platform.claude.com/docs/en/about-claude/models/overview , no date shown): Claude Haiku 5.5 has a context window of 1M tokens and a maximum output of 128K tokens, and the page lists its price as "From $0.10" for input, which fits the two price levels. So the limit of 600 pages applies to it, and a PDF of 100 pages (about 310,000 to 460,000 tokens by the figures above) fits into one request. By the same figures, a PDF crosses the line of 100,000 tokens at 22 to 33 pages, depending on the tokens of each page (a calculation).
6. For "the agent writes a document", there are four patterns with very different cost. The cheapest for this product is the answer as Markdown with a download, or a tool where the backend builds the file from structured content (no model-written code runs). A sandbox (Azure Container Apps dynamic sessions) is the next step, and it adds a pool, a role, and a price per session-hour.
7. The SDK's file tools, and the SDK's working folder, are on the server. They never see the user's own disk. The user's disk is reached only by the user's browser (picker, drag and drop, folder upload), or by software on the user's machine (a desktop app or a local helper).
8. The File System Access API (read and write back) works in Chrome, Edge and Opera on desktop. It does not work in Safari, Firefox, or Chrome on Android (caniuse snapshot, no date). So it can be an extra for some users, never the base.
9. The largest request body that Container Apps ingress allows is not stated on the pages I read. The request timeout is 240 seconds. So large uploads should go straight to Blob Storage with a short-lived SAS link (an inference), not through the backend.
10. Almost everything new in an organization here is small: a Blob container with a delete rule, Defender for Storage malware scanning (per GB), and perhaps a Document Intelligence resource. Items with real wait: an Entra app registration with Graph permissions (for OneDrive and SharePoint files), and a dynamic sessions pool.

## 1. A user sends a photo

### 1.1 The model side: Anthropic Messages API

All from the vision page of Anthropic: https://platform.claude.com/docs/en/build-with-claude/vision (no date; READ; VENDOR CLAIM).

| Point | What the page says |
|---|---|
| Forms | Bytes in the request (base64), a URL (`url` source), or a file uploaded before (`file_id`, Files API). |
| Formats | JPEG, PNG, GIF, WebP. Animation is not supported; only the first frame is used. |
| Size per image | 10 MB (base64-encoded) on the Claude API; 5 MB on Amazon Bedrock. |
| Number | 600 images per request (100 for models with a 200k-token window); 20 per turn on claude.ai. Above 20 images in one request, a stricter dimension limit applies; keeping each side under 3,000 px avoids it. |
| Size of the whole request | 128 MB on the Claude API for Messages (API overview page, no date, READ). Bedrock 20 MB. Microsoft Foundry 32 MB for Messages. |
| Dimensions | At most 8000 x 8000 px per image. |
| Token count | Each 28 x 28 pixel patch is one visual token. Cost is ceil(width/28) x ceil(height/28). |
| Limit by model | "High-resolution" tier for Claude 4.7 and later: long edge 2,576 px, at most 4,784 tokens. "Standard" tier for the rest: 1,568 px, 1,568 tokens. Larger images are shrunk first. |
| Compression advice | Heavy JPEG compression "can make text difficult to read". Resize before upload to save latency. |
| Limits named | The model may hallucinate or err on low-quality, rotated or very small (under 200 px) images; counts are approximate; it cannot tell if an image is AI-made; it will not name people. |

- Haiku 5.5 supports "text and images to text" (Haiku 5.5 page, released 2026-10-07, READ). Which tier it uses is not written on the pages I read. "Claude 4.7 and later" most likely includes it (INFERENCE). Haiku 5.5 also uses the newer tokenizer (about 30% more tokens for the same text).
- Price of Haiku 5.5: $0.10 per million input tokens for prompts up to 100,000 tokens, $0.50 above; output $0.50 or $2.50; cache read $0.01 or $0.05 (pricing page, no date, READ).
- Added by the main agent on 2026-12-07, from the same pricing page, section "Long context pricing" (READ). The prompt length of a request counts all of its input tokens, with cache reads and cache writes. A request whose prompt is over 100,000 tokens pays the higher prices for the whole request, also for the part that is a cache hit. Each request is priced on its own. So a long conversation, a large file or many images can move a request to prices five times higher. The page says that the other models from Claude 4.6 on have one price for the whole window.
- One image costs, by my calculation (INFERENCE from the formula and the price):

| Image | Visual tokens | Cost of one image at $0.10 per million | Per 1,000 images |
|---|---|---|---|
| 1000 x 1000 | 1,296 | $0.00013 | $0.13 |
| 1920 x 1080 (high tier, not resized) | 2,691 | $0.00027 | $0.27 |
| 4K, shrunk to the tier limit | 4,784 | $0.00048 | $0.48 |

- An image stays in the conversation, so it is sent again on each later turn. With prompt caching the repeat costs the cache-read price ($0.01 per million for Haiku 5.5). Whether the SDK runtime sets the cache markers for the project's key is "not found" in the SDK notes. (INFERENCE.)
- How well a model reads text in a photo, a screenshot or a chart. I found no independent measurement that compares Claude with other models on photos, dense text and tables. What I found: (a) the vendor's own limits above; (b) a 2026 comparison blog that says small specialist OCR models beat general vision models on OmniDocBench v1.6, and a model paper whose authors sell the specialist model and say theirs has fewer hallucinations (SNIPPET only, vendor-made, so weak). Conclusion: the one honest limit I can give is the vendor's. Reading text in a good, straight, large photo is usually fine; blurred, small, rotated or dense photos can give wrong text without a warning. Test on the owner's own photos.

### 1.2 Through Copilot SDK 2.0.1

From the SDK notes, section 7 (seen in the source of 2.0.1, not tried):

- `session.send(prompt, attachments=[...])`. A `FileAttachment` has a path on the machine of the runtime. A `BlobAttachment` has base64 data and a MIME type.
- The size limit is inside the runtime and not in the Python source. Stored events can say `too_large`, `asset_unavailable` or `unsupported_format` as the reason an attachment was left out.
- The model's capability (vision, largest image, number of images, media types) is held by the runtime. For a "bring your own key" model the application may have to declare it with `inference.capabilities`. Whether Haiku 5.5 on the Anthropic route is known to the runtime: not found.
- Later releases (v2.0.2, v2.0.5, v2.0.8) fixed or changed blob and PDF attachments several times (main branch / release notes only). So treat the 2.0.1 behavior as unknown.
- A blob needs no disk. A path needs the file to exist on the container's disk (and the runtime's reading of it in the mode "empty" is not known).
- Whether an image reaches the Anthropic provider with the project's key: **not tried**. This is the first test. Test: send one small PNG as a blob, look at `assistant.usage` input tokens, and look for `omitted_reason` in the stored `user.message` event.
- If the SDK path fails: the fallback is a custom tool that returns the image as `ToolBinaryResult` (base64, MIME type; SDK notes section 1). Whether the Anthropic provider shows it to the model: not found. Or call the Anthropic API directly for the image, outside the SDK (a design change, not recommended without a test).

### 1.3 The path in a web chat

| Step | Options | Notes |
|---|---|---|
| Pick | `<input type="file" accept="image/*">`; paste from the clipboard; drag and drop | The `capture` attribute (`user` or `environment`) asks a phone for the camera. MDN: it works better on mobile; on a desktop you usually get a normal picker; it is "not Baseline" (READ, MDN, no date). Without `capture`, a phone usually offers camera or library. |
| Make it smaller in the browser | Draw to a canvas, export JPEG or WebP | LibreChat does this by default: `clientImageResize` with `maxWidth` 1900, `maxHeight` 1900, `quality` 0.92 (LibreChat docs, no date, READ; open-source precedent). Redrawing to a canvas also drops EXIF data (SNIPPET, tool vendors, ONE ACCOUNT), but may lose the orientation and color profile (not verified). Anthropic's own advice is to resize before upload and to avoid heavy compression for text. |
| Send | (a) bytes inside the chat request (base64 in JSON); (b) a separate upload endpoint that returns an id, then the chat message carries the id; (c) direct upload to Blob Storage with a short-lived SAS link | (a) is simplest and breaks at the entrance limit (not stated; timeout 240 s), grows 33% by base64, and sits in every retry. (b) is the usual shape: Open WebUI and LibreChat both upload first, then chat (README and docs, READ). (c) is for big files. SAS link and direct upload to Blob are my inference, not read in this research. |
| Keep it | The SDK stores only its own events. Open question: whether blob bytes are kept in the session files (the stored form has `AttachmentBlob` with `data`, `asset_id`: SDK notes section 7). The product's history function reads text only. | The product needs its own store (Blob container) and a table that ties an upload to a conversation, a user and a message. The history endpoint then returns a link that the backend checks per user. (INFERENCE.) |
| Show later | Backend streams the image from Blob with a user check, or returns a short-lived SAS link | A public link to a photo is a leak; the earlier knowledge report (section 5.7) already says that images in answers must come from allowed addresses only. |

What the contract of the API and the stream would need (INFERENCE):

- A new endpoint, for example "upload a file", returning an id, a name, a MIME type and a size.
- The chat request gets a list of attachment ids. The history response gets, for each user message, a list of attachments (id, name, type, link).
- The stream does not need a new event for an upload. A new event is needed only if the product wants to show "reading the file..." (a new piece in the project's message format).
- Limits to enforce on the server, not only in the page: number of files per message, bytes per file, total bytes per conversation and per user, allowed MIME types by content (not only by name), image pixel size, and a rate limit. Reference points: Claude.ai allows 20 files per chat and 500 MB per chat file (Anthropic help, no date, READ); ChatGPT allows 20 MB per image, 25 GB per user and 100 GB per organization (OpenAI help, no absolute date, READ).
- A database table (SQL Server reader view): `attachments(id, conversation_id, user_id, message_id, blob_name, mime_type, byte_size, sha256, scan_state, created_at, deleted_at)`. This is my inference.

### 1.4 Safety and privacy

- **Malware scanning.** Microsoft Defender for Storage has malware scanning with two modes: on upload, and on demand (Learn page, updated 2026-12-05, READ, VENDOR CLAIM).
  - Scans blobs up to 50 GB; scan result goes into blob index tags, a Defender for Cloud alert, and optionally Event Grid and Log Analytics. Index tags "aren't tamper-resistant", so do not use them as the only control.
  - **On-upload scanning is not supported for Azure Files.** It works for Blob. The product's session files are on an Azure Files share. So upload landing should be Blob.
  - Price: "per GB scanned". $0.15 per GB is in the Microsoft announcement shown in a search summary (SNIPPET, older, 2023). The page says the default cap is 10,000 GB per storage account per month. The per-account fee is "not read".
  - Added by the main agent on 2026-12-07, from the Azure Retail Prices API, region East US. Malware scanning: 0.15 dollars for each GB scanned (meter "Malware Scanning Data Ingested"). This agrees with the older summary. The plan of Defender for Storage itself: 0.0134 dollars an hour for each storage account (about 9.80 dollars a month at 730 hours; my arithmetic), and 0.1492 dollars for each million transactions (the answer does not say above which amount this starts). A trial meter at 0 exists.
  - Added by the main agent on 2026-12-07, from the same Learn page (READ). Three more limits that matter for a design: scan results cannot be delivered to an Event Grid topic that has no public network access; a file that is uploaded in fragments may not be detected; a scan of a large or complex blob can run 30 minutes to 3 hours before it is marked as timed out. The page names the role of the scanner in two ways: "Storage Blob Data Owner" in one section and "Defender for Storage Data Scanner" in another.
  - Scan time varies; the page says the application must "account for possible variations in scan times". A design that reads a file before the scan ends must decide what to do (wait, or refuse). Chunked uploads can be missed. Scanning needs the Defender plan on the subscription, which is a security-team decision (INFERENCE).
  - It deploys an Event Grid system topic and a `StorageDataScanner` identity that gets "Storage Blob Data Owner" on the account (page).
- **Content checks.** Not researched in depth. Anthropic's usage policy applies to the images (the vision page: Claude "does not process inappropriate or explicit images"). Azure AI Content Safety for images was not read. "Not found."
- **Prompt injection through an image or a file.** Text hidden in an image or a PDF can steer the model. A March 2026 note of the Cloud Security Alliance says the main risk in assistants that take uploaded images is direct injection by a crafted image, and that agents which fetch images from untrusted sources are at higher risk (SNIPPET, two arXiv preprints of March 2026 (2603.03637 and 2603.29418)). The earlier knowledge report (section 5.7) already names EchoLeak (images as a way out). The honest protection is: the model gets no tool that writes or sends, images in answers come from allowed addresses only, and uploaded content is treated as data. (INFERENCE.)
- **Personal data in a photo.** Faces, screens, documents, names. The model provider receives the photo. The Files API keeps a file until deleted and is not eligible for zero data retention (Anthropic Files API page, READ). Inline images in a Messages request are covered by the normal API retention rules; I did not read that page. Whether the organization allows photos to go to an external provider is a question for the privacy and security teams (INFERENCE).
- **EXIF data.** A photo file can carry the place (GPS), the time and the device. Options: strip in the browser (canvas redraw), or on the server (re-encode with an image library). The sources I saw are tool vendors and personal blogs (ONE ACCOUNT, SNIPPET). I found no independent test of how complete the stripping is. The server-side re-encode also gives one more benefit: a file that is not a real image fails to decode. (INFERENCE.)

### 1.5 How open-source chat platforms do it

| Platform | License and date | Where files go | Limits | Evidence |
|---|---|---|---|---|
| LibreChat | MIT; README shows v0.8.9, no date (READ) | README names S3 with CloudFront for media links. Other strategies (local, Firebase, Azure Blob) are in its docs; I did not read that page. | `fileConfig`: per endpoint `fileLimit`, `fileSizeLimit` (MB), `totalSizeLimit`, `supportedMimeTypes`; `clientImageResize` (1900 px, 0.92); `serverFileSizeLimit` (global); OCR for images, PDFs and Office files by default (docs, READ). Defaults "vary by endpoint". | VENDOR CLAIM (docs) |
| Open WebUI | "Open WebUI License": not a standard license; "requires preserving the Open WebUI branding" (repo page, READ; the license files were not opened); about 160,000 stars | On Azure it can use Blob Storage: `STORAGE_PROVIDER=azure`, `AZURE_STORAGE_ENDPOINT`, container name; key or managed identity; the slim image has no Azure Blob client (Open WebUI doc on Azure Container Apps, no date, READ). Uses PostgreSQL with pgvector; says the container disk is temporary; Tika as extraction engine in its example; notes a 240-second ingress timeout. | The names of its file-size and file-count settings: not read (page too large for my tool). | VENDOR CLAIM |

- Both resize or compress images before sending, and both make uploads a separate step. Neither source says how they scan for malware: not found.

## 2. A user sends a file

### 2.1 The ways

| Way | How it works | Good for | Weak at | Cost and limits |
|---|---|---|---|---|
| A. Whole text into the conversation | Backend extracts text, puts it in the message | Short text, CSV, Markdown | Large files fill the context window; PDF layout lost | Tokens at the input price. A text file in a `document` block: plain text only; `.docx` and `.xlsx` are not accepted by the document block, convert them first (Anthropic Files API page, READ). |
| B. The model reads the PDF itself | `document` block, base64 or `file_id` | Scans, charts, tables as pictures | Dense pages; cost | 600 pages (100 if the window is under 1M tokens), 128 MB per request; text 1,500 to 3,000 tokens per page plus up to 1,568 image tokens per page; "no additional PDF fees" (PDF page, READ, VENDOR CLAIM). Standard PDFs only (no password). |
| C. Convert to Markdown first, then give text | MarkItDown, Docling or Document Intelligence | Office files; searchable text; cheaper tokens | Tables, scans, slides depend on the tool | See 2.2. |
| D. Search over the files of one conversation | Chunk, embed, retrieve | Many large files | Needs an embedding model and an index (round 1) | Round 1 covers it. |
| E. Code analyses a data file | Upload to a sandbox; model writes code | Excel, CSV with many rows | Needs a sandbox | See 3.3. |

- Through the SDK in 2.0.1, way B is a blob attachment with a PDF MIME type. The stored event has `supported_native_document_mime_types`, so the runtime seems to decide between native and fallback. Rule: not found. PDF blob attachments were fixed in v2.0.8 (release notes only). **Not tried.**
- Way C needs no SDK feature: the backend converts and sends text. This is the way that the SDK 2.0.1 path cannot break (INFERENCE).
- A Claude `.docx` with images: Anthropic says convert it to PDF first to get image parsing (Files API page, READ).

### 2.2 Converters

| Tool | License | What it does | Reported quality | Evidence |
|---|---|---|---|---|
| MarkItDown (Microsoft) | MIT (repo page, READ); latest release not visible | PDF, PowerPoint, Word, Excel, images, audio, HTML, CSV, JSON, ZIP, EPUB. Optional Azure Document Intelligence mode (`az-doc-intel`), then add-ons cost extra. | Its own page: output is "designed for text analysis pipelines, not high-fidelity human reading". It runs with the process's privileges: "Sanitize your inputs in untrusted environments"; it enforces some resource limits but you must set process limits. The OCR plug-in "silently skips OCR" without an LLM client. In an OpenDataLoader benchmark (run by a PDF-tool maker) it scored 0.589 overall against Docling 0.882 (SNIPPET; vendor-made). One small test found a broken table and an empty result on a scanned PDF (SNIPPET, ONE ACCOUNT). No benchmark on PowerPoint found. | VENDOR CLAIM, SNIPPET |
| Docling (IBM, open source) | MIT for the code; models have their own licenses (repo page, READ) | PDF, DOCX, PPTX, XLSX, HTML, images, more; layout, reading order, tables; OCR for scans; export to Markdown; runs locally; has an API server and an MCP server. | Better than MarkItDown in the same benchmark (0.882) and in the small test above (SNIPPET). Needs model downloads; RAM and GPU needs: not stated. | VENDOR CLAIM, SNIPPET |
| Azure Document Intelligence (now "Azure Document Intelligence in Foundry Tools", v4.0, generally available) | Paid service | OCR, layout, tables, Markdown output (not read in detail), prebuilt models | Not measured by me. | Price below |

- Document Intelligence prices, East US, Retail Prices API, queried 2026-12-07 (READ, VENDOR price): "Read" pages $1.50 per 1,000 pages for the first tier and $0.60 above it (two rows with tier minimums 0 and 1,000 units; my reading. The main agent reads one unit as 1,000 pages, so the lower price starts after 1,000,000 pages); "Pre-built" pages $10 per 1,000; batch layout pages $10 per 1,000; a Free tier exists with transactions at $0 (limits not read). The earlier report gave $1.50 to $10 per 1,000 pages (Chinese knowledge report, 6.2). This matches.
- Quality for slides: both MarkItDown and Docling take PPTX. I found no measured result. Slides with diagrams lose the picture in text conversion. For such files way B (convert the deck to PDF and let Claude look at pages) may be better. (INFERENCE.)

### 2.3 How ChatGPT and Claude treat a large file, and the limits that products set

| Product | Limits | Source |
|---|---|---|
| ChatGPT | 512 MB per document; 2 million tokens per text file (not spreadsheets); about 50 MB for spreadsheets and CSV; 20 MB per image; 80 uploads per 3 hours (paid); 3 per day (free); 25 GB per user and 100 GB per organization; projects 5, 25 or 40 files by plan; GPT knowledge 20 files. The page does not say how large documents are retrieved or cut. PDFs in a chat can be read with charts and diagrams; files kept as project or GPT knowledge "may not automatically include embedded images". | OpenAI help, "Updated 2 days ago" (no absolute date), READ, VENDOR CLAIM. Earlier snapshots in a search summary show 10 files per GPT, which differs from "20" now. |
| Claude (claude.ai) | Chat: 500 MB per file, 20 files per chat, images up to 8000 x 8000 px, PDFs up to 1,000 pages (pages 1 to 100: text and visuals; 101 to 1,000: text only). Projects: 30 MB per file; total must fit the context window; "text extraction only, except for multimodal PDFs". XLSX needs code execution. Other file types are text only. The page says to split large documents. | Anthropic help, "Updated this week", READ, VENDOR CLAIM. A second Anthropic page says 30 MB for upload and download of created files. The two pages differ (500 MB for chat uploads, 30 MB for file creation); I report both. |
| LibreChat | per endpoint limits, set by the operator | docs, READ |

## 3. The agent writes or edits a document for the user

### 3.1 Pattern A: the answer as Markdown, with copy and download

- What it needs: the frontend renders Markdown (check what exists today in `frontend/`); a "copy" button; a "download .md" button that makes a Blob in the browser. No new backend piece.
- Risks: model output is not a Word file. Copy of tables into Word is poor. Images in Markdown can load from any address (the earlier warning, section 5.7 of the knowledge report).
- Examples: this is the base of every chat product.

### 3.2 Pattern B: a side panel with one document

- ChatGPT canvas: the model was trained to choose among opening a canvas, targeted edits, and a full rewrite; targeted edits when the user selects text, otherwise it favors rewrites; a back button restores older versions (OpenAI launch post, Oct 2024, older; SNIPPET; VENDOR CLAIM). One reviewer found that the "Fix bugs" action sometimes removed working code and comments (SNIPPET, ONE ACCOUNT). The help page for canvas gave a 404 for me.
- Claude artifacts: documents, slides, designs and small tools open beside the chat; the user can ask Claude to change them or edit them directly; "Edit with Claude" on highlighted text; to try another direction, edit an earlier message; templates export to Word, PDF, PowerPoint, HTML. Starts private. Storage 100 MB per artifact; uploads 20 MB per file. For Enterprise, artifacts need "cloud code execution and file creation" to be on (Anthropic help, no date, READ, VENDOR CLAIM).
- LibreChat: Artifacts for React, HTML and Mermaid in chat; fullscreen preview (README, READ). Open WebUI artifacts: not read. Gemini Canvas: not researched.
- How an edit is sent. Two forms:

| Form | How | Cost | Risk |
|---|---|---|---|
| Whole text again | Tool `set_document(text)` | Output tokens for the full text each time; slow for long text | Model drift: it may change parts that the user did not ask to change |
| Targeted replacement | Tool `replace_in_document(old, new)` (like a text-editor tool) | Few tokens | Fails when `old` is not found or appears twice; needs a good error message to the model |

  ChatGPT trains the model to pick between them (above). For a small model like Haiku 5.5, whole-text rewrite is simpler to get right for short documents; targeted replacement saves cost on long ones. (INFERENCE; no measurement found.)
- User edits too: the document must be a first-class object in the product's database (`documents`, `document_versions`), with a version number, so the model's edit and the user's edit do not overwrite each other (use a version check; the Graph API has an etag for the same reason). (INFERENCE.)
- What the SDK's `canvas` is (SDK notes section 10, seen in 2.0.1, experimental): the model can open a canvas declared by the application and call its actions. The application supplies the handler, a web page at a URL, and the storage. The SDK stores no document. Canvas ids changed in v2.0.7 (release notes only). It is a way for the model to drive a panel, not a document editor. If the product wants a side panel, the cheaper way is its own tools (`set_document`, `replace_in_document`) and its own panel, without `canvas`. (INFERENCE.)
- Needs in the product: tools (SDK notes section 1 gives the changes: an allowlist, permission handling, results kept small), a panel in the frontend, a stream piece for "document changed" (a new message type in the product's format), two tables, and a size limit for a document.

### 3.3 Pattern C: the model writes code that makes a real file, in a sandbox

- Claude's own: Agent Skills for `pptx`, `xlsx`, `docx`, `pdf`, run in the code execution tool's container. On the Claude API the skills run with no network and no package install. Files made by the tool are downloaded through the Files API (Anthropic Skills page and Files API page, READ). Code execution: free when used with web search or web fetch; otherwise 1,550 free hours per month per organization, then $0.05 per hour per container, minimum 5 minutes (pricing page, READ). Skills are not eligible for zero data retention. On Microsoft Foundry only "hosted on Anthropic" deployments support skills and `file_id` document sources. **Whether the Copilot SDK in BYOK mode can pass this server tool: not found.** Probably not without changing how the product calls the model (INFERENCE).
- claude.ai: file creation in a sandbox; security warnings in the help page: hidden instructions in files or websites can make Claude run untrusted code or send data out; MCP connections can talk over the network whatever the egress setting; Enterprise has network egress off by default (Anthropic help, no date, READ, VENDOR CLAIM). Admin choices: off, package managers only, plus chosen domains, all domains.
- ChatGPT data analysis: a similar sandbox; not read in detail in this research.
- **On Azure: dynamic sessions in Azure Container Apps** (Learn, ms.date 2026-03-31 and 2026-01-30; READ; VENDOR CLAIM):
  - Code interpreter pool: built-in Python (NumPy, pandas, scikit-learn are installed); Hyper-V isolation between sessions; "designed to run untrusted code"; each run at most 220 seconds; upload limit 128 MB (HTTP 413 above); files in `/mnt/data`; REST calls with `api-version=2025-10-02-preview` (the examples use a preview API version; the page does not say "preview" for the feature, so its status is not clear).
  - Session identifier: a string you choose, for example the conversation id. "The session identifier is sensitive information"; the application must make sure each user reaches only their own sessions.
  - Identity: a Microsoft Entra token for an identity with the roles "Azure ContainerApps Session Executor" and "Contributor" on the pool; the token audience is `https://dynamicsessions.io`.
  - Cost: code interpreter sessions are billed from allocation to release "in increments of one hour" (billing page, updated 2026-03-25). The price per hour: not read (the Retail API returned nothing for my filter). Added by the main agent on 2026-12-07, Azure Retail Prices API, East US: 0.03 dollars for one session-hour (meter "Dynamic Sessions"). Custom container pools run on dedicated E16 nodes and cost more.
  - Network: the page says "optional network controls". The Foundry page says its sandbox "can't make outbound network requests". Whether a plain code interpreter pool has egress by default: not found.
  - No logs in Log Analytics for code interpreter sessions; metrics are in response headers (page).
  - Regions: a long list in the Americas, Europe and Asia, including East US and East US 2 (page). Quota: a limit on session pools per subscription and region (quota page, 2026-10-09).
  - Libraries: LangChain, LlamaIndex and Semantic Kernel have plug-ins. For the Copilot SDK the product would write a tool that calls the REST API.
- **Foundry Agent Service code interpreter** (Learn, updated 2026-12-06): runs in the same dynamic sessions technology, in the region of the Foundry project; extra charges beyond tokens ("see the pricing page", not read); a session lasts one hour with a 30-minute idle timeout; the examples use `gpt-5-mini`; **containers are not isolated per user or agent inside a project**: "a caller who can use Code Interpreter in the project and references an active container can access its files and state". File types include docx, pptx, xlsx, pdf, csv, images. Whether Claude models can drive it: not found. It is made for Foundry agents; this product's tool loop is in the SDK runtime, so using it means calling its API from a tool, the same as for dynamic sessions.
- Options without a sandbox (INFERENCE): a tool such as `create_docx(title, sections[])` where the backend turns structured content into a file with a library. No model-written code runs. The file is stored and downloaded. Limits: no free-form layout; each new kind of document needs code. This is the lowest-risk first step.
- Risks of a sandbox: prompt injection can make the model run harmful code (contained by isolation, but data in the session can still leak if there is network); cost per session-hour; leftover files; a session id that leaks gives access.

### 3.4 Pattern D: edit a document where it lives

- Microsoft Graph, files in OneDrive and SharePoint (READ, VENDOR CLAIM):
  - Simple upload (`PUT .../content`) works up to 250 MB; larger files use an upload session (Graph page, updated 2026-08-11). Replacing a file protected by a sensitivity label is "not supported with app-only authentication". Use delegated permissions.
  - Delegated `Files.Read`, `Files.ReadWrite`, and also the `.All` forms: admin consent "No" in the table; application permissions `Files.Read.All` and `Files.ReadWrite.All`: "Yes" (OneDrive permissions page, updated 2026-05-14). But whether a user may consent in a given organization is the organization's setting (Entra consent page, updated 2026-02-19): user consent can be turned off, limited to low-impact permissions of verified publishers, or open; there is also an admin consent workflow. So a "no admin consent needed" in the table can still end in an admin approval in practice. (INFERENCE.)
  - `Sites.Selected` and `Files.SelectedOperations.Selected`: named in the brief; I could not read their entries. Not verified.
  - A model that edits a file that a user also has open can overwrite their changes. Use the etag or a version check. Not read in the pages I opened; INFERENCE.
- Office add-ins: web pages shown in a task pane in Word, Excel, PowerPoint on the web, Windows, Mac and iPad; the Office.js API reads and changes document content; admins deploy centrally; a unified manifest; "custom Copilot agents that read and write documents open in Office (preview)" (Office Add-ins overview, updated 2026-09-18, READ). Needs the add-in's web app to be hosted (for example on Container Apps), an admin to deploy it, and its own sign-in. A big step for a first product.
- Copilot in Word as a comparison: not read in this research. Not found.

## 4. Files on the user's own computer

### 4.1 What the SDK's file tools mean

- The runtime runs inside the backend process, in the container. Its built-in file tools, and the `working_directory` of a session, act on the container's disk. They never see the user's computer. A message attachment `FileAttachment.path` is a path "on the machine of the runtime" (SDK notes section 7). So a user path like `C:\Users\...` means nothing to the server.
- In the mode "empty" no built-in file tool is offered anyway (SDK notes section 9).
- Design in which each conversation has its own working folder on the server (INFERENCE from SDK notes section 11):
  - The product creates `<root>/<conversation id>/uploads` and `<root>/<conversation id>/outputs`.
  - `create_session` and `resume_session` both get `working_directory=<that folder>`. The product's own tools check that every path stays inside it (the SDK notes say the SDK has no "only this folder" option for built-in tools).
  - Upload: the browser sends the file to the upload endpoint; the backend writes to Blob, the scan runs, then the file is copied into `uploads` (or read from Blob by the tool on demand, which avoids copies).
  - Results: a tool writes into `outputs`; the backend lists and serves it through a download endpoint with the user check. Files are deleted with the conversation or after N days.
  - Where the folder lives: the container's disk is lost at restart; the Azure Files share survives (the product already mounts one for session files). On-upload scanning does not work for Azure Files; on-demand scanning is listed as available for "existing blobs and files" (Defender page). A scan before the copy, at the Blob step, avoids the problem.
  - With one replica and an Azure Files share this works. With more replicas, a shared share is needed anyway (earlier report, section 5.9).

### 4.2 What a web page can do

| Ability | Browsers | Notes |
|---|---|---|
| File picker, drag and drop | All | The user chooses; the page gets only those files. |
| Upload a folder | All major browsers (`webkitdirectory`) | Not read in this research; from my own knowledge (INFERENCE). |
| File System Access API (`showOpenFilePicker`, `showDirectoryPicker`, `showSaveFilePicker`; write back with `createWritable`) | Chrome 105 and later, Edge 105 and later, Opera 91 and later (desktop); **not** Safari, Firefox, Chrome on Android, Safari on iOS; global use about 30% (caniuse, no date, READ) | MDN (READ, last modified 2026-09-11): "limited availability", marked experimental; HTTPS only; needs a user click; mode `read` by default or `readwrite`; the browser can refuse a folder it thinks "too sensitive or dangerous"; the wording of the permission prompt and how long permission lasts: not stated on the pages I read. |
| Origin private file system | Part of the same API | A private area of the site, invisible to the user. Not a way to reach the user's files. |
| Camera | `capture` on a file input (above) | |
| What it cannot do | Read a path without the user choosing it; watch a folder in the background; run a program; read files in system folders | From the MDN pages and the rule that the user must choose. |

### 4.3 Ways around the browser

| Way | What it is | Who approves it in an organization (INFERENCE unless said) | Evidence |
|---|---|---|---|
| Desktop extension (MCPB) for Claude Desktop | A local MCP server in a `.mcpb` file; Claude Desktop has a built-in Node.js; sensitive values in the OS keychain | Admins can upload their own extension, turn on an allowlist, "Block all" (Enterprise, beta), and set device keys such as `isDesktopExtensionEnabled`, `isDesktopExtensionSignatureRequired`. The page says extensions "run on your members' computers and can use files and tools there", and "Don't rely on the allowlist alone"; it "does not guard against individuals tampering with local MCP file contents after installation". The engineering post does not describe sandboxing or a runtime permission model. | Claude Desktop admin page (no date, READ); Anthropic engineering post, 2025-06-26 (READ); VENDOR CLAIM |
| ChatGPT desktop app, "Work with Apps" on macOS | The app reads content of some other apps through the macOS Accessibility API; admins can switch it off | Enterprise admin toggle | OpenAI help, SNIPPET only |
| Agent programs on the user's machine (for example coding agents in a terminal) | The program has the user's file rights | Software approval; endpoint security | Not researched here; Claude Skills page says Claude Code skills have "the same network access as any other program on the user's computer" (READ) |
| A small local helper that the web page talks to over `localhost` | The page sends a request to a program on the user's machine | Software approval; the program must be installed and signed; browsers limit calls from a public page to `localhost` | Not researched. INFERENCE. |
| A browser extension | Extension reads files or page content | Browser policy; extension store or private distribution | Not researched. Not found. |

- For an internal product on a server, none of these is a first step. They matter if users ask to "let the agent work in my folder". The cost is software on every computer, plus a new class of risk (the agent acts with the user's file rights).

### 4.4 Folders synchronized to the cloud: OneDrive and SharePoint

- If the files are in OneDrive or SharePoint, the server can reach them through Microsoft Graph with the user's own permission (delegated). The app needs an Entra app registration, the delegated Graph permissions, and the user's sign-in to give a token to the backend. This is the same registration as single sign-on (Azure deployment report, section 5.11 and 6.2: "Entra app registration", "admin consent" rows), with extra permissions.
- The user's own permission is passed on: the app sees only what the user can see. That is a strong point against copying files into one shared store. The cost is a token for each user, kept and renewed by the backend (a new place for secrets and a refresh cycle: INFERENCE).
- Size and speed: Graph simple upload is limited to 250 MB; larger needs an upload session.
- No read here of: Graph throttling limits, change notifications, Purview data loss prevention behavior. Not found.

### 4.5 Risks, and what organizations usually restrict

- Admin controls of Claude Desktop extensions (above) show what a vendor expects an organization to restrict: which extensions, unsigned ones, and the whole feature.
- A sandbox with network can leak data (Anthropic help, READ). The documented safe default is egress off.
- Files and the model provider: files go to an outside provider. The Files API keeps content until deletion or `expires_at` (1 hour to 90 days when set), and is not eligible for zero data retention (Anthropic Files API page, READ). Files are not scoped to a user: "any API key with access to a workspace can access any files uploaded to that workspace"; a user-supplied `file_id` would let one user read another's file. Anthropic says to keep the user-to-file mapping in your own application (READ). The product's key sits in one workspace.
- What organizations usually restrict (INFERENCE; no source): sending documents outside the tenant, personal data in photos, installing software on laptops, consent to apps that read files, public links to stored files, and storage accounts with public access. A data loss prevention review (Microsoft Purview) is a likely request for any feature that stores user documents. I did not read Purview documents. Not found.

## What others do

| Who | What they built | What they chose | What went wrong or changed | Kind of evidence | Link and date |
|---|---|---|---|---|---|
| Anthropic (claude.ai) | Chat uploads and file creation | 500 MB chat files, 20 per chat; PDFs read with visuals only to page 100; creation in a sandbox with egress settings by plan | Two help pages give different file size limits (500 MB, 30 MB); warns that hidden instructions can leak data | VENDOR CLAIM, READ | https://support.claude.com/en/articles/8241126-uploading-files-to-claude and https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude (no date) |
| Anthropic (API) | Files API with `file_id` | Workspace-scoped files, expiry 1 hour to 90 days, no download of uploaded files, 500 MB per file | Files are not tied to a user; not eligible for zero data retention | VENDOR CLAIM, READ | https://platform.claude.com/docs/en/build-with-claude/files (no date) |
| OpenAI (ChatGPT) | Uploads, projects, canvas | 512 MB, 2M tokens per text file, 50 MB spreadsheets, 20 MB images, storage caps; canvas with targeted edit or rewrite | Project and GPT file caps changed between snapshots; a reviewer saw canvas "Fix bugs" remove working code | VENDOR CLAIM (READ); one reviewer (SNIPPET) | https://help.openai.com/en/articles/8555545-file-uploads-faq (no absolute date); canvas post 2024-10 (older) |
| LibreChat | Chat platform | Upload then chat; browser resize 1900 px; per-endpoint file limits; Artifacts; code interpreter in a sandbox | Not found | VENDOR CLAIM, READ | https://github.com/danny-avila/LibreChat (MIT; v0.8.9 shown, no date; the repository has moved to https://github.com/LibreChat-AI/LibreChat and the old address forwards) |
| Open WebUI | Chat platform | Blob Storage for uploads on Azure; Tika or Docling to extract; pgvector | Its Azure guide says not to use the container disk or SQLite for durable files | VENDOR CLAIM, READ | https://docs.openwebui.com/deployment/azure-container-apps (no date); license is the "Open WebUI License" |
| Microsoft (Azure) | Dynamic sessions; Foundry code interpreter | Hyper-V isolated sessions, session id per user or conversation | In Foundry, containers are not isolated per user in a project | VENDOR CLAIM, READ | https://learn.microsoft.com/en-us/azure/container-apps/sessions-code-interpreter (2026-01-30); https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/code-interpreter (2026-12-06) |
| Microsoft MarkItDown, Docling | File to Markdown | MIT tools run in your process | MarkItDown: no sandbox, weak on PDFs in one benchmark; Docling: better but heavier | VENDOR CLAIM; benchmark by a PDF-tool maker (SNIPPET) | https://github.com/microsoft/markitdown ; https://github.com/docling-project/docling (no release date seen) |
| Anthropic Claude Desktop | Local extensions (MCPB) | Local MCP server with user's file rights; admin allowlist, block, device keys | Admin page says the allowlist alone does not control what runs and cannot stop tampering after install | VENDOR CLAIM, READ | https://claude.com/docs/connectors/custom/desktop-extensions-admin (no date); https://www.anthropic.com/engineering/desktop-extensions (2025-06-26) |

## What must be requested

"Earlier" means the section in the two earlier Chinese reports: Azure = `Azure 部署调研.md`, Knowledge = `知识库调研.md`.

| Item | What it is | Which approach needs it | When | Rough cost | Who usually approves (INFERENCE) | Cannot be changed after creation | Earlier or new |
|---|---|---|---|---|---|---|---|
| Storage account | Account that holds files | All upload paths | First build | Not read | Whoever may create storage; policy may limit public access and keys | Region; some security settings (not verified) | Earlier: Azure 6.2 (storage account row); Knowledge 6.1 |
| Blob container for uploads, private | A folder in Blob Storage, no public access | Photos, files, outputs; needed for on-upload scanning | First build of uploads | $0.0208 per GB per month (Knowledge 6.3, hot) | Same as storage | Name | Earlier: "Blob 存储容器" is under "以后" in Azure 6.2 and in Knowledge 6.3; the upload use is new |
| Role on the container for the backend identity: Storage Blob Data Contributor | Lets the app write and read blobs without a key | Uploads | First build of uploads | 0 | Someone who can assign roles | None | Earlier: role assignment right (Azure 6.2); "Storage Blob Data Reader" in Azure 6.2; the Contributor form is new |
| Lifecycle rule to delete old files | A rule that deletes blobs after N days; free; runs about once a day, may take up to 24 h to apply; cannot delete blobs in immutable containers; with soft delete, blobs go to soft-deleted state first (Learn, updated 2026-08-25) | All | First build of uploads | Free for delete | Storage owner | None | New |
| Microsoft Defender for Storage with malware scanning | Scans each uploaded blob; results as index tags, alerts, Event Grid | Photos and files from users | Before real users | Per GB scanned: 0.15 dollars (confirmed by the main agent from the Azure Retail Prices API, East US, 2026-12-07), plus about 9.80 dollars a month for each storage account; monthly cap, default 10,000 GB per account; plus Event Grid and storage reads | Security team; enabled per subscription or storage account | None | New |
| Event Grid system topic and the `StorageDataScanner` identity | Created by Defender; the scanner gets Storage Blob Data Owner on the account | Same | Same | Small | Security team | Deleting them stops scanning | New |
| A way to read scan results in the backend | Read the blob index tag, or an Event Grid subscription with a Function or webhook | Same | Same | Small | Developer; Event Grid needs permissions | None | New |
| Azure Files share for per-conversation working folders | The share already used for session files | Folder design (4.1) | First build if built | Earlier: about $0.06 per GB per month for 1 GB (Knowledge 6.1) | Same as storage | None | Earlier: Azure 6.2; Knowledge 6.1 |
| Azure AI Document Intelligence resource ("in Foundry Tools") | OCR and layout service | Way C for scans and tables | Later | Read $1.50 per 1,000 pages (first tier), pre-built and batch layout $10 per 1,000 (Retail API, 2026-12-07) | Who may create AI services; region policy | Region | Earlier: Knowledge 6.2 (optional, later); prices match |
| Role on that resource for the backend: "Cognitive Services User" or key | Lets the app call it | Same | Later | 0 | Role assignment right | None | Role name: not verified in this research |
| Outbound opening to the Document Intelligence address | Network rule | Same | Later | 0 | Network team | None | Earlier pattern: outbound allowlist (Azure 6.2) |
| Dynamic sessions pool (code interpreter) | Pool of isolated Python sandboxes | Pattern C on Azure | Later | Billed per allocated session in one-hour increments; 0.03 dollars for a session-hour (the main agent, Azure Retail Prices API, East US, 2026-12-07) | Whoever creates Container Apps resources; a quota for session pools per subscription and region (quota page) | Pool type; region (not verified) | New |
| Roles "Azure ContainerApps Session Executor" (and Contributor, as the page says) on the pool for the backend identity | Lets the app run code and move files | Same | Later | 0 | Role assignment right | None | New |
| Quota for session pools | A per-region limit | Same | Later | 0 | Azure quota system; may go to support | None | New |
| Anthropic code execution tool and Files API (if the provider route allows) | Provider-side sandbox and file store | Pattern C at the provider | Later | $0.05 per hour per container after 1,550 free hours per month; Files API operations free | Whoever approves sending files to the provider | None | New. Whether the SDK route allows it: not found |
| Entra app registration with delegated Graph permissions `Files.Read` or `Files.ReadWrite` | Lets the app act on the user's OneDrive and SharePoint files | Section 4.4, Pattern D | Later | 0 | Application administrator role to register; admin approval if the tenant restricts user consent | Supported account types (not verified) | Earlier: Entra app registration and admin consent rows (Azure 6.2, "不久之后"); the file permissions are new |
| Admin consent, or the admin consent workflow | An administrator agrees for all users | Same | Later | 0 | Tenant administrator | None | Earlier row exists; this use is new |
| Review for data loss prevention and privacy | A review of what the feature stores and sends | Any feature that stores user files | Before real users | 0 | Security and privacy teams | None | New; no source |
| Largest request body at the entrance of Container Apps | Not stated on the pages I read; timeout is 240 s | Uploads through the backend | First build | 0 | Platform team | Not known | Earlier: the 240 s timeout is in Azure 6.2 (premium ingress row); the body size is new and unknown |
| Public network access of the storage account (browser direct upload with SAS) | Browser talks straight to Blob; needs CORS settings on the account | Direct upload | Later | 0 | Network or security team | None | New. CORS and SAS: not read |
| Software approval for desktop extensions or helpers | Install on user computers | Section 4.3 | Much later, if at all | 0 | Endpoint management and security | None | New |

## What this means for this product

These are options. I do not decide for the owner.

### A. Photos

| Option | What it is | Cost | Product change |
|---|---|---|---|
| A1. Inline blob in the chat request | The browser sends base64 inside the request; the SDK gets a `BlobAttachment` | Smallest code; grows 33%; hits the entrance limit; nowhere to show it later | Backend: one field in the request model; `agent.py`: pass the attachment. API: a new field. Frontend: picker and preview. Database: none, but no history of photos |
| A2. Upload endpoint, store in Blob, chat carries ids | Same as the usual products | One new Azure resource (Blob container), a role, a lifecycle rule; an upload table | Backend: upload and download endpoints, a table, a scan step. `agent.py`: read bytes from Blob and pass a blob attachment. API: upload endpoint, `attachment_ids` in the chat request, attachments in history. Frontend: upload, preview, history. Database: one table |
| A3. A2 plus malware scan, EXIF strip, content check | A2 with safety | Defender per-GB price; more code; waits | As A2 plus a scan state and a re-encode step |

- The evidence favors A2 for anything real. A1 is fine to try whether images work at all (the first test).
- Before building any of this, test on 2.0.1 whether a blob image reaches Haiku 5.5 with the project's key.

### B. Files

| Option | Cost | Product change |
|---|---|---|
| B1. Text and Markdown only, up to a size, as text in the message | Almost none; no Office support | Backend text extraction for `.txt`, `.md`, `.csv` |
| B2. Convert on the server (MarkItDown or Docling in the backend or in a second container), send text | Python packages; Docling is heavier and needs model downloads; an untrusted-input risk for MarkItDown (runs in-process) | A conversion step in the upload endpoint; a worker or a limit on time and memory; a table for converted text |
| B3. Let Claude read PDFs as PDFs | Token cost per page; limits above | PDF as a blob attachment; test on 2.0.1 |
| B4. Document Intelligence for scans and tables | Per-page price; one more Azure resource | One more call in the conversion step |

- Order by risk, lowest first: B1, then B2 with MarkItDown or Docling, then B4 where scans matter. B3 depends on the SDK test.

### C. The agent writes a document

| Option | Cost | Product change |
|---|---|---|
| C1. Markdown answer, copy and download | Almost none | Frontend only |
| C2. Own tool that builds a file from structured content (no model-written code) | A library in the backend; each file kind needs code | One tool; outputs table; a download endpoint |
| C3. Side panel with versions | Two tools, a panel, two tables, a new stream piece | Backend, frontend, API contract, database |
| C4. Sandbox (dynamic sessions) | A pool, roles, per-hour price, a tool that calls the REST API | New Azure items; session id equal to the conversation id; isolation depends on never sharing ids |
| C5. Edit in Microsoft 365 | Entra registration, consent, Graph, token storage | Largest |

### D. Local files

- D1. Picker, drag and drop, folder upload only (the base).
- D2. Add the File System Access API for Chrome and Edge users, with a fallback for others.
- D3. OneDrive and SharePoint through Graph.
- D4. A desktop helper. Not recommended before the rest, because of the software on every machine.

## What can only be learned by trying

- Whether an image blob reaches Haiku 5.5 through SDK 2.0.1 with the project's key, and the real size limit of the runtime.
- Whether a PDF blob works on 2.0.1, and whether the model then sees the pages as images.
- What the runtime does with a file path attachment in the mode "empty".
- What a very large tool result does (an image returned from a tool is above 20,480 bytes after base64: SDK notes section 1).
- The largest request body that Container Apps ingress accepts, and where the 413 comes from (the proxy or FastAPI).
- How long Defender takes to scan a typical photo and a 20 MB PDF, and whether blob index tags are readable with the backend's role.
- Real token counts for the owner's photos and PDFs with Haiku 5.5, using the token counting endpoint of the Anthropic API.
- How Haiku 5.5 reads small text in screenshots and phone photos. No independent measure was found.
- Whether MarkItDown or Docling handles the owner's real documents (tables, slides, scans). Docling's memory need is unknown.
- Whether a dynamic sessions pool can run in the organization's chosen region and what an hour costs.
- Whether the SDK's `working_directory` has any effect when no file tool is offered.

## Not found or not verified

Most important first.

1. Whether an image or PDF reaches the Anthropic provider through Copilot SDK 2.0.1 with the project's own key, and the runtime's size limits. This is the main question of section 1 and it is not answered.
2. The largest request body that Azure Container Apps ingress allows. The ingress page gives only the 240-second request timeout. A search found no official figure.
3. The price per hour of a code interpreter session in dynamic sessions, and the per-account price of Defender for Storage. The Retail API gave empty results for my filters, or HTTP 429. The $0.15 per GB figure is from an older search summary. Settled by the main agent on 2026-12-07 from the same price interface: see its notes in 1.4 and 3.3.
4. An independent measurement of how well Claude reads text in photos, screenshots and charts. Only the vendor's limits and unrelated OCR benchmarks (vendor-made) were found.
5. Whether the provider's code execution tool and skills can be used through the Copilot SDK in BYOK mode.
6. Document Intelligence: limits per file and per page, Markdown output details, the role name, the free tier limits. The overview page was too large for my tool.
7. Content-safety checks for images (Azure AI Content Safety or similar): not read.
8. Gemini Canvas, Open WebUI artifacts, ChatGPT data analysis, Copilot in Word: not read.
9. Open WebUI's file-size and file-count settings. LibreChat's Azure Blob strategy details. Neither page could be read in full.
10. The exact wording and lifetime of the browser's permission prompt for the File System Access API; the list of folders that browsers refuse. MDN does not state them. The caniuse figures have no date.
11. The Graph permissions `Sites.Selected` and `Files.SelectedOperations.Selected`; throttling; Purview data loss prevention behavior.
12. Whether Haiku 5.5 uses the high-resolution tier of images. The pages say "Claude 4.7 and later" without naming it.
13. Agent programs on the user's machine, local helper programs, and browser extensions as ways to reach local files: no sources read.
14. The date of most help pages: they show "updated this week" or no date. The ChatGPT canvas post is from October 2024 and is older.
15. The licenses of the Open WebUI files were not opened; I read only the repository page's sentence.
