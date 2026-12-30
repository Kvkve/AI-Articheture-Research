# What the packages of the checks and the browser hold

Step 2 of task 9. Date: 2026-12-30. The plan is in `docs/tasks.md`.

`implementer` did the work with the tools: lists, scans and searches. A tool can
only mark a place. `researcher` reads the marked places next, and its part of
this note is still empty. So a finding below is what a tool said, and not yet a
judgment.

Nothing here is in the product. It serves the checks only.

## Result in short

- The lock file of the frontend names 328 packages. 297 are installed on the
  owner's computer. The other 31 are parts for other systems or for WebAssembly.
- By the lock file, all 328 are under licenses of the list of `AGENTS.md`.
- ScanCode Toolkit read all 9,757 installed files with no error, and no file was
  cut short.
- For 290 of the 297 packages the field `license` and the license file agree. Six
  packages have no license file. One, `uri-js`, has another form of the BSD
  license in its file.
- In 33 installed files the scan gave a license that the list does not have, or a
  reference that it could not follow. Many look like false alarms. The clearest
  real ones: WTFPL in `lz-string` and in the copy of it in
  `@testing-library/dom`, and terms of Unicode, W3C and Khronos in the notices of
  `typescript` and `jsdom`.
- The notice file of `typescript` says that Microsoft gives the parts of others
  on under the terms of an agreement of its own. **For the owner.**
- The browser has a file with 283 parts, each with a text. For 219 of them the
  scan found only licenses of the list. 25 more are under Unicode-3.0, which the
  list allows for a part inside a package. 38 have other terms, such as LGPL,
  FreeType and "public domain". One, `intl-messageformat`, is under BSD-3-Clause,
  with a line that the tool could not follow.
- The browser also has a file `ABOUT` that says "Google Chrome", "All rights
  reserved", and names terms of service. **For the owner.**
- The main program of the browser holds a notice of a font under the SIL Open Font
  License and one of a color profile in the public domain. The file with the 283
  parts names neither.
- `ffmpeg` is under LGPL-2.1-or-later by its own text. It also holds `libvpx` and
  `zlib`, and its folder has no license text for those two. **For the owner.**

## The programs

| Program | Version |
|---|---|
| npm | 10.9.2 |
| Node.js | 23.9.0 |
| ScanCode Toolkit (`scancode-toolkit-mini`) | 33.0.0 |
| `jq` | 1.7.1, as macOS has it |
| `file` | 5.41, as macOS has it |

The system was macOS on an ARM processor. `F` stands for the folder `frontend/`
of the repository, `S` for the scratch folder of this step, and `T` for the folder
of the trial of ScanCode Toolkit. `C` stands for the folder of the browser and `G`
for that of `ffmpeg`. The commands were run with the whole paths.

- `S`: `/private/tmp/claude-501/s/210312928201/scratchpad/task9_step2`
- `T`: `/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial`
- `C`: `~/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64`
- `G`: `~/Library/Caches/ms-playwright/ffmpeg-1011`

A restart of the computer clears `S` and `T`.

## The two lists of packages

The list of the lock file, started in `F`:

```sh
npm sbom --package-lock-only --sbom-format cyclonedx --offline --no-update-notifier --logs-max=0 > S/lists/sbom.json
```

It ended without an error and gave 328 packages. `git status --short` showed no
change after it. The lock file itself, by `jq '(.packages|length)-1'`, has 328 too.
Folder, name and version were held against each other:

```sh
jq -r '.components[]|"\(.properties[]|select(.name=="cdx:npm:package:path").value)\t\(if .group then .group+"/"+.name else .name end)\t\(.version)"' S/lists/sbom.json | sort > S/lists/sbom_lines.txt
jq -r '.packages|to_entries[]|select(.key!="")|"\(.key)\t\(.value.name // (.key|sub("^.*node_modules/";"")))\t\(.value.version)"' F/package-lock.json | sort > S/lists/lock_lines.txt
diff S/lists/sbom_lines.txt S/lists/lock_lines.txt
```

`diff` showed no line.

**A side effect.** The option `--logs-max=0` tells npm to keep no log. npm then
also deletes old logs in `~/.npm/_logs`. Three old logs of npm were gone after the
command: 11 files before, 8 after. Nobody had looked at what they
held. They cannot be brought back.

The licenses that the lock file names:

| License | Packages in the lock file | Packages installed, by their `package.json` |
|---|---|---|
| MIT | 270 | 250 |
| Apache-2.0 | 18 | 18 |
| MPL-2.0 | 12 | 2 |
| ISC | 12 | 12 |
| BSD-2-Clause | 8 | 8 |
| BlueOak-1.0.0 | 3 | 3 |
| BSD-3-Clause | 3 | 3 |
| CC-BY-4.0 | 1 | 1 |
| 0BSD | 1 | 0 |
| Together | 328 | 297 |

All of these are in the list of `AGENTS.md`. For each installed package the field in
its own `package.json` equals the field in the lock file.

### In the lock file and not installed

The list of what is installed is `F/node_modules/.package-lock.json`. It was
brought to lines in the same way, and `comm` held it against the lock file:

```sh
jq -r '.packages|to_entries[]|"\(.key)\t\(.value.name // (.key|sub("^.*node_modules/";"")))\t\(.value.version)"' F/node_modules/.package-lock.json | sort > S/lists/installed_lines.txt
comm -23 S/lists/lock_lines.txt S/lists/installed_lines.txt
comm -13 S/lists/lock_lines.txt S/lists/installed_lines.txt
```

31 packages are only in the lock file. None is only in the installed list. All 31
are marked `optional`. The system comes from the fields `os` and `cpu`.

| Packages | Version | License | For |
|---|---|---|---|
| `@rolldown/binding-android-arm-eabi`, `-android-arm64` | 1.2.19 | MIT | Android |
| `@rolldown/binding-darwin-x64` | 1.2.19 | MIT | macOS on Intel |
| `@rolldown/binding-freebsd-x64` | 1.2.19 | MIT | FreeBSD |
| `@rolldown/binding-linux-arm-gnueabihf`, `-linux-arm64-gnu`, `-linux-arm64-musl`, `-linux-ppc64-gnu`, `-linux-s390x-gnu`, `-linux-x64-gnu`, `-linux-x64-musl` | 1.2.19 | MIT | Linux |
| `@rolldown/binding-openharmony-arm64` | 1.2.19 | MIT | OpenHarmony |
| `@rolldown/binding-win32-arm64-msvc`, `-win32-x64-msvc` | 1.2.19 | MIT | Windows |
| `@rolldown/binding-wasm32-wasi` | 1.2.19 | MIT | WebAssembly, by its field `cpu`, `wasm32` |
| `@emnapi/core`, `@emnapi/runtime` | 2.0.0-beta.2 | MIT | WebAssembly |
| `@emnapi/wasi-threads` | 2.2.0 | MIT | WebAssembly |
| `@napi-rs/wasm-runtime` | 1.2.6 | MIT | WebAssembly |
| `@tybys/wasm-util` | 0.10.5 | MIT | WebAssembly |
| `tslib` | 2.9.1 | 0BSD | Helper functions for the packages for WebAssembly |
| `lightningcss-android-arm64` | 1.33.0 | MPL-2.0 | Android |
| `lightningcss-darwin-x64` | 1.33.0 | MPL-2.0 | macOS on Intel |
| `lightningcss-freebsd-x64` | 1.33.0 | MPL-2.0 | FreeBSD |
| `lightningcss-linux-arm-gnueabihf`, `-linux-arm64-gnu`, `-linux-arm64-musl`, `-linux-x64-gnu`, `-linux-x64-musl` | 1.33.0 | MPL-2.0 | Linux |
| `lightningcss-win32-arm64-msvc`, `-win32-x64-msvc` | 1.33.0 | MPL-2.0 | Windows |

`@emnapi/*`, `@napi-rs/wasm-runtime`, `@tybys/wasm-util` and `tslib` name no system
in the lock file. That they serve WebAssembly is taken from the lock file:
only `@rolldown/binding-wasm32-wasi` and the packages that it asks for ask for them.

## The scan of the packages

`scan.sh` of the trial gives one file 120 seconds, and the tool stops matching
after 48 of them with no error. So a second script was put next to it. It has the
same sandbox, which refuses every connection, and two more options. Its text is in
"The small files of this read" below.

```sh
zsh T/scripts/scan_with_times.sh packages_of_the_checks 3600 F/node_modules
```

- It took 478 seconds and ended without an error.
- It read 9,757 files. That is every file: `find F/node_modules -type f` lists the
  same 9,757 paths, and `comm` showed no difference. There are 20 links next to
  them, in the folders `.bin`, which the tool does not follow.
- The field `scan_errors` is empty in every file.
- In 1,141 files it found a license.
- **No file was cut short.** With `--timeout 1200` the tool stops matching a file
  after 480 seconds (`timeout / 2.5` in `scancode/cli.py`). The slowest file was
  `typescript/lib/typescript.js` with 183 seconds, then `typescript/lib/_tsc.js`
  with 95. All others took under 38. With the old limit of 48 seconds, these two
  could have been cut short with no word about it.

The folders of packages in the result equal the list of what is installed:

```sh
jq -r '.folder' S/lists/one_list_with_agreement.jsonl | sort | comm -3 - <(jq -r '.packages|keys[]' F/node_modules/.package-lock.json | sort)
```

It showed no line. No folder is empty. 9,710 files belong to the 297 packages. The
47 others belong to no package:

| Files | Count | What they are |
|---|---|---|
| `.vite/deps/` | 23 | Copies of React, `react-dom`, `react-markdown`, `rehype-external-links` and `rehype-harden` that Vite built for the tests. The scan found only MIT |
| `.vite/vitest/` | 2 | A cache of Vitest |
| `.vitest-cache/` | 19 | A cache of Vitest |
| `.tmp/` | 2 | Two files of the TypeScript compiler |
| `.package-lock.json` | 1 | The list of npm. The scan found the names of licenses in it |

## The one list by package

The full list has 297 lines. It is in `S/lists/one_list_with_agreement.jsonl`. This
part gives the counts and the lines that are not plain.

How the columns were made:

- "Field" is the field `license` of the `package.json`.
- "License file" is a file whose name begins with `license`, `licence`, `copying`
  or `unlicense`, or ends with `.license`, in any case of letters, at the top of
  the folder. Names that begin with `notice`, `third-party` or `ThirdPartyNotice`
  count as license files too, but not for the agreement: they hold the terms of
  others.
- "First terms" are those of the first match in that file, by the line.
- "Agree" holds the field against the first terms. The library `license-expression`
  reads both and says whether they are equal, also when terms are joined by "and"
  or "or". No field and no first terms here are joined, so nothing had to be
  weighed.
- Each license file that the scan read holds a whole license text: the shortest
  match is 112 words, the text of ISC.

| Agree | Packages |
|---|---|
| yes | 290 |
| no license file | 6 |
| no | 1 |

- **No agreement: `uri-js` 4.4.1.** The field says BSD-2-Clause. The tool calls the
  text in `LICENSE` BSD-2-Clause-Views, the form with a last sentence on views.
  "BSD" stands in the list of `AGENTS.md` with no number. Step 1 took the two
  common forms for it, and this is a third form.
- **No license file, six packages.** In each, `package.json` names the license:
  `@humanfs/types` 0.15.0 (Apache-2.0), `@rolldown/binding-darwin-arm64` 1.2.19
  (MIT), `esrecurse` 4.3.0 (BSD-2-Clause), `imurmurhash` 0.1.4 (MIT),
  `natural-compare` 1.4.0 (MIT) and `saxes` 6.0.0 (ISC). The scan found the same
  license in other files of each.
- No package has a license file in which the scan found nothing.

### License files with further terms

| Package | Where | Further terms by the scan |
|---|---|---|
| `jsdom` 31.0.1 | `LICENSE.txt` | W3C Software and Document License 2023, Unicode-3.0 |
| `typescript` 6.0.3 | `ThirdPartyNoticeText.txt` | MIT, an older license of Unicode, W3C and W3C-20150513, W3C Community Final Specification Agreement, Khronos, CC-BY-4.0 |
| `vite` 8.3.8 | `LICENSE.md`, the packages inside it | BSD-2-Clause, CC0-1.0, ISC |
| `vitest` 5.1.1 | `LICENSE.md`, the packages inside it | BSD-3-Clause, ISC |
| `rolldown` 1.2.19 | `THIRD-PARTY-LICENSE` | None but MIT |
| `undici` 8.13.1 | `lib/milo/LICENSE.md`, `lib/web/fetch/LICENSE` | ISC, MIT |
| `lz-string` 1.5.0 | `tests/lib/jasmine-1.3.1/MIT.LICENSE` | MIT |

### Other files with terms that differ from the field

Terms of the list: `@eslint/config-array` (MIT), `@humanwhocodes/retry` (ISC),
`eslint` (BSD-3-Clause), `eslint-plugin-react-hooks` (0BSD), `eslint-scope` (MIT),
`espree` (MIT, BSD-3-Clause), `esquery` (BSD-2-Clause, MIT), `estraverse` (MIT),
`esutils` (BSD-3-Clause), `tough-cookie` (MIT), `vitest` (Apache-2.0) and `zod`
(Apache-2.0). Other terms are in the next part.

## The lists for `researcher`

### Findings outside the list

The table of keys is that of step 1, `T/lists/keys_of_the_list_of_AGENTS.json`. A
file is a finding when one of its keys is not in the group `allowed`. The keys come
from the whole expression of the file, from each single match and from
`license_clues`. Step 1 did not look at the single matches. The full list, with the
text of each place, is `S/lists/findings_outside.json`: 33 files.

| Key | Package and file | Lines | Score |
|---|---|---|---|
| `wtfpl-2.0` | `lz-string`: `libs/base64-string.js`, `libs/lz-string.js`, `reference/lz-string-1.0.2.js` | 2 to 4 in each | 100 |
| `wtfpl-2.0` | `@testing-library/dom`: `dist/@testing-library/dom.umd.js`, and two maps, `dom.umd.js.map` and `dom.umd.min.js.map` | 11967 to 11969; 12646 to 12648; 12434 to 12436 | 100 |
| `bsd-2-clause-views` | `uri-js`: `LICENSE`, and five files in `dist/` | `LICENSE` 3 to 11 | 98 to 100 |
| `bsd-2-clause-views` | `ajv`: `dist/ajv.bundle.js` | 5248; 5965 to 5987 | 100; 98 |
| `unicode` | `typescript`: `ThirdPartyNoticeText.txt` | 23 to 45; 50 to 79 | 100 |
| `w3c`, `w3c-software-doc-20150513` | the same file | 85; 86 to 99 | 100; 92 |
| `w3c-community-final-spec` | the same file | 118 to 165 | 100 |
| `khronos` | the same file | 172 to 189 | 100 |
| `w3c-software-2023` | `jsdom`: `LICENSE.txt` | 59 to 95 | 100 |
| `unicode-v3`, of the second group | the same file | 117 to 140 | 97 |
| `artistic-2.0` | `flatted`: `README.md` | 3, a badge that names ISC | 52 |
| `cc-by-3.0` | `property-information`: `readme.md`. Step 1 read it and took it for a false alarm | 1004 to 1008 | 13 |
| `json` | `electron-to-chromium`: `package.json` | 14 to 15, names of files | 100 |
| `uoi-ncsa`, `pi-lab-1.0` | `tough-cookie`: `dist/index.cjs.map` | 1 | 24 and 31; 72 |
| `gpl-1.0-plus`, a clue | `@rolldown/binding-darwin-arm64`: the compiled file | 20106 by the tool, the text `0.gpl` | 50 |
| `public-domain`, a clue | `hashery`: `README.md` | 832 | 70 |
| `public-domain`, a clue | `json-stable-stringify-without-jsonify`: `package.json` | 4, "no public domain dependencies" | 70 |

- The second group of the table, the keys that the list allows only for a part
  inside a package, has one hit: `unicode-v3` in `jsdom`. No key of the GPL with the
  GCC exception was found in the packages.
- `implementer` saw the text of each match and did not open the files, but for
  `ThirdPartyNoticeText.txt` and `LICENSE.txt` of `jsdom` in part.

### Unknown references

The key `unknown-license-reference` is in 13 files of 8 packages. The tool gives it
to a sentence that points to terms in another place.

| Package | File and lines | The words |
|---|---|---|
| `@eslint-community/eslint-utils` | `index.js` 1806, `index.mjs` 1802, `index.js.map` 1803, `index.mjs.map` 1 | "See LICENSE file in root directory" |
| `eslint-visitor-keys` 5.0.1 | `dist/eslint-visitor-keys.cjs` 122, `lib/index.js` 3 | the same |
| `eslint-visitor-keys` 3.4.3, inside `@eslint-community/eslint-utils` | `dist/eslint-visitor-keys.cjs` 321, `lib/index.js` 3 | the same |
| `deep-is` | `README.markdown` 70 | "see LICENSE for details" |
| `fsevents` | `README.md` 87 | "see LICENSE file" |
| `which` | `CHANGELOG.md` 137 to 139, a clue | "isc license" |
| `jsdom` | `LICENSE.txt` 108 | "COPYRIGHT AND PERMISSION NOTICE" |
| `typescript` | `ThirdPartyNoticeText.txt` 3, 10 and 47 | See "For the owner" |

### Packages with no license file or text, and files not read

- No license file: the six packages named above. No text found in a license file:
  none.
- By the errors of the result, the tool failed on no file. But it reads next to
  nothing in a compiled file: see "Compiled files" below.

## Words of origin

The scan reports no license at a comment that only says where a part comes from. So
two searches by words went over the source files, readmes, license files and data
files of the packages: 8,801 files. Left out are the files of no package, the source
maps and the three compiled files. **A search by words is no proof that the list is
full.** The script is in "The small files of this read".

| List | Lines | Packages | Full list |
|---|---|---|---|
| Strong words, such as "copied from" and "port of" | 2,133 | 249 | `S/lists/words_strong.txt` |
| The same, with set phrases of license texts and "exported from" taken out | 1,383 | 147 | `S/lists/words_strong_without_set_phrases.txt` |
| Weak words, and links to a repository, a specification or a forum | 17,393 | 290 | `S/lists/words_weak.txt` |

The second line is a help for reading, made with `grep -v`. The first list stays the
full one. The counts by package are in the files with `_by_package` in the name. The
largest are:

- Strong: `typescript` 332, `@types/node` 118, `vitest` 96, `eslint` 79, `vite` 74,
  `@eslint/config-array` 74, `zod` 60, `lru-cache` inside `jsdom` 57, `undici` 46.
- Weak: `typescript` 8,076, `csstype` 1,068, `jsdom` 799, `undici` 598, `zod` 463,
  `@testing-library/dom` 355, `lightningcss` 340, `@types/node` 274.

Most hits say nothing on origin, such as "support of" and "based on the value". The
lines below do. `implementer` saw them in the list and judged none of them. They are
examples for `researcher`, and not all that there is:

| Package | File and line | What it says |
|---|---|---|
| `jsdom` | `lib/jsdom/living/custom-elements/CustomElementRegistry-impl.js` 35 | "Borrowed from" an answer on Stack Overflow |
| `jsdom` | `lib/jsdom/level3/xpath.js` 1449 | "copied from" the Closure library |
| `jsdom` | `lib/jsdom/living/css/utils/color-spaces.js` 3 | "adapted from" CSS Color 4. Its license file names this |
| `zod` | `v3/types.js` 422 and `v4/core/regexes.cjs` 93 and 130, and copies | "Adapted from" and "based on" Stack Overflow |
| `vite` | `dist/node/chunks/node.js` 12347 | "Based on this answer on SO" |
| `vite`, `vitest` | `dist/node/chunks/node.js` 21557; `dist/chunks/cli-api.D6E8EtSi.js` 970 | "Ported from" `utf8_check.c` by Markus Kuhn |
| `vite`, `vitest` | `node.js` 21031; `cli-api.D6E8EtSi.js` 325 | A job queue, "Adapted from" |
| `@eslint/config-array` | `dist/cjs/std__path/posix.cjs` 82 | "Ported from" `path-browserify` |
| `@babel/runtime` | `regenerator/index.js` 6 | "Copied from" `facebook/regenerator` |
| `@typescript-eslint/eslint-plugin` | `dist/util/astUtils.js` 47 and 71, and other files of `dist/util/` | "copied from" ESLint and TypeScript |
| `@typescript-eslint/eslint-plugin` | `dist/rules/naming-convention-utils/format.js` 6 | "taken from" `tslint-consistent-codestyle` |
| `@typescript-eslint/utils` | `dist/json-schema.js` 3 | "a fork of" DefinitelyTyped |
| `@vitejs/plugin-react` | `dist/refresh-runtime.js` 593 | "Taken from" `react-refresh-webpack-plugin` |
| `@vitest/mocker` | `dist/chunk-mocker.js` 230 | "Based on" `error-stack-parser` |
| `entities` | `dist/decode-codepoint.js` 1 | "Adapted from" `he` |
| `eslint` | `lib/rules/no-magic-numbers.js` 2 | "adapted from" `buddy.js` |
| `hermes-parser` | `dist/babel/TransformESTreeToBabel.js` 63 | "Copied from" Babel |
| `fast-deep-equal` | `README.md` 44 | "borrowed from" `react-fast-compare` |
| `undici` | `lib/core/util.js` 750 | "lifted from" |
| `micromark-util-html-tag-name` | `index.js` 11 and 88 | "copied from" the CommonMark specification. Step 1 read it: CC-BY-SA 4.0 |

## Archives, fonts, pictures and compiled files

Found by the endings of the names, by `file` and by `file --mime-encoding`:

- **Archives: none.** So nothing was unpacked.
- **Fonts: none.**
- **Pictures as files: none.** One file holds two pictures as text:
  `eslint/lib/cli-engine/formatters/html.js`, lines 42 and 43, the small picture of
  a page in PNG and SVG. No terms stand next to them.
- `file` calls eight `.cjs` files "Apache Avro". They are JavaScript, and the name is
  a wrong guess of `file`.

### Compiled files

| Package | File | Bytes | What `file` says |
|---|---|---|---|
| `@rolldown/binding-darwin-arm64` 1.2.19 | `rolldown-binding.darwin-arm64.node` | 18,176,464 | Mach-O 64-bit dynamically linked shared library arm64 |
| `lightningcss-darwin-arm64` 1.33.0 | `lightningcss.darwin-arm64.node` | 8,532,944 | Mach-O 64-bit dynamically linked shared library arm64 |
| `fsevents` 2.3.3 | `fsevents.node` | 163,626 | Mach-O universal binary, x86_64 and arm64 |

**Nobody can read these here.** The scan only looks for sentences in them. It found
the MIT line of `regenerator-runtime` two times in the file of Rolldown and the word
`gpl` once, and nothing in the other two. Which parts of others are compiled in stays
unseen. Syft, which the plan names for this, is not installed: it is a download, and
step 3 asks the owner.

**Compiled code inside text files.** Twelve files of `.js` and `.cjs` hold compiled
WebAssembly as base64 text. The search was for the first letters of such a text,
`AGFzbQE`. No list by the ending of a name shows them:

| Package | Files |
|---|---|
| `es-module-lexer` | `dist/lexer.js`, `lexer.cjs`, `lexer.minimal.js`, `lexer.minimal.cjs` |
| `@vitest/mocker` | `dist/chunk-automock.js` |
| `vite` | `dist/node/chunks/build.js`, `dist/node/chunks/node.js` |
| `undici` | `lib/llhttp/llhttp-wasm.js`, `llhttp_simd-wasm.js`, `lib/milo/no-simd.js`, `simd.js` |
| `hermes-parser` | `dist/HermesParserWASM.js` |

`undici/lib/milo` has a license file of its own (ISC). `undici/lib/llhttp` has none.
Nobody read what these compiled parts hold.

## The browser

### The files

Playwright made two empty files in each folder, `DEPENDENCIES_VALIDATED` and
`INSTALLATION_COMPLETE`. The other files, by `file`:

| File in `C` | Bytes | What `file` says | Is its name in `LICENSE.headless_shell`? | A part there that seems to belong to it |
|---|---|---|---|---|
| `chrome-headless-shell` | 169,253,248 | Mach-O 64-bit executable arm64 | no | The first part, "The Chromium Project", and most others |
| `libvk_swiftshader.dylib` | 16,376,112 | Mach-O 64-bit library arm64 | no | "SwiftShader" |
| `libvulkan.dylib` | 499,472 | Mach-O 64-bit library arm64 | no | "Vulkan Loader Components" |
| `libEGL.dylib`, `libGLESv2.dylib` | 736 each | Mach-O 64-bit library arm64 | no | "Almost Native Graphics Layer Engine" |
| `icudtl.dat` | 10,823,536 | data | no | "icu" |
| `v8_context_snapshot.arm64.bin` | 747,232 | data | no | None. No part is named for V8 itself, only "V8 fork of fdlibm" |
| `headless_lib_strings.pak` | 4,214,399 | data | no | None |
| `headless_lib_data.pak` | 727,838 | data | no | None |
| `headless_command_resources.pak` | 3,033 | data | no | None |
| `PrivacySandboxAttestationsPreloaded/privacy-sandbox-attestations.dat` | 7,624 | data | no | None |
| `PrivacySandboxAttestationsPreloaded/manifest.json` | 122 | JSON data | no | None |
| `vk_swiftshader_icd.json` | 110 | JSON data | no | "SwiftShader" |
| `resources/accessibility/reading_mode_gdocs_helper_manifest.json` | 2,375 | JSON data | no | None |
| `resources/accessibility/reading_mode_gdocs_helper/content.js`, `gdocs_script.js` | 439; 1,425 | ASCII text | no | Each says "The Chromium Authors" and "BSD-style license" in its first lines |
| `ABOUT` | 248 | ASCII text | no | None |
| `LICENSE.headless_shell` | 2,003,323 | ASCII text | - | - |

How it was decided: `grep -c -i -F` looked for the name of each file in
`LICENSE.headless_shell`. **No name of a file is there.** The file names projects and
not files. The last column is an inference of `implementer` from the names, and no
file says it. For the files with "None", no part could be named even so. They may be
work of Chromium and fall under its first part. Nothing in the folder says that.

### `ABOUT`, whole. For the owner

It is the first lead for `researcher`, who looks for the terms of Google.

```text
Google Chrome

Copyright 2026 Google LLC. All rights reserved.

Chrome is made possible by the Chromium open source project
(https://www.chromium.org/) and other open source software
(chrome://credits).

See the Terms of Service at chrome://terms.
```

The main program holds the texts "Google Chrome for Testing" and "Google Chrome".

### The scans

A scan takes one folder, so the files were copied into folders of their own in
`T/inputs`: the seven files of text, and the eleven compiled files and data files.
The license file was also cut at its headings.

```sh
zsh T/scripts/scan_with_times.sh browser_text_files 3600 T/inputs/browser_text_files
zsh T/scripts/scan_with_times.sh browser_license_parts 3600 T/inputs/browser_license_parts
zsh T/scripts/scan_with_times.sh browser_compiled_files 1800 T/inputs/browser_compiled_files
```

| Scan | Files | Seconds | Errors | Slowest file |
|---|---|---|---|---|
| Files of text | 7 | 45 | 0 | `LICENSE.headless_shell`, 40 seconds |
| Pieces of the license file | 283 | 14 | 0 | under 4 seconds |
| Compiled files and data files | 11 | 106 | 0 | `chrome-headless-shell`, 102 seconds |

No file came near the limit of 480 seconds. In the compiled files the tool gave up on
none, but it finds only sentences there:

- `chrome-headless-shell`: "Created by Graeme W. Gill. Released into the public
  domain." See below. One more clue, the word `mpl2`.
- `icudtl.dat`: the line of Unicode, "License & terms of use:
  http://www.unicode.org/copyright.html", many times. The key `ngpl` there is the
  bare text `ngpl`.
- The other nine: nothing.

### How `LICENSE.headless_shell` is built

It has 37,485 lines and 283 parts. Each part has a heading between two lines of 20
dashes, and then one or more license texts. No line of 20 dashes stands anywhere
else. The first part is "The Chromium Project". Eight headings are there more than
once, such as "BoringSSL" and "syn", so there are fewer names than parts. The headings
and the pieces:

```sh
awk '{l[NR]=$0} END{d="--------------------"; for(i=1;i<=NR-2;i++) if(l[i]==d && l[i+2]==d && l[i+1]!=d) print i"\t"l[i+1]}' C/LICENSE.headless_shell > S/lists/browser_parts.tsv
cd T/inputs/browser_license_parts
csplit -s -k -n 3 -f part_ C/LICENSE.headless_shell $(cut -f1 S/lists/browser_parts.tsv | tail -n +2)
cat part_* | cmp - C/LICENSE.headless_shell
```

The pieces together equal the file. In every piece the scan found at least one
license.

| Parts | Count |
|---|---|
| Only licenses of the list | 219 |
| Unicode-3.0, which the list allows only for a part inside a package, and the title line of that text | 25 |
| `intl-messageformat`: BSD-3-Clause, and a line that the tool could not follow | 1 |
| At least one other key | 38 |

Each key of the scan, with the count of parts that have it:

`apache-2.0` 132, `bsd-new` 54, `mit` 50, `unknown-license-reference` 33,
`unicode-v3` 27, `bsd-simplified` 10, `public-domain` 10, `mpl-2.0` 8,
`other-permissive` 4, `google-patent-license-webm` 3, `ijg` 3, `isc` 3, `lgpl-2.1`
3, `zlib` 3, `alliance-open-media-patent-1.0` 2, `blessing` 2, `boost-1.0` 2,
`cc-by-4.0` 2, `gpl-2.0-plus` 2, `gpl-3.0-plus` 2, `llvm-exception` 2,
`proprietary-license` 2, `unicode` 2, `x11` 2, `autoconf-simple-exception` 1,
`autoconf-simple-exception-2.0` 1, `bsd-x11` 1, `cc-by-3.0` 1, `clear-bsd` 1,
`fftpack-2004` 1, `free-unknown` 1, `freetype` 1, `gpl-2.0` 1, `gpl-3.0` 1,
`ijg-2020` 1, `khronos` 1, `lgpl-2.0` 1, `lgpl-2.1-plus` 1, `lgpl-3.0` 1,
`lgpl-3.0-plus` 1, `mit-0` 1, `mit-khronos-old` 1, `mit-modern` 1,
`mit-old-style-no-advert` 1, `naist-2003` 1, `ooura-2001` 1, `pi-lab-1.0` 1,
`protobuf` 1, `sunpro` 1, `takuya-ooura` 1, `uoi-ncsa` 1, `warranty-disclaimer` 1,
`x11-lucent` 1, `x11-xconsortium` 1, `x11-xconsortium-veillard` 1

### The parts with other terms

"Second group" marks a key that the list allows only for a part inside a package.
The two hits of `gpl-3.0-plus` do not stand with the GCC exception: one is a list of
files of `ffmpeg`, the other stands with an exception of Autoconf. The lines are
those of `LICENSE.headless_shell`. The keys for unknown references are left out here.

| Part | Heading at line | Keys | Lines |
|---|---|---|---|
| 2-dim General Purpose FFT (Fast Fourier/Cosine/Sine Transform) Package | 32 | `ooura-2001` | 36-37 |
| Alliance for Open Media Video Codec | 913 | `alliance-open-media-patent-1.0` | 944-1050 |
| Blackmagic DeckLink SDK - Mac | 2122 | `boost-1.0` | 2129-2149 |
| dragonbox | 6921 | `boost-1.0`, `llvm-exception (second group)` | 6924-7141, 7143-7165 |
| ffmpeg | 8249 | `gpl-2.0`, `gpl-2.0-plus`, `gpl-3.0`, `ijg`, `lgpl-2.1`, `lgpl-2.1-plus`, `lgpl-3.0`, `lgpl-3.0-plus`, `other-permissive`, `gpl-3.0-plus (second group)` | 8252-8264, 8291, 8312, 8313, 8314-8315, 8320-8321, 8335, 8348-8349, 8351, 8356-8357, 8362, 8364-8366, 8745-9246 |
| fft | 9247 | `x11-lucent` | 9254-9264 |
| FreeType | 9848 | `freetype` | 9851-10014 |
| General Purpose FFT (Fast Fourier/Cosine/Sine Transform) Package | 10241 | `takuya-ooura` | 10245-10250 |
| harfbuzz | 10488 | `mit-modern`, `other-permissive` | 10491-10493, 10516-10532 |
| iamf_tools | 11193 | `alliance-open-media-patent-1.0`, `clear-bsd` | 11198-11227, 11230-11336 |
| icu | 11393 | `autoconf-simple-exception`, `autoconf-simple-exception-2.0`, `gpl-2.0-plus`, `mit-old-style-no-advert`, `naist-2003`, `public-domain`, `unicode`, `x11`, `gpl-3.0-plus (second group)`, `unicode-v3 (second group)` | 11408-11434, 11436, 11448-11450, 11455-11481, 11534-11536, 11619-11685, 11694, 11777-11796, 11866-11885, 11897-11915, 11929-11937 |
| In line A-law and u-law conversion routines | 12696 | `public-domain` | 12708-12711 |
| jpeg-encoder | 13459 | `ijg`, `ijg-2020` | 13687-13694, 13691-13731 |
| jsoncpp | 13760 | `public-domain` | 13767-13785, 13812-13817 |
| jsoncpp | 13819 | `public-domain` | 13826-13844, 13871-13876 |
| libjpeg-turbo | 14830 | `free-unknown`, `ijg`, `warranty-disclaimer` | 14833, 14836, 14838, 14857, 14896-14897, 15021-15031, 15035-15038, 15041-15068 |
| libm | 15070 | `other-permissive` | 15304-15305, 15326-15327 |
| libusbx | 15371 | `lgpl-2.1` | 15374-15875 |
| libutf | 15879 | `unicode` | 15911-15947 |
| libvpx | 15948 | `google-patent-license-webm` | 15983-16005 |
| libxslt | 16035 | `x11-xconsortium`, `x11-xconsortium-veillard` | 16042-16061, 16070-16089 |
| llvm-libc | 16944 | `uoi-ncsa`, `llvm-exception (second group)` | 16948, 16951-17168, 17183-17186, 17199-17224 |
| opus | 19988 | `proprietary-license` | 20024-20034 |
| Paul Hsieh's SuperFastHash | 20067 | `bsd-x11`, `other-permissive` | 20070, 20075-20096 |
| Perfetto | 20098 | `blessing`, `public-domain` | 20335, 20351-20355 |
| PFFFT: a pretty fast FFT. | 20387 | `fftpack-2004` | 20395-20434 |
| Protocol Buffers | 21107 | `protobuf` | 21112-21141 |
| SMHasher | 25258 | `public-domain` | 25261 |
| Snappy: A fast compressor/decompressor | 25285 | `cc-by-3.0`, `public-domain` | 25322-25324, 25338-25341 |
| SPIRV-Headers | 25784 | `khronos`, `mit-khronos-old`, `public-domain` | 25790-25812, 25819-25836, 25845-25863 |
| spl sqrt floor | 26496 | `public-domain` | 26508-26509 |
| sqlite | 26527 | `blessing` | 26530-26535 |
| The ITU G.722 codec, encode and decode part. | 31888 | `public-domain` | 31900-31903 |
| unicode-ident | 32987 | `x11`, `unicode-v3 (second group)` | 33179-33187, 33179-33205 |
| V8 fork of fdlibm | 34056 | `sunpro` | 34061-34064 |
| WebKit | 34916 | `lgpl-2.0`, `lgpl-2.1`, `pi-lab-1.0`, `proprietary-license` | 34948-34970, 34972-34987, 34990-35426, 35428-35885 |
| WebM container parser and writer. | 35887 | `google-patent-license-webm` | 35921-35943 |
| WebP image encoder/decoder | 35945 | `google-patent-license-webm` | 35979-36001 |

What `implementer` saw in these texts, for `researcher` to check:

- `ffmpeg`: the text says that the parts under the GPL are used only when a builder
  asks for them. The whole text of LGPL 2.1 follows. How this build was made is not
  known.
- `libusbx` and `WebKit` have texts of the LGPL.
- `opus`: the key `proprietary-license` stands on three links to patent licenses that
  are free of charge.
- `WebKit`: the key `proprietary-license` has a score of 30 and stands on a text in
  the form of BSD. It looks like a false alarm.
- "2-dim General Purpose FFT": the text allows use, copies and changes, and then says
  "You may distribute this ORIGINAL package." Whether a changed copy may be given on
  is not clear.
- `Snappy`: CC-BY-3.0 stands on a picture among its test data.

Unknown references: 33 parts. In 27 places the line is only the title "COPYRIGHT AND
PERMISSION NOTICE". The others are in `jsoncpp` (two parts) and `SPIRV-Headers`,
`ffmpeg`, `harfbuzz` ("consult the individual files"), `intl-messageformat` and
`unicode-ident`.

### The parts with terms of the list

By the keys of the scan:

- **apache-2.0** (119): @bufbuild/protobuf; @puppeteer/replay; Abseil; adler2; Anonymous Tokens; anyhow; array-init; base64; bitflags; bytemuck; bytemuck_derive; calendrical_calculations; cfg-if; codespan-reporting; Compact Encoding Detection; Compact Language Detector v3; CrabbyAvif - Library for decoding AVIF files.; Crashpad; crc32fast; CSP Evaluator Core Library, a tool that allows developers to check if a Content Security Policy (CSP) serves as mitigation against XSS attacks; cxx; cxxbridge-macro; diplomat; diplomat; diplomat-runtime; diplomat_core; diplomat_core; displaydoc; either; Emoji Segmenter; equivalent; fdeflate; federated-compute; Fiat-Crypto: Synthesizing Correct-by-Construction Code for Cryptographic Primitives; FlatBuffers; flate2; font-types; gemmlowp; googleapis; hashbrown; heck; Highway: C++ library for SIMD; image; indexmap; International Phone Number Library; itoa; lazy_static; legacy-javascript; libc; libgav1; Lighthouse; Lighthouse i18n.js; LiteRT; log; Material color utilities; Mediapipe Tasks Vision; messageformat; miniz_oxide; moxcms; num-complex; num-derive; num-integer; num-traits; oak; once_cell; png; primal-check; proc-macro2; PSM (Private Set Membership) client side; Puppeteer Core; pxfm; quote; read-fonts; ref-cast; ref-cast-impl; regex-lite; regex-syntax; rustfft; rustversion; ryu; serde; serde_core; serde_derive; serde_json; serde_json_lenient; sfv; Simple Homomorphic Encryption Library with Lattices; skrifa; smallvec; SPIR-V Headers; SPIR-V Tools; SPIRV-Tools; stable_deref_trait; strength_reduce; SwiftShader; syn; syn; temporal_capi; temporal_rs; TensorFlow Lite; TensorFlow Lite Support; TensorFlow Text; The Diff Match and Patch libraries offer robust algorithms to perform the operations required for synchronizing plain text.; The ruy matrix multiplication library; thiserror; thiserror-impl; timezone_provider; transpose; unicode-width; URI Template Parser; utf16_iter; utf8_iter; Vulkan API headers; Vulkan Loader Components; Wasmparser; Web Vitals; write16; zune-core; zune-jpeg.
- **bsd-new** (40): The Chromium Project; Almost Native Graphics Layer Engine; ARM_NEON_2_x86_SSE; Core ML Tools; CRC32C; Dependencies sourced from the upstream `chromium` repository; Devtools-Frontend; flac; Google Double Conversion; inspector protocol; inspector protocol; intl-messageformat; ipcz; jxl; jxl_macros; jxl_simd; jxl_transforms; LevelDB: A Fast Persistent Key-Value Store; libsrtp; libyuv; libzip; Lit; Lit; Lit; Metrics Protos; modp base64 decoder; One Euro Filter; Open Screen Protocol Library; OTS (OpenType Sanitizer); Polymer; Protocol Buffers (javascript); QUICHE; re2 - an efficient, principled regular expression library; Recurrent neural network for audio noise reduction; Search Engines resources; source-map-scopes-codec; subtle; WebRTC; XNNPACK; Zstandard.
- **mit** (38): @vscode/web-custom-data; Acorn, a tiny, fast JavaScript parser written in JavaScript.; Brotli; byteorder; byteorder-lite; CityHash; CityHash; CodeMirror 5; CodeMirror 6; core_maths; derivre; Expat XML Parser; FarmHash; fast_float; FP16; FXDiv; harfrust; json5; libxml; llguidance; Lottie Web; memchr; Microsoft Authentication Library for JavaScript (MSAL.js) for Browser-Based Single-Page Applications; simd-adler32; simdutf unicode transcoder; strck; strum; strum_macros; synstructure; termcolor; third-party-web; toktrie; URL Pattern Library; Volk Meta loader for Vulkan API; VulkanMemoryAllocator; woff2; xml; zmij.
- **unicode-v3** (25): icu_calendar; icu_calendar_data; icu_capi; icu_collections; icu_locale; icu_locale_core; icu_locale_data; icu_normalizer; icu_normalizer_data; icu_provider; icu_provider_adapters; ixdtf; litemap; potential_utf; resb; tinystr; writeable; yoke; yoke-derive; zerofrom; zerofrom-derive; zerotrie; zerovec; zerovec-derive; zoneinfo64.
- **mpl-2.0** (8): symphonia; symphonia-bundle-flac; symphonia-bundle-mp3; symphonia-codec-pcm; symphonia-codec-vorbis; symphonia-common; symphonia-core; symphonia-metadata.
- **bsd-simplified** (5): cpuinfo; dav1d is an AV1 decoder :); OpenH264; pthreadpool; rapidhash.
- **apache-2.0, bsd-new** (4): BoringSSL; BoringSSL; Dawn; dom-distiller-js.
- **isc** (2): d3; hmac-sha256.
- **zlib** (2): foldhash; zlib.
- **apache-2.0, mit** (1): Wuffs (Wrangling Untrusted File Formats Safely).
- **bsd-new, mit** (1): Marked.

### Two notices that the license file does not name

A search of the program itself, with `strings -a C/chrome-headless-shell` and
`grep -i`, found two notices of others. `LICENSE.headless_shell` holds neither
"Gill", "Spider", "Open Font" nor "OFL". The numbers are lines of the output of
`strings` of the command line tools of Apple; its version was not found.

| Notice | Line | Terms |
|---|---|---|
| `Copyright (c) 2015, Google.SpiderSymbolRegularV1http://scripts.sil.org/OFL` | 404058 | The SIL Open Font License, by the link. The list of `AGENTS.md` does not have it |
| A color profile, "sRGB IEC61966-2.1": "Created by Graeme W. Gill. Released into the public domain. No Warranty, Use at your own risk." | 404134 | A statement of public domain by the author |

So the file with the 283 parts is not a full list of what the browser holds. Other
parts with no notice would not show at all.

## `ffmpeg`

| File in `G` | Bytes | What `file` says | Named in `COPYING.LGPLv2.1`? |
|---|---|---|---|
| `ffmpeg-mac` | 2,580,312 | Mach-O 64-bit executable arm64 | no. The file is only the text of the license and names no program |
| `COPYING.LGPLv2.1` | 26,526 | ASCII text | - |

```sh
zsh T/scripts/scan_with_times.sh ffmpeg_text_files 600 T/inputs/ffmpeg_text_files
zsh T/scripts/scan_with_times.sh ffmpeg_compiled_files 1800 T/inputs/ffmpeg_compiled_files
```

The two scans took 6 and 9 seconds, with no error.

- `COPYING.LGPLv2.1` is the whole text of LGPL 2.1, lines 1 to 502, score 100, and
  nothing else.
- The program says of itself that it is "free software", under the LGPL, "either
  version 2.1 of the License, or (at your option) any later version".
- Seven libraries in it say "LGPL version 2.1 or later": `libavdevice`,
  `libavfilter`, `libavformat`, `libavcodec`, `libswresample`, `libswscale` and
  `libavutil`. The search was
  `strings - G/ffmpeg-mac | grep -n -i 'license\|copyright\|configuration'`.
- Its version is `n7.0.1-playwright-build-1011`. The settings of the build have no
  `--enable-gpl`, `--enable-nonfree` or `--enable-version3`. They have
  `--disable-everything`, and then turn on a few parts.
- **It holds two more works.** The settings have `--enable-libvpx` and
  `--enable-zlib`, and the program holds "WebM Project VP8 Encoder v1.14.1" and
  "deflate 1.3.1 Copyright 1995-2024 Jean-loup Gailly and Mark Adler". The folder has
  no license text for either. That `libvpx` is under a BSD license with a grant of
  patents, and `zlib` under Zlib, stands in the license file of the browser, not here.

## What cannot be read on macOS, for step 4

- `@rolldown/binding-linux-x64-gnu` 1.2.19 (MIT by the lock file).
- `lightningcss-linux-x64-gnu` 1.33.0 (MPL-2.0 by the lock file).
- The browser for Linux and `ffmpeg` for Linux, of the same revisions of Playwright,
  1243 and 1011.

For Linux on ARM and for the variant `musl`, the lock file has more packages of the
two: they are in the table of the 31 packages above.

## For the owner

These are the parts whose terms may limit the use, that are under an agreement of a
company, or for which no license is named. `researcher` has not read them yet.

1. **`ABOUT` of the browser.** It says "All rights reserved" and names terms of
   service of Google. The terms are not in the folder.
2. **`typescript` 6.0.3, `ThirdPartyNoticeText.txt`, line 10.** It says that
   "Microsoft, not the third party, licenses the Third Party Code to you under the
   terms set forth in the EULA for the Microsoft Product". The package itself is under
   Apache-2.0 by its field and its license file. Which agreement is meant is not
   known.
3. **`ffmpeg`: `libvpx` and `zlib`.** The folder names no license for them.
4. **Files of the browser that no license file names**: the table above has them.
   They are the snapshot of V8, three `.pak` files, the two files of the Privacy
   Sandbox, and one manifest.
5. **Copied pieces that name no license**, such as those from Stack Overflow in
   `jsdom`, `zod` and `vite`. The list is not read yet.
6. **"2-dim General Purpose FFT" in the browser.** It is not clear whether a changed
   copy may be given on.

## For the list of step 5

Parts under terms that the list of `AGENTS.md` does not have, by the scan. But for
the last line, none is in the product as far as this step shows. Step 1 says which
packages are in the page.

| Part | Terms |
|---|---|
| npm itself, a tool | Artistic License 2.0. The owner answered on 2026-12-30: it stays in use. The record is in `docs/sources.md` |
| `ffmpeg` of the browser test, with the file `COPYING.LGPLv2.1` | LGPL-2.1-or-later |
| The browser of the tests, the build of Google | Not known yet |
| The browser, 38 of its 283 parts | The table above: among them LGPL, FreeType, IJG, Boost, patent licenses of the Alliance for Open Media and of Google, old forms of MIT and X11, and statements of public domain |
| The browser, a font in the program | SIL Open Font License, by a link |
| `lz-string` 1.5.0, three files, and the copy of it in `@testing-library/dom` 10.4.2 | WTFPL version 2. The field and the license file of `lz-string` say MIT |
| `jsdom` 31.0.1, a part of `LICENSE.txt` | W3C Software and Document License 2023 |
| `typescript` 6.0.3, parts of its notice file | Older terms of Unicode, two of W3C, the W3C Community Final Specification Agreement, Khronos |
| `uri-js` 4.4.1, and the copy of it in `ajv` 6.15.0 | BSD-2-Clause-Views, a third form of BSD |
| `micromark-util-html-tag-name` 2.0.1 | CC-BY-SA 4.0, by the read of step 1. It is in the page |

## What `researcher` read itself

This read comes next. Nothing is recorded here yet.

## Who read what

- **Read by a tool.** `npm sbom` and `jq` read the lists of packages. ScanCode Toolkit
  read all 9,757 installed files, the 18 files of the browser, the 283 pieces of its
  license file, and the two files of `ffmpeg`. `grep` searched 8,801 files for words
  of origin, and `strings` with `grep` the programs of the browser and of `ffmpeg`.
- **Read by `implementer` itself.** `ABOUT` whole, and the small files of text of the
  browser but for their long keys. Of `LICENSE.headless_shell`: the headings, and the
  texts of `ffmpeg` in its first 100 lines, `opus`, `WebKit` in part, `Snappy` in part,
  `PFFFT` and "Blackmagic DeckLink SDK - Mac". Of `typescript/ThirdPartyNoticeText.txt`
  the first 30 lines, and of `jsdom/LICENSE.txt` the first 58. For every finding, the
  beginning of the text that the tool marked. Of the first list of words, a
  part. `implementer` is an agent.
- **Not read by anyone.** The findings in their files; the lists of words; most
  license files; the compiled files and the compiled code inside text files; the terms
  of Google; the parts inside npm itself. The browser and `ffmpeg` were not started.

## The small files of this read

A restart clears the scratch folder, so the text stands here. The whole paths are
shortened to `F`, `S`, `T`, `C` and `G`.

### The scan with the time of each file

`T/scripts/scan_with_times.sh`, made from `scan.sh`: two options are new, and the
comment in the second line.

```zsh
#!/bin/zsh
# scan_with_times.sh <name> <limit in seconds> <folder>: scan.sh with the time of each file and 1200 seconds for one file.
set -eu
T=T
start=$(date +%s)
env -i HOME=$T/home PATH=/usr/bin:/bin TMPDIR=$T/tmp SCANCODE_CACHE=$T/cache \
  SCANCODE_TEMP=$T/tmp SCANCODE_TMP=$T/tmp LANG=en_US.UTF-8 PYTHONDONTWRITEBYTECODE=1 \
  sandbox-exec -f $T/scripts/no_network.sb perl -e 'alarm shift; exec @ARGV' $2 \
  $T/env/bin/scancode --no-check-version --license --license-text --info --processes 6 --timing --timeout 1200 \
  --json-pp $T/results/$1.json $3 > $T/results/$1.log 2>&1
echo "$1: ended without error, $(( $(date +%s) - start )) seconds" | tee -a $T/results/times.log
```

### The packages: the fields, the list and the agreement

The filters are in `S/config`. `jq` finds the shared one with `-L S/config`.

```sh
jq -r '.packages|keys[]' F/node_modules/.package-lock.json | while read -r d; do jq -c --arg d "$d" '{($d): (.license // .licenses // null)}' "F/$d/package.json"; done | jq -s add > S/lists/package_fields.json
jq --slurpfile installed F/node_modules/.package-lock.json --slurpfile fields S/lists/package_fields.json -L S/config -f S/config/one_list.jq T/results/packages_of_the_checks.json > S/lists/one_list.json
T/env/bin/python -I S/config/compare_terms.py S/lists/one_list.json > S/lists/one_list_with_agreement.jsonl
jq -r '.agree' S/lists/one_list_with_agreement.jsonl | sort | uniq -c
```

`S/config/packages.jq`:

```jq
# The packages of the installed list, and the package that a file belongs to: the longest key that its path begins with.
def license_file_name: test("^(licen[sc]e|copying|notice|third-party|thirdpartynotice|unlicense)|\\.license$"; "i");
def package_of($keys):
  split("/") as $parts
  | first(range(($parts | length) - 1; 0; -1) | $parts[0:.] | join("/") | select($keys[.])) // "no package";
```

`S/config/one_list.jq`:

```jq
# One line for each package of the installed list.
# "First terms" are those of the first match in the file LICENSE (or LICENCE, COPYING, UNLICENSE, *.LICENSE) at the top of the folder.
# Further terms are all others of the files at the top, a file of notices for other works among them.
include "packages";
def terms: map(.detected_license_expression_spdx // empty) | unique | join("; ");
def matched_terms: [.license_detections[].matches[]] | sort_by(.start_line) | map(.license_expression_spdx);
def own_license_name: test("^(licen[sc]e|copying|unlicense)|\\.license$"; "i");
$installed[0].packages as $packages
| ($packages | map_values(true)) as $keys
| ([.files[] | select(.type == "file") | . + {package: (.path | package_of($keys))}] | group_by(.package) | map({key: .[0].package, value: .}) | from_entries) as $files
| $packages | keys[] as $k
| ($files[$k] // []) as $own
| [$own[] | select(.name | license_file_name)] as $license_files
| [$license_files[] | select((.path | ltrimstr($k + "/") | contains("/")) | not)] as $top
| ($license_files - $top) as $inner
| ([$top[] | select(.name | own_license_name) | matched_terms[0] // empty] | unique) as $first
| {folder: $k, name: ($k | sub("^.*node_modules/"; "")), version: $packages[$k].version, field: $fields[0][$k],
   files: ($own | length),
   top_files: ($top | map(.name)), first_terms: $first,
   further_terms: (([$top[] | matched_terms[]] | unique) - $first),
   inner_files: ($inner | map(.path | ltrimstr($k + "/"))), inner_terms: ($inner | terms),
   other_terms: ($own - $license_files | map(.detected_license_expression_spdx // empty) | unique)}
```

`S/config/compare_terms.py`:

```python
"""Adds to each package whether the field and the first license of its top license file agree.

"The same" means: license-expression reads both, and finds them equal after it has made them simple.
"""

import json
import sys

from license_expression import get_spdx_licensing

licensing = get_spdx_licensing()


def the_same(one: str, other: str) -> bool:
    return licensing.is_equivalent(licensing.parse(one), licensing.parse(other))


text = open(sys.argv[1], encoding="utf-8").read()
decoder = json.JSONDecoder()
position = 0
while position < len(text):
    package, position = decoder.raw_decode(text, position)
    while position < len(text) and text[position].isspace():
        position += 1
    if not package["top_files"]:
        agree = "no license file"
    elif not package["first_terms"]:
        agree = "no license found in the file"
    elif all(the_same(package["field"], terms) for terms in package["first_terms"]):
        agree = "yes"
    else:
        agree = "NO"
    print(json.dumps({**package, "agree": agree}))
```

### The summary of the scan, and the files of no package

```sh
jq '[.files[]|select(.type=="file")] as $f|{files:($f|length),errors:([$f[]|select((.scan_errors|length)>0)]|length),found:([$f[]|select(.detected_license_expression)]|length)}' T/results/packages_of_the_checks.json
jq -r '.files[]|select(.type=="file")|[([.scan_timings[]?]|add//0),.path]|@tsv' T/results/packages_of_the_checks.json | sort -rn | head -12
jq -r -L S/config --slurpfile installed F/node_modules/.package-lock.json 'include "packages"; ($installed[0].packages|map_values(true)) as $k|.files[]|select(.type=="file" and (.path|package_of($k))=="no package")|[.path,.size,(.detected_license_expression_spdx//"-")]|@tsv' T/results/packages_of_the_checks.json > S/lists/files_of_no_package.tsv
```

### The findings outside the list

```sh
jq --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json --slurpfile installed F/node_modules/.package-lock.json -L S/config -f S/config/findings_outside_the_list.jq T/results/packages_of_the_checks.json > S/lists/findings_outside.json
jq -s -r '[.[]|. as $f|(.outside[],.only_for_a_part[])|{k:.,p:$f.package}]|group_by(.k)[]|[.[0].k,length,(map(.p)|unique|join(", "))]|@tsv' S/lists/findings_outside.json
```

`S/config/findings_outside_the_list.jq`:

```jq
# For each file: the keys that the scan found, less the keys of the list of AGENTS.md. The two groups of that list stay apart.
include "packages";
def keys_of: [scan("[A-Za-z0-9.+_-]+")] | map(select(ascii_downcase | IN("and", "or", "with") | not));
$list[0] as $list
| ($installed[0].packages | map_values(true)) as $keys
| .files[] | select(.type == "file")
| .path as $path
| ([.detected_license_expression // empty] + [.license_detections[].matches[].license_expression] + [.license_clues[]?.license_expression // empty]
   | map(keys_of) | add // [] | unique) as $found
| ($found - $list.allowed) as $outside
| select($outside != [])
| {package: ($path | package_of($keys)), path: $path,
   outside: ($outside - $list["allowed only for a part inside a package"]),
   only_for_a_part: ($outside - ($outside - $list["allowed only for a part inside a package"])),
   matches: [((.license_detections[].matches[] | . + {place: "detection"}), (.license_clues[]? | . + {place: "clue"}))
             | (.license_expression | keys_of) as $here | select($here - $list.allowed != [])
             | {place, terms: .license_expression, start_line, end_line, score, rule: .rule_identifier, text: (.matched_text // "" | .[0:300])}]}
```

### The words of origin

```sh
cd F; find node_modules -type f | sort > S/lists/files_before_the_scan.txt
grep -v -E '^node_modules/(\.vite|\.tmp|\.vitest-cache)/|^node_modules/\.package-lock\.json$|\.map$|\.node$' S/lists/files_before_the_scan.txt > S/lists/files_for_the_word_search.txt
zsh S/config/words_of_origin.sh F S
grep -v -i -E '(im|ex)ported from|obtain a copy of|obtaining a copy of|a copy of this software|gets a copy of|readable copy of the attribution|based on \(or derived from\)' S/lists/words_strong.txt | grep -v -i -E '/(licen[sc]e|copying|notice|thirdpartynotice)[^/:]*:[0-9]+:.*derivative work' > S/lists/words_strong_without_set_phrases.txt
```

`S/config/words_of_origin.sh`. It cuts a line of a hit after 600 characters:

```zsh
#!/bin/zsh
# words_of_origin.sh <folder frontend> <scratch folder>: the two searches for words of origin. It judges nothing.
set -u
cd $1
strong='copied from|copy of|modified copy of|derivative|derived from|adapted from|ported from|port of|taken from|borrowed from|forked from|fork of|lifted from|based on|same as|retrieved from'
weak='inspired by|originally (from|by|written)|^[ /*]*from:|credit|courtesy|https?://[^ )]*(github|gitlab|stackoverflow|spec\.|w3\.org|whatwg|ecma|unicode\.org|ietf|mozilla)'
package_of() { cut -d: -f1 | sed -E 's#^(.*node_modules/(@[^/]+/)?[^/]+)/.*#\1#' }
for kind in strong weak; do
  tr '\n' '\0' < $2/lists/files_for_the_word_search.txt | xargs -0 env LC_ALL=C grep -a -H -n -i -E ${(P)kind} | LC_ALL=C cut -c1-600 > $2/lists/words_$kind.txt
  LC_ALL=C package_of < $2/lists/words_$kind.txt | sort | uniq -c | sort -rn > $2/lists/words_${kind}_by_package.txt
  echo "$kind: $(wc -l < $2/lists/words_$kind.txt) lines in $(wc -l < $2/lists/words_${kind}_by_package.txt) packages"
done
```

### Archives, fonts, pictures and compiled files

Started in `F`:

```sh
find node_modules -type f -print0 | xargs -0 file --separator '|' -N > S/lists/file_types.txt
grep -v -i -E '\|\s*.*(text|JSON data|source code)' S/lists/file_types.txt
find node_modules -type f -print0 | xargs -0 file --mime-encoding -N | grep -E ': *binary$'
grep -i -E '\.(png|jpe?g|gif|svg|ico|webp|bmp|ttf|otf|woff2?|eot|icns|pdf)$' S/lists/files_before_the_scan.txt
grep -i -E '\.(zip|tgz|gz|tar|bz2|xz|br|zst|7z|jar|whl|node|wasm|dylib|so|exe|dll|a|o)$' S/lists/files_before_the_scan.txt
tr '\n' '\0' < S/lists/files_for_the_word_search.txt | LC_ALL=C xargs -0 grep -a -l -E 'AGFzbQE'
tr '\n' '\0' < S/lists/files_for_the_word_search.txt | LC_ALL=C xargs -0 grep -a -o -n -i -E 'data:(font|image|application|audio|video)/[a-z0-9.+-]+;base64,.{0,20}|d09GR.{10}|H4sIA.{10}|iVBORw0KGgo.{8}'
```

The third command also names three files of text that hold unusual or almost no
characters: `xmlchars/xml/1.1/ed2.d.ts`, `rolldown/dist/shared/prompt-DkftHXS7.mjs`
and `@testing-library/user-event/dist/esm/event/types.js`.

### The browser and `ffmpeg`

The copies. `cp -c` makes a copy that shares its blocks on the disk of macOS:

```sh
cd C; for f in ABOUT LICENSE.headless_shell vk_swiftshader_icd.json PrivacySandboxAttestationsPreloaded/manifest.json resources/accessibility/reading_mode_gdocs_helper_manifest.json resources/accessibility/reading_mode_gdocs_helper/content.js resources/accessibility/reading_mode_gdocs_helper/gdocs_script.js; do mkdir -p T/inputs/browser_text_files/$(dirname $f); cp -p $f T/inputs/browser_text_files/$f; done
cp -cp chrome-headless-shell *.dylib *.pak icudtl.dat v8_context_snapshot.arm64.bin PrivacySandboxAttestationsPreloaded/privacy-sandbox-attestations.dat T/inputs/browser_compiled_files/
cp -p G/COPYING.LGPLv2.1 T/inputs/ffmpeg_text_files/; cp -cp G/ffmpeg-mac T/inputs/ffmpeg_compiled_files/
```

The list of the files, and the search for their names. The same first command, with
`G`, gave the list of `ffmpeg`:

```sh
cd ~/Library/Caches/ms-playwright/chromium_headless_shell-1243; find . -type f | sort | while read f; do printf '%s\t%s\t%s\t%s\n' "$f" "$(stat -f %z "$f")" "$(file -b "$f" | tr '\n' ';' | cut -c1-160)" "$(shasum -a 256 "$f" | cut -c1-64)"; done > S/lists/browser_files.tsv
for f in $(cd C; find . -type f | sed 's#.*/##'); do echo "$f: $(grep -c -i -F -- "$f" C/LICENSE.headless_shell)"; done
strings -a C/chrome-headless-shell | grep -n -i -E 'Graeme W. Gill|scripts.sil.org'
grep -n -i 'graeme\|open font\|scripts.sil\|OFL\|spider\|srgb' C/LICENSE.headless_shell
```

For `ABOUT` the second command counts 7 lines: they hold the word "about". The
hashes of the four main files, by `shasum -a 256`:

| File | SHA-256 |
|---|---|
| `LICENSE.headless_shell` | `14561bfc58f207af7ade768e8b95e99f9cf8af6d9aa46b4c0d9ae0b3a97585cc` |
| `chrome-headless-shell` | `a0bfe7b4da4787b66058477d696cd1d09065d25f06a548947722b9af77ee8282` |
| `COPYING.LGPLv2.1` | `b634ab5640e258563c536e658cad87080553df6f34f62269a21d554844e58bfe` |
| `ffmpeg-mac` | `662398c99429f5493ff0ff40cdcd97ea25132addcbdedafd0741389964147825` |

The parts of the license file:

```sh
jq --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json --rawfile headings S/lists/browser_parts.tsv -f S/config/browser_parts.jq T/results/browser_license_parts.json > S/lists/browser_parts_with_terms.json
jq -s -r '[.[]|.found[]]|group_by(.)|sort_by(-length)[]|"\(.[0]) \(length)"' S/lists/browser_parts_with_terms.json
```

`S/config/browser_parts.jq`:

```jq
# One line for each part of LICENSE.headless_shell: its heading, its terms by the scan, and the keys that the group "allowed" does not have.
def keys_of: [scan("[A-Za-z0-9.+_-]+")] | map(select(ascii_downcase | IN("and", "or", "with") | not));
$list[0] as $list
| .files[] | select(.type == "file")
| (.name | ltrimstr("part_") | tonumber) as $number
| ($headings | split("\n")[$number] | split("\t")) as $heading
| ([.detected_license_expression // empty] + [.license_detections[].matches[].license_expression] + [.license_clues[].license_expression]
   | map(keys_of) | add // [] | unique) as $found
| ($found - $list.allowed) as $outside
| {part: .name, line: ($heading[0] | tonumber), heading: $heading[1], size, terms: .detected_license_expression_spdx,
   found: $found,
   outside: ($outside - $list["allowed only for a part inside a package"]),
   only_for_a_part: ($outside - ($outside - $list["allowed only for a part inside a package"])),
   matches: [((.license_detections[].matches[] | . + {place: "detection"}), (.license_clues[] | . + {place: "clue"}))
             | (.license_expression | keys_of) as $here | select($here - $list.allowed != [])
             | {place, terms: .license_expression, first_line_in_the_file: (.start_line + ($heading[0] | tonumber) - 1), last_line_in_the_file: (.end_line + ($heading[0] | tonumber) - 1), score, rule: .rule_identifier, text: (.matched_text // "" | .[0:300])}]}
```

## New files in the folder of the trial

- `T/scripts/scan_with_times.sh`: the new script. `scan.sh` and `no_network.sb` are
  unchanged.
- `T/inputs/browser_text_files/`, `browser_license_parts/`, `browser_compiled_files/`,
  `ffmpeg_text_files/` and `ffmpeg_compiled_files/`: copies. The packages were scanned
  where they are.
- `T/results/packages_of_the_checks`, `browser_text_files`, `browser_license_parts`,
  `browser_compiled_files`, `ffmpeg_text_files` and `ffmpeg_compiled_files`, each with
  `.json` and `.log`. The script also added six lines to `T/results/times.log`.
