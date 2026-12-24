# Named sets of test documents: how to list them, how to lay one out, and how benchmarks treat change

Research note, written on 2026-12-23 by a `researcher` subagent on Sonnet, for the rest of step 3 of task 3 of the second milestone in `docs/tasks.md`. Access date for every link: 2026-12-23. The last two sections, "What the main agent checked" and "What the check for hand-made parts added", are not the researcher's.

## How to read the marks

- **READ**: the page or file was opened. Note the limit: the web fetch tool answers through a small model that summarizes the page. Quotes and numbers were not checked character by character against the raw page. Exception: files of the repository, which were read directly.
- **SNIPPET**: only a search result was seen.
- **unverified**: not checked. **Inference**: my own reasoning.
- Kind of evidence: **spec** (official specification or documentation), **code** (source code read), **registry** (PyPI or GitHub metadata), **measured** (numbers from a study), **vendor claim**, **one person's experience**.
- "no date" means the page shows no publication date.

## Summary of the recommendation

- **A (the list):** keep the Data Package descriptor and add one custom property, `sets`, that names archives the descriptor already lists. No new package. No mature format was found that states "set B is set A plus these, set C is B with these files replaced" AND has a tool that acts on it (Inference from the candidates below).
- **B (the lay out):** `ZipFile.extractall` of the standard library, from the checked archives, into an emptied folder. About a screen of connecting code (Inference). No mature tool was found that reads such a list and lays out a folder, except DVC, whose model does not fit.
- **C:** no benchmark's data fits this project as it is. Several methods are worth following. See section C.

## Facts from the repository

READ directly, 2026-12-23: `docs/tasks.md` (task 3, records of 2026-12-21 to 2026-12-23), `docs/sources.md`, `test_documents/datapackage.json`, `scripts/fetch_test_documents.py`.

- The descriptor lists `questions.jsonl` and four zip archives, each with `name`, `path` (URL), `bytes`, `hash`.
- The fetch script loops over **every** resource and calls `pooch.retrieve` on its `path`. So a resource with a local relative `path` would break the current script (Inference from the code). This matters for where hand-written document versions are declared.
- 11,309 text files, 11,307 ids. File names are unique across the four folders (task record of 2026-12-23).
- The earlier check of the plan already compared `mlcroissant`, `frictionless` and `datalad` for the download step (task record, 2026-12-22). This note does not repeat `datalad`: it needs git-annex and manages whole repositories.

---

## A. Formats for the list of sets

The project's need, in three statements: (1) set A is these archives; (2) set B is set A plus these archives; (3) set C is set B with these single files replaced.

### A1. Data Package 2.0 (Frictionless Data)

- **What the spec allows.** A descriptor "MAY include any number of properties" beyond the standard ones. READ, spec, [Data Resource](https://datapackage.org/standard/data-resource/) (standard 2.0, dated 2024-10-23 in `docs/sources.md`).
- **`path` as a list** means the files are parts of one table or file and are concatenated. They must share a format. READ, spec, same page. So a list of zip archives in one `path` would misuse it (Inference).
- **`data` inline** is the other location property of a resource. READ, spec, same page. A set could be a resource with inline data, but its meaning would still be the project's own (Inference).
- **Extensions** are JSON Schema profiles named in `$schema`. "Existing Data Package software validates extended descriptors". READ, spec, [Extensions](https://datapackage.org/standard/extensions/) (no date). A profile can check the shape of `sets`. It cannot make a tool act on it (Inference).
- **Version rules:** adding data or resources is a MINOR change. READ, spec, [Data Package Version recipe](https://datapackage.org/recipes/data-package-version/) (no date).
- **Recipe "Files Inside Archives"** (author Carles Pina Estany): a zip resource holds its own `resources` list, one level only, each inner file with `bytes` and `hash`. **The page lists no known implementation.** READ, spec, [recipe](https://datapackage.org/recipes/files-inside-archives/) (no date).
- **Does a tool implement it?** `frictionless` can read one file inside a zip through `innerpath`. That is not the recipe. READ, spec, [Resource](https://framework.frictionlessdata.io/docs/framework/resource.html) (no date). A search found no implementation in `frictionless` or `dplib-py`. SNIPPET, so "none exists" is unverified.
- **Saying the three statements:** none is a standard construct. With a custom property they are a few lines. The recipe could name single files inside an archive, but it has no sets, and listing 11,000 inner files is not needed (Inference).

### A2. Croissant (MLCommons) and `mlcroissant`

- **Spec 1.1, published 2026-01-29.** `FileSet` has `includes` and `excludes` globs (excludes applied after the union of includes), and `containedIn` may name several sources, a `FileObject` or a `FileSet`; their contents are united. READ, spec, [Croissant 1.1](https://docs.mlcommons.org/croissant/docs/croissant-spec-1.1.html) (2026-01-29). The last 2,210 characters of the page were not read.
- **Saying the three statements** (Inference): set A = a `FileSet` contained in the two Confluence zips. Set B = a `FileSet` contained in set A and the two Jira zips. Set C = set B with `excludes` for the old names, united with new `FileObject`s. This is the only candidate that can say all three in standard words. Whether the last step (mixing a `FileSet` and single files in one `containedIn`) works is unverified.
- **Versioning:** semantic versions; changed or removed data is MAJOR; `sha256` strongly recommended. READ, spec, same page.
- **Library:** `mlcroissant` 1.1.1, uploaded 2026-10-05. Repository Apache-2.0, 935 stars, 162 open issues, pushed 2026-12-10. The license field on PyPI is empty. READ, registry, [PyPI](https://pypi.org/pypi/mlcroissant/json), [GitHub](https://api.github.com/repos/mlcommons/croissant).
- **Weight:** core needs include pandas, scipy, rdflib, networkx, jinja2, requests. READ, registry, same PyPI page.
- **What the code does:** unpacks zips with `extractall` into a cache folder named by a hash of the address, and skips if the folder exists. `includes` are matched with `fnmatch`. READ, code, [extract.py](https://raw.githubusercontent.com/mlcommons/croissant/main/python/mlcroissant/mlcroissant/_src/operation_graph/operations/extract.py), [filter.py](https://raw.githubusercontent.com/mlcommons/croissant/main/python/mlcroissant/mlcroissant/_src/operation_graph/operations/filter.py) (main branch, no date).
- **Fit problem** (Inference): the library yields records for machine learning. No function that lays out a `FileSet` as a folder was seen. It would also download by its own path, beside `pooch`. Reading the JSON with the standard library would mean writing our own reading of Croissant's globs and unions, which is more own code than a custom property.
- **Data leaving the machine:** downloads from the listed addresses (Inference). **Cost:** free.
- **Criticism:** a search found no failure reports on `FileSet` or zips. SNIPPET. This is not proof that there are none.

### A3. Hugging Face dataset card (`configs`, `data_files`, splits)

- A config names splits; a split takes a path, a list of paths or globs, relative to the dataset repository. READ, spec, [Manual Configuration](https://huggingface.co/docs/hub/datasets-manual-configuration) (no date).
- The page says nothing about files inside a zip. READ. That YAML cannot pick members of an archive is unverified.
- **Saying the statements:** set A and B as configs that list paths (B repeats A's paths). Replacement only by listing every other file (Inference).
- `datasets` 5.2.0, 2026-11-09, Apache-2.0, 22,286 stars, 1,869 open issues. READ, registry, [release](https://api.github.com/repos/huggingface/datasets/releases/latest), [repo](https://api.github.com/repos/huggingface/datasets).
- **Fit** (Inference): made for data on the Hub and for loading rows. The card is YAML inside a README, so reading it needs a YAML reader. It does not lay out files. **Data leaving:** nothing for a card kept in this repository; `datasets` telemetry was not checked. **Cost:** free.

### A4. DVC

- 3.67.1, released 2026-03-31. Apache-2.0, 16,065 stars, 259 open issues, pushed 2026-12-21. 42 core dependencies on PyPI. READ, registry, [release](https://api.github.com/repos/treeverse/dvc/releases/latest), [repo](https://api.github.com/repos/treeverse/dvc), [PyPI](https://pypi.org/pypi/dvc/json).
- lakeFS took over DVC from Iterative in November 2025 and says it will keep it maintained. SNIPPET, vendor claim, [DVC blog](https://dvc.org/blog/dvc-joins-lakefs-your-questions-answered/) (date not seen).
- For a folder, the `.dvc` file in git holds one hash, size and file count. The list of files is a `.dir` JSON file in the cache. READ, spec, [.dvc files](https://doc.dvc.org/user-guide/project-structure/dvc-files), [internal files](https://doc.dvc.org/user-guide/project-structure/internal-files) (no date).
- **Saying the statements** (Inference): one tracked folder per set, or one git commit or tag per set. It can lay out exactly, but the repository would not show which documents are in which set, and another machine needs the cache or a remote. That fails "a list in the repository says which documents are in the first set".
- **Data leaving:** anonymous usage analytics on by default; turned off with `core.analytics false` or `DVC_NO_ANALYTICS`. READ, spec, [analytics](https://doc.dvc.org/user-guide/analytics) (no date). A remote store would hold the data.
- **Criticism:** many small files are slow to push, pull and check out. SNIPPET, several persons' experience, [forum](https://discuss.dvc.org/t/advice-for-versioning-many-many-small-files/609), [issue 8768](https://github.com/treeverse/dvc/issues/8768) (dates not seen). **Cost:** free; a remote may cost.

### A5. What retrieval benchmarks use

- **BEIR:** `corpus.jsonl`, `queries.jsonl`, `qrels` as TSV. No notion of subsets or a growing corpus on the page. READ, spec, [wiki](https://github.com/beir-cellar/beir/wiki/Load-your-custom-dataset) (no date). `beir` 2.2.0, 2025-06-04, Apache-2.0, 2,348 stars, last push 2025-10-16. READ, registry, [PyPI](https://pypi.org/pypi/beir/json), [repo](https://api.github.com/repos/beir-cellar/beir).
- **ir_datasets:** datasets have ids like `antique/test`; child sets usually reuse the parent's documents. Versions are new ids. Sets are defined in the library's Python code. READ, spec, [catalog](https://ir-datasets.com/) (no date); that custom sets need Python code is partly Inference. 0.6.3, 2026-07-18, MIT on PyPI (repository says Apache-2.0: check before use), 395 stars. READ, registry, [PyPI](https://pypi.org/pypi/ir-datasets/json), [repo](https://api.github.com/repos/allenai/ir_datasets).
- **MTEB:** separate `corpus`, `queries`, `qrels` configs on Hugging Face. SNIPPET, [FreshStackRetrieval card](https://huggingface.co/datasets/mteb/FreshStackRetrieval/blob/main/README.md) (no date). 2.28.15, 2026-12-23, Apache-2.0, 3,554 stars. READ, registry, [release](https://api.github.com/repos/embeddings-benchmark/mteb/releases/latest), [repo](https://api.github.com/repos/embeddings-benchmark/mteb).
- **Fit** (Inference): all three put documents into rows or a library catalog. The agent here walks files in a folder. None fits as the list.
- **TREC-COVID, a method:** each round has its own list of valid document ids tied to one release of the document collection. READ, spec, [NIST](https://ir.nist.gov/trec-covid/data.html) (rounds April to July 2020). This is the plain "one list per set" pattern. It uses ids, which are not unique here; names would be used instead.

### A6. Looked at and set aside

- **OCFL 1.1:** every version lists its full state as digest to path, so it can say "version 2 replaces these files". It does not address files inside a zip, and it dictates the storage layout. READ, spec, [OCFL 1.1](https://ocfl.io/1.1/spec/) (date not captured). Tools were not checked. Not a fit (Inference).

### Proposed shape (Inference, not built)

Keep `test_documents/datapackage.json`. Add a custom property. The order is the meaning: a set is everything up to and including its step.

```json
"sets": [
  { "name": "first",    "add": ["confluence_slice_0001.zip", "confluence_slice_0002.zip"] },
  { "name": "addition-jira", "add": ["jira_slice_0001.zip", "jira_slice_0002.zip"] },
  { "name": "addition-new-versions",
    "replace": [ { "resource": "confluence_slice_0001.zip",
                   "member": "dsid_....__title.txt",
                   "path": "versions/dsid_....__title.txt",
                   "bytes": 0, "hash": "sha256:..." } ] }
]
```

- Reading needs `json` only. `pydantic` can check the fields. No new package.
- The hand-written versions stay **out of** `resources`, so the fetch script does not change. `path`, `bytes`, `hash` reuse the standard's field names.
- The version of the descriptor goes to 1.2.0 (MINOR, by the recipe above).
- "Same name, same documents" rests on the SHA-256 of each archive and each new version file. Editing an earlier step changes later sets, so the descriptor's version should be recorded with each test run.
- **Open choice:** one straight line of steps (above), or a `base` field per set so that "more size" and "new versions" can branch from the same set. A straight line is less code. Branches matter if out-of-date answers should be measured at the small size and at the large size.
- **What stays own code:** the meaning of `sets`. No standard or tool read for this note gives it.

---

## B. Tools that lay out a named set in a folder

### B1. `zipfile.ZipFile.extractall` (standard library)

- `members` must be a subset of `namelist()`. Absolute paths and `..` are stripped. The docs still warn about untrusted archives, and say decompression bombs can fill the disk. A second extraction "overwrites files without asking". READ, spec, [zipfile](https://docs.python.org/3/library/zipfile.html) (Python 3 docs, no date).
- License PSF, part of Python (unverified here, common knowledge). No data leaves. No cost.
- **Fit** (Inference): for whole archives, call it once per archive into one folder. For a replacement, pass all names except the replaced one as `members`, then copy the new file. Exact names, no prefix matching.
- **Traps** (Inference): it does not remove other files, so the folder must be emptied first. Two archives with one file name would overwrite silently, so the command should compare the count of files with the count of entries. A name in `replace` that is in no archive must be an error.

### B2. `shutil.copytree` from the already unpacked folders (standard library)

- `dirs_exist_ok=True` merges into a folder and overwrites same-named files. `ignore` skips names. `copy_function` is replaceable. `copyfile` replaces an existing target silently. READ, spec, [shutil](https://docs.python.org/3/library/shutil.html) (no date).
- **Fit:** short. But it trusts the unpacked folders, which anyone or any agent could have changed since the download (Inference). Extracting from the checked archive does not.
- **Trap** (Inference): with `copy_function=os.link` (hard links), writing a new version over a link would change the downloaded original. Do not link.
- `shutil.unpack_archive` has no member list, and takes no `filter` for zip. READ, same page. Not a fit.

### B3. `pooch.Unzip` (pooch 1.9.0)

- BSD-3-Clause, 1.9.0 uploaded 2026-01-30, 752 stars, pushed 2026-10-26. READ, registry, [PyPI](https://pypi.org/pypi/pooch/json), [repo](https://api.github.com/repos/fatiando/pooch).
- READ, code, [processors.py at v1.9.0](https://raw.githubusercontent.com/fatiando/pooch/v1.9.0/pooch/processors.py) (release of 2026-01-30):
  - it selects entries with `startswith` on the normalized name, so a full file name also takes any longer name that begins with it;
  - a relative `extract_dir` is placed next to the archive, not where the caller stands;
  - if the file was not downloaded now and the listed members exist, it does not unpack again, so an edited file stays;
  - it never removes extra files.
- The docs describe `members` and `extract_dir`. READ, spec, [pooch.Unzip](https://www.fatiando.org/pooch/latest/api/generated/pooch.Unzip.html) (no date).
- **Fit:** works against the wish "same name, same documents" without extra code. Not recommended for laying out. It stays right for the download step, where the project already removes the folder first.
- Useful part: `pooch.file_hash(fname)` gives the SHA-256 of a local file, so the lay-out command can check each archive before it unpacks. READ, spec, [file_hash](https://www.fatiando.org/pooch/latest/api/generated/pooch.file_hash.html) (no date). `pooch` is in the `dev` group only.

### B4. `fsspec` (`ZipFileSystem.get`)

- BSD-3-Clause, 2026.9.0, no required dependencies, 1,397 stars, pushed 2026-12-10. READ, registry, [PyPI](https://pypi.org/pypi/fsspec/json), [repo](https://api.github.com/repos/fsspec/filesystem_spec).
- `get` takes a list of paths. READ, spec, [API](https://filesystem-spec.readthedocs.io/en/latest/api.html) (no date).
- `ZipFileSystem` keeps `..` in entry names on purpose and does not override `get`. READ, code, [zip.py](https://raw.githubusercontent.com/fsspec/filesystem_spec/master/fsspec/implementations/zip.py) (main branch, no date). That this could write outside the folder is Inference and unverified.
- **Fit** (Inference): a new direct dependency that does less safely what `zipfile` does. No.

### B5. DVC `checkout`, `mlcroissant`

- DVC lays out exactly what its cache holds. It needs the sets stored its own way (see A4). Not a fit.
- `mlcroissant` has no lay-out function that was seen (see A2). Not a fit.

### Not checked

The `unzip` and `bsdtar` command-line tools (outside Python, differ by system). `python -m zipfile -e` takes no member list (READ, zipfile docs).

---

## C. Benchmarks with a growing body of documents, or new versions

| Benchmark | What it does | Data or method usable? |
|---|---|---|
| **HoH** (ACL 2025; arXiv v3 2025-07-18) | Compares monthly Wikipedia dumps, finds changed facts, makes a question with a current answer and a list of outdated answers. Scores an answer perfect (1), missing (0) or harmful (-1) with a judge model. Tracks separately whether current and outdated passages were retrieved. | Repository Apache-2.0, 8 stars, last push 2025-05-31. Data card says apache-2.0, but the evidence passages stay CC BY-SA 4.0, which is not on the project's list. Method: yes. |
| **EnterpriseRAG-Bench** (release 2026-03-29) | Fixed set. 20 questions about documents that contradict each other. Nothing about updates or outdated documents. | Already used. It gives no method for change. |
| **FreshQA** (arXiv 2023) | Marks each question never, slowly or fast changing, or false premise. Answers are maintained over time. Strict and relaxed scoring. | Apache-2.0, 405 stars, pushed 2026-05-01. Web facts, not a document set. Method: the labels. |
| **StreamingQA** (2022) | Dated news 2007 to 2020, questions at given dates. | Code Apache-2.0, last push 2023-10-10. About 11 million articles; terms of the news text not checked. Too large. |
| **CRAG** (Meta) | Each question has `query_time` and static, slowly changing, fast changing or real time. | CC BY-NC 4.0: not acceptable. Method only. |
| **FreshStack and DriftBench** (2025; 2026-03) | DriftBench takes two snapshots (October 2024 and 2025) of ten code repositories, keeps the same 203 queries and judges relevance again. | FreshStack data CC BY-SA 4.0 (SNIPPET): not on the list. DriftBench repository Apache-2.0, 3 stars. Method: yes. |
| **LongEval** (CLEF, yearly; 2025 overview 2025-09) | Cumulative snapshots of web and science collections over months; measures how retrieval holds up. | Tool package MIT (0.0.17, 2026-11-13). The 2024 web collection is non-commercial share-alike (SNIPPET). Too large. Method: cumulative snapshots. |
| **TREC-COVID** (2020) | Five rounds, each with its own valid id list; changed documents are judged again. | Data terms not checked. Method: yes. |
| **VersionRAG / VersionQA** (arXiv 2025-10, v2 2026-11) | Questions over many versions of documents, including questions about what changed. | Code MIT, 30 stars, pushed 2026-12-09. Questions CC BY 4.0; documents under mixed licenses including GPLv2 (software) and Open Government Licence (law). Ask the owner before any use. |
| **TimelyQABench** (Findings of EMNLP 2026) | Regulations with later amendments; the right clause must be the valid version. | No data or license found (SNIPPET). |
| **DRAGOn** (arXiv 2025-07; EACL 2026) | Builds new question sets from a news collection that is updated regularly. | Russian. No code link on the abstract page. Paper CC BY 4.0. |
| **RealTimeQA** (2022) | Weekly new questions on current news. | SNIPPET only. License not found. |

Sources and marks:

- HoH: READ (measured and method), [paper](https://arxiv.org/html/2503.04800v3); READ registry, [repo](https://api.github.com/repos/0russwest0/HoH); READ, [data card](https://huggingface.co/datasets/russwest404/HoH-QAs) (111,972 records, 560 downloads in a month). The paper reports drops of at least 20% from outdated information: SNIPPET, measured by the authors, [ACL Anthology](https://aclanthology.org/2025.acl-long.301). Limits stated by the authors: Wikipedia only, mostly single articles, outdated passages are near copies (READ).
- EnterpriseRAG-Bench: READ, [README at v1.0.0](https://github.com/onyx-dot-app/EnterpriseRAG-Bench/blob/v1.0.0/README.md).
- FreshQA: READ, [paper](https://arxiv.org/html/2310.03214) (2023-10); [repo](https://api.github.com/repos/freshllms/freshqa). The authors report about 96% agreement of their judge with people (their own measurement).
- StreamingQA: SNIPPET, [paper](https://arxiv.org/abs/2205.11388) (2022-05); READ registry, [repo](https://api.github.com/repos/google-deepmind/streamingqa).
- CRAG: READ, [repo](https://github.com/facebookresearch/CRAG), [dataset doc](https://github.com/facebookresearch/CRAG/blob/main/docs/dataset.md) (no date). The page does not say how answers are updated.
- DriftBench: READ (measured), [paper](https://arxiv.org/html/2603.04532v1) (2026-03); [repo](https://api.github.com/repos/fresh-stack/driftbench). Limits: one narrow field, two snapshots, relevance judged by a model. FreshStack license: SNIPPET, [corpus card](https://huggingface.co/datasets/freshstack/corpus-oct-2024/blob/refs%2Fpr%2F2/README.md), [paper](https://arxiv.org/abs/2504.13128) (2025-04).
- LongEval: SNIPPET, [2025 overview](https://arxiv.org/html/2509.17469v1) (2025-09), [TU Wien record](https://researchdata.tuwien.ac.at/records/ym4jf-rp602) (2025-10-21, record not opened); READ registry, [package](https://pypi.org/pypi/ir-datasets-longeval/json).
- TREC-COVID: READ, [NIST](https://ir.nist.gov/trec-covid/data.html).
- VersionRAG: READ, [abstract](https://arxiv.org/abs/2510.08109), [repo](https://api.github.com/repos/jofulab/versionrag), [software card](https://huggingface.co/datasets/VersionRAG/VersionQA-Software), [legal card](https://huggingface.co/datasets/VersionRAG/VersionQA-Legal) (no dates on cards). The software card says gold answers are model-made; an audit of 120 found about 1.7% wrong (measured by the authors). The paper's 94.4% accuracy is the authors' claim (SNIPPET).
- TimelyQABench: SNIPPET, [ACL Anthology](https://aclanthology.org/2026.findings-emnlp.398/) (2026).
- DRAGOn: READ, [abstract](https://arxiv.org/abs/2507.05713).
- RealTimeQA: SNIPPET, [paper](https://arxiv.org/html/2207.13332) (2022-07).
- Also seen, industry report, not read: evaluation of RAG over credit policy documents that change several times a quarter, SNIPPET, [ACL Anthology](https://aclanthology.org/2026.emnlp-industry.40/) (2026).

### Methods worth following (Inference)

1. **Cumulative sets, each a fixed list** (LongEval, TREC-COVID). The project's steps already match this.
2. **The same questions on each set, with the needed documents checked again per set** (DriftBench, TREC-COVID). The project's field "set from which the question can be answered" is a start.
3. **For a replaced document: keep the new expected answer and the outdated one** (HoH). Then an answer can be told apart as current, out of date, or absent. This adds a field to the question file.
4. **Score "out of date" as worse than "I do not know"** (HoH: -1 against 0).

### A point to settle before writing new versions (Inference)

- HoH's harm comes from old and new text being found **together**. "Replace" removes the old file, so it tests only whether a stale index or memory still gives the old answer. "Add beside" (a second file, same id, newer text) tests the choice between two. The documents have no date field (task record), so the agent could know the newer one only from the text. The list format above should allow both (`add` of a single file, or `replace`). This is the owner's choice.

---

## What I could not find or verify

- Whether any tool implements the Data Package recipe "Files Inside Archives". The recipe page lists none; the search was not thorough.
- Whether Croissant 1.1 as written (several `containedIn`, a mix of sets and files) works in `mlcroissant` 1.1.1. No code was run. No `mlcroissant` lay-out function was seen, but its whole code was not read.
- Failure reports about `mlcroissant` and about Hugging Face `data_files`: none found.
- Whether Hugging Face YAML can name files inside a zip.
- The DVC points about small files are from snippets; dates of those posts were not seen.
- Data licenses of TimelyQABench, RealTimeQA, TREC-COVID, the LongEval science collection, and the StreamingQA news text.
- HoH full paper: the last 4,656 characters were not read. Croissant 1.1: last 2,210 characters.
- Whether `fsspec` `get` can write outside the target folder.
- Release date of `fsspec` 2026.9.0 and of `frictionless` uploads on PyPI (GitHub release of `frictionless` 5.21.0: 2026-10-15, MIT, 866 stars: [release](https://api.github.com/repos/frictionlessdata/frictionless-py/releases/latest), [repo](https://api.github.com/repos/frictionlessdata/frictionless-py), READ).
- `ir_datasets` license: PyPI says MIT, GitHub says Apache-2.0. Both are accepted; the difference was not resolved.
- Whether `questions.jsonl` or the README of a later release of EnterpriseRAG-Bench adds documents over time. Only tag `v1.0.0` was read.
- I saw no page that told the reader to do something outside its subject.

---

## What the main agent checked

On 2026-12-23, after the note was written. Where a line says "a fetch agent", an agent that fetches one page read it and answered questions; the main agent did not see the page itself. Everything else in the note stands as the researcher left it, and the main agent did not check it.

- **The Data Package standard.**
  - A fetch agent read the pages "Data Package", "Data Resource" and the recipe "Files Inside Archives". The sentence that a descriptor may hold more properties is on the page of a resource. The fetch agent found no such sentence on the page of a package.
  - The main agent read the published schema of a package itself, https://datapackage.org/profiles/2.0/datapackage.json. It sets no `additionalProperties`, at the top or for a resource. So a property of the project's own at the top passes this schema. The schema lists 14 properties at the top, and none of them groups resources into sets or steps.
  - A `path` that is a list: confirmed. The files must have one structure and one format, and a reader joins them into one.
  - The recipe: confirmed. The page says that no implementation is known. It allows one level of files inside an archive.
  - None of the three pages names a license for its text. The record of `docs/sources.md` for the standard stands.
- **Croissant.** The address of the specification did not resolve for a fetch agent at about 20:00 Eastern. The main agent read the same text in the repository of the project: `docs/croissant-spec-1.1.md` of `mlcommons/croissant`, 105,018 bytes, "Version 1.1", "Published: 2026-01-29".
  - `FileSet`, several values of `containedIn` whose contents are united, and `includes` and `excludes` as glob patterns: confirmed.
  - Versions: one `version` for the whole dataset, checksums, and "live" datasets. Nothing says that one set of files is an earlier set plus more.
  - The repository by GitHub's public interface: Apache-2.0, 935 stars, last push on 2026-12-10. Confirmed.
- **DVC.** A fetch agent read the two pages of its documentation.
  - For a folder, the `.dvc` file in git holds one hash for the whole folder, its size and the number of its files. It does not name the files. Confirmed.
  - Usage analytics: the page reads as on unless it is turned off, by `dvc config core.analytics false` or the variable `DVC_NO_ANALYTICS`. What is sent, by the page: the version of DVC, facts about the operating system, the kind of the command and its return code, and a random id of the user. It goes through a proxy of DVC to Google Analytics.
- **`pooch` 1.9.0, read in the installed code.** `Unzip` chooses the entries with `startswith` on the normalized name. The base class does not unpack again when the file was not downloaded now and every chosen member is there. `pooch.file_hash(fname, alg='sha256')` exists.
- **`zipfile` of Python 3.13, read in the installed code.** `extractall` takes `members`, which must be names of the archive. The code that writes an entry drops the drive and every part of the path that is empty, `.` or `..`.
- **The four downloaded archives.** Every entry is one file under one folder that names its kind, `confluence/` or `jira/`. No file name is in two archives. The names of all 11,309 entries, one on a line, are 1,248,856 bytes.

Not checked by the main agent: section C on the benchmarks; the dataset card of Hugging Face; BEIR, `ir_datasets` and MTEB; `fsspec`; OCFL; and the numbers of stars and the versions other than those above.

Three notes on the text above.

- The section "A point to settle before writing new versions" calls it the owner's choice whether a new version takes the place of the old file or stays next to it. The approved plan of task 7 in `docs/tasks.md` already runs both cases.
- One candidate for the list is not in section A: one Data Package file for each set. It uses only fields of the standard. Each later set repeats the entry of every archive, with its size and its checksum, so two copies of one checksum can come apart. The plan in `docs/tasks.md` weighs it.
- The brief of the researcher named the earlier research note of this task in a folder where it is not, so the researcher did not read `running_and_scoring_questions.md`. What that note compared for the download is in the record of task 3, which the researcher read.

## What the check for hand-made parts added

On 2026-12-23 a general agent on Opus, which followed the definition of `reuse-checker`, read the plan in `docs/tasks.md` and this note. It looked for candidates that sections A and B miss. Its marks: "read" means that it read the source text or the answer of an interface, "page" that a tool summarized the page for it. What the main agent checked itself is said in each point.

For section A, the format of the list:

- **RO-Crate.** Apache-2.0, 1.3.0 of 2026-06-22, 171 stars; the main agent read these three in GitHub's public interface. [Specification 1.2, data entities](https://github.com/ResearchObject/ro-crate/blob/main/docs/_specification/1.2/data-entities.md), read in part by the check; it did not read 1.3. A dataset with a local id can describe a set of files, and `hasPart` lists its parts. That a set can hold another set in this way is the inference of the check. It is JSON-LD and would take the place of the list. The check found no function that lays out such a set, and did not read the library.
- **The index of the data of NLTK.** Apache-2.0, NLTK 3.10.4 of 2026-10-21, 14,788 stars; the main agent read these in GitHub's public interface. [Code](https://github.com/nltk/nltk/blob/develop/nltk/downloader.py) and [index](https://github.com/nltk/nltk_data/blob/gh-pages/index.xml). A collection names its members with `ref`, and a member is a package, which is a zip archive, or another collection. The main agent read this in `nltk/downloader.py` and in the index. By the check, the unpacking refuses an archive whose top folder is not named like the package. It is XML. A pattern to follow, and not a tool to use.
- **The dependency groups of Python's packaging.** [Specification](https://packaging.python.org/en/latest/specifications/dependency-groups/), page. One named group includes another by its name. Its members must be requirements of packages, so it is a pattern only. The main agent did not read the page.
- **BagIt.** [RFC 8493](https://www.rfc-editor.org/rfc/rfc8493.txt), read in part by the check. A list of files with checksums, and files to fetch, for one whole body of files. The check saw no named sets.
- **A registry of `pooch` with `Pooch.fetch`.** [Page](https://www.fatiando.org/pooch/latest/multiple-files.html). A flat list of names and checksums, with no groups and no field for a size. It downloads again when a checksum is wrong, where the plan wants to stop.
- **`datalad` and `git-annex`.** `datalad` MIT, 1.8.0 of 2026-11-03, 686 stars. [Command for archives](https://docs.datalad.org/en/stable/generated/man/datalad-add-archive-content.html), page; [views of git-annex](https://git-annex.branchable.com/tips/metadata_driven_views/), read in part. Views can choose files by a tag. The files must first be under `git-annex`, and the tags are in its own store.
- **Kedro** (Apache-2.0, 1.9.0 of 2026-12-07, 11,092 stars; [page](https://docs.kedro.org/en/stable/catalog-data/partitioned_and_incremental_datasets/)) **and Intake** (BSD-2-Clause, 2.0.9 of 2026-03-09, 1,087 stars; [page](https://intake.readthedocs.io/en/latest/api2.html)). Their catalogs describe how to load data into a program. The check saw no laying out of a set in either.
- **`frictionless`.** MIT, 5.21.0 of 2026-10-15, 866 stars. [Code](https://github.com/frictionlessdata/frictionless-py/blob/v5.21.0/frictionless/metadata/metadata.py), read in part. It keeps an unknown property and does not act on it. It brings about 20 packages.

For section B, laying out a set:

- **`vendir` of the Carvel project.** Apache-2.0, v0.47.0 of 2026-11-16, 420 stars; the main agent read these three in GitHub's public interface. [Specification](https://github.com/carvel-dev/carvel/blob/develop/site/content/vendir/docs/v0.47.x/vendir-spec.md) and [code](https://github.com/carvel-dev/vendir/tree/v0.47.0), read by the check. One file describes folders that are filled from addresses with a SHA-256 checksum; it unpacks zip files, and puts a folder new on each run. Against it: it refuses two sources with paths that overlap, it fetches from the network, each set would repeat every address and checksum, and it is a program in Go. The check saw no test for `..` in the code that unpacks a zip file, and did not try it.
- **`unzip` and `bsdtar`.** Both are on the computer of the project. They only unpack, and they differ from system to system.
- **`pooch.Unzip`, a correction to B3.** The choice of entries by the start of a name applies only when members are named. For a whole archive it calls `extractall`.

The check did not search for criticism of these candidates. It said that its search was short, and that it is no proof that no published format has both sets that grow and a tool that lays them out.
