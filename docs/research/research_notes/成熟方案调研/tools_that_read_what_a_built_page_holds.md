# Tools that read what a built page, the checks' npm packages and the test browser hold

Research for task 9. Research date and access date for every source: 2026-12-30.

## How to read this note

- **No web page was read in full as raw text.** The web tool sums a page up. A quote is in close words.
- Marks: **[page N]** = the tool's summary of source N. **[search N]** = search result only, unverified. **[local]** = a file of this repository. **[mine]** = my inference. **[unverified]** = no source confirms it.
- Kind of evidence: **maker** (docs, source code, release data), **data** (download counts), **user** (one person or project).
- Sources and their dates are at the end.
- Nothing was installed, downloaded or run. No package was scanned.

## Result in short

1. **For the page: Vite's `build.license` first, and a second way beside it.** Alone it is not enough.
2. It misses code that the build tools put into the page themselves. Its source skips every module whose name starts with `\0` and every module outside `node_modules` [page 3]. Vite adds a preload polyfill by default [page 6]. Users report that this polyfill and Rolldown's runtime helpers are in built pages and in no list [search 7].
3. It also misses packages reached only through a CSS `@import` (open bug) [page 4]. Our `frontend/src` shows no such import today [local].
4. **For the checks: `npm sbom` or the lock file give the list. ScanCode reads the files.** No tool reads what is inside the compiled files.
5. **For the browser: the archive is expected to hold `LICENSE.headless_shell`.** Three user reports say so [search 8]. It is built by a Chromium tool that skips directories without metadata [page 9, 10].
6. Playwright 1.63 downloads Google's "Chrome for Testing" build, not its own Chromium [page 11]. I found no terms of Google for that binary.

## Facts of this repository that shape the choice [local]

- Five direct packages go to the page: `react`, `react-dom`, `react-markdown`, `rehype-external-links`, `rehype-harden`. The lock file has 328 package entries, 237 marked `dev`. The rest (about 91) is an upper bound for the page, not the page's content [mine].
- Vite 8.3.8, Rolldown 1.2.19. The config sets no `build` option.
- The only compiled npm packages for Linux x64 in the lock file are `@rolldown/binding-linux-x64-{gnu,musl}` and `lightningcss-linux-x64-{gnu,musl}`. **The brief's premise about ESLint does not hold here:** I saw no compiled part of ESLint, no `esbuild`, and TypeScript is 6.0.3 (the JavaScript one). This rests on a search of the lock file by name [mine].
- `scripts/setup.sh` runs `playwright install --only-shell chromium`. CI runs `install-deps chromium` on `ubuntu-latest`.

## Question 1. The built page

### Table of tools

| Tool | License of the tool | Maintainer; latest release | Use | Page or only installed? | Reads license files? | Sends off the machine | Cost |
|---|---|---|---|---|---|---|---|
| Vite `build.license` | MIT [page 5] | Vite team; 8.4.6, 2026-12-24 [page 12]. We have 8.3.8 | 315,536,707 downloads of `vite` in a week [page 13] | **Page** (modules of the JavaScript chunks) | `license` field, plus the first root file named `license*`, `licence*`, `copying*`. No `NOTICE` [page 3] | Nothing seen in the source [mine] | Nothing to download. One normal build |
| `rollup-plugin-license` | MIT [page 14] | one person (mjeanroy); 3.8.0, 2026-12-19 [page 15] | 520,017 a week [page 16]; 142 stars [page 17] | **Page** (modules of the bundle) | `license`, `licence` and `notice` files [page 18] | Unverified | 379 KB plus `lodash`, `moment` and more [page 19]. Vite 8 support is not named [page 15] |
| Source maps of a build, read with `jq` (or `sonda`, `source-map-explorer`) | `jq` comes with macOS [local]; `sonda` MIT, `source-map-explorer` Apache-2.0 (package data) [page 20, 21] | `sonda` 0.15.0, 2026-12-27 [page 22]; `source-map-explorer` last push 2023-03-14 [page 23] | `sonda` 146,524 a week, 789 stars; `source-map-explorer` 886,209 a week, 3,925 stars [page 24, 25, 26] | **Page** (original file of each piece of code) | **No.** File names only [mine] | Unverified; both report tools may open a browser [mine] | `jq`: nothing. `sonda` 644 KB, `source-map-explorer` 352 KB, plus what they bring [page 20, 21] |
| `license-checker-rseidelsohn` / its successor `@lizenz/checker` | BSD-3-Clause [page 27, 28] | two people; 6.0.0 is the last of the old one; `@lizenz/checker` 1.0.0 (date not found) [page 29, 28] | 673,665 and 15,266 a week [page 30, 31] | **Only installed.** `--production` is closer, not the page [page 32] | `package.json` first; `LICENSE`, `LICENCE`, `COPYING`, `README` only when that fails [page 32] | Unverified | 184 KB / 162 KB plus `@npmcli/arborist` and more [page 27, 28] |
| `npm sbom` | npm is **Artistic-2.0**, outside the project's list [page 33] | npm, GitHub; comes with Node | Part of npm | **Only installed** or lock file | No: the declared field [mine] | Docs do not say [page 34]. Unverified | Nothing to download |
| `@cyclonedx/cyclonedx-npm` | Apache-2.0 [page 35] | OWASP CycloneDX; 7.0.1, 2026-11-13 [page 36] | 713,388 a week [page 37]; 154 stars [page 38] | **Only installed** | Only with `--gather-license-texts`, marked experimental [page 38] | Unverified | 90 KB plus its library and more [page 39] |
| ScanCode Toolkit mini 33.0.0 | Apache-2.0, data CC-BY-4.0 (note of 2026-12-26) | AboutCode; 2026-12-01 [local] | 30,554 a month [local] | **Only the folders given to it** | Every text file. Its npm reader takes only the field from `package.json` and the lock file; the file scan finds the texts [page 40, mine] | Asks PyPI for a new version unless `--no-check-version` [local] | Was installed for the trial of task 5; a data wheel of 96.6 MB [local] |

Syft and Trivy also read npm (below). They are not in the table because they do not tell the page from the installed tree.

### Vite `build.license`, exactly

- `false` by default. `true` writes `.vite/license.md` in the output folder. `{ fileName }` renames it; a name ending in `.json` gives an array of `name`, `version`, `identifier`, `text` [page 1]. Added in Vite 7.2 (7.2.0-beta.0, 2025-10-28) [search 2].
- **JavaScript:** yes, every module in a chunk that lies in `node_modules`, so also indirect packages [page 3].
- **Styles:** no handling. A stylesheet reached from CSS `@import` is left out; so are worker builds and Less, says the reporter [page 4]. Issue #24111 was opened on 2026-11-16 and is open [page 4].
- **Fonts and pictures:** assets are skipped [page 3]. The same report saw 14 font files in the output with an empty license list [page 4].
- **A part inside a package:** not covered. It takes one root file per package [page 3, mine].
- **A wrong license field:** copied as it is into `identifier`. The text file is added, but nothing compares the two [page 3, mine].
- **Effect on the output:** one added file. The code of the page should not change [mine, must be tested]. A file under `dist/.vite/` would go wherever `dist` goes, so it may be served or put in the image [mine]. For a read only, build into a scratch folder.
- **Other known bugs:** wrong version `0.0.0` and no text for some packages (#23355, fixed, closed 2026-09-04) [page 41]. The build fails when a package has a `LICENSES` folder (#24526, seen on 8.4.2, closed 2026-12-21) [page 42]. Vite declined an option to list direct packages only (#23990) [page 43].

### What the build tools put into the page

- Vite: "the polyfill is auto injected into the proxy module of each `index.html` entry" [page 6]. It can be turned off (`build.modulePreload.polyfill: false`), which **changes the product** [mine]. Rolldown's copy of the polyfill has no attribution comment [page 44].
- Rolldown: helpers that wrap CommonJS packages (`__commonJS`, `__toESM`). Its design follows esbuild [search 45]. React ships CommonJS, so I expect the helpers in our page [mine, unverified]. The compiled binding package is said to ship no license file [search 7].
- Whether Rolldown's third-party notice file names esbuild: two readings disagree [page 46, search 45]. Unverified. Rolldown's own license is MIT, VoidZero [page 47].
- `rollup-plugin-license` walks up from each module's folder to a `package.json` [page 18]. For `\0` names it would likely find none [mine].

### `rollup-plugin-license`, `checker` tools, lists of parts

- `rollup-plugin-license` reads `NOTICE`, which Vite does not, and can fail a build on a license not allowed [page 17, 18]. It is a build plugin. I found no report on it with Vite 8 [search 48].
- The checker tools mark a license guessed from a file with `*` [page 32]. Guesses from `README` have been wrong before [search 49, user].
- `npm sbom`: fixed in the past, packages with the old `licenses` array showed `NOASSERTION` [search 50]. Open: its SPDX output copies invalid strings such as `MIT/X11`; its CycloneDX output drops them (issue #10491, 2026-12) [page 51]. **So CycloneDX output can lose a wrong field without a word** [mine].
- I found no CycloneDX plugin for Vite or Rollup [unverified].

## Question 2. The npm packages of the checks

### Listing them all with licenses

- **Smallest way:** the lock file already has a `license` field per entry, and `npm sbom --package-lock-only` reads only the lock file [page 34]. Then dependency descriptions from `package.json` are missing [page 34]. It should list the packages of every system, Linux included [mine, unverified].
- `cyclonedx-npm` (`--package-lock-only`, `--omit`) does the same with more options [page 38].
- Both give the declared field, not what the files say.

### Reading files for parts inside a package

- **ScanCode** over `frontend/node_modules`. It is the one tool of the table that reads every text file. Its trial found the limits: next to nothing in fonts, archives and compiled files, too little in lists of parts [local]. Use "What goes next to the tool" of `scancode_trial.md`.
- **Trivy `--license-full`** skips paths that contain `node_modules/` (source code, read on 2026-12-26) [local]. It reads npm licenses from installed packages and leaves out dev packages unless `--include-dev-deps` [search 52].
- **Syft** reads the lock file's license field and skips dev packages unless told to include them [page 53].
- A hand-written `THIRD-PARTY` file inside a package (Vite, Rolldown) is a text file, so ScanCode should see it [mine].

### Linux files from a macOS computer

- `npm install` has `--os`, `--cpu`, `--libc` to choose the platform [page 54]. Run `npm ci --os=linux --cpu=x64 --libc=glibc --ignore-scripts` **in a copy** of `frontend/` [mine, not tried; I did not confirm that `ci` takes these three].
- Smaller: `npm pack <name>@<version>` fetches one archive and installs nothing [page 55]. Only two Linux x64 glibc packages are needed: `@rolldown/binding-linux-x64-gnu@1.2.19` (21.1 MB unpacked, MIT) and `lightningcss-linux-x64-gnu@1.33.0` (10.0 MB unpacked, MPL-2.0) [page 56, 57]. Compare each with the lock file's `integrity` value [mine]. This contacts `registry.npmjs.org`.
- Both are compiled Rust. Their built-in crates cannot be read from the file [local, mine]. A list from each project's Rust lock file at the release tag is a possible way, not researched [unverified].

## Question 3. The browser

### What is downloaded

- With `--only-shell`: `chromium-headless-shell` **and also `ffmpeg`** (from the source code) [page 58]. So task 9 has two things to read [mine].
- Version for Playwright 1.63: 153.0.8010.12, revision 1243 [page 59, 11].
- Address: `https://cdn.playwright.dev/builds/cft/<version>/<platform>/chrome-headless-shell-<platform>.zip` [page 58]. A report says it hands on to Google's store [search 60]. The same file is at `https://storage.googleapis.com/chrome-for-testing-public/153.0.8010.12/{mac-arm64,linux64}/...` [page 61].
- Size: not found for this version. Snippets give 106 MB (macOS arm64), 132 MB (Linux), 113.6 MB (a repacked 156) [search 62, 60, 8]. Plan for about 100 to 135 MB per system.
- **The macOS copy is probably already on the owner's computer**, under `~/Library/Caches/ms-playwright` [page 63, mine]. I did not look. **The Linux copy that CI uses is a new download** and needs the owner's yes.

### Where it says what it holds

- **`LICENSE.headless_shell` in the archive.** One report counts 312 components, with Chromium's BSD-3-Clause, LGPL parts (ffmpeg, gtk) and MPL-2.0 parts (symphonia) — for version 156, not ours [page 64, user]. Others report the same file [search 8]. Not confirmed for 153.
- **How it is built:** Chromium's `headless/BUILD.gn` at tag 153.0.8010.12 runs `tools/licenses/licenses.py license_file` for `//headless:headless_shell`, only `if (proprietary_codecs)` [page 10]. So a build with the file likely has proprietary video codecs turned on [mine].
- **Misses of that tool:** it reads `README.chromium` files under `third_party`. A directory without one is silently skipped unless warnings are on. Metadata errors drop the entry. Entries marked not shipped are left out of the credits page [page 9, search 65]. A user asked a repackager for separate notices of the graphics libraries; no answer shows whether any are missing [page 66].
- **Credits page of Chromium** (`chrome://credits`): made by the same tool [search 65]. I do not know if the headless shell serves it [unverified].
- **Playwright's notices:** `ThirdPartyNotices.txt` of `playwright-core` covers npm code inside its bundles. It names no browser and no ffmpeg [page 67].
- **ffmpeg:** commonly LGPL-2.1-or-later, GPL if built with GPL parts [search 68]. Which build Playwright ships and which license file its folder holds: not found. Read the folder.

### Does it differ from Chromium, and under which terms

- Since 1.57 Playwright uses "Chrome for Testing" builds, `chrome-headless-shell` for headless runs. Version 1.63 does so on Linux arm64 too [page 11].
- Chrome for Testing is "a new Chrome flavor" for testing and automation. Its page states Apache-2.0 for the repository and **no terms for the binaries** [page 69].
- One packager treats the full `chrome` archive as under Google's Chrome terms (it holds Widevine), and the headless shell as Chromium BSD-3-Clause with no Widevine [page 70, user, another version].
- Google's Chrome terms name neither product. They grant the AVC video patent only for personal or unpaid use [page 71]. Whether this touches the headless shell is unverified. **If it does, `AGENTS.md` says to ask the owner** (terms that limit use).

### `install-deps` on GitHub

- The lists are in Playwright's `server/registry/nativeDeps.ts`. It installs the `chromium` group **and always the `tools` group** (fonts and `xvfb`) [page 72, 58].
- `ubuntu-latest` is now Ubuntu 26.04 by the runner README [page 73]. I read only the 24.04 list: 21 packages for `chromium`, 12 for `tools` [page 72]. Read the 26.04 one.
- It runs `apt-get install -y --no-install-recommends`. Its dry run uses `apt-get install -s` and reports the missing packages [page 74].
- apt also brings what those packages need. The full list is in the CI job's log, or from the dry run on the runner [mine]. Each Debian or Ubuntu package keeps its terms in `/usr/share/doc/<name>/copyright` [mine, unverified].
- These packages are on the CI runner only. Whether task 9 covers them is for the main agent [mine].

## Question 4. Known misses

| Tool or way | Known miss |
|---|---|
| Vite `build.license` | CSS `@import`, workers, assets [page 4]; `\0` modules and code outside `node_modules` [page 3]; no `NOTICE` [page 3] |
| `rollup-plugin-license` | Same likely blind spot for build-tool code [mine]; Vite 8 use unproven [search 48] |
| Source maps | Code with no source shows as unmapped [page 75]; no license [mine] |
| `checker` tools, `npm sbom`, CycloneDX | Trust the field; wrong guesses or dropped values [search 49, page 51] |
| ScanCode | False alarms; little in fonts, archives, compiled files, lists of parts [local] |
| Trivy | `node_modules/` paths skipped in the full read; compiled files not read [local] |
| Chromium's license tool | Skips what has no metadata [page 9] |
| Every one | Code copied into a file with no notice [local] |

## Which of the eighteen tools of 2026-12-26 read npm packages

- **Read npm package data:** ScanCode (`package.json`, lock files) [page 40]; Trivy [search 52]; Syft with Grant [page 53]; Provenant and the OSS Review Toolkit, by their scope [mine, unverified].
- **Read any text files, so npm folders too:** ScanCode, Provenant, Trivy (but see the skip), Grant, FOSSology, askalono, google/licenseclassifier, App-Licensecheck [local, mine]. licensee looks at one project folder [local].
- **Not for this:** pip-licenses, pip-licenses-cli, licensecheck, liccheck, uv, cyclonedx-py (Python); go-license-detector (root only); REUSE (own project); SCANOSS (needs a service) [local, mine].

## Recommendation

**Page. Try first, with no download:**

1. A build into a scratch folder with `build.license` as JSON, through a second small config file or a one-time command [mine].
2. A second build into another scratch folder with hidden source maps [page 76]; list the `sources` of each map with `jq`.
3. Compare the two package lists. Read the built files for code that neither names (`modulepreload`, the CommonJS wrappers).

Why: both ways use what is already there, neither changes the product, and each sees what the other may not. Add `rollup-plugin-license` only if `NOTICE` files matter and Vite's list cannot be completed. If the list shall stay current later, that is a design choice for the owner: a build option, and notices for Vite and Rolldown code that no plugin adds [mine].

**The trial must show:**

- The page's files are byte for byte the same with and without the option and the maps.
- Every package of the maps is in Vite's list, and every difference has a reason.
- Whether maps name the polyfill and the Rolldown helpers.
- That no CSS, font or picture from a package is in the output.
- For each package of the page: the field agrees with the license file (ScanCode over only those folders).

**Checks.** Lock file list first (`npm sbom --package-lock-only`, CycloneDX format; keep the lock file's own field beside it, since bad values are dropped). Then ScanCode over `node_modules` and the two unpacked Linux packages. The trial must show: the count matches the lock file, dev packages included; `THIRD-PARTY` and `LICENSE.md` files are found; how long the run takes.

**Browser.** Read `LICENSE.headless_shell` and the ffmpeg folder of the macOS copy first, with no download. Then ask the owner for the Linux download. The trial must show: the file exists for 153; its components and licenses; what files in the folder it does not cover (for example graphics libraries); what Google's binary terms are.

**Downloads that need the owner's yes before they happen:** the Linux headless shell and Linux ffmpeg (about 100 to 135 MB for the shell) from Playwright's or Google's server; two npm archives (about 31 MB unpacked) from the npm registry; ScanCode again if the trial's install is gone; any new tool. A plain request to the registry or CDN sends the computer's address and the package name, no project content [mine].

## What I could not find or verify

- Whether Vite's list, source maps, or any tool names the polyfill and Rolldown's helpers in **our** page. No build was run.
- Whether `npm sbom` or `npm sbom --package-lock-only` contacts the registry, and whether it lists every platform's package.
- Whether `npm ci` accepts `--os`, `--cpu`, `--libc`.
- The release date of `@lizenz/checker` and its repository (pages gave 403 or 404). The release date of Vite 8.3.8. Whether #24111 or #24526 touch 8.3.8 in our setup.
- The LICENSE file of `sonda` (404 at the address I tried); its license is from npm package data. The licenses of what any tool brings with it: not checked. Check them before an install.
- The size of the headless shell and ffmpeg for 153. Whether `LICENSE.headless_shell` is in the 153 archive. The license file of Playwright's ffmpeg.
- Google's terms for the Chrome for Testing binaries, and whether the AVC patent note applies.
- Whether the headless shell serves `chrome://credits`.
- The 26.04 package list, and the licenses of any system package.
- What is compiled into the Rolldown and lightningcss binaries.
- Whether Vite 8's minifier keeps license comments in the page. This bears on the notices, and no one checked it.
- npm itself is Artistic-2.0 and is already in use. I did not check how the project has recorded that.

## Sources

"Date" is the publication date where one was shown. Accessed 2026-12-30.

| N | Source | Date |
|---|---|---|
| 1 | https://vite.dev/config/build-options | no date |
| 2 | https://github.com/vitejs/vite/commit/b42c3fb2cb75bb4fdf7557cb35946564d6dc4384 , https://x.com/vite_js/status/1986024676599189824 | 2025-10-28 (beta) |
| 3 | https://raw.githubusercontent.com/vitejs/vite/v8.3.8/packages/vite/src/node/plugins/license.ts | tag v8.3.8 |
| 4 | https://github.com/vitejs/vite/issues/24111 | 2026-11-16 |
| 5 | https://raw.githubusercontent.com/vitejs/vite/main/packages/vite/LICENSE.md | no date |
| 6 | https://vite.dev/config/build-options#build-modulepreload | no date |
| 7 | https://github.com/antonsamper/pdf-internals-viewer/issues/565 , https://github.com/usk6666/yorishiro-proxy/pull/421 , https://github.com/Wokesay/growcontroller-software/pull/116 | not shown |
| 8 | https://github.com/cy-pca/cvcpkg/pull/191 , https://github.com/gominimal/pkgs/pull/928 , https://github.com/Sparticuz/chromium/issues/533 (search) | not shown |
| 9 | https://chromium.googlesource.com/chromium/src/+/main/tools/licenses/licenses.py | main branch |
| 10 | https://raw.githubusercontent.com/chromium/chromium/153.0.8010.12/headless/BUILD.gn | tag 153.0.8010.12 |
| 11 | https://playwright.dev/python/docs/release-notes | no date |
| 12 | https://api.github.com/repos/vitejs/vite/releases?per_page=8 | 2026-12-24 |
| 13 | https://api.npmjs.org/downloads/point/last-week/vite | 2026-12-22 to 28 |
| 14 | https://raw.githubusercontent.com/mjeanroy/rollup-plugin-license/master/LICENSE | no date |
| 15 | https://raw.githubusercontent.com/mjeanroy/rollup-plugin-license/master/CHANGELOG.md | 2026-12-19 |
| 16 | https://api.npmjs.org/downloads/point/last-week/rollup-plugin-license | 2026-12-22 to 28 |
| 17 | https://github.com/mjeanroy/rollup-plugin-license | no date |
| 18 | https://raw.githubusercontent.com/mjeanroy/rollup-plugin-license/master/src/license-plugin.js | master branch |
| 19 | https://registry.npmjs.org/rollup-plugin-license/latest | no date |
| 20 | https://registry.npmjs.org/sonda/latest | no date |
| 21 | https://registry.npmjs.org/source-map-explorer/latest | no date |
| 22 | https://api.github.com/repos/filipsobol/sonda/releases/latest | 2026-12-27 |
| 23 | https://api.github.com/repos/danvk/source-map-explorer | 2023-03-14 |
| 24 | https://api.npmjs.org/downloads/point/last-week/sonda | 2026-12-22 to 28 |
| 25 | https://api.npmjs.org/downloads/point/last-week/source-map-explorer | 2026-12-22 to 28 |
| 26 | https://github.com/filipsobol/sonda | no date |
| 27 | https://registry.npmjs.org/license-checker-rseidelsohn/latest , https://raw.githubusercontent.com/RSeidelsohn/license-checker-rseidelsohn/master/LICENSE | 2026 |
| 28 | https://registry.npmjs.org/@lizenz%2Fchecker/latest | not shown |
| 29 | https://raw.githubusercontent.com/RSeidelsohn/license-checker-rseidelsohn/master/CHANGELOG.md | not shown |
| 30 | https://api.npmjs.org/downloads/point/last-week/license-checker-rseidelsohn | 2026-12-22 to 28 |
| 31 | https://api.npmjs.org/downloads/point/last-week/@lizenz/checker | 2026-12-22 to 28 |
| 32 | https://github.com/RSeidelsohn/license-checker-rseidelsohn | no date |
| 33 | https://raw.githubusercontent.com/npm/cli/latest/LICENSE | no date |
| 34 | https://docs.npmjs.com/cli/v11/commands/npm-sbom | no date |
| 35 | https://raw.githubusercontent.com/CycloneDX/cyclonedx-node-npm/main/LICENSE | no date |
| 36 | https://api.github.com/repos/CycloneDX/cyclonedx-node-npm/releases/latest | 2026-11-13 |
| 37 | https://api.npmjs.org/downloads/point/last-week/@cyclonedx/cyclonedx-npm | 2026-12-22 to 28 |
| 38 | https://github.com/CycloneDX/cyclonedx-node-npm | no date |
| 39 | https://registry.npmjs.org/@cyclonedx%2Fcyclonedx-npm/latest | no date |
| 40 | https://raw.githubusercontent.com/aboutcode-org/scancode-toolkit/develop/src/packagedcode/npm.py | develop branch |
| 41 | https://github.com/vitejs/vite/issues/23355 | closed 2026-09-04 |
| 42 | https://github.com/vitejs/vite/issues/24526 | closed 2026-12-21 |
| 43 | https://github.com/vitejs/vite/issues/23990 | closed 2026-11-26 |
| 44 | https://raw.githubusercontent.com/rolldown/rolldown/v1.2.19/crates/rolldown_plugin_vite_module_preload_polyfill/src/module-preload-polyfill.js | tag v1.2.19 |
| 45 | https://github.com/rolldown/rolldown/issues/35 (search) | not shown |
| 46 | https://raw.githubusercontent.com/rolldown/rolldown/main/THIRD-PARTY-LICENSE | main branch |
| 47 | https://raw.githubusercontent.com/rolldown/rolldown/main/LICENSE | no date |
| 48 | https://vite.dev/blog/announcing-vite8 (search; no report found) | not shown |
| 49 | https://classic.yarnpkg.com/en/package/license-checker-rseidelsohn (search) | not shown |
| 50 | https://github.com/npm/cli/pull/9010 (search) | not shown |
| 51 | https://github.com/npm/cli/issues/10491 | 2026-12 |
| 52 | https://trivy.dev/docs/dev/coverage/language/nodejs/ (search) | no date |
| 53 | https://raw.githubusercontent.com/anchore/syft/main/syft/pkg/cataloger/javascript/parse_package_lock.go | main branch |
| 54 | https://docs.npmjs.com/cli/v11/commands/npm-install | no date |
| 55 | https://docs.npmjs.com/cli/v11/commands/npm-pack | no date |
| 56 | https://registry.npmjs.org/@rolldown%2Fbinding-linux-x64-gnu/1.2.19 | not shown |
| 57 | https://registry.npmjs.org/lightningcss-linux-x64-gnu/1.33.0 | not shown |
| 58 | https://raw.githubusercontent.com/microsoft/playwright/release-1.63/packages/playwright-core/src/server/registry/index.ts | release 1.63 |
| 59 | https://raw.githubusercontent.com/microsoft/playwright/release-1.63/packages/playwright-core/browsers.json | release 1.63 |
| 60 | https://projects.halit.org/shotsnap/blog/chrome-headless-shell.html and a guide in the same search (search) | not shown |
| 61 | https://googlechromelabs.github.io/chrome-for-testing/153.0.8010.12.json | no date |
| 62 | https://github.com/m96-chan/blinkterm/issues/91 and other hits of the same search (search) | not shown |
| 63 | https://playwright.dev/python/docs/browsers | no date |
| 64 | https://github.com/cy-pca/cvcpkg/pull/191 | not shown |
| 65 | https://chromium.googlesource.com/chromium/src/+/main/docs/adding_to_third_party.md (search) | no date |
| 66 | https://github.com/Sparticuz/chromium/issues/533 | not shown |
| 67 | https://raw.githubusercontent.com/microsoft/playwright/release-1.63/packages/playwright-core/ThirdPartyNotices.txt | release 1.63 |
| 68 | https://www.ffmpeg.org/legal.html (search) | no date |
| 69 | https://github.com/GoogleChromeLabs/chrome-for-testing | no date |
| 70 | https://github.com/gominimal/pkgs/pull/928 | not shown |
| 71 | https://www.google.com/chrome/terms/ | not shown |
| 72 | https://raw.githubusercontent.com/microsoft/playwright/release-1.63/packages/playwright-core/src/server/registry/nativeDeps.ts | release 1.63 |
| 73 | https://github.com/actions/runner-images/blob/main/README.md | no date |
| 74 | https://raw.githubusercontent.com/microsoft/playwright/release-1.63/packages/playwright-core/src/server/registry/dependencies.ts | release 1.63 |
| 75 | https://raw.githubusercontent.com/danvk/source-map-explorer/master/README.md | no date |
| 76 | https://vite.dev/config/build-options#build-sourcemap | no date |

## After the research, on 2026-12-30

Added after the research. "The check" is the read of the plan of task 9 by `reuse-checker`. It ran nothing, and it read web pages through a tool that sums a page up. "The main agent" is its look at the owner's computer, which changed nothing.

**A correction (the check).** The note says above: "I found no CycloneDX plugin for Vite or Rollup". There is one, `rollup-plugin-sbom`. The check found three plugins that the research missed. None is better than what the plan takes.

| Plugin | License, maintainer | Version | Why not better |
|---|---|---|---|
| [`rollup-plugin-sbom`](https://github.com/janbiasi/rollup-plugin-sbom) | MIT, J. Biasi and one more | 5.0.4, 2026-12-03 | It names Vite 8 and Rolldown, and writes CycloneDX from the bundle. Its README has no option for the texts of licenses |
| [`rolldown-license-plugin`](https://github.com/silverwind/rolldown-license-plugin) | BSD-2-Clause, one person | 3.0.15, 2026-11-07 | By its source it skips `\0` modules, emitted files and code outside `node_modules`, as Vite does |
| [`rollup-license-plugin`](https://github.com/codepunkt/rollup-license-plugin) | MIT, one person | 3.0.2 seen, date not found | It does not name Rolldown |

**Inside the compiled files (the check).** The note says that no tool reads them. That is too strong.

- Syft (Apache-2.0, 1.58.0) has a reader for the list of parts that `cargo-auditable` puts into a compiled file of Rust. The plan tries it on the files of Rolldown and of `lightningcss`. It finds parts only if the maker put the list in. Whether these two makers did is not verified.
- [`cargo-about`](https://github.com/EmbarkStudios/cargo-about) (Apache-2.0, Embark Studios, 0.9.3 of 2026-10-26) is the reserve. It works from the source of a release, and needs Rust and downloads.

**Counts (the check).** The lock file has 328 packages. The install in the worktree has 297, by `node_modules/.package-lock.json`. The other 31 are for other systems or for WebAssembly.

**The browser and `ffmpeg`.**

- The check: in the cache of Playwright, the folder of `ffmpeg` holds a file `COPYING.LGPLv2.1`. The LGPL is not in the list of `AGENTS.md`.
- The check: a [question of 2025-11-04](https://groups.google.com/a/chromium.org/g/chromium-discuss/c/KKJLGEzeeWU) on the list of Chromium asks about the terms of "Chrome for Testing". It shows no answer. The check found no published terms either.
- The main agent: the copy for macOS is on the computer. The folder `chromium_headless_shell-1243` (195 MB) holds a file `LICENSE.headless_shell`, and `ffmpeg-1011` has 2.5 MB. So the file that this note expected is there for revision 1243. Nobody has read yet what it says.
