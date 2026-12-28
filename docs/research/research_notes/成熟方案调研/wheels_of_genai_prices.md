# What the wheel of genai-prices holds

Read and access date for everything: 2026-12-28 (US Eastern Time). The
computer: a Mac with an Apple chip, macOS 15, CPython 3.13. Of the packages
that this note reads, nothing was installed.

A wheel is the file in which PyPI ships a Python package. It is a zip archive.
"The list" is the list of licenses in `AGENTS.md`. "Mine" marks my own
conclusion. "Unverified" marks what I did not see myself. `data.py`,
`types.py` and other short names are files in the folder `genai_prices/` of
the wheel.

## Result in short

1. `genai-prices` 0.4.1 brings **one new package: itself**. It needs `httpx2`
   and `pydantic`, and the lock file of `evaluation/` has both. No version in
   the old lock file changes, and no package gets new files.
2. Its license is MIT, which is in the list.
3. **No part needs the owner's yes before the install.** No file of the wheel
   names terms that limit who may use it or for what, or terms that are not
   free.
4. Two kinds of content go into the next report to the owner, because the
   wheel names no terms for their source: the texts that describe models, and
   the prices, some of them "Imported from OpenRouter". An earlier read found
   that OpenRouter's terms forbid scraping and reserve rights. The wheel says
   nothing about that. See (c) 2.
5. The wheel holds 18 files, and 17 of them are readable text; one is empty.
   There is no font, picture, archive, compiled file or list of parts. So
   nothing stayed unreadable.
6. The function for a price opens no connection, and neither does the import
   of the package. Only the class `UpdatePrices` does, after a caller starts it.
7. It brings no package for telemetry (reports that a program sends about its
   own use).
8. The scanner is whole again: the same 78 versions, and the same
   130,459,870 bytes.

## The list for the owner

### (a) Terms that limit who may use a part or for what

None seen.

### (b) Terms that are not a free or open-source license

None seen.

### (c) No license named, or not clear which terms hold

For the owner's next report. The work does not stop for these. All of it is
in one file, `data.py`. The package gives the whole file under MIT, as far as
the package can give it. The list of licenses of `AGENTS.md` holds again before
any of this data goes into the repository, the image or the page.

**1. Descriptions of models.** 397 texts, 365 of them different, for 25 of the
47 providers. A text says in one to five sentences what a model is good at.

- Many read like the words of the makers, such as "Our most capable model"
  (line 18023). No file says where the texts come from.
- At least one came from OpenRouter, a company that resells access to models:
  the text for `o3` (line 19348) tells the reader to set up a key at
  `https://openrouter.ai/settings/integrations`. Four more have the rest of a
  link that was lost in a copy: "Read the launch announcement here" (14265),
  "Read more at the blog post here" (14546), "See details here" (31385) and
  "see the Phi-4 Multimodal blog post" (3880).
- So texts were copied from outside (mine). Which ones, and under which
  terms, the wheel does not say.
- Does the project touch them? The first call for a price loads the whole
  file, and the texts with it. No code of the package reads the field
  `description`, and the price does not need it.

**2. Prices and facts from pages of companies.** Prices, names of models and
sizes, for 47 providers. For each provider the field `pricing_urls` names
the pages. The wheel names no terms of these pages.

- For Anthropic, which is what the project uses, the comments point to
  Anthropic's own pages.
- Ten entries say "Imported from OpenRouter pricing": lines 9683, 13917,
  13925, 14588, 17281, 18980, 19177, 19186, 19195 and 31395. Two say that
  their earlier rates came from there (9706, 9726), and two "Seen on
  OpenRouter before OpenAI" (16882, 16888).
- Six more comments use OpenRouter in another way. Two say that Google's rates
  for Claude "match" those of "OpenRouter's Google endpoint" (7955, 8199). Two
  give its rate for a web search as support (13689, 13715). One takes the size
  of the context window from it (3791). One matches the names of models that it
  returns (33236).
- Eleven providers with a name that begins with `huggingface_` (lines 10317 to
  13577) are of the same kind. Their `pricing_urls` name
  `https://router.huggingface.co/v1/models`, the list of a go-between, and not
  the pages of the companies that run the models.
- The provider `openrouter` itself has 995 models, lines 19669 to 30801. An
  importer (a program that reads prices from a source) of the package reads
  its rates (24076).
- One entry trusts "the original source" and does not name it (8285).
- **The terms of OpenRouter**, <https://openrouter.ai/terms>. This read did not
  open them. `prices_for_token_counts.md` in this folder, a read of 2026-12-24,
  says that they "forbid scraping and reserve rights to the materials".
- **Why this is under (c)** (mine). `AGENTS.md`, line 14, says to record a part
  and to tell the owner when it is not clear which terms hold, "such as a file
  that says that its content comes from another source". This file says so.
  Line 13, to ask the owner first, is for a part that is under terms that
  limit its use or are not free. The wheel puts no such terms on the data. The
  only license that it names is MIT, and that holds as far as the package can
  give it.
- **What speaks against it.** The project knows from the earlier read that the
  source has the terms of a company. A strict reader could count them as "a
  license agreement of a company" (line 13). Whether they bind a person who
  gets the data from Pydantic is a legal question. Nothing that was read here
  answers it, and nothing says whether Pydantic had a permission.
- Does the project touch it? The rows of OpenRouter are loaded with the file.
  With `provider_id="anthropic"` they are not used for a price.

### (d) The license of a package itself is outside the list

None.

## The packages

| Package | Version | License by the package data | In the list | Wheel, bytes | Files |
|---|---|---|---|---|---|
| genai-prices | 0.4.1 | `license_expression`: MIT; `license`: empty; classifier: "OSI Approved :: MIT License" | yes | 195,695 | 18 |

What it needs, by its package data and the new lock file:

| Need | In the lock file | New? |
|---|---|---|
| `httpx2>=2.0` | 2.16.2 | no, the same version and files |
| `pydantic>=2.10` | 2.14.4 | no, the same version and files |
| `pydantic-settings>=2.11`, only for the extra `cli` | 2.16.3 | no, it was there before |
| `rich>=14.3.2`, only for the extra `cli` | 15.0.0 | no, it was there before |
| `rich-argparse>=1.8.0`, only for the extra `cli` | not there | not brought, because the extra `cli` is not asked for. With the extra it would be new |

`httpx2`, `pydantic` and what they bring were not read again, because nothing
of them changes.

## The parts of genai-prices

| Part | File | Terms | In the wheel? |
|---|---|---|---|
| The code | 10 files `.py`, without the two of data | MIT, `licenses/LICENSE`, "Copyright (c) Pydantic Services Inc. 2025 to present" | held |
| Table of prices | `data.py`, 1,820,104 bytes, 34,427 lines, made by a program | MIT as a part of the package, as far as the package can give it; the sources are under (c) 2 | held |
| Descriptions of models | `data.py`, field `description` | the same; the sources are under (c) 1 | held |
| Table of units | `data_units.py`, 12,906 bytes | MIT | held |
| Workaround for `pydantic-settings` | `_cli.py:128-138` | MIT. It points to a pull request of `pydantic-settings`, a project of the same organization on GitHub. Whether code was copied is not said | held |
| Links to pictures (badges) | `METADATA:44-49` | - | named only: the pictures are on web sites |

## The scan

ScanCode Toolkit 33.0.0 read the 18 files in 17 seconds, with no error and no
warning. It gave ten findings and no clue (a weaker kind of finding). I looked
at each in its file:

| File and lines | What the tool says | What it is |
|---|---|---|
| `licenses/LICENSE:1` and `:5-21` | MIT | right: the license of the package |
| `METADATA:9-10`, `:17` | MIT | right: the package data |
| `METADATA:10` | unknown license reference | no license: the line "License-File: LICENSE" |
| `data.py:14272` | Apache-2.0 | wrong as a license of the file: a text says that the model Mistral Large 3 is under Apache 2.0 |
| `data.py:14553`, `:14561` | Apache-2.0 | the same, for Mistral Small 3 |
| `data.py:14608` | Apache-2.0 | the same, for Mistral Small |
| `data.py:19184` | Apache-2.0 | the same, for gpt-oss-20b |

The wheel holds none of these models.

## The lists of parts

None. The wheel has no folder `sboms`, no CycloneDX or SPDX file and no JSON
file. So `jq` had nothing to read.

## The search by words

Four searches ran over all 18 files, without regard to case. The words are in
"The commands". **200 lines** came out: 13, 15, 151 and 21. I read every hit
with the words around it. Lines without a file name are in `data.py`.

First search, the words of the first search of step 3:

| Lines | What it is |
|---|---|
| 9683, 13917, 13925, 14588, 17281, 18980, 19177, 19186, 19195, 31395 | "Imported from OpenRouter pricing": see (c) 2. For 18980 the comment adds that the rates were checked with OpenAI |
| 9706, 9726 | the earlier rates came from OpenRouter |
| `LICENSE:5` | the text of the MIT license |

Second search, the further words of step 3:

| Lines | What it is |
|---|---|
| 8285 | "trusting the original source": see (c) 2 |
| `__init__.py:49`, `types.py:411`, `:413`, `:920`, `data_snapshot.py:56` | "based on" in an explanation of the code |
| 2529, 6799, 8648, 14090, 14983, 31117, 31402 | "based on" or a like word, about a model or a price |
| `LICENSE:18`, `METADATA:8` | the text of the MIT license; the name of the author |

Third search, further words for a source, such as "source", "importer",
"quoted" and a link after "from" or "see":

| Lines | What it is |
|---|---|
| the 12 lines on OpenRouter above | the same hits again |
| 388, 7059, 24076, 27346, 33236 | the comment speaks of an importer of prices |
| 27078 | the rates of OpenRouter "mirror" those of OpenAI |
| 13743, 34225 | "Prices sourced from" MiniMax and from Zhipu AI. The second are changed from yuan to dollars |
| 13934, 33991 | prices from a page of MiniMax and of Z.AI |
| 4034, 4082, 4115, 4230, 4365, 4573, 5024, 5033, 5042, 5051, 5789, 6533, 6869, 7935, 8478, 9589, 9639, 9663, 9715, 10275, 13906, 14032, 14200, 14219, 14779, 16264, 16991, 17504, 17561, 31558, 32013, 32026, 32041, 32054, 32127, 32139, 33080, 34205, 34420 | 39 comments: a price or a size "from" a page. All pages are of the company that sells the model |
| 4380, 5567, 5655, 5700, 5913, 5937, 5978, 5997, 6098, 6154, 6301, 6407, 6432, 6483, 6504, 6523, 6575, 6593, 6602, 6610, 6620, 8462, 8494, 8514, 8585, 8606, 8650, 8727, 8755, 8783, 8802, 8818, 8868, 8887, 8909, 8917, 8925, 8934, 8977, 9014, 9056, 9104, 9153, 9176, 9253, 9330, 9367, 9390, 9452, 9477, 9492, 9513, 9552, 9567, 9599, 9607, 9627, 9734, 10174, 10211, 10291, 10305, 14680, 14881, 16452, 16815, 18988, 19015, 19044, 19073, 19105, 19137, 19162, 19168, 19210, 19226, 19248, 19263, 19269, 19285, 19408, 19516, 19580, 33958, 33973, 33981 | 86 comments: "See" a page. Three point to an issue of the package itself (5567, 5655, 5700), the others to a page of the company |
| _cli.py:150, update_prices.py:74, update_prices.py:136, types.py:453 | "prices from" and "data from" in an explanation of the code |

Fourth search, words for terms and limits:

| Lines | What it is |
|---|---|
| 14272, 14553, 14561, 19184 | the license of a model, as in the scan |
| 3926, 4954, 5193, 14265 | a model is called "proprietary" |
| 3772, 31354 | topics that were "restricted" for a model. No terms |
| `LICENSE:1,3,7,8,12,18`, `METADATA:9,10,17,48`, `RECORD:17` | the license of the package |

**Links.** The wheel holds 920 addresses, 404 different ones. A few are parts
of patterns that match an address. I read the list of all sites, and every
address of GitHub, Hugging Face, OpenRouter and the Internet Archive. Beyond
the sites of the providers:

- Nine comments point to a public repository of Mistral,
  `mistralai/platform-docs-public`, for a price or a date: 14066, 14145, 14172,
  14341, 14355, 14389, 14601, 14609, 14720. The facts were taken over, and no
  code (mine).
- Four comments point to copies of price pages in the Internet Archive: 10275,
  14646, 33729, 33785.
- One text on a model names a post on X (14661).

**The texts in the data.** I also read all 365 different descriptions. Of the
635 comments on prices, 473 are different; I read those that a search
found, and not all. Twelve different passages of five words or more stand
in quotation marks in the comments (the command is below). All are short: names in a price list, or
a sentence or two of a price page (8416, 9427, 13950, 33918, 34215).

A search for text that speaks to an AI model found none.

## Fonts, archives and compiled files

None. `file` calls 17 of the 18 files text, and `py.typed` is empty. By its
names, `RECORD` lists the same 18 files.

What nobody could read: nothing. The descriptions do not say where they come
from, and no tool can close that gap.

## Three questions on genai-prices

### The table of prices

- It is `data.py`: 1,820,104 bytes, code in Python and no JSON. Its first line
  says that it is made by `make package-data` and not to be edited.
- It has 47 providers, each with `pricing_urls`. For `anthropic` (lines 11 to
  1033) that is `https://www.anthropic.com/pricing#api`.
- The entries of the four models of the project give Anthropic's own pages in
  their comments: `claude-fable-5-2` (258), `claude-haiku-5-5` (341),
  `claude-opus-5-6` (752) and `claude-sonnet-5-6` (1004).
- **Terms of the data:** no file names terms of their own for it. So the MIT
  license of the package holds for the file, as far as the package can give it.
- The package warns that "these prices will not be 100% accurate"
  (`METADATA:74`).

### Connections

| When | Opens one? | Where it shows |
|---|---|---|
| At import | **no** | `__init__.py:3-11` loads `update_prices.py`, which loads `httpx2` (line 13) and makes an object that waits (line 304). Nothing is started |
| At `calc_price` | **no** | `__init__.py:62` calls `data_snapshot.py:19-32`, which takes the table inside the package |
| After `UpdatePrices().start()`, or `with UpdatePrices()` | **yes**, at once and then every hour | `update_prices.py:84-98` starts a thread (214-220); the thread calls `fetch`, and line 153 is `httpx2.get(...)`. The address is in line 25: `https://genai-prices.pydantic.dev/v1/prices` |
| At the command `genai-prices calc -u` | yes | `_cli.py:325-327`. It needs the extra `cli` |

`update_prices.py:153` is the only place in the 12 Python files that opens a
connection. A search for `httpx`, `socket`, `urllib`, `requests`, `aiohttp`
and `subprocess`, and the list of all imports, show no other. `urlsplit` in
`data_snapshot.py:8` only takes an address apart.

So step 4 works with no connection, as long as nobody starts `UpdatePrices`.
One thing to know: the updater holds for the whole process. If another library
in the same process starts it, `calc_price` uses the fetched prices
(`data_snapshot.py:19-22`). The result shows it: `auto_update_timestamp` is
then not empty (`data_snapshot.py:76`). `METADATA:304-305` names Logfire and
Pydantic AI as libraries that update prices in this way. `logfire` is not in
the lock file of `evaluation/`. Fetched prices also stay in use after `stop()`
(`update_prices.py:120`, `METADATA:311`). `set_custom_snapshot(None)` brings
the prices of the package back (`METADATA:318`).

I read the code and ran nothing. The trial of 2026-12-24 in
`prices_for_token_counts.md` ran it and saw no try to connect. I did not
read what `httpx2` does at import.

### Telemetry

It brings none. The package data names no such package, and no code imports
one. `logfire` appears only in a link and a sentence of `METADATA` (49, 304).
`opentelemetry-api` is in the lock file already, through `anthropic` and
`fastapi`, and `genai-prices` does not use it. When the updater runs, it sends
its name and version, and Pydantic logs them (`METADATA:265`).

## What was fetched

From PyPI, for the read:

| Wheel | Bytes | SHA-256 |
|---|---|---|
| `genai_prices-0.4.1-py3-none-any.whl` | 195,695 | `7112e1cb12460a1ad002e1f72f077fe574663310878b9ad347f0e5862cd10bf4` |

Size and hash are those of the lock file and of the package data. Also fetched:
the package data of `genai-prices` 0.4.1, and what `uv` reads from PyPI to
make a list or a lock file.

**Linux:** the wheel is for any platform. So Linux with x86-64 gets this same
file, and task 9 has no other wheel of `genai-prices` to read.

For the scanner: the 78 wheels below. Both scans ran with every connection
refused.

## The scanner, made again on 2026-12-28

**Why.** The computer restarted on 2026-12-27, and the scratch folder with the
tool was cleared. `docs/status.md` says what to do then: pin the 78 versions of
the table in `scancode_trial.md`, because the commands alone may give newer ones.

**Result.** The compiled list has exactly the 78 names and versions. The wheels
are 130,459,870 bytes together, the number of the first trial. The first note
kept no hashes of single files, so that number is the comparison. `pip`
checked each file against the hash that PyPI gives. The environment was made
from the wheels, with no download, and holds the 78 versions. `libmagic` 5.48
was on the computer.

**The sandbox.** Before the first scan, a test under the profile tried an
outside address, an address of this computer and a write outside the folder.
All three were refused with "Operation not permitted". A write inside was
allowed. Then a small scan of 7 files ended in 12 seconds with no error. The
log of macOS shows one kind of refusal in the two scans: seven times each, one
for each process, a try to bind to port 0 of this computer. It fits
`urllib3/util/connection.py:127`, a test at import for IPv6 (mine). A bind
sends nothing. The command that reads the log, and its output, one line for
each second, with the number of refusals in front. The path of the file is
shortened. The first three lines are the test:

```sh
/usr/bin/log show --start '2026-12-28 01:37:00' --end '2026-12-28 01:40:00' --style compact \
  --predicate 'sender == "Sandbox" AND eventMessage CONTAINS "deny"' | /usr/bin/grep -i python \
  | /usr/bin/sed -E 's/^([0-9-]+ [0-9:]+)\.[0-9]+.*Sandbox\) /\1 /; s/\([0-9]+\)//' | sort | uniq -c
```

```text
   1 2026-12-28 01:37:21 Sandbox: Python deny(1) file-write-create .../license_read_step4/tmp/sandbox_test.txt
   1 2026-12-28 01:37:21 Sandbox: Python deny(1) network-outbound remote:*:443
   1 2026-12-28 01:37:21 Sandbox: Python deny(1) network-outbound remote:*:9
   1 2026-12-28 01:37:24 Sandbox: Python deny(1) network-bind local:*:0
   6 2026-12-28 01:37:27 Sandbox: Python deny(1) network-bind local:*:0
   1 2026-12-28 01:37:36 Sandbox: Python deny(1) network-bind local:*:0
   6 2026-12-28 01:37:38 Sandbox: Python deny(1) network-bind local:*:0
```

The commands, as the script `make_scanner.sh` ran them. `clean_uv` is `uv`
through `env -i` with `HOME`, `PATH`, `TMPDIR` and `UV_CACHE_DIR`, all but
`PATH` inside `T`:

```sh
T=/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial
P=/opt/homebrew/bin/python3.13
cd $T
clean_uv pip compile --no-config --only-binary :all: --python $P \
  --generate-hashes --default-index https://pypi.org/simple \
  -o lists/requirements.txt lists/requirements.in
env -i HOME=$T/home PATH=/usr/bin:/bin TMPDIR=$T/tmp $P -I -m pip --isolated download \
  --no-deps --only-binary=:all: --require-hashes --no-cache-dir \
  --disable-pip-version-check -d $T/wheels -r $T/lists/requirements.txt
clean_uv venv --no-config --python $P env
clean_uv pip install --no-config --python $T/env/bin/python --no-index \
  --find-links $T/wheels --only-binary :all: --require-hashes --offline \
  -r lists/requirements.txt
```

`lists/requirements.in` has one line `name==version` for each row of the table
in `scancode_trial.md`. The profile `no_network.sb` is the one of that note,
with the new path of `T`. The 78 wheels:

| Wheel | Bytes | SHA-256 |
|---|---|---|
| `attrs-26.1.0-py3-none-any.whl` | 67,548 | `c647aa4a12dfbad9333ca4e71fe62ddc36f4e63b2d260a37a8b83d2f043ac309` |
| `banal-1.1.2-py3-none-any.whl` | 6,681 | `318701725015375e2e87589406a9c9f300f5a6c696c24e9f4ce5847163fe1ddd` |
| `beartype-0.23.1-py3-none-any.whl` | 1,582,101 | `4461b4dc57e3fdd6c8a8464b22cf118002eea107c33e9fef651c69068ab3cce3` |
| `beautifulsoup4-4.15.0-py3-none-any.whl` | 109,924 | `d6f88de62e1d4e38ecb1077eb9724cd0eff29d2a08ca16a401e9b9e93f117cf9` |
| `boolean_py-5.0-py3-none-any.whl` | 26,577 | `ef28a70bd43115208441b53a045d1549e2f0ec6e3d08a9d142cbc41c1938e8d9` |
| `certifi-2026.11.20-py3-none-any.whl` | 127,913 | `7422df25243767b9877031a2248cb14d09ddac9beee846f4cef3d5c9191d488f` |
| `cffi-2.1.1-cp313-cp313-macosx_11_0_arm64.whl` | 184,764 | `19ee6127ee34de7d83ce3d371ebc5ed91addbdcc39f9ab15ce4eb35a4e534971` |
| `chardet-7.8.0-cp313-cp313-macosx_11_0_arm64.whl` | 1,273,899 | `c131e7fef56d8dd5706c01a1e3dc7d261233386ea775521bfb7080ff9b874210` |
| `charset_normalizer-3.5.3-cp313-cp313-macosx_10_13_universal2.whl` | 386,082 | `499e4bbeb1e79b14756311a1d12cb88112f244423e152d80981d9bcaff3279fa` |
| `click-8.5.1-py3-none-any.whl` | 126,163 | `8bb5376d2006950386f8c6427613334a2acadc5f559cb80e638d00b4df957e37` |
| `colorama-0.4.6-py2.py3-none-any.whl` | 25,335 | `4f1d9991f5acc0ca119f9d443620b77f9d6b33703e51011c16baf57afb285fc6` |
| `commoncode-33.0.1-py3-none-any.whl` | 131,024 | `92a74e4daf5eaafcabd0938f12b15ae4b027f3d3605e698bcb981fa743d38452` |
| `container_inspector-33.1.0-py3-none-any.whl` | 42,442 | `0061e48948d67920f3f1074ddd63b7b4b7e45cda3c8b67f7ed1b71f5dc2d6cd0` |
| `cryptography-51.0.1-cp311-abi3-macosx_11_0_arm64.whl` | 4,032,048 | `bd30acaa76c9f3a0037cb2a9250558bf207b98b9fc97dc1322654986f8a789c2` |
| `cyseq-0.1.4-cp313-cp313-macosx_11_0_arm64.whl` | 119,730 | `763ceb760b0e3763097811a8a3c88146f06aabbf5f81b11648f8c939525332cd` |
| `debian_inspector-31.1.1-py3-none-any.whl` | 47,619 | `32335cccccd194c8dc5ad900a1b078324c44bfc48f496a415af7b2346d834906` |
| `dockerfile_parse-2.0.1-py2.py3-none-any.whl` | 14,845 | `bdffd126d2eb26acf1066acb54cb2e336682e1d72b974a40894fac76a4df17f6` |
| `dparse2-0.7.0-py3-none-any.whl` | 10,887 | `2b935161700cdad4f27fa7ada85900756739be65ba3ef614ac4436e7ba929102` |
| `fasteners-0.20-py3-none-any.whl` | 18,702 | `9422c40d1e350e4259f509fb2e608d6bc43c0136f79a00db1b49046029d0b3b7` |
| `fingerprints-1.2.3-py2.py3-none-any.whl` | 17,125 | `b8f83ad13dcdadce94903383db3b9b062b85a3a86f54f9e26d8faa97313f20bf` |
| `ftfy-6.3.1-py3-none-any.whl` | 44,821 | `7c70eb532015cd2f9adb53f101fb6c7945988d023a085d127d1573dc49dd0083` |
| `gemfileparser2-0.9.4-py3-none-any.whl` | 19,504 | `372e9dff807854a37cdc58c692e150a6bea31031e7d5ce8a2762dd63437b22c0` |
| `html5lib-1.1-py2.py3-none-any.whl` | 112,173 | `0d78f8fde1c230e99fe37986a60526d7049ed4bf8a9fadbad5f00e22e58e041d` |
| `idna-3.22-py3-none-any.whl` | 70,668 | `31a31af1332d71003834bba75d6ace36b5c68932a27e803d745d3fb0e78988e4` |
| `importlib_metadata-10.2.0-py3-none-any.whl` | 34,109 | `c7a4bf1c7479601f6b8e437cfc14f4f77028ba62a8f34ae95cd93d9774dfba51` |
| `intbitset-4.1.2-cp313-cp313-macosx_11_0_arm64.whl` | 91,177 | `d8fd47bf8f56c307ba1c5ee6f5bb29d9c066fa73cdf4fdb229bae9c7b7356130` |
| `jaraco_functools-4.6.0-py3-none-any.whl` | 11,677 | `99e3dc0060c5cbe8fcd1cdb36258e2a65ca40f1566b2033b12abb1bb44dd3c30` |
| `javaproperties-0.8.2-py3-none-any.whl` | 23,734 | `30141f83c45b574e204ee8170071535815994f468726813ec90f2d7f9fa6e7c1` |
| `jinja2-3.1.6-py3-none-any.whl` | 134,899 | `85ece4451f492d0c13c5dd7c13a64681a86afae63a5f347908daf103ce6d2f67` |
| `jsonstreams-0.6.0-py2.py3-none-any.whl` | 10,617 | `b2e609c2bc17eec77fe26dae4d32556ba59dafbbff30c9a4909f2e19fa5bb000` |
| `lazy_importer-0.1.0-py3-none-any.whl` | 12,580 | `bd93fab7bef18e842eea02b839410954d37889140dc64ca4d9680aec6880c739` |
| `license_expression-30.4.4-py3-none-any.whl` | 120,615 | `421788fdcadb41f049d2dc934ce666626265aeccefddd25e162a26f23bcbf8a4` |
| `licensedcode_index-33.0.0-py3-none-any.whl` | 96,637,272 | `bf2351cf7ccdb5d6698b89d3fb156373fcc83cc01a92e7294758b2462d1d5004` |
| `lxml-6.2.1-cp313-cp313-macosx_10_13_universal2.whl` | 8,801,769 | `759d057e3e59f5aace82069c7855016f5a0cb86e2fef517db1e64492efcd4bed` |
| `markupsafe-3.0.4-cp313-cp313-macosx_11_0_arm64.whl` | 12,061 | `73e77980c7207854f00fc4e71fb1626868d5740ab4012623d55c7a99ad122a72` |
| `more_itertools-11.2.1-py3-none-any.whl` | 74,405 | `35a7377edd1dd6608dcb2cdf534ded55ea32d49448875ad042cd3f879fb1ded0` |
| `multiregex-2.0.4-py3-none-any.whl` | 7,964 | `7ece35bc815bebf46cfc06774b2fc3d737f1acb43f642522d58adc08f20e2e0d` |
| `normality-2.6.1-py3-none-any.whl` | 17,057 | `cdbc1edd144b3fba6d2aa457cb6abd123e7f3c6e46960c9b80321cac9caaf494` |
| `packageurl_python-0.17.6-py3-none-any.whl` | 36,776 | `31a85c2717bc41dd818f3c62908685ff9eebcb68588213745b14a6ee9e7df7c9` |
| `packaging-26.4-py3-none-any.whl` | 140,049 | `81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2` |
| `packvers-21.5-py3-none-any.whl` | 40,762 | `a05e4a2b0f2eecb49d2568bfe180168a99165ab5167aa791f82266e33740ac87` |
| `parameter_expansion_patched-0.3.1-py3-none-any.whl` | 11,839 | `832f04bed2a81e32d9d233cbe27448a7a22edf9a744086dbd01066c41ad0f535` |
| `pdfminer_six-20260107-py3-none-any.whl` | 6,592,252 | `366585ba97e80dffa8f00cebe303d2f381884d8637af4ce422f1df3ef38111a9` |
| `pefile-2024.8.26-py3-none-any.whl` | 74,766 | `76f8b485dcd3b1bb8166f1128d395fa3d87af26360c2358fb75b80019b957c6f` |
| `pip_requirements_parser-32.0.1-py3-none-any.whl` | 35,648 | `4659bc2a667783e7a15d190f6fccf8b2486685b6dba4c19c3876314769c57526` |
| `pkginfo2-30.1.0-py3-none-any.whl` | 18,009 | `aab1222645196047b6e654f6ee0564fe946b1812030d0d4166e92a2f81e19933` |
| `pluggy-1.6.0-py3-none-any.whl` | 20,538 | `e920276dd6813095e9377c0bc5566d94c932c33b27a3e3945d8389c374dd4746` |
| `plugincode-32.0.0-py3-none-any.whl` | 19,000 | `344bb9943fcf4d6d05669c3c61efd4093fffa6a290fba7c5c11db15f2b51305e` |
| `ply-3.11-py2.py3-none-any.whl` | 49,567 | `096f9b8350b65ebd2fd1346b12452efe5b9607f7482813ffca50c22722a807ce` |
| `publicsuffix2-2.20191221-py2.py3-none-any.whl` | 89,033 | `786b5e36205b88758bd3518725ec8cfe7a8173f5269354641f581c6b80a99893` |
| `pyahocorasick-2.3.1-cp313-cp313-macosx_11_0_arm64.whl` | 34,160 | `ec6908893dffc271c1f89fe5a0f6ae872c5b7fdfb82ce032185a1fcf02339a60` |
| `pycparser-3.12-py3-none-any.whl` | 62,600 | `a076f3f489b39b43ed13563a1dafe42447445bec2e294154ec5c57fcdda4c85e` |
| `pygmars-1.0.0-py3-none-any.whl` | 32,839 | `69b75840f28ff5489de69b2604f100b0550a6ceee4e6aaefd60bc5d4b0025728` |
| `pygments-2.21.1-py3-none-any.whl` | 1,256,096 | `25abec17e464ad42ce80606a0f2f9d9097c59868e168ec41f28620c1d74f15e6` |
| `pymaven_patch-0.3.2-py3-none-any.whl` | 23,953 | `29a67d508e5d7a55c4359435e009ab87217ceb604a48caeb7b5b7d26b3099f65` |
| `pyparsing-3.3.4-py3-none-any.whl` | 124,815 | `908d480b884e4c8418067f47abf4c4a90ac920b2b4e9436d6ca18080337b2dac` |
| `pyyaml-6.0.5-cp313-cp313-macosx_11_0_arm64.whl` | 180,512 | `a4b16f83777eef76db37cc56ff6a00db7a9fd140e3b3eac8e3c10ba8bde7fe9b` |
| `rdflib-7.6.0-py3-none-any.whl` | 615,416 | `30c0a3ebf4c0e09215f066be7246794b6492e054e782d7ac2a34c9f70a15e0dd` |
| `requests-2.34.2-py3-none-any.whl` | 73,075 | `2a0d60c172f83ac6ab31e4554906c0f3b3588d37b5cb939b1c061f4907e278e0` |
| `saneyaml-0.6.1-py3-none-any.whl` | 13,063 | `60553363ac55433cef2bc1d6c5a1c9f6e2787e5f40e8c6fad5983eb701592c5b` |
| `scancode_toolkit_mini-33.0.0-py3-none-any.whl` | 3,758,994 | `b890a3203a2dd8deae6ab733e2d0d906555e552aa986b1c1b44ddfa35f789a34` |
| `semantic_version-2.10.0-py2.py3-none-any.whl` | 15,552 | `de78a3b8e0feda74cabc54aab2da702113e33ac9d9eb9d2389bcf1f58b7d9177` |
| `six-1.17.0-py2.py3-none-any.whl` | 11,050 | `4721f391ed90541fddacab5acf947aa0d3dc7d27b2e1e8eda2be8970586c3274` |
| `soupsieve-4.1.6-py3-none-any.whl` | 66,010 | `85558f511c7d71e6695637939f3ff5997d54100abeca44df0d02903fe9368808` |
| `spdx_tools-0.8.2-py3-none-any.whl` | 285,129 | `8c336c873f9caaf110693a1d38c007031e67bea53aa4b881007b680be66de934` |
| `text_unidecode-1.3-py2.py3-none-any.whl` | 78,154 | `1311f10e8b895935241623731c2ba64f4c455287888b18189350b67134a822e8` |
| `toml-0.10.2-py2.py3-none-any.whl` | 16,588 | `806143ae5bfb6a3c6e736a764057db0e6a0e05e338b5630894a5f779cabb4f9b` |
| `tomli-2.5.0-cp313-cp313-macosx_11_0_arm64.whl` | 162,246 | `463b16086865b97facd8d0b3fb4cb7c544e3f58d2a69dc3113d6db9653fdb043` |
| `typecode-31.0.0-py3-none-any.whl` | 1,032,286 | `cf31beb55c0a8e817ca3e21fb8279103646aae862ed8043c48c7d2a89a444435` |
| `typecode_libmagic_system_provided-33.0.0-py3-none-any.whl` | 18,078 | `736bdc1a734ac8ee850c2e73f004d0ffba7ab16ef4856f4ebdbb947f1f9c9820` |
| `typing_extensions-4.16.0-py3-none-any.whl` | 45,571 | `481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8` |
| `uritools-7.0.3-py3-none-any.whl` | 12,940 | `d65981a3fd2e18972a67324834d7e8a013d5998835210b9d06355d6f987f58ce` |
| `urllib3-2.8.1-py3-none-any.whl` | 137,362 | `12e17a1ecf5a4b92c85b50e43c624b039033bf0ffadb98f77cd8e53fa57b0435` |
| `urlpy-0.5-py2.py3-none-any.whl` | 9,086 | `841673d97e0dd7a4d7ba47abd49fa8e3a61709e189e40de1b04b150ce7c5ed9f` |
| `wcwidth-0.9.6-cp310-abi3-macosx_11_0_arm64.whl` | 643,260 | `588d1eca0332b5032ac36d659a429f6a0ed37e30a9160101d08352568d9f7349` |
| `webencodings-0.6.1-py3-none-any.whl` | 8,745 | `7fab6269c8bf237c657876b52058ccb182e861518d1c695c1a9aaa8c1c105d5b` |
| `xmltodict-1.1.1-py3-none-any.whl` | 14,959 | `6bf5d7f787c3faa3d6925421162bc403bc8bc8294a915cbf710b23f3b7beed96` |
| `zipp-4.1.2-py3-none-any.whl` | 10,581 | `b30cb6cd253122169c47de245ca24a86bac2a5d3802ba15bf7ba6414eb9e144d` |

## The commands

`L` is `/private/tmp/claude-501/s/644203369904/scratchpad/license_read_step4`.
The new packages, on a copy of the four project files, with
`"genai-prices==0.4.1"` added to the copy of `evaluation/pyproject.toml`:

```sh
cd $L/lock/evaluation && env -i HOME=$L/home PATH=/opt/homebrew/bin:/usr/bin:/bin \
  TMPDIR=$L/tmp UV_CACHE_DIR=$L/uvcache /opt/homebrew/bin/uv lock --python $P
diff $L/lock_before/evaluation/uv.lock uv.lock
```

Package data, wheel and unpacking. `new_packages.txt` has the name, the version
and the hash of the lock file:

```sh
curl -sS -o $L/pypi/genai-prices.json https://pypi.org/pypi/genai-prices/0.4.1/json
env -i HOME=$L/home PATH=/usr/bin:/bin TMPDIR=$L/tmp $P -I -m pip --isolated download \
  --no-deps --only-binary=:all: --require-hashes --no-cache-dir \
  --disable-pip-version-check -d $L/wheels -r $L/lock/new_packages.txt
/usr/bin/unzip -q $L/wheels/genai_prices-0.4.1-py3-none-any.whl -d $L/unpacked/genai_prices
```

The scan, started by `scan.sh genai_prices 1800 $L/unpacked/genai_prices`:

```sh
env -i HOME=$T/home PATH=/usr/bin:/bin TMPDIR=$T/tmp SCANCODE_CACHE=$T/cache \
  SCANCODE_TEMP=$T/tmp SCANCODE_TMP=$T/tmp LANG=en_US.UTF-8 PYTHONDONTWRITEBYTECODE=1 \
  sandbox-exec -f $T/scripts/no_network.sb perl -e 'alarm shift; exec @ARGV' 1800 \
  $T/env/bin/scancode --no-check-version --license --license-text --info --processes 6 \
  --json-pp $T/results/genai_prices.json $L/unpacked/genai_prices
```

The four searches by words. Each ran as `/usr/bin/grep -rnIEi -- "<words>" .`
in the unpacked folder:

```sh
first='generated from|copied from|retrieved from|taken from|vendored|wikipedia|port of|derived from|stack ?overflow|code from|adapted from|extracted from|all rights reserved|ported from|excerpt|permission (to|is)|originally|downloaded from|obtained from|inspired by|public domain|creative commons|non-?commercial|activestate|borrowed from|\bgists?\b|credit to'
second='based on|python (port|version|implementation)|adapted (by|for|to)|written by|cop(y|ied) (of|from)|copied|modifications? (to|of|by|from)|port (from|to)|modified (from|by|version)|thanks to|\bcredits?\b|contributed by|original (code|author|source)|reimplementation|(reference|official) implementation|implementation of|translat(ed from|ion of)|follows the algorithm|courtesy of|@author|\bauthors?\b'
third='pasted from|simplified from|heavily based|quoted from|quot(e|es|ed|ing)\b|scraped?|scraping|crawl|imported from|import(ed|er)s? |collected from|gathered from|mirror(s|ed)?\b|according to|sourced? from|source:|data from|prices from|from https?://|verbatim|transcribed|perl\b|emulat|see https?://'
limits='licen[cs]e|copyright|\(c\)|©|terms of (use|service)|proprietary|academic use|research use|used with permission|personal use|not for|may not|must not|prohibit|restrict|trademark|confidential|internal use'
```

The links, text that speaks to an AI model, and the texts in the data. The script reads `data.py` as text, with
the module `ast` of Python, and does not import it:

```sh
/usr/bin/grep -rnoE 'https?://[^][ )>,;"'"'"'`]+' .
/usr/bin/grep -rnEio '.{0,60}(ignore (all|previous|any)|system prompt|you are an? |as an ai|assistant,|do not tell|instructions? (for|to) (ai|llm|agents?|claude)).{0,80}' .
$T/env/bin/python -I -B $L/scripts/texts_in_data.py $L/unpacked/genai_prices/genai_prices/data.py \
  > $L/results/texts_in_data.tsv
```

The passages in quotation marks, five words or more. It prints 12:

```sh
/usr/bin/awk -F'\t' '$1=="price_comments"{print $6}' $L/results/texts_in_data.tsv \
  | /usr/bin/grep -oE '"([^" ]+ ){4,}[^" ]+"' | sort -u | wc -l
```

## What was not done or not verified

- The pages that the data names were not opened, and their terms were not read.
- Whether a description is word for word the text of a maker or of OpenRouter
  was not compared with any outside page.
- The comments on prices were not all read: see "The texts in the data".
- The searches cannot find a source that is named in other words.
- The project's page on GitHub was not opened. The file with the source code
  on PyPI (`.tar.gz`) was not fetched.
- The packages already in the lock file were not read again.
- No script or log was kept of `uv lock`, of `curl` and of the download and
  the unpacking of `genai-prices`. Only their results are there. So nobody
  else can check that they ran exactly as written above.
- No check of the repository was run by me. The main agent runs it.

Assumptions: the version that `uv` resolved today is the one that the build
pins. The extra `cli` is not installed. A statement on the license of a model
says nothing on the license of the text that describes it.

## Sources

All accessed on 2026-12-28.

- Package data: <https://pypi.org/pypi/genai-prices/0.4.1/json>.
- The wheel:
  <https://files.pythonhosted.org/packages/11/89/741d4d21df5bd2150d2af704f1de2d4a2ce3963cd6541ec6182d624df1c4/genai_prices-0.4.1-py3-none-any.whl>.
- The 78 wheels of the scanner: <https://pypi.org/simple>, by the names above.
- The notes `scancode_trial.md`, `wheels_of_nltk_pandas_pyarrow.md` and
  `prices_for_token_counts.md` in this folder.
- Links that files of the wheel name were not opened.
