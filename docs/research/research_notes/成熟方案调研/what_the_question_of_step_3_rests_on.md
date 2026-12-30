# What the question of step 3 rests on

Step 3 of task 9. Date: 2026-12-30. The plan is in `docs/tasks.md`.

Step 3 is one question to the owner on the downloads of step 4. The same dialog asks about
the browser of the tests, and which rule holds for a thing that a tool fetches when it runs.
**The question was not asked when this note was written.** The note records the facts. It
gives no recommendation and no judgment on terms.

The owner answered the question later on 2026-12-30. The answers, and what the main agent
found in Docker Desktop before it asked, are under step 3 of the plan of task 9 in
`docs/tasks.md`. This note was not changed after the answers, but for this paragraph.

MB is 1,000,000 bytes. A size is that of the packed file as it travels, unless a line says
"unpacked".

## Result in short

- The build of the image for Linux on x86-64 downloads about 380 to 382 MB, and the packages
  of npm on top. The build for ARM adds about 274 to 276 MB.
- The other reads of step 4 download about 361 MB: Syft, 34 wheels, the browser and `ffmpeg`.
  Two compiled packages of npm come on top. Only their unpacked size was found, 31.2 MB.
- Together: about 742 to 744 MB for x86-64 only, and about 1,016 to 1,020 MB with the build
  for ARM. The packages of npm of the build and the two compiled packages are not in these
  sums, because their packed size was not found.
- The browser of the tests has a file `ABOUT` that points to terms of Google. Google names no
  license for the program on its pages of Chrome for Testing. Six ways to go on were read,
  the present one among them. The tests were tried in none of the other five. The comparison is
  not complete: see "What the comparison lacks".
- The rule for a tool in `AGENTS.md` does not say what holds for a thing that a tool fetches
  when it runs. Three readings are below, each with its cost.
- Nothing was downloaded or installed for this note.

## Who read what

- **`researcher`** read the sizes at the pages of the registries and of the releases, and the
  options for the browser. It ran on the model `sonnet`, as its definition names it. The pages
  came through a tool that gives an extract, so it saw no raw page. Its two reads stand near
  the end of this note.
- **The main agent** read the sizes of the wheels from the two lock files first, with a script
  that was replaced later. It asked the server of Playwright for the size alone of four files.
- **`implementer`** wrote this note. It read the sizes of the wheels again with
  `wheel_sizes_with_pylock.py`, and did the sums again from the bytes. It opened no web page and did not ask the
  server again.
- **`reuse-checker`** checked the sums of the wheels in another way, and `reviewer` read this
  note, both on 2026-12-30.
- The terms of the browser as it is on the computer are in the note
  `what_the_packages_of_the_checks_and_the_browser_hold.md`, "What goes into the question of
  step 3".

## The downloads

### For the image

| What | Where it comes from | For x86-64, MB | For ARM, MB | What it is for |
|---|---|---|---|---|
| `node:22-bookworm-slim`. The tag moves; last push 2026-12-19 | Docker Hub | 79.9, the copy for ARM | the same copy | The first stage of the `Dockerfile` builds the page. It runs on the CPU of the computer that builds, so one copy serves both builds (an inference from line 23) |
| `docker/dockerfile:1`. The tag moves; last push 2026-11-11 | Docker Hub | 13.9, the copy for ARM | the same copy | It reads the `Dockerfile`. One copy for both builds is an inference |
| `python:3.13-slim-bookworm`. The tag moves; last push 2026-12-19 | Docker Hub | 44.2 | 43.8 | The base of the image of the product |
| The image of uv 0.13.10 | `ghcr.io/astral-sh/uv`. The size was read at `astral/uv` on Docker Hub; that both are the same is not verified | 19.9 | 18.6 | It installs the wheels in the build. It is not in the final image |
| Six packages of Debian: the three that the `Dockerfile` names and three that they need | The mirrors of Debian 12 | 1.0, at most 3.0 | 0.9, at most 2.7 | Libraries for the driver of the database |
| The wheels of the product, without the group `dev`: 41 packages, the project itself not counted | PyPI | 30.8 | 26.2 | The packages of Python in the image |
| The packages of npm. The lock file names 328, and `npm ci` takes those for its system | The registry of npm | not found | the same download | The first stage runs `npm ci` |
| The release package of the runtime of the SDK, 1.0.129, of 2026-12-18 | The releases of `github/copilot-cli` on GitHub | 190.8 | 184.6 | The runtime that the agent needs |
| **Sum without the packages of npm** | | **380.4 to 382.4** | **274.2 to 276.0 more** | |

- The six packages of Debian: the higher number holds if two libraries that the base has are
  fetched again. `apt-get update` also fetches lists of packages. Their size was not read.
- The packages of npm on the owner's computer, 297 of the 328, hold 142.0 MB in 9,757 files
  and take 170 MB of the disk. How many a build on Linux takes was not counted.
- Docker Desktop builds the image. The owner answered on it on 2026-12-30: it stays in use.
  That is point 34 of "What waits for the owner" in `docs/status.md`. The question of step 3
  names that answer.
- Whether an image of today's lock file is on the owner's computer was not read. Docker
  Desktop was not running at about 01:50 on 2026-12-30, and the main agent did not start it.

### For the other reads

| What | Where it comes from | Size, MB | What it is for |
|---|---|---|---|
| Syft 1.58.0 for macOS on ARM, of 2026-12-16 | The releases of `anchore/syft` on GitHub | 28.5 | It lists what the image holds. Its own parts are read before the install |
| The wheels for Linux on x86-64 that the checks on GitHub install and that are not the wheel for macOS: 34 files of both lock files, each counted one time | PyPI | 210.5 | To read them. `backend/` has 15 of them, 103.1 MB; the largest is `playwright`, 48.2. `evaluation/` has 32, 161.6 MB; the largest is `pyarrow`, 62.7 |
| `@rolldown/binding-linux-x64-gnu` 1.2.19 and `lightningcss-linux-x64-gnu` 1.33.0 | The registry of npm | unpacked: 21.1 and 10.0. Packed: not found | The two compiled packages of npm that the checks on GitHub use. For ARM, unpacked: 19.0 and 8.9 |
| `chrome-headless-shell` 153.0.8010.12 for Linux on x86-64 | `cdn.playwright.dev/builds/cft/` | 119.8. For ARM: 120.3 | The copy that the checks on GitHub use |
| `ffmpeg`, revision 1011, for Linux on x86-64 | `cdn.playwright.dev`, which leads on to `playwright.download.prss.microsoft.com` | 2.4. For ARM: 1.7 | It comes with every browser that Playwright installs |
| **Sum without the two packages of npm** | | **361.1** | |

- The plan said "about 100 to 135 MB" for the browser and `ffmpeg` for Linux. By the server
  it is 122.2 MB for x86-64.
- Eight wheels for x86-64, 26.2 MB, are in both tables. The build of the image fetches them,
  and so does the read of the wheels.
- ScanCode Toolkit again, after a restart of the computer, is not part of the question. The
  owner said yes to it on 2026-12-30.
- A reserve, such as Trivy, is asked for when it is needed, as the plan says. No size of a
  reserve was read.

## The browser of the tests

### What was found on its terms

The note of step 2 has the facts with their sources. In short:

- The file `ABOUT` in the folder of the browser names "Google Chrome", says "All rights
  reserved" and points to the terms of service at `chrome://terms`.
- The published terms of Google for Chrome are an agreement of a company. They name neither
  Chrome for Testing nor the headless shell.
- What these terms limit, in short. A patent license for AVC video is only for the personal use
  of a consumer or for uses with no remuneration. The software may not be copied, changed or
  distributed. When the use is for an organization, an authorized representative must agree.
  There are requirements of age. Open-source terms can override parts of these terms. "What goes
  into the question of step 3" in the note of step 2 has each with its source.
- Google names no license for the program on the pages of Chrome for Testing. No text of
  Google was found that says which terms hold.
- A public question of 2025-11-04 on this has no answer.
- The same folder holds a license file with texts for 283 parts. Six of these parts have a
  patent text with conditions.

### The candidates

| Candidate | The terms of the program | What it costs |
|---|---|---|
| 1. Stay with `chrome-headless-shell`, as now | No license named by Google. `ABOUT` points to terms of Google | No work. The open point stays and is recorded |
| 2. The Firefox that Playwright downloads, 155.0 | Mozilla gives its programs out under MPL-2.0, which `AGENTS.md` has for a package that is used as it is. The license of the patches of Playwright as shipped was not verified | About 187 MB installed, by a sample in the documents of Playwright. The size of the download was not found. The tests were not tried in it. The install, the start of the browser in the test and the system libraries of the checks change. It brings `ffmpeg` too |
| 3. The WebKit that Playwright downloads, 26.6 | LGPL and BSD. The list has BSD. The LGPL is a free license outside the list | About 180 MB installed, by the same sample. The size of the download was not found. The tests were not tried in it. The same changes as for Firefox. It brings `ffmpeg` too. Reports of crashes on Linux, seen in search results only |
| 4. Chrome or Edge that is on the machine already, through `channel` | Agreements of Google or of Microsoft | No download on the runner of GitHub. On the owner's computer it must be there or be installed by hand; nobody looked. The version moves by itself, so a run can change with no change in the repository (an inference) |
| 5. A Chromium with no Google branding, through `executable_path` | The source is under BSD, with parts under other licenses. For the built program it depends on who built it | Playwright says "use at your own risk". The owner's computer and the runner would likely need builds of different makers |
| 6. Playwright 1.56, which downloaded builds of Chromium that were its own, by an extract of a search and the wording of a release note; not verified | Not verified | Chromium 141, about 12 versions behind 153, with no security fixes. The pin and the lock file change. It brings `ffmpeg` too |

What the test needs of a browser, as `researcher` read it: no interface that only Chromium has
is visible in `backend/tests/test_browser.py`. The report of a broken security policy and the
check of one header are the places where browsers could differ. Both are inferences.

### What the comparison lacks

The rule "Use mature outside work first" in `AGENTS.md` asks for more on each candidate than
the reads found. `reuse-checker` named the general gaps on 2026-12-30: the use by others, most release
dates, the download sizes of Firefox and WebKit, who builds each candidate, what data leaves
the machine, and the candidate with Selenium. The gaps of each single candidate below were
worked out by `implementer` from the read of `researcher`. Nothing was read to close them.

| Candidate | What is missing |
|---|---|
| All six | How widely each is used: no figure. What data leaves the machine: no source measured it. The table above does not say who builds each; the second read below does, where it was found |
| 1. `chrome-headless-shell` | The date of its latest release |
| 2. The Firefox of Playwright | The date of its release, the size of the download, and the license of the patches as shipped |
| 3. The WebKit of Playwright | The date of its release, the size of the download, and the license files of its folder |
| 4. Chrome or Edge on the machine | The dates of the releases, and what Chrome sends |
| 5. A Chromium with no Google branding | The dates of most releases, the size of most downloads, and who builds the one for Ubuntu |
| 6. Playwright 1.56 | The terms of its Chromium, and the size of the download |
| 7. The Firefox of Mozilla itself, driven by Selenium | Everything: it was not read |

Candidate 7 was named by `reuse-checker` and is not verified by a read. It needs another test
tool, so the browser test would be written again. Selenium is under Apache-2.0. `geckodriver` of
Mozilla is at 0.37.1 of 2026-07-20, with its license not verified. Mozilla gives its Firefox
programs out under MPL-2.0.

The question of step 3 asks only whether the browser stays for now. Before another browser is
chosen, `researcher` completes it, and the owner is asked again with the complete comparison.

### How others treat the build of Chrome for Testing

This is evidence of what others do. It is no authority on the terms.

- Nixpkgs, in its files for Playwright, declares no license for the browser, neither free nor
  unfree, and gives no reason.
- `OSSystems/artex-nix` wrote on 2026-12-16 that these builds "declare no license", and left
  open whether to mark them as unfree.
- `gominimal/pkgs` treats the headless shell as BSD-3-Clause and the full `chrome` bundle as
  not to be given on.
- `cutweave` has an open question, of 2026-12-01, on the source under BSD and the file `ABOUT`
  that points to terms of Google. The link is in the note of step 2.
- No decision of Debian, Fedora, Homebrew or conda-forge on this build was found.

## The rule for a thing that a tool fetches when it runs

`docs/status.md`, point 14 of "What waits for the owner", says that the rule for a tool does
not cover this. The browser is the case: Playwright, a tool under Apache-2.0, fetches it when
`playwright install` runs. Three readings:

| Reading | What it means | What it costs |
|---|---|---|
| It is a tool of its own | It needs a license of the list itself. For any other license the owner is asked first | More questions. It is clear for a large program of another maker, such as a browser |
| It is a part inside the tool that fetches it | It is recorded. The owner is asked first only when its terms limit who may use it or for what, or are no free or open-source license | Fewer questions. A whole program of another maker then counts as a "part" |
| No general rule | Each such thing is asked when it comes up | `AGENTS.md` does not change. The same question comes again |

A change of `AGENTS.md` needs the owner's yes, with the wording shown first.

## What was not read

- The packed size of any package of npm, and how many packages `npm ci` takes on Linux.
- The size of the image of uv at `ghcr.io` itself, and of the lists that `apt-get update`
  fetches.
- Whether an image of today's lock file is on the owner's computer.
- The license files of the Firefox and the WebKit of Playwright and of its older builds of
  Chromium. Nothing was downloaded.
- Whether the tests pass in another browser, and what data each browser sends.
- Which browsers are on the owner's computer.
- The parts inside Syft. They are read before its install.
- The rest is under "Not found or not verified" in each of the two reads below.

## What `researcher` read itself

Two reads, both on 2026-12-30. Every page and file was accessed on that day. The text of the
two parts is that of the agent: "I", "my" and "me" mean `researcher`, and "the main agent's
part" is the script below. `implementer` changed the headings, named this project's notes in
the place of scratch files, left out two names of persons, and corrected one slip: Playwright
1.56 is 7 minor versions behind 1.63, and the text had also said 3.

### The first read: the sizes of the downloads

Access date for every link: 2026-12-30. No package, image or binary was downloaded. MB = 1,000,000 bytes.

How to read the marks:
- "seen" = the number itself was in the answer of the fetch tool. That tool passes a page through a small model, so no page was read in full by eye. "Repository file" = read directly on disk.
- Kind of evidence: sizes are data that a registry or publisher states about its own files. None was measured here.
- "Inference" = my own reading, not stated by a source.

#### 1. Images named by the Dockerfile (compressed, as they travel)

| Image | linux/amd64 | linux/arm64 | Last push (amd64; publication date) | Source |
|---|---|---|---|---|
| node:22-bookworm-slim (tag moves) | 80.0 MB (79,973,632) | 79.9 MB (79,907,192) | 2026-12-19 | [Docker Hub tags](https://hub.docker.com/v2/repositories/library/node/tags/22-bookworm-slim) |
| python:3.13-slim-bookworm (tag moves) | 44.2 MB (44,207,665) | 43.8 MB (43,840,189) | 2026-12-19 | [Docker Hub tags](https://hub.docker.com/v2/repositories/library/python/tags/3.13-slim-bookworm) |
| ghcr.io/astral-sh/uv:0.13.10 (size read from Docker Hub astral/uv) | 19.9 MB (19,859,206) | 18.6 MB (18,597,947) | 2026-11-24 | [Docker Hub astral/uv](https://hub.docker.com/v2/repositories/astral/uv/tags/0.13.10) |
| docker/dockerfile:1 (tag moves) | 15.2 MB (15,186,336) | 13.9 MB (13,933,831) | 2026-11-11 (tag last pushed 2026-11-20) | [Docker Hub tags](https://hub.docker.com/v2/repositories/docker/dockerfile/tags/1) |
| Sum of the four | 159.2 MB (159,226,839) | 156.3 MB (156,279,159) | | my addition |

All sizes seen. The pages give the field `size`; that it means compressed layers is inference.

uv: the [GitHub package page](https://github.com/astral-sh/uv/pkgs/container/uv) (undated) states no size. That the ghcr.io image has the same layers as astral/uv on Docker Hub is **unverified**. The [uv Docker guide](https://docs.astral.sh/uv/guides/integration/docker/) (undated) names only ghcr.io.

Unpacked sizes, "virtual size", amd64 only, from the files of docker-library/repo-info (images created 2026-12-19, seen): [node](https://raw.githubusercontent.com/docker-library/repo-info/master/repos/node/local/22-bookworm-slim.md) about 226.8 MB, [python](https://raw.githubusercontent.com/docker-library/repo-info/master/repos/python/local/3.13-slim-bookworm.md) about 120.31 MB. Not found for arm64, uv or dockerfile.

Which CPU is fetched (Dockerfile is a repository file; the rest is inference):
- Line 23 runs the node stage on `$BUILDPLATFORM`. On an Apple computer the arm64 node image is used for both targets, and `npm ci` fetches arm64 Linux packages.
- `docker/dockerfile:1` likely runs on the builder's CPU too. python and uv likely follow the target CPU.
- So both builds on an ARM Mac: node arm64 + dockerfile arm64 + python x2 + uv x2 = 220.3 MB (220,346,030).

#### 2. Debian 12 packages installed by apt-get (compressed .deb; units as the page writes them, kB)

| Package | amd64 download / installed | arm64 download / installed | In python base image (amd64)? |
|---|---|---|---|
| [libltdl7](https://packages.debian.org/bookworm/libltdl7) (named) | 383.8 / 421.0 | 383.1 / 449.0 | not listed |
| [libkrb5-3](https://packages.debian.org/bookworm/libkrb5-3) (named) | 324.5 / 1,077.0 | 308.1 / 1,164.0 | not listed |
| [libgssapi-krb5-2](https://packages.debian.org/bookworm/libgssapi-krb5-2) (named) | 132.0 / 425.0 | 121.2 / 422.0 | not listed |
| [libk5crypto3](https://packages.debian.org/bookworm/libk5crypto3) | 77.8 / 261.0 | 78.0 / 277.0 | not listed |
| [libkeyutils1](https://packages.debian.org/bookworm/libkeyutils1) | 8.6 / 40.0 | 8.6 / 84.0 | not listed |
| [libkrb5support0](https://packages.debian.org/bookworm/libkrb5support0) | 32.4 / 134.0 | 31.8 / 150.0 | not listed |
| [libcom-err2](https://packages.debian.org/bookworm/libcom-err2) | 19.6 / 55.0 | 19.5 / 103.0 | listed |
| [libssl3](https://packages.debian.org/bookworm/libssl3) | 1,992.1 / 6,042.0 | 1,786.3 / 5,990.0 | listed |
| libc6 | size not read | size not read | listed |

- Sizes and dependencies seen. The pages are undated; versions seen include krb5 1.20.1-2+deb12u5 and libssl3 3.0.22-1~deb12u2.
- "Listed" comes from the [repo-info file of the python image](https://raw.githubusercontent.com/docker-library/repo-info/master/repos/python/local/3.13-slim-bookworm.md) (image created 2026-12-19, amd64 only). That arm64 is the same is inference.
- libssl3 on armel/mipsel also needs libatomic1; this does not apply here.

Totals (my addition):
- Without the three the base has: **amd64 959.1 kB (about 1.0 MB), arm64 930.8 kB (about 0.9 MB)**. Installed: 2,358 kB and 2,546 kB.
- Upper end, if libssl3 and libcom-err2 were fetched again: amd64 2,970.8 kB (3.0 MB), arm64 2,736.6 kB (2.7 MB).
- `apt-get update` also fetches package index lists. Their size was not read.

#### 3. Runtime of the SDK, version 1.0.129 (compressed .tgz)

Version and address form: repository file `copilot/_cli_version.py`. Sizes seen at the [release API](https://api.github.com/repos/github/copilot-cli/releases/tags/v1.0.129), published 2026-12-18.

| File | Bytes |
|---|---|
| github-copilot-1.0.129-linux-x64.tgz | 190.8 MB (190,767,738) |
| github-copilot-1.0.129-linux-arm64.tgz | 184.6 MB (184,649,567) |
| SHA256SUMS.txt | 1,748 |

Both: 375.4 MB (375,417,305). Address: `https://github.com/github/copilot-cli/releases/download/v1.0.129/<file>`. Unpacked size not found (not on the release API answer).

#### 4. Syft

[Latest release API](https://api.github.com/repos/anchore/syft/releases/latest): v1.58.0, published 2026-12-16. `syft_1.58.0_darwin_arm64.tar.gz` = **28.5 MB (28,497,959)**, compressed, seen. "About 28.5 MB" holds. Checksums file 2,690 bytes. Unpacked size not found. Address (GitHub's usual form, inference): `https://github.com/anchore/syft/releases/download/v1.58.0/syft_1.58.0_darwin_arm64.tar.gz`.

#### 5. npm packages for Linux (UNPACKED sizes)

Versions: repository file `frontend/package-lock.json`. `dist.unpackedSize` seen.

| Package | Unpacked |
|---|---|
| [@rolldown/binding-linux-x64-gnu 1.2.19](https://registry.npmjs.org/@rolldown/binding-linux-x64-gnu/1.2.19) | 21.1 MB (21,118,337) |
| [@rolldown/binding-linux-arm64-gnu 1.2.19](https://registry.npmjs.org/@rolldown/binding-linux-arm64-gnu/1.2.19) | 19.0 MB (18,951,020) |
| [lightningcss-linux-x64-gnu 1.33.0](https://registry.npmjs.org/lightningcss-linux-x64-gnu/1.33.0) | 10.0 MB (10,048,780) |
| [lightningcss-linux-arm64-gnu 1.33.0](https://registry.npmjs.org/lightningcss-linux-arm64-gnu/1.33.0) | 8.9 MB (8,909,709) |

Per CPU: x64 31.2 MB, arm64 27.9 MB (unpacked). The packed size was not stated in any of the four version documents as the tool reported their `dist` fields. The registry pages give no publication date in what was read. Download address: the `resolved` field of the lock file.

#### 6. Browser and ffmpeg for Linux

Repository files: `playwright/driver/package/browsers.json` (chromium-headless-shell revision 1243, browser 153.0.8010.12; ffmpeg revision 1011), `playwright/driver/package/lib/coreBundle.js` (Playwright 1.63.0, lines 32652-32661, 32803-32810, 32876-33029), `scripts/setup.sh` line 36 (`playwright install --only-shell chromium`, so the full Chrome is not fetched).

Addresses (path from the file; joined to the host by me):
- Browser x86-64: `https://cdn.playwright.dev/builds/cft/153.0.8010.12/linux64/chrome-headless-shell-linux64.zip`
- Browser ARM: `https://cdn.playwright.dev/builds/cft/153.0.8010.12/linux-arm64/chrome-headless-shell-linux-arm64.zip`
- ffmpeg x86-64: `https://cdn.playwright.dev/dbazure/download/playwright/builds/ffmpeg/1011/ffmpeg-linux.zip`
- ffmpeg ARM: `https://cdn.playwright.dev/dbazure/download/playwright/builds/ffmpeg/1011/ffmpeg-linux-arm64.zip`
- ffmpeg mirrors in the same file: `https://playwright.download.prss.microsoft.com/dbazure/download/playwright/...` and `https://cdn.playwright.dev/...`

Browser size, compressed zip, seen in the object metadata of Google's Chrome for Testing bucket (objects created 2026-08-25):
- x86-64: **119.8 MB (119,809,080)**, [metadata](https://storage.googleapis.com/storage/v1/b/chrome-for-testing-public/o/153.0.8010.12%2Flinux64%2Fchrome-headless-shell-linux64.zip)
- ARM: **120.3 MB (120,278,638)**, [metadata](https://storage.googleapis.com/storage/v1/b/chrome-for-testing-public/o/153.0.8010.12%2Flinux-arm64%2Fchrome-headless-shell-linux-arm64.zip)
- That Playwright's CDN serves the same file is inference.

ffmpeg size: **not found**. No page states it. The server can be asked for the size alone.

#### Not found or not verified

- ffmpeg size, both CPUs.
- Size of the uv image at ghcr.io itself (read at Docker Hub's copy; identity unverified).
- Unpacked sizes: arm64 images, uv, dockerfile, runtime, Syft, browser.
- Packed size of the four npm packages.
- Package list of the arm64 python base image.
- Which versions apt will really install on the day (the security repository may be newer).
- Whether the CDN of Playwright serves a file of the same size as Google's bucket.
- Not in this read: wheels and other npm packages (lock files, main agent's part); which CPU the runners of GitHub use.
- No criticism or failure reports were searched: the task was a read of sizes.

#### Exactly what was read

Repository (read only): `Dockerfile` whole; `_cli_version.py` whole; `browsers.json` whole; `coreBundle.js` by search and two short ranges; `playwright/driver/package/package.json` version line; matching entries of `frontend/package-lock.json`; search of `scripts/` and `frontend/package.json` for "playwright"; `docs/tasks.md` lines 2985-3014. The brief named `browsers.json` for Playwright; `coreBundle.js`, its `package.json` and `setup.sh` were read in addition to find the addresses.
Web: the links above.

### The second read: the options for the browser of the tests

Access date for every link and file: 2026-12-30. No recommendation and no judgment of the terms.

Marks:
- **[file]** read on this computer (measured data).
- **[tool]** web page read through a fetch tool that answers with an extract or summary. Words in quotation marks are as the tool returned them. I saw no raw page. The tool did not read very long pages to the end.
- **[snippet]** seen only in search results (a search tool's summary).
- **[mine]** my inference.
- Kind of evidence: "vendor" = claim or legal text of the maker or a project about itself; "person" = one person's or one project's experience or reading.
- "n/s" = no publication date stated or returned.

The earlier read of the terms of the present build is in the note `what_the_packages_of_the_checks_and_the_browser_hold.md`, "The first read: the terms of the browser and of `ffmpeg`". It is not repeated.

"List" below = the licenses named in `AGENTS.md`, "Hard limits": MIT, Apache-2.0, BSD, and for an installed package also BlueOak-1.0.0, Unlicense, MIT-0, 0BSD, MPL-2.0, CC-BY-4.0, ISC, PSF-2.0, Zlib, CC0-1.0, CNRI-Python. The browser is a "tool" there: the tool itself needs a license of the list; for parts inside a tool the list does not apply.

#### What the test needs of a browser [file]

`backend/tests/test_browser.py`, `scripts/setup.sh`, `scripts/check.sh`, `.github/workflows/checks.yml`:
- `playwright.chromium.launch()` with no argument: headless, bundled headless shell.
- Pages on `http://127.0.0.1`; goto, reload, locators by role/label/text, fill, click, auto-waiting `expect`, text that arrives in pieces, console events.
- `add_init_script`, `expose_function`, `set_content`, `evaluate`, `response.headers_array()` (checks one empty `Server` header), the `securitypolicyviolation` event with `effectiveDirective` and the full `blockedURI`.
- No screenshots, video, audio, codecs or CDP calls seen in the file.
- Sign-in uses the header `Authorization: Bearer` (`backend/app/login.py`, `dependencies.py`); no `set_cookie` found in `backend/app`.
- `checks.yml`: `runs-on: ubuntu-latest`, then `playwright install-deps chromium`.
- `setup.sh` installs nothing outside lock files except the runtime and this browser; `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD` already skips the browser.
- **[mine]** No Chromium-only API is visible. Whether all tests pass in Firefox or WebKit was not tried; the CSP event and header checks are the places where engines could differ.

#### Facts about Playwright that apply to several candidates

- Installed 1.63.0 [file `browsers.json`]: chromium 153.0.8010.12, firefox 155.0 (rev 1543), webkit 26.6 (rev 2359; older rev only for macOS 14), ffmpeg 1011. Released 2026-09-15; latest is 1.66.1 of 2026-12-18 ([PyPI](https://pypi.org/project/playwright/1.63.0/), vendor [tool]).
- Installing **any** of Playwright's browsers also installs its ffmpeg: `lib/coreBundle.js` lines 33842-33850 [file]. So candidates 1, 2, 3 and 6 bring ffmpeg (LGPL 2.1 text; open points in the earlier read). With 4 or 5 nothing has to be downloaded by Playwright [mine].
- `executable_path`: "Playwright only works with the bundled Chromium, Firefox or WebKit, use at your own risk." ([API docs](https://playwright.dev/python/docs/api/class-browsertype), n/s, vendor [tool]). The `channel` entry carries no such wording.
- Channels `chrome`, `msedge` and their beta/dev are supported; Firefox and WebKit: "Playwright doesn't work with the branded version" of Firefox or Safari ([browser docs](https://playwright.dev/python/docs/browsers), n/s, vendor [tool]).
- Differences: the docs warn that the new headless mode differs from the headless shell, "so expect different behavior in some cases"; codecs "vary substantially between Linux, macOS and Windows"; bundled Chromium is ahead of the stable channels (same page [tool]). I found no general statement on tests that pass in one engine and fail in another.
- Disk size: a sample on the same page shows about 281M Chromium, 187M Firefox, 180M WebKit (installed, not download size; which build and system n/s) [tool].
- Switches Playwright 1.63 passes to Chromium-based browsers include `--disable-background-networking`, `--disable-component-update`, `--metrics-recording-only`, `--disable-sync`, `--disable-breakpad`, `--no-first-run` ([chromiumSwitches.ts v1.63.0](https://raw.githubusercontent.com/microsoft/playwright/v1.63.0/packages/playwright-core/src/server/chromium/chromiumSwitches.ts), vendor source [tool]). This is not proof that nothing is sent.

#### The candidates

##### 1. Stay: chrome-headless-shell of Chrome for Testing

- Built by Google; served from Playwright's CDN (earlier read).
- Terms: no license named for the binary by Google; folder has `ABOUT` (Google Chrome, all rights reserved, points to terms) and `LICENSE.headless_shell` (BSD text first). Not settled.
- Playwright: supported, the default. Change: none.
- Data sent: no source states it for this build; switches above apply.
- Criticism: the open terms question ([chromium-discuss](https://groups.google.com/a/chromium.org/g/chromium-discuss/c/KKJLGEzeeWU), 2025-11-04, no answer, person).
- Use: it is Playwright's default since 1.57 ([release notes](https://playwright.dev/python/docs/release-notes), date n/s, vendor [tool]).

##### 2. Firefox of Playwright

- Mozilla Firefox 155.0 with patches of the Playwright team; maintained by Microsoft's Playwright project.
- Terms: Mozilla says Firefox binaries are "made available under the terms of the MPL" ([Mozilla licensing](https://www.mozilla.org/en-US/foundation/licensing/), n/s, vendor [tool]); MPL 2.0 is in the list ("used as it is"). The same page speaks of "tight restrictions" on Mozilla names and logos (trademark, not copyright). **Not verified:** the license of Playwright's patches as shipped, the files in the downloaded folder, the branding of this build. No Playwright statement on terms of its builds found.
- Changes: `setup.sh` installs `firefox` instead of `--only-shell chromium`; the test launches `firefox`; `checks.yml` installs the system libraries for `firefox`; `docs/sources.md`.
- Download: from Playwright's CDN; download size not found. Paths exist for `mac15-arm64` and `ubuntu26.04-x64` (the latter uses the Ubuntu 24.04 build) [file, coreBundle.js 32948, 32972].
- Data sent: not found (no source on telemetry of Playwright's Firefox).
- Problems: older reports of very slow Firefox on macOS arm64 runners of GitHub ([bug 1893921](https://bugzilla.mozilla.org/show_bug.cgi?id=1893921), [bug 1964338](https://bugzilla.mozilla.org/show_bug.cgi?id=1964338), dates not seen, person [snippet]). They concern macOS runners; our checks run on Ubuntu.
- Use: one of Playwright's three engines (vendor). No usage figure looked up.

##### 3. WebKit of Playwright

- WebKit 26.6 from upstream with Playwright's patches; maintained by the Playwright project. On macOS and Linux it is not Safari.
- Terms: "open source software with portions licensed under the LGPL and BSD licenses" ([webkit.org](https://webkit.org/licensing-webkit/), n/s, vendor [tool]). BSD is in the list; **LGPL is a free license outside the list**. How the tool-itself rule reads a mixed license is for the owner. Contents and license files of the downloaded folder (it brings further libraries, above all on Linux) **not read**.
- Changes: as for Firefox, with `webkit`.
- Download: Playwright CDN; size not found.
- Data sent: not found.
- Problems: WebKit "loses its network process mid-test" on Linux ([tellma issue 155](https://github.com/tellma-ltd/tellma-platform/issues/155), person [snippet]); flaky drag-and-drop in Linux containers ([kie-tools issue 4018](https://github.com/apache/incubator-kie-tools/issues/4018), person [snippet]). Reports that WebKit drops `Secure` cookies on plain-HTTP loopback ([LAPTracker PR 648](https://github.com/daniro-san/LAPTracker/pull/648), person [snippet]); the project's sign-in uses no cookie [file], so [mine] these do not apply.
- The docs say WebKit is closest to Safari when run on macOS; availability of features varies by platform [tool].

##### 4. Google Chrome or Microsoft Edge already on the machine (`channel=`)

- Built and maintained by Google / Microsoft; updates itself; Playwright does not download it.
- On the runner: `ubuntu-latest` was scheduled to move to Ubuntu 26.04 between 2026-10-19 and 2026-11-19 ([GitHub changelog](https://blog.github.com/changelog/2026-09-17-ubuntu-26-generally-available-and-latest-migration/), 2026-09-17, vendor [tool]). The 26.04 image 20261214.36.1 lists Google Chrome 159.0.8154.58, Microsoft Edge 159.0.4402.55, Chromium 159.0.8154.0, Firefox 162.0 ([readme](https://raw.githubusercontent.com/actions/runner-images/main/images/ubuntu/Ubuntu2604-Readme.md), vendor [tool]). The 24.04 image 20261129.29.1 lists Chrome 158 and Edge 158 too. Which image the project's last run used: not checked.
- Terms, Chrome: agreement of Google, no free license ([Chrome terms](https://www.google.com/chrome/terms/), 2025-09-30; details and the AVC note in the earlier read).
- Terms, Edge: "Microsoft Software License Terms", last updated September 2026 ([Edge terms](https://explore.microsoft.com/edge/terms), vendor [tool]). Agreement of a company, no free license. On non-Windows: one instance, used by one person at a time; no publishing or copying beyond a backup; no reverse engineering; H.264/AVC patent notice for personal and non-commercial use of a consumer; it "periodically checks for updates, and downloads and installs them"; data as in the Microsoft Privacy Statement.
- Playwright: supported channels. The docs warn that enterprise browser policies may affect launch and control [tool].
- Changes: test passes `channel`; `setup.sh` downloads nothing (or skip variable); `checks.yml` likely needs no browser step [mine]. The owner's computer must have the browser (not looked), installed by hand, outside the lock files.
- Data sent: a branded browser with its own updater. What Chrome sends: not found ([privacy page](https://www.google.com/chrome/privacy/) returned no data list [tool]). Playwright's switches turn some traffic off.
- Problems: version moves without the project (runner image and auto-update), so a run can change with no change in the repository [mine]. Chrome and Edge have only the new headless mode ([Playwright issue 33566](https://github.com/microsoft/playwright/issues/33566) [snippet]). An Edge 145 `newContext()` failure is reported ([issue 39481](https://github.com/microsoft/playwright/issues/39481) [snippet], cause not checked).

##### 5. An unbranded Chromium from open source, by `executable_path`

"At your own risk" per the Playwright docs (above). The version is not the one Playwright 1.63 was built for (153). Data sent by any of these: not verified.

| Build | macOS arm64 | Ubuntu x86-64 | Who builds | Terms |
|---|---|---|---|---|
| Debian `chromium-headless-shell` | no | Debian package; not an Ubuntu package (a Debian container or repository would be needed [mine]) | Debian | BSD-3-Clause for `Files: *`, other parts incl. LGPL, MPL, Unicode |
| Fedora `chromium-headless` | no | no (Fedora, EPEL) | Fedora | BSD-3-Clause AND LGPL AND others |
| Ubuntu `chromium` | no | snap | Ubuntu/Canonical (not checked) | not read |
| Homebrew cask `chromium` | disabled 2026-09-01 | no | downloads chromium.org snapshots | not named |
| chromium.org snapshots | yes | yes | Google's build system | source BSD; binary: none named on the page |
| `ungoogled-chromium` | yes | portable tarball, .deb, Flatpak etc. (only portable and Debian/Ubuntu seen) | volunteers | project BSD-3-Clause |

Sources and notes:
- Debian: version 156.0.8078.159-1~deb13u1, amd64 download 67,765 kB, installed 230,209 kB ([package page](https://packages.debian.org/trixie/chromium-headless-shell), n/s, vendor [tool]); [copyright file](https://metadata.ftp-master.debian.org/changelogs//main/c/chromium/chromium_156.0.8078.159-1~deb13u1_copyright) (first 100,000 of 285,000 characters [tool]). Described as "old headless shell", the same mode as Playwright's shell. A run of 25 security fixes in late 2026 was reported [snippet].
- Fedora: 159.0.8154.112-1, license tag as above ([page](https://packages.fedoraproject.org/pkgs/chromium/chromium-headless/), n/s, vendor [tool]).
- Ubuntu: `chromium-browser` is a "Transitional package - chromium-browser -> chromium snap" ([packages.ubuntu.com, resolute](https://packages.ubuntu.com/resolute/chromium-browser), n/s [tool]). Problems with tools and the snap: confinement blocks profile writes or launch ([Snap forum](https://forum.snapcraft.io/t/snap-which-chromium/17278), [Launchpad 2026200](https://bugs.launchpad.net/bugs/2026200), person [snippet], dates not seen).
- Homebrew: `disable! date: "2026-09-01", because: :fails_gatekeeper_check`; URL is `download-chromium.appspot.com ... ?type=snapshots` ([cask file](https://raw.githubusercontent.com/Homebrew/homebrew-cask/main/Casks/c/chromium.rb), vendor [tool]).
- Snapshots: "made available on a best-effort basis", "built from arbitrary revisions", no auto-update; the page states no terms ([chromium.org](https://www.chromium.org/getting-involved/download-chromium/), n/s [tool]). Downloaded Mac builds can be blocked by Gatekeeper ([mac_arm64.md](https://chromium.googlesource.com/chromium/src/+/lkgr/docs/mac_arm64.md) [snippet]). Chromium [LICENSE](https://chromium.googlesource.com/chromium/src/+/main/LICENSE) is BSD text [tool].
- **The runner's preinstalled "Chromium" is such a snapshot**, fetched from Google's `chromium-browser-snapshots` bucket ([install script](https://raw.githubusercontent.com/actions/runner-images/main/images/ubuntu/scripts/build/install-google-chrome.sh), vendor source [tool]). Whether its folder holds Google API keys, an `ABOUT` or other notices: not verified.
- ungoogled-chromium: [LICENSE](https://raw.githubusercontent.com/ungoogled-software/ungoogled-chromium/master/LICENSE) BSD-3-Clause, 2015-2026 [tool]. Binaries are "NOT official", "authenticity cannot be guaranteed" ([binaries page](https://ungoogled-software.github.io/ungoogled-chromium-binaries/), n/s, vendor [tool]); portable Linux x86-64 listed at 159.0.8154.112-1; its macOS arm64 page is stale (130). The macOS repository released 159.0.8154.112-1.1 on 19 December, notarized with a personal Apple Developer ID ([releases](https://github.com/ungoogled-software/ungoogled-chromium-macos/releases) [tool]). Homebrew cask `ungoogled-chromium` is not disabled ([page](https://formulae.brew.sh/cask/ungoogled-chromium) [tool]). The Ubuntu side and the macOS side come from different builders.
- What would change: the test reads a browser path from configuration; `setup.sh` stops downloading; each machine gets the browser another way (by hand, Homebrew, a package step or a pinned download in `checks.yml`) [mine]. The browser version is then not pinned by Playwright's lock [mine].

##### 6. An older Playwright (before 1.57)

- 1.56.0, released 2025-11-11, Chromium 141.0.7390.37, Firefox 142.0.1, WebKit 26.0, Python 3.9-3.13 ([PyPI](https://pypi.org/project/playwright/1.56.0/), vendor [tool]).
- Downloads from `builds/chromium/<rev>/chromium-headless-shell-{linux,mac-arm64}.zip` on Microsoft's CDN ([registry v1.56.0](https://raw.githubusercontent.com/microsoft/playwright/v1.56.0/packages/playwright-core/src/server/registry/index.ts), vendor source [tool]). That these were Playwright's own builds of open-source Chromium: [snippet] and the release note that 1.57 moved "rather than Chromium".
- **Terms of those binaries: not verified.** I did not download or read the folder, and found no statement by Playwright. Whether it holds an `ABOUT` file: unknown.
- Cost: Chromium 141 is about 12 major versions behind 153 and gets no security fixes; 1.56 is 7 minor versions behind 1.63. The test loads only local pages [file]. Ubuntu 26.04 support of 1.56: not checked, and the runner is scheduled to be 26.04 (a possible blocker [mine]; pinning `ubuntu-24.04` is the other way).
- Security of Playwright itself: CVE-2025-59288 (browser install scripts with `curl -k` on macOS) is fixed in 1.55.1, so 1.56 has the fix ([OSV](https://osv.dev/vulnerability/CVE-2025-59288) [snippet]).
- Changes: the pin in `backend/pyproject.toml` and the lock file.

#### How others treat the build of Chrome for Testing

- **Nixpkgs:** its Playwright expressions for [chromium](https://raw.githubusercontent.com/NixOS/nixpkgs/master/pkgs/development/web/playwright/chromium.nix) and [headless shell](https://raw.githubusercontent.com/NixOS/nixpkgs/master/pkgs/development/web/playwright/chromium-headless-shell.nix) have no `meta` or `license` block; [driver.nix](https://raw.githubusercontent.com/NixOS/nixpkgs/master/pkgs/development/web/playwright/driver.nix) names only `asl20` for Playwright (n/s [tool]). So neither free nor unfree is declared for the browsers. No reason stated. Branded `google-chrome` is marked unfree [snippet].
- **OSSystems/artex-nix** ([PR 3](https://github.com/OSSystems/artex-nix/pull/3), 2026-12-16, merged, one project): "the Chrome for Testing builds declare no license"; `ABOUT` says "All rights reserved"; the choice between no license field and `unfree` was left open [tool].
- **gominimal/pkgs** (earlier read): treats the headless shell zip as BSD-3-Clause and redistributable, the full `chrome` bundle as not ([issue 684](https://github.com/gominimal/pkgs/issues/684), [PR 718](https://github.com/gominimal/pkgs/pull/718), [PR 928](https://github.com/gominimal/pkgs/pull/928), 2026).
- **Debian and Fedora:** ship their own builds from source (above). No decision or reason about Chrome for Testing found.
- **Homebrew:** no `chrome-for-testing` cask found (two addresses gave 404, search found none; not proof of absence). The [`chromedriver`](https://formulae.brew.sh/cask/chromedriver) cask is deprecated, disable date 2026-09-01 [snippet]; I saw no license reason.
- **conda-forge:** nothing found.

#### Not found or not verified

- Terms or license files of Playwright's Firefox and WebKit folders, of its patches as shipped, and of the pre-1.57 Chromium builds. Nothing was downloaded.
- Any Playwright statement on the terms of its browser downloads.
- Download sizes of Playwright's builds, snapshots, ungoogled and Chrome/Edge (only installed-size sample and Debian sizes).
- What data any candidate actually sends while running. No source measured it.
- Whether the tests pass in any other candidate. Nothing was run.
- Which browsers are on the owner's computer (not looked at, as told).
- Licenses inside the runner's Chrome, Edge and Chromium installs; the runner's snapshot terms.
- The image the project's last CI run used.
- A Debian, Fedora, Homebrew or conda-forge decision about Chrome for Testing.
- Publication dates of most vendor pages.
- XtraDeb and other third-party Ubuntu repositories, Flathub builds, other unbranded builds (for example Thorium): not read.

#### Read

Files: the brief; the earlier read of the terms; in the worktree `backend/tests/test_browser.py`, `scripts/setup.sh`, `.github/workflows/checks.yml`, matches in `scripts/check.sh`, `backend/app`, `backend/pyproject.toml`; Playwright's `browsers.json` and parts of `lib/coreBundle.js`.

Web pages [tool]: the ones linked above with that mark. Searches: the summaries marked [snippet].

## The commands and the small files

A restart of the computer clears the scratch folder, so the text stands here. `R` is the root
of the repository and `S` is the scratch folder.

### The sizes of the wheels

Two outside parts do the work, and a small script connects them. `uv export` writes the lock
file in the standard form `pylock.toml`, with the size of each wheel. `Pylock.select` of
`packaging` picks the packages and the wheels for a platform. `packaging` has it since 26.1.
Version 26.4 is installed in `backend/.venv` already, and its `METADATA` there names the
license `Apache-2.0 OR BSD-2-Clause`. Nothing is downloaded.

The first read used another script, with a loop of its own that picked the wheel, and a
pattern over the text of `uv tree`. `reuse-checker` found that a ready way exists for the
loop, and that the pattern missed `pwdlib` (9,881 bytes), because `uv tree` writes it as
`pwdlib[argon2] v0.4.2`.

`uv tree --show-sizes` does not fit. It ignores the platform: asked for Linux on x86-64, it
gives 21.3 MiB for `mssql-python-rs`, which is the wheel for macOS. The wheel for Linux has
11.9 MB.

`wheel_sizes_with_pylock.py`:

```python
"""Sums the sizes of the wheels that a lock file of uv gives one platform.

`uv export` writes the lock file in the standard form `pylock.toml`, with the
size of each wheel. `Pylock.select` of `packaging` picks the packages and the
wheels for a platform. Nothing is downloaded.

Use: wheel_sizes_with_pylock.py <folder of uv.lock> <platform> <dev or no-dev> [list]
"""

import subprocess
import sys
import tomllib

from packaging.markers import default_environment
from packaging.pylock import PackageWheel, Pylock
from packaging.tags import compatible_tags, cpython_tags, mac_platforms

PYTHON = (3, 13)


def linux(cpu: str, glibc_minor: int) -> list[str]:
    """The platform names for Linux, the newest glibc first.

    Written by hand, because `packaging` gives them only for the machine that
    it runs on.
    """
    old_names = {17: "manylinux2014", 12: "manylinux2010", 5: "manylinux1"}
    oldest = 5 if cpu == "x86_64" else 17
    names = []
    for minor in range(glibc_minor, oldest - 1, -1):
        names.append(f"manylinux_2_{minor}_{cpu}")
        if minor in old_names:
            names.append(f"{old_names[minor]}_{cpu}")
    return [*names, f"linux_{cpu}"]


LINUX = {"sys_platform": "linux", "platform_system": "Linux", "os_name": "posix"}
MACOS = {"sys_platform": "darwin", "platform_system": "Darwin", "os_name": "posix"}
PLATFORMS = {
    "linux-x86-64-glibc-2.36": (LINUX | {"platform_machine": "x86_64"}, linux("x86_64", 36)),
    "linux-arm-glibc-2.36": (LINUX | {"platform_machine": "aarch64"}, linux("aarch64", 36)),
    "linux-x86-64-glibc-2.39": (LINUX | {"platform_machine": "x86_64"}, linux("x86_64", 39)),
    "macos-arm": (MACOS | {"platform_machine": "arm64"}, list(mac_platforms((15, 0), "arm64"))),
}


def read_lock(folder: str, groups: str) -> Pylock:
    command = ["uv", "export", "--frozen", "--offline", "--format", "pylock.toml", "--no-emit-project"]
    if groups == "no-dev":
        command.append("--no-dev")
    text = subprocess.run(command, cwd=folder, check=True, capture_output=True, text=True).stdout
    return Pylock.from_dict(tomllib.loads(text))


def select(lock: Pylock, platform: str) -> tuple[dict[str, int], list[str]]:
    """The size of each wheel by its file name, and the packages with no wheel."""
    markers, names = PLATFORMS[platform]
    environment = default_environment() | markers
    tags = [*cpython_tags(PYTHON, platforms=names), *compatible_tags(PYTHON, "cp313", names)]
    wheels, others = {}, []
    for package, source in lock.select(environment=environment, tags=tags):
        if isinstance(source, PackageWheel):
            wheels[source.filename] = source.size
        else:
            others.append(package.name)
    return wheels, others


def show(sizes: list[int]) -> str:
    return f"{len(sizes)} wheels, {sum(sizes)} bytes, {sum(sizes) / 1_000_000:.1f} MB"


folder, platform, groups = sys.argv[1:4]
lock = read_lock(folder, groups)
wheels, others = select(lock, platform)
mac_wheels, _ = select(lock, "macos-arm")
different = {file: size for file, size in wheels.items() if file not in mac_wheels}
print(f"{folder} | {platform} | {groups}")
print(f"  all: {show(list(wheels.values()))}")
print(f"  not the wheel for macOS on ARM: {show(list(different.values()))}")
print(f"  packages with no wheel: {others}")
if len(sys.argv) > 4:
    for file, size in sorted(different.items(), key=lambda item: -item[1]):
        print(f"    {size:>10}  {file}")
```

Its own are the platform names for Linux, the markers of each platform, and the sums. `packaging`
does not give the names and the markers for another machine than the one that runs the
script; uv and pip work them out inside for a named platform. The
names are right for this estimate, by `reuse-checker`. Where the script could go wrong:

- On a Linux with musl in the place of glibc. The names are for glibc only.
- When a wheel needs a newer glibc than the number that is given. It is then not picked.
- When two versions of one package fit. `Pylock.select` then stops with an error.
- When a package has no wheel that fits. If it has a source package, the script names it under
  "packages with no wheel", and its size is not in the sum. With no source package,
  `Pylock.select` stops. Neither came up.

The calls, in `R`:

```sh
uv run --no-sync --offline --project backend python -I S/wheel_sizes_with_pylock.py backend linux-x86-64-glibc-2.36 no-dev list
uv run --no-sync --offline --project backend python -I S/wheel_sizes_with_pylock.py backend linux-arm-glibc-2.36 no-dev
uv run --no-sync --offline --project backend python -I S/wheel_sizes_with_pylock.py backend linux-x86-64-glibc-2.39 dev list
uv run --no-sync --offline --project backend python -I S/wheel_sizes_with_pylock.py evaluation linux-x86-64-glibc-2.39 dev list
uv run --no-sync --offline --project backend python -I S/wheel_sizes_with_pylock.py backend macos-arm no-dev
uv run --no-sync --offline --project backend python -I S/wheel_sizes_with_pylock.py backend macos-arm dev
uv run --no-sync --offline --project backend python -I S/wheel_sizes_with_pylock.py evaluation macos-arm dev
```

The output:

```text
backend | linux-x86-64-glibc-2.36 | no-dev
  all: 41 wheels, 30773831 bytes, 30.8 MB
  not the wheel for macOS on ARM: 8 wheels, 26161801 bytes, 26.2 MB
  packages with no wheel: []
      11928258  mssql_python_rs-0.5.0-cp310-abi3-manylinux_2_34_x86_64.whl
       4752576  cryptography-50.0.2-cp311-abi3-manylinux_2_34_x86_64.whl
       3785058  mssql_python-1.19.0-cp313-cp313-manylinux_2_28_x86_64.whl
       2926924  mssql_python_odbc-18.6.2.2-py3-none-manylinux_2_28_x86_64.whl
       2264332  pydantic_core-2.50.5-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
        256179  charset_normalizer-3.5.3-cp313-cp313-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64.whl
        221824  cffi-2.1.1-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
         26650  argon2_cffi_bindings-26.2.0-cp310-abi3-manylinux_2_26_x86_64.manylinux_2_28_x86_64.whl
backend | linux-arm-glibc-2.36 | no-dev
  all: 41 wheels, 26156615 bytes, 26.2 MB
  not the wheel for macOS on ARM: 8 wheels, 21544585 bytes, 21.5 MB
  packages with no wheel: []
backend | linux-x86-64-glibc-2.39 | dev
  all: 66 wheels, 110341424 bytes, 110.3 MB
  not the wheel for macOS on ARM: 15 wheels, 103074746 bytes, 103.1 MB
  packages with no wheel: []
      48217159  playwright-1.63.0-py3-none-manylinux1_x86_64.whl
      15467623  mypy-2.4.1-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
      11928258  mssql_python_rs-0.5.0-cp310-abi3-manylinux_2_34_x86_64.whl
      10645279  ruff-0.17.6-py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
       4752576  cryptography-50.0.2-cp311-abi3-manylinux_2_34_x86_64.whl
       3785058  mssql_python-1.19.0-cp313-cp313-manylinux_2_28_x86_64.whl
       2926924  mssql_python_odbc-18.6.2.2-py3-none-manylinux_2_28_x86_64.whl
       2264332  pydantic_core-2.50.5-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
       1313260  ast_serialize-0.13.1-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
        623779  greenlet-3.5.6-cp313-cp313-manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl
        622828  librt-0.17.0-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
        256179  charset_normalizer-3.5.3-cp313-cp313-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64.whl
        221824  cffi-2.1.1-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
         26650  argon2_cffi_bindings-26.2.0-cp310-abi3-manylinux_2_26_x86_64.manylinux_2_28_x86_64.whl
         23017  markupsafe-3.0.4-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
evaluation | linux-x86-64-glibc-2.39 | dev
  all: 126 wheels, 229315133 bytes, 229.3 MB
  not the wheel for macOS on ARM: 32 wheels, 161617022 bytes, 161.6 MB
  packages with no wheel: []
      62700091  pyarrow-27.0.0-cp313-cp313-manylinux_2_28_x86_64.whl
      15713899  numpy-2.5.5-cp313-cp313-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl
      15467623  mypy-2.4.1-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
      11989029  pandas-3.1.2-cp313-cp313-manylinux_2_24_x86_64.manylinux_2_28_x86_64.whl
      11928258  mssql_python_rs-0.5.0-cp310-abi3-manylinux_2_34_x86_64.whl
      10645279  ruff-0.17.6-py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
       5567661  zstandard-0.26.0-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
       4752576  cryptography-50.0.2-cp311-abi3-manylinux_2_34_x86_64.whl
       4006461  debugpy-1.8.23-cp313-cp313-manylinux_2_34_x86_64.whl
       3785058  mssql_python-1.19.0-cp313-cp313-manylinux_2_28_x86_64.whl
       2926924  mssql_python_odbc-18.6.2.2-py3-none-manylinux_2_28_x86_64.whl
       2264332  pydantic_core-2.50.5-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
       1911038  aiohttp-3.14.5-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
       1313260  ast_serialize-0.13.1-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
       1203884  tiktoken-0.14.0-cp313-cp313-manylinux_2_28_x86_64.whl
        839453  pyyaml-6.0.5-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
        837391  regex-2026.12.25-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
        622828  librt-0.17.0-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
        542012  multidict-7.3.0-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
        458086  jiter-0.21.0-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
        370391  rpds_py-2026.12.2-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
        256179  charset_normalizer-3.5.3-cp313-cp313-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64.whl
        248696  wrapt-2.5.2-cp313-cp313-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64.whl
        234391  frozenlist-1.8.0-cp313-cp313-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64.whl
        234316  propcache-0.5.4-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
        221824  cffi-2.1.1-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
        155560  psutil-7.2.2-cp36-abi3-manylinux2010_x86_64.manylinux_2_12_x86_64.manylinux_2_28_x86_64.whl
        150203  ijson-3.6.0-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
        117012  yarl-1.25.1-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
        103640  mmh3-5.3.2-cp313-cp313-manylinux1_x86_64.manylinux_2_28_x86_64.manylinux_2_5_x86_64.whl
         26650  argon2_cffi_bindings-26.2.0-cp310-abi3-manylinux_2_26_x86_64.manylinux_2_28_x86_64.whl
         23017  markupsafe-3.0.4-cp313-cp313-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
backend | macos-arm | no-dev
  all: 41 wheels, 37096481 bytes, 37.1 MB
  not the wheel for macOS on ARM: 0 wheels, 0 bytes, 0.0 MB
  packages with no wheel: []
backend | macos-arm | dev
  all: 66 wheels, 108205901 bytes, 108.2 MB
  not the wheel for macOS on ARM: 0 wheels, 0 bytes, 0.0 MB
  packages with no wheel: []
evaluation | macos-arm | dev
  all: 126 wheels, 187524031 bytes, 187.5 MB
  not the wheel for macOS on ARM: 0 wheels, 0 bytes, 0.0 MB
  packages with no wheel: []
```

The files of the two lists for glibc 2.39, each counted one time, are 34 with 210457960 bytes.
With the output of the third and the fourth call in `S/checks.txt`:

```sh
awk '/\.whl$/{print $1,$2}' S/checks.txt | sort -u | awk '{s+=$1;n++}END{print n,s}'
```

glibc 2.36 is that of Debian 12, the base of the image. glibc 2.39 is that of Ubuntu 24.04.
`researcher` read that the runner of GitHub was to move to Ubuntu 26.04. In the two
lock files no wheel for x86-64 or ARM asks for a level above `manylinux_2_34`, so a newer
glibc picks the same wheels.

### The sizes at the server of Playwright

The main agent asked with `curl -sI -L`, which fetches the headers and no file. The text of the
calls was not kept. By its record the form was this, one time for each address:

```sh
curl -sI -L https://cdn.playwright.dev/builds/cft/153.0.8010.12/linux64/chrome-headless-shell-linux64.zip
curl -sI -L https://cdn.playwright.dev/builds/cft/153.0.8010.12/linux-arm64/chrome-headless-shell-linux-arm64.zip
curl -sI -L https://cdn.playwright.dev/dbazure/download/playwright/builds/ffmpeg/1011/ffmpeg-linux.zip
curl -sI -L https://cdn.playwright.dev/dbazure/download/playwright/builds/ffmpeg/1011/ffmpeg-linux-arm64.zip
```

What was kept of the answers. The two lines with 0 bytes are those of the first server, which
leads on to another:

```text
chrome-headless-shell-linux64.zip
  status 200, 119809080 bytes, 119.8 MB
chrome-headless-shell-linux-arm64.zip
  status 200, 120278638 bytes, 120.3 MB
ffmpeg-linux.zip
  status 200, 0 bytes, 0.0 MB
ffmpeg-linux-arm64.zip
  status 200, 0 bytes, 0.0 MB
ffmpeg-linux.zip: 2376500 bytes, 2.4 MB (the server that the address leads on to: playwright.download.prss.microsoft.com)
ffmpeg-linux-arm64.zip: 1717234 bytes, 1.7 MB (the server that the address leads on to: playwright.download.prss.microsoft.com)
```

The two sizes of the browser equal those that `researcher` read in the bucket of Google.

### The size of the installed packages of npm

```sh
find R/frontend/node_modules -type f -print0 | xargs -0 stat -f %z | awk '{s+=$1;n++}END{print n,s}'
du -sk R/frontend/node_modules
```

The first gave 9757 files and 141989047 bytes. The second gave 165940 blocks of 1,024 bytes,
which is 169.9 MB.
