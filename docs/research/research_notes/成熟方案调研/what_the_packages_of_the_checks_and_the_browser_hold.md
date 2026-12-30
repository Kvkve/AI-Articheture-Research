# What the packages of the checks and the browser hold

Step 2 of task 9. Date: 2026-12-30. The plan is in `docs/tasks.md`.

This note has two parts of work. `implementer` did the work with the tools: lists,
scans and searches. A tool can only mark a place. `researcher` then read the marked
places, in four reads. What it found is in "What `researcher` read itself". A finding
in the sections before that one is what a tool said.

All of it serves the checks. Some packages are also in the page: step 1 names them. npm
also builds the page.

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
  reference that it could not follow. `researcher` read each: 8 are false alarms, 10
  are references to a license of the list, and 15 are real parts under other terms or
  point to one. The real ones: WTFPL in `lz-string` and in the copy of it in
  `@testing-library/dom`, a third form of BSD in `uri-js` and its copy in `ajv`, and
  terms of W3C and Khronos in the notices of `jsdom` and `typescript`.
- `researcher` read 1,383 lines with words of origin. 135 say that something comes
  from another work, 1,223 do not, and 25 are not clear. Some pieces come from Stack
  Overflow, and no file names a license for them.
- The notice file of `typescript` says that Microsoft gives the parts of others
  on under the terms of an agreement of its own. **For the owner.**
- The browser has a file with 283 parts, each with a text. For 219 of them the
  scan found only licenses of the list. 25 more are under Unicode-3.0, which the
  list allows for a part inside a package. 38 have at least one other key. By the read
  of `researcher`, 6 of these are under licenses of the list after all, 24 are under
  other terms, 5 of them with a text for which no rating was found, 6 have a patent text
  of a company or an alliance, and 2 are not clear. The last part, `intl-messageformat`,
  is under BSD-3-Clause.
- The browser also has a file `ABOUT` that says "Google Chrome", "All rights
  reserved", and names terms of service. **For the owner.** `researcher` found the
  terms of Google for Chrome. It found no text of Google that says whether they hold
  for this build.
- The main program of the browser holds a notice of a font under the SIL Open Font
  License and one of a color profile in the public domain. The file with the 283
  parts names neither.
- `ffmpeg` is under LGPL-2.1-or-later by its own text. It also holds `libvpx` and
  `zlib`, and its folder has no license text for those two. No offer of the source was
  found. `libvpx` comes with a patent grant of Google. **For the owner.**
- npm itself holds 215 packages. 69 of its files have a finding outside the list or a
  reference that the tool could not follow. `researcher` read them. 40 are under
  BSD-3-Clause, by two that it opened and a search; `reviewer` then found the line in
  all 40. Of the other 29, 18 are false alarms, 3
  are references, and 8 are real terms or statements. Not all of npm was read: see "The parts
  inside npm".
- `researcher` found terms that npm names for its registry and its website: terms of a
  company. **For the owner.**

## The programs

| Program | Version |
|---|---|
| npm, which was also read itself | 10.9.2 |
| Node.js | 23.9.0 |
| ScanCode Toolkit (`scancode-toolkit-mini`) | 33.0.0 |
| `jq` | 1.7.1, as macOS has it |
| `file` | 5.41, as macOS has it |

The system was macOS on an ARM processor. `F` stands for the folder `frontend/`
of the repository, `S` for the scratch folder of this step, and `T` for the folder
of the trial of ScanCode Toolkit. The commands were run with the whole paths. The folder
of the browser, the folder of `ffmpeg` and the folder of npm are written out.

- `S`: `/private/tmp/claude-501/s/210312928201/scratchpad/task9_step2`
- `T`: `/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial`

The folder of the browser is `~/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64`,
and that of `ffmpeg` is `~/Library/Caches/ms-playwright/ffmpeg-1011`.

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
held. They cannot be brought back. `npm config get logs-max` gives 10: npm keeps 10
logs. The eight that were left are all of 2026-12-30.
**Do not repeat the command as it stands.** By the code of npm 10.9.2,
`lib/utils/log-file.js`, npm cleans its logs also when it writes none. It removes all old
logs beyond `logs-max`, so 0 means all. Why only three were gone was not looked into. By the
same code, `--logs-dir=<a scratch folder>` and no `--logs-max` avoids it: npm then writes and
cleans only there. This was not run.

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

## The lists that `researcher` was given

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

**Folders named `dist`.** `researcher` saw that a folder search of its own tool skipped
them without a word. These lists came from `find` and `grep`, which do not. Of the 9,757
installed files, 2,431 are below a folder `dist`, and 2,199 of these are in the 8,801
files of the search. In the hits, 512 of the 2,133 strong lines, 467 of the 1,383 lines
and 1,039 of the 17,393 weak lines are from there.

The second line is a help for reading, made with `grep -v`. The first list stays the
full one. The counts by package are in the files with `_by_package` in the name. The
largest are:

- Strong: `typescript` 332, `@types/node` 118, `vitest` 96, `eslint` 79, `vite` 74,
  `@eslint/config-array` 74, `zod` 60, `lru-cache` inside `jsdom` 57, `undici` 46.
- Weak: `typescript` 8,076, `csstype` 1,068, `jsdom` 799, `undici` 598, `zod` 463,
  `@testing-library/dom` 355, `lightningcss` 340, `@types/node` 274.

Most hits say nothing on origin, such as "support of" and "based on the value". The
lines below do. `implementer` saw them in the list and judged none of them. They are
examples. The whole read is in "The third read: the words of origin":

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

### Words on limits of use

One more search went over the same 8,801 files, for words such as "non-commercial", "personal
use only", "proprietary", "used with permission" and "terms of use". It gave 8 lines, in
`S/lists/words_of_limits.txt`:

- `lightningcss/LICENSE` and `lightningcss-darwin-arm64/LICENSE`, line 257 in each: "end user
  license agreements", in the text of MPL-2.0.
- `typescript/ThirdPartyNoticeText.txt` 50: "Terms of Use", in the older license of Unicode.
- `jsdom/lib/jsdom/living/webidl/DOMException-impl.js` 40: "A proprietary V8 extension".
- `eslint-scope`, `eslint` and `gensync`: "for evaluation" of code. `ansi-regex`: a sentence on
  the history of terminals.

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

| File in the folder of the browser | Bytes | What `file` says | Is its name in `LICENSE.headless_shell`? | A part there that seems to belong to it |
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

It was the first lead for `researcher`, who looked for the terms of Google.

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
awk '{l[NR]=$0} END{d="--------------------"; for(i=1;i<=NR-2;i++) if(l[i]==d && l[i+2]==d && l[i+1]!=d) print i"\t"l[i+1]}' ~/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/LICENSE.headless_shell > S/lists/browser_parts.tsv
cd T/inputs/browser_license_parts
csplit -s -k -n 3 -f part_ ~/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/LICENSE.headless_shell $(cut -f1 S/lists/browser_parts.tsv | tail -n +2)
cat part_* | cmp - ~/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/LICENSE.headless_shell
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

What `implementer` saw in these texts, before the read of `researcher`:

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

A search of the program itself, with `strings -a ~/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell` and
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

| File in the folder of `ffmpeg` | Bytes | What `file` says | Named in `COPYING.LGPLv2.1`? |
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
  `strings - ~/Library/Caches/ms-playwright/ffmpeg-1011/ffmpeg-mac | grep -n -i 'license\|copyright\|configuration'`.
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

This holds the parts of case 3 and case 4 of the four reads of `researcher` and of the work
with the tools. `implementer` held the reads against the two tables, part by part. The rule for a part inside a tool has four cases. In the words of
`AGENTS.md`:

1. The license is in the list.
2. "A free or open-source license is one that the Open Source Initiative approves, that
   the Free Software Foundation marks as free, or that the Blue Oak Council rates", and
   "a clear statement by the authors or the maintainers of a part that it is in the
   public domain counts as one too". Such a part is recorded.
3. "Ask the owner first when the terms of a part limit who may use it or for what, such
   as non-commercial use only, or when a part is under terms that are not a free or
   open-source license, such as a license agreement of a company or of a person."
4. "When no license is named for a part, or it is not clear which terms hold": "record the
   part and tell the owner in the next report. The work does not stop for it."

The note records the facts. It gives no judgment and no proposal.

### Asked first

Case 3, and six texts for which no rating was found.

| Part | The fact that decides it |
|---|---|
| The browser of the tests, `ABOUT` | It says "Google Chrome", "All rights reserved" and "See the Terms of Service at chrome://terms". The published terms of Google for Chrome, and the Google Terms of Service that they bring in, are agreements of a company. The first says that a patent license for AVC video is only for the personal use of a consumer or uses with no remuneration. The second does not allow copying, changing or distributing the software. For whom: when the use is for an organization, a representative with the authority to do so must agree, and there are requirements of age. The second also says that open-source terms can override parts of it. No text of Google was found that says whether these terms hold for this build |
| `typescript` 6.0.3, `ThirdPartyNoticeText.txt` line 10 | "Microsoft, not the third party, licenses the Third Party Code to you under the terms set forth in the EULA for the Microsoft Product". The package holds no such agreement |
| `typescript` 6.0.3, the same file, lines 115 to 165: Web Background Synchronization | "W3C Community Final Specification Agreement", with patent commitments. No rating was found |
| The browser, Alliance for Open Media Video Codec | A patent license of an alliance, with conditions for whoever takes it |
| The browser, `iamf_tools` | The same patent license. Its BSD text gives no patent rights |
| The browser, `libvpx` | A patent grant of Google that ends when the taker sues |
| The browser, WebM container parser and writer | The same grant |
| The browser, WebP | The same grant |
| The browser, `opus` | Patent licenses at three pages of the IETF. They are not in the file, and they cover only programs that follow the specification of Opus |
| `ffmpeg` of the tests, for the `libvpx` 1.14.1 inside it | The separate patent grant of Google that comes with `libvpx`. It ends when the taker sues. It is the grant of the `libvpx` in the browser. The folder of `ffmpeg` does not hold its text |
| `baseline-browser-mapping` 2.11.39, data from useragents.io | The [terms of useragents.io](https://useragents.io/terms-and-conditions) are an agreement of a named person, last updated in May 2026. They name no free license. They forbid repackaging the service as a competing one without permission. On giving the data on they say: "Attribution to UserAgents.io is appreciated when data or results are redistributed or publicly displayed." Read raw by `reviewer` on 2026-12-30. **The doubt:** the readme of the package, line 518, says that useragents.io "provides a private API for this module", so it is not clear that the public terms hold for this data. The stricter case is taken |
| npm, its registry and its website | Terms of a company. The `LICENSE` of npm says "Use governed by terms published on https://www.npmjs.com", under the registry and the website. It does not say whether these terms hold for the program. The terms were not read |

Seven parts here have a patent text: six in the browser, and the `libvpx` in `ffmpeg`.
`researcher` says that the copyright license of each of the six is BSD, and the license of
`libvpx` at its source is BSD too. It read the patent texts as an agreement of a company or a
person. They add rights, and they have conditions.

**Six texts with no rating found.** Each grants use, change and distribution.
`researcher` found no rating of the Open Source Initiative, the Free Software Foundation or
the Blue Oak Council for them. `AGENTS.md` names these three as what makes a license free
or open source, so this note does not call the six free. `researcher` marked
five of them. `implementer` added the sixth after the review: the reads show no rating for it.

| Text | Where |
|---|---|
| The form of MIT of Khronos, with "Materials" for "Software" | `typescript` 6.0.3, notices, lines 169 to 189; SPIRV-Headers in the browser |
| W3C Software and Document License 2023 | `jsdom` 31.0.1, `LICENSE.txt` lines 48 to 95 |
| The terms of "fft" of Mark Olesen | The browser |
| The terms of the "General Purpose FFT" of Takuya Ooura | The browser |
| The FFTPACK license of UCAR, for PFFFT | The browser |
| The text of M.I.T. for the file `install-sh`: "use, copy, modify, distribute, and sell" | The browser, inside `icu`, "only for ICU4C" |

### To tell, no question

Case 4: no license is named, or it is not clear which terms hold.

| Part | The fact that decides it |
|---|---|
| The program of the browser itself | Google names no license for it on the pages of Chrome for Testing. The folder points to terms of Google and to open-source texts |
| The browser: the snapshot of V8, three `.pak` files, the two files of the Privacy Sandbox, the manifest of the reading mode | No terms in the files, and no part of the license file could be named for them |
| The browser: `vk_swiftshader_icd.json`, and the two scripts of the reading mode | The first names no terms. The scripts name a "BSD-style license" in a file `LICENSE`, and the folder has no file of that name. That they belong to the parts "SwiftShader" and "The Chromium Project" is an inference |
| The browser, "2-dim General Purpose FFT" of Ooura | "You may distribute this ORIGINAL package". Nothing on a changed copy |
| The browser, the ITU G.722 codec | A part is based on a codec "Copyright (c) CMU 1993", with no terms for it |
| The browser, `harfbuzz` | It points to files `COPYING` in folders that the license file does not hold |
| The browser, `icu` | A copyright line of Chih-Hao Tsai with no terms of its own |
| `ffmpeg` of the tests | Its folder has no license text for `libvpx` and `zlib`, which it holds. No offer of the source and no build files of this revision were found |
| `typescript` 6.0.3, notices, line 10 | It is not clear whether the line covers one section or all of them. The question to the project got no answer |
| `lz-string` 1.5.0, and its copy in `@testing-library/dom` 10.4.2 | The field and `LICENSE` say MIT, and the files say WTFPL 2 |
| `jsdom`, `zod`, `vite`: four pieces that say "Borrowed from", "Adapted from" or "Based on" Stack Overflow | No file names a license |
| `zod`, `jsdom`, `ajv`, `update-browserslist-db`, `debug`: nine places with a link to Stack Overflow next to code | The same. That code was copied is an inference |
| `typescript`, `lib.dom.d.ts`, and `csstype` 3.2.4: descriptions that seem to come from MDN | One sentence equals the page of MDN, whose prose is under CC BY-SA. The files name Apache-2.0 and MIT |
| `estraverse` 5.3.0, and its copy in `esquery` 1.7.0 | "based on John Freeman's implementation". No link and no terms |
| `fast-levenshtein` 2.0.6; `cross-spawn` 7.0.6 | "Based on the algorithm at" a page of Wikipedia; "Algorithm below is based on" a page of qntm.org. Whether text or code was taken is not said |
| Eleven rows in `vitest`, `vite`, `micromark-util-edit-map`, `fast-deep-equal`, `extend` and `vfile` | The package names no terms of the other work, and `researcher` did not look them up in this read. Step 1 had looked up three of them, `markdown-rs`, jQuery and `node-process`: all under MIT |
| `@babel/core` 7.29.13, `lib/vendor/import-meta-resolve.js` | A file in a folder `vendor`, with no copyright line. The `LICENSE` of Babel does not name it |
| `jsdom` 31.0.1, `lib/jsdom/level3/xpath.js` | A whole file by an author who is not named, with no license. `LICENSE.txt` does not name it |
| `ajv` 6.15.0, `lib/compile/formats.js` 38, 43 and 48 | Patterns with a link to `is-my-json-valid`, "sources from jsen validator", and a link to a page of the book "Regular Expressions Cookbook". The file names no terms, and they were not looked up |
| `@exodus/bytes`, `fallback/multi-byte.encodings.json` | Tables that may come from the Encoding standard of the WHATWG. Nobody opened them |
| npm, the logo | "Copyright (c) Mathias Pettersson and Brian Hammond", and no license |
| npm, the typeface "Gubblebum Blocky" | "Copyright (c) Tjarda Koster", "Used with permission". Who has the permission, and for what, is not said. No file of a font was found in npm |
| npm, `normalize-package-data` 7.0.0 | "code originally written by Isaac Z. Schlueter. Used with permission." No license is named for that code |
| npm, `@npmcli/redact` 3.0.0 | The field says ISC, and the license file is MIT. Both are in the list |
| npm, `@pkgjs/parseargs` 0.11.0 | The field says MIT, and the license file is Apache-2.0. Both are in the list |
| npm, `sprintf-js` 1.1.3 | `bower.json` says BSD-3-Clause-Clear, and `package.json` and `LICENSE` say BSD-3-Clause |

### What goes into the question of step 3

The criterion says that the owner is asked in step 3, before the copy of the browser for
Linux is fetched, if terms are found that limit the use or that are no free or open-source
license. Such terms were found, and whether they hold for this build was not. The facts for
that question:

- What `ABOUT` says, and that the main program holds the text "Google Chrome for Testing".
- The terms of Google for Chrome, last changed on 2025-09-30, "apply to the executable code
  version of Chrome and ChromeOS". They name neither Chrome for Testing nor the headless
  shell. They bring in the Google Terms of Service.
- What these two limit: the AVC patent license is only for the personal use of a consumer or
  uses with no remuneration, and the software may not be copied, changed or distributed.
- For whom: an authorized representative must agree when the use is for an organization, and
  there are requirements of age.
- The Google Terms of Service say that open-source terms can override parts of them.
- The pages of Google for Chrome for Testing name no terms for the program. One says that it
  was made "purely for browser automation and testing purposes".
- A public question on this of 2025-11-04 has no answer.
- `LICENSE.headless_shell` in the same folder holds open-source texts. No sentence that says
  what it covers was found in its first 80 lines.
- Whether this build can decode AVC video is not verified.
- No source says that the terms differ for Linux. Whether the copy for Linux holds the same
  `ABOUT` was not checked.
- `researcher` read the web pages through a tool that gives an extract. `reviewer` then read
  the terms of Google raw on 2026-12-30, and found the quotes and dates of this note right.

## For the list of step 5

Parts of case 2: a free or open-source license that the list of `AGENTS.md` does not have.
The parts of cases 3 and 4 are in the tables above and belong to that list too.

In the table of case 2 below, only the last row is in the product, as far as this step shows.
Step 1 says which packages are in the page. Of the parts of case 4, it lists three there:
`micromark-util-edit-map`, `extend` and `vfile`.

| Part | Terms |
|---|---|
| npm itself, a tool | Artistic License 2.0. The owner answered on 2026-12-30: it stays in use. The record is in `docs/sources.md` |
| `ffmpeg` of the tests, with the file `COPYING.LGPLv2.1` | LGPL-2.1-or-later, by what the program says |
| `lz-string` 1.5.0, three files, and its copy in `@testing-library/dom` 10.4.2 | WTFPL 2 |
| `uri-js` 4.4.1, and its copy in `ajv` 6.15.0 | BSD-2-Clause-Views. If "BSD" in the list takes in this third form, it is case 1 |
| `typescript` 6.0.3, notices, the part on the DOM | W3C Software and Document License, the form of 2015 |
| The browser: Blackmagic DeckLink SDK, `dragonbox` | Boost Software License 1.0 |
| The browser: `ffmpeg`, `libusbx`, WebKit | LGPL |
| The browser: FreeType | FreeType Project License |
| The browser: `libjpeg-turbo`, `jpeg-encoder`, and files inside `ffmpeg` | IJG |
| The browser: `harfbuzz`, `libxslt` | Old forms of MIT and X11 |
| The browser: `llvm-libc` | NCSA |
| The browser: `icu` | ICU License, NAIST, GPL with the exception of Autoconf for files of the build, public domain. The text of M.I.T. in it is under "Asked first" |
| The browser: `libutf` | An older license of Unicode |
| The browser: V8 fork of fdlibm | SunPro |
| The browser: G.711, SMHasher, Snappy, spl sqrt floor, SQLite, Perfetto | Statements of public domain, or the blessing of SQLite. Snappy also has a picture under CC BY 3.0 |
| The browser: a font in the main program, "SpiderSymbol" | SIL Open Font License, by a link |
| The browser: a color profile in the main program | A statement of public domain |
| npm, `spdx-exceptions` 2.5.0 | CC-BY-3.0, by its field. It has no license file |
| npm, `jsbn` 1.1.0 | MIT with one more condition: "All redistributions must retain an intact copy of this copyright notice and disclaimer". The Blue Oak Council rates it "Silver" |
| npm, the logo that the readme of `glob` names | CC BY-SA 4.0. No file of the logo was found in the package |
| `micromark-util-html-tag-name` 2.0.1 | CC BY-SA 4.0, copied from the CommonMark specification. It is in the page |

Facts that step 5 needs next to the table:

- **The terms of Google for the browser.** Terms for Chrome were found. "Any Google statement
  that says which terms hold for Chrome for Testing binaries" was not found.
- **`ffmpeg`.** No offer of the source was found, in the folder or on the pages that were
  read. The build files of this revision are not public, as far as was found. The folder has
  no text for `libvpx` and `zlib`. The [license of
  `libvpx`](https://raw.githubusercontent.com/webmproject/libvpx/v1.14.1/LICENSE) asks that
  its text goes with a compiled copy. The [license of
  `zlib`](https://raw.githubusercontent.com/madler/zlib/v1.3.1/LICENSE) does not.
- **The files of the browser that no license file covers.** They are under "To tell". The
  license file also names neither the font nor the color profile.
- **The pieces from Stack Overflow.** By its page on licensing, content is under CC BY-SA 2.5
  before 2011-04-08, 3.0 from then until before 2018-05-02, and 4.0 from 2018-05-02 on. None
  is in the list. The date of no piece was looked up.
- **npm: what is not read.** No search for words of origin was made there. Of the eight packages
  with no license file, seven were not opened. The terms on npmjs.com were not read. The rest is
  in "What was not read inside npm".

## The parts inside npm

`docs/sources.md` said that the parts inside npm would be read in step 2. npm 10.9.2 lies in
`/opt/homebrew/lib/node_modules/npm`. Nothing was changed there. The sandbox
could read the place, so no copy was made.

```sh
zsh T/scripts/scan_with_times.sh npm_10_9_2 1800 /opt/homebrew/lib/node_modules/npm
```

- It read 2,408 files in 62 seconds, with no error. The slowest file took 4 seconds. In 598
  files it found a license.
- The folder has 2,409 files. The one that the tool skipped is
  `node_modules/sprintf-js/dist/.gitattributes`. 16 links in `node_modules/.bin` were not
  followed.
- There is no compiled program, archive or font by the endings and by `file`. Two pictures:
  `node_modules/qrcode-terminal/example/basic.png` and `node_modules/retry/equation.gif`.

### The packages

npm holds 215 packages in its `node_modules`, 197 by name and version. 174 are at the top,
and 41 inside another package. npm has no list of them of its own there, so each folder of a
package with a `package.json` was taken. The full list is
`S/lists/npm_one_list_with_agreement.jsonl`. It also has a line for npm itself.

| License by the field | Packages |
|---|---|
| ISC | 101 |
| MIT | 86 |
| Apache-2.0 | 11. `qrcode-terminal` writes it in an old form, "Apache 2.0" |
| BlueOak-1.0.0 | 7 |
| BSD-2-Clause | 6 |
| BSD-3-Clause | 2 |
| CC0-1.0 | 1, `spdx-license-ids` |
| CC-BY-3.0 | 1, `spdx-exceptions`. The list of `AGENTS.md` does not have it |

| Agree | Packages |
|---|---|
| yes | 192 |
| no license file | 8 |
| no | 15 |

- **No license file:** `@npmcli/agent` 3.0.0 (ISC), `eastasianwidth` 0.2.0, `err-code` 2.0.3
  and `imurmurhash` 0.1.4 (MIT), `is-cidr` 5.1.0 (BSD-2-Clause), `@sigstore/verify` 2.0.0
  inside `sigstore` (Apache-2.0), `spdx-exceptions` 2.5.0 (CC-BY-3.0) and
  `spdx-license-ids` 3.0.20 (CC0-1.0). The license is that of the field.
- **No agreement.** The first terms are those of the first match in the license file:

| Package | Field | First terms in the license file | Further terms there |
|---|---|---|---|
| `@npmcli/redact` 3.0.0 | ISC | MIT | - |
| `@pkgjs/parseargs` 0.11.0 | MIT | Apache-2.0 | - |
| `encoding` 0.1.13 | MIT | MIT-0 | - |
| `abbrev` 3.0.0, and 2.0.0 inside `nopt` | ISC | "ISC OR MIT" | ISC, MIT |
| `chownr` 3.0.0 and `yallist` 5.0.0, each inside `cacache` and inside `node-gyp`; `package-json-from-dist` 1.0.1 | BlueOak-1.0.0 | A key of the GPL with the Classpath exception or the CDDL, on lines 2 to 5, score 50 | BlueOak-1.0.0 |
| `normalize-package-data` 7.0.0, `npm-install-checks` 7.1.1, `npm-user-validate` 3.0.0 | BSD-2-Clause | BSD-3-Clause | BSD-2-Clause |
| `jsbn` 1.1.0 | MIT | A reference that the tool could not follow | A form of MIT with more words |
| `qrcode-terminal` 0.12.0 | "Apache 2.0" | Apache-2.0. The library does not read the old form of the name | MIT |

Two packages have license files in inner folders: `@npmcli/fs` (`lib/cp/LICENSE`, MIT) and
`node-gyp` (`gyp/LICENSE`, BSD-3-Clause, and three files in `gyp/pylib/packaging/`,
Apache-2.0 and BSD-2-Clause). In `@npmcli/arborist` it is only a program named `license.js`.

### The findings

The same filter gives **69 files**. In 52 of them there is a reference that the tool could
not follow.

**One thing to know first.** When a file says "see the LICENSE file", the tool looks for that
file and adds its findings to the first one. In 40 files of `node-gyp/gyp` the only findings
of this kind stand in the file `LICENSE` of npm itself. The first lines of
`gyp/pylib/gyp/generator/make.py` name a "BSD-style license", and `gyp/LICENSE` is
BSD-3-Clause by the scan. The other 29 files have a finding in their own text:

| Key | Files | Where |
|---|---|---|
| `artistic-2.0` | 2 | `LICENSE` 3 and 32 to 232, `package.json` 260, both of npm |
| `gpl-2.0`, `classpath-exception-2.0`, `cddl-1.1` | 5 | The license files of `chownr`, `yallist` and `package-json-from-dist`, lines 2 to 5, score 50 |
| `mit-addition` | 1 | `jsbn/LICENSE` 10 to 34, score 100 |
| `cc-by-3.0` | 1 | `spdx-exceptions/package.json` 9, score 100 |
| `apple-runtime-library-exception`, `u-boot-exception-2.0`, `wxwindows-exception-3.1` | 1 | `spdx-exceptions/index.json` 60, 62 and 66, a list of names |
| `cc-by-sa-4.0` | 1 | `glob/README.md` 866 to 868: "The logo is licensed under a Creative Commons Attribution-ShareAlike 4.0 International License", score 86 |
| `clear-bsd` | 2 | `sprintf-js/bower.json` 6, "BSD-3-Clause-Clear", score 100; `spdx-correct/index.js` 176 |
| `gpl-1.0-plus`, `lgpl-2.0-plus`, `lgpl-2.1-plus`, `mpl-1.0`, `wtfpl-2.0`, `other-permissive` | 1 | `spdx-correct/index.js` 31 to 180, a table of names |
| `gpl-1.0-plus`, a clue | 3 | The help of npm on its settings, the text `gpld` |
| `gpl-3.0`, `free-unknown`, and in some `json` and `unknown-spdx` | 5 | The help of npm on `package.json`, in five files |
| `dco-1.1` | 1 | `node-gyp/CONTRIBUTING.md` 10 to 34 |
| `proprietary-license` | 2 | `lib/commands/view.js` 271 and 281; `validate-npm-package-license/index.js` 21, score 80 |
| `unknown-license-reference` | 12 | `LICENSE` of npm 7 and 26; five files of help; `jsbn/LICENSE` and `index.js`; `node-gyp/README.md`, `gyp/pyproject.toml` and `lib/Find-VisualStudio.cs`; `normalize-package-data/LICENSE` 2 |

Every match with its file, lines, key, score, the file that its text stands in and the start
of the text is in `S/lists/npm_findings_for_researcher.tsv`, 224 lines and a heading.
`implementer` judged none.
`researcher` read them: see "The fourth read: the findings inside npm". In short:

- The 40 files of `node-gyp/gyp` are under `gyp/LICENSE`, BSD-3-Clause. It opened two of them
  and searched the headers of a folder. For the others this is an inference.
- Of the 29 other files, 13 are false alarms. 5 are false alarms on the key, and their text is
  BlueOak-1.0.0. 3 are references. 8 are real terms or statements.
- Of the 15 packages whose field and license file do not agree by the scan, it reads 12 as
  under a license of the list, `@npmcli/redact` and `@pkgjs/parseargs` as not clear, and `jsbn`
  as a form of MIT that the list does not have.

In the scan of the packages of the checks the tool did the same in 14 files. There it added
only findings of MIT, so no finding outside the list came from another file.

### What the `LICENSE` of npm names next to its license

Lines 1 to 26 of `/opt/homebrew/lib/node_modules/npm/LICENSE`, before the text of the Artistic License 2.0:

```text
The npm application
Copyright (c) npm, Inc. and Contributors
Licensed on the terms of The Artistic License 2.0

Node package dependencies of the npm application
Copyright (c) their respective copyright owners
Licensed on their respective license terms

The npm public registry at https://registry.npmjs.org
and the npm website at https://www.npmjs.com
Operated by npm, Inc.
Use governed by terms published on https://www.npmjs.com

"Node.js"
Trademark Joyent, Inc., https://joyent.com
Neither npm nor npm, Inc. are affiliated with Joyent, Inc.

The Node.js application
Project of Node Foundation, https://nodejs.org

The npm Logo
Copyright (c) Mathias Pettersson and Brian Hammond

"Gubblebum Blocky" typeface
Copyright (c) Tjarda Koster, https://jelloween.deviantart.com
Used with permission
```

- The logo has a copyright line and no license. The typeface is "Used with permission". No
  file of a font is in the folder.
- The use of the registry and of the website is under terms on the web page of npm. They were
  not read.

### What was not read inside npm

The rule for a tool asks for the read of its parts before the install. npm was in use before.
`researcher` read the findings on 2026-12-30. This stays not read, and goes into the list of
step 5 as not read:

- No search for words of origin was made. A part with no word on a license would not show.
- The eight packages with no license file were not opened, but for `spdx-exceptions`.
- The 192 packages whose field and license file agree by the scan.
- 38 of the 40 files of `node-gyp/gyp`, one by one. The folders named `dist`, as a whole.
- The terms on npmjs.com, and the terms of the logo and of the typeface.
- The file that the tool skipped, `sprintf-js/dist/.gitattributes`.

## What `researcher` read itself

Four reads, all on 2026-12-30. The agent ran on the model `sonnet`, as its definition
`.claude/agents/researcher.md` names it. It ran and installed nothing. Every web page and
file below was accessed on 2026-12-30.

The text of the four parts below is that of the agent. "I" and "my" mean `researcher`.
`implementer` shortened paths, wrote the marks of the agent out in full, and moved its lists
"For the owner" and "For the list of step 5" into the sections above. The counts are as the
agent gave them. The four cases are those of "For the owner".

### The first read: the terms of the browser and of `ffmpeg`

How to read its marks: **[file]**: the agent read the file, or the lines that it names, on
the computer. **[page, via tool]**: the page came through a tool that answers with an
extract, so the raw page was not seen; words in quotation marks are as the tool gave them.
**[snippet]**: seen only in a result of a search. **[inference]**: a conclusion of the agent.
"Date n/s": the page states no date, or the tool gave none.

`implementer` adds: this read says that the versions of the libraries and the options of
`ffmpeg` 1011 were not found. The program itself holds them: see "`ffmpeg`" above.

#### What the files on the computer say

Folder: that of the browser

`ABOUT`, whole text **[file]** (vendor claim; copyright year 2026):

```
Google Chrome

Copyright 2026 Google LLC. All rights reserved.

Chrome is made possible by the Chromium open source project
(https://www.chromium.org/) and other open source software
(chrome://credits).

See the Terms of Service at chrome://terms.
```

- It names the product "Google Chrome". It names no version, and not "Chrome for Testing" or "headless". **[file]**
- `LICENSE.headless_shell`, lines 1 to 80 **[file]**: it starts with the heading "The Chromium Project", a 2015 copyright of The Chromium Authors and a BSD three-clause text, then other parts with their texts. The first 80 lines hold no sentence that says which files or which binary the license file covers. I did not read the rest (another agent does).
- The file listing of the folder shows no file with "Widevine" in its name. **[file listing]**

ffmpeg folder: `ffmpeg-mac`, `COPYING.LGPLv2.1`, two marker files. The first 30 lines of the COPYING file are the plain text of the GNU LGPL 2.1; they name no library of this build. **[file]**

#### Where Playwright gets the build

From the installed files (Playwright 1.63) **[file]**:
- `driver/package/browsers.json`: `chromium-headless-shell`, revision 1243, browser version 153.0.8010.12, title "Chrome Headless Shell". `chromium` has the title "Chrome for Testing". `ffmpeg` has revision 1011.
- `driver/package/lib/coreBundle.js`, lines 32652 to 32661 and 32937: the path is `builds/cft/153.0.8010.12/mac-arm64/chrome-headless-shell-mac-arm64.zip`, from the one mirror `https://cdn.playwright.dev`.
- Linux x64 and arm64 use `cftUrl` too (lines 32911 to 32921; the arm64 names are `linux-arm64/...`).
- ffmpeg path: `builds/ffmpeg/%s/ffmpeg-mac-arm64.zip` (line 33042).

Same in the source at tag v1.63.0: [registry/index.ts](https://raw.githubusercontent.com/microsoft/playwright/v1.63.0/packages/playwright-core/src/server/registry/index.ts) **[page, via tool]**, date of the tag n/s.

What the vendor says: since 1.57 "Playwright now runs on Chrome for Testing builds rather than Chromium" ([release notes](https://playwright.dev/docs/release-notes#version-157), date n/s, **[page, via tool]**, first 100,000 characters only). The same notes say Arm64 Linux still used Chromium in 1.57; the 1.63 files above use the Google path for arm64.

The [docs on browsers](https://playwright.dev/docs/browsers) say the default download is from "Microsoft's CDN" (date n/s, **[page, via tool]**).

**[inference]** The build is Google's "Chrome for Testing" `chrome-headless-shell`, served from a Microsoft address; it is not a Microsoft build of Chromium. Grounds: the path `builds/cft/<version>/<Google's archive name>`, the release notes, and Google's `ABOUT` file. Not shown: that the archive on Microsoft's server is byte for byte Google's.

#### The terms of Google

##### `chrome://terms`: the Chrome terms

[Chrome/ChromeOS/GooglebookOS Additional Terms of Service](https://www.google.com/chrome/terms/), "Last modified: 30 September, 2025". **[page, via tool]**, vendor's legal text.

- Scope: they "apply to the executable code version of Chrome and ChromeOS."
- "By using Chrome or ChromeOS, you agree to the Google Terms of Service" (the tool cut the sentence there).
- The tool found no "Testing" and no "headless" on the page. So the terms do not cover Chrome for Testing or `chrome-headless-shell` by name.
- They say most source code is free under open-source licenses listed at `chrome://credits`.
- AVC note, under a heading "AVC", as the tool returned it: "licensed under the AVC patent portfolio license for the personal use of a consumer or other uses in which it does not receive remuneration" (to encode, and to decode certain video). "No license is granted or shall be implied for any other use." (Capitals on the page.)
- The words "non-commercial" and "H.264" do not appear. So the earlier wording "personal and non-commercial" is not the page's wording; it says personal use of a consumer, or uses without remuneration.
- I did not read the text that `chrome://terms` shows inside this build, or check that the build serves that address. The web page may differ from the text in a binary. Unverified.

##### The Google Terms of Service, which the Chrome terms bring in

[policies.google.com/terms](https://policies.google.com/terms), effective July 30, 2026. **[page, via tool]**, vendor's legal text.

- On software given as part of the services: "We give you permission to use that software as part of the services." The tool summarised: worldwide, non-exclusive, free of fees, not transferable.
- "You may not copy, modify, distribute, sell, or lease any part of our services or software." Reverse engineering is also limited.
- Open source: the tool summarised that open-source license terms can override parts of these terms.
- Tool summary: for use for an organization, an authorized representative must agree; users under the age for an own Google Account need a parent's permission; business users indemnify Google in some cases.

**[inference]** These are terms of a company, and they are not a free or open-source license. Whether they bind a user of `chrome-headless-shell` is not settled by any Google text I found. The only link is the `ABOUT` file in the folder.

##### What Google says about Chrome for Testing

- [Announcement blog](https://developer.chrome.com/blog/chrome-for-testing) (date not returned by the tool), **[page, via tool]**: made "purely for browser automation and testing purposes"; "It should only be used to consume trustworthy content." The tool found no license or terms in it. Whether the first sentence limits use in law is not said.
- [Repository](https://github.com/GoogleChromeLabs/chrome-for-testing) and its [README](https://raw.githubusercontent.com/GoogleChromeLabs/chrome-for-testing/main/README.md): label Apache-2.0; no terms for the binaries, nothing on who may use them. Date n/s. **[page, via tool]**
- [Download page](https://googlechromelabs.github.io/chrome-for-testing/): no license or terms text. Date n/s. **[page, via tool]**

##### Public questions

- [chromium-discuss thread](https://groups.google.com/a/chromium.org/g/chromium-discuss/c/KKJLGEzeeWU), 2025-11-04: one message, **no reply** on 2026-12-30. It asks whether the binaries are under the same license as Chromium. **[page, via tool]**, one person's question.
- [cutweave issue 389](https://github.com/cutweave/cutweave/issues/389), opened 2026-12-01, open, no replies: "The source is BSD-3-Clause, but the binary's `ABOUT` file points to Google's Terms of Service." **[page, via tool]**, one project's open question.
- A search for an issue of Playwright on these terms found none **[snippet]**. I could not search GitHub's issue tracker itself.
- I found no issue of the Chrome for Testing repository on the terms (searched by web search only).

##### How one packager read it (criticism and a contrary reading)

All **[page, via tool]**; one project's reading of files, not legal authority. Project `gominimal/pkgs`:
- [Issue 684](https://github.com/gominimal/pkgs/issues/684) (2026-09-09, closed 2026-11-05): treats the full `chrome` bundle as under Chrome terms that do not permit redistribution; treats the `chrome-headless-shell` zip as BSD-3-Clause, with no Widevine files.
- [PR 718](https://github.com/gominimal/pkgs/pull/718) (2026-09-18, merged): the same for version 153.0.8010.52. It reports no Widevine wording in the license file. The tool found no mention of `ABOUT` there.
- [PR 928](https://github.com/gominimal/pkgs/pull/928) (closed 2026-10-20): the full `chrome` bundle's `ABOUT` points to `chrome://terms`; the author judged the bundle non-redistributable. A reviewer noted that it holds patent-licensed H.264 and AAC decoders.

Note **[inference]**: the headless shell copy here also has an `ABOUT` that names Google Chrome and points to `chrome://terms`. PR 718 does not discuss it.

##### Video codecs in this build

- At tag 153.0.8010.12, [chrome_for_testing/args.gni](https://chromium.googlesource.com/chromium/src/+/refs/tags/153.0.8010.12/chrome/browser/chrome_for_testing/args.gni) sets `proprietary_codecs = true` and `ffmpeg_branding = "Chrome"`; [features.gni](https://chromium.googlesource.com/chromium/src/+/refs/tags/153.0.8010.12/build/config/features.gni) turns the codecs on for Chrome for Testing builds. **[page, via tool]**, source code.
- [headless/BUILD.gn](https://chromium.googlesource.com/chromium/src/+/refs/tags/153.0.8010.12/headless/BUILD.gn), same tag: the file `LICENSE.headless_shell` is made only `if (proprietary_codecs)`. **[page, via tool]**; the tool gave an extract, not the block.
- **[inference]** Since this folder holds that file, the headless shell was probably built with the proprietary-codec setting on. I did not see the build arguments of the headless shell, and read no compiled file.
- Against: [an issue of OpenChatCut](https://github.com/0xsline/OpenChatCut/issues/162) (2026-09-22, Windows) says its bundled headless shell cannot decode H.264 or AAC; a later comment says it advertises H.264 and fails to decode. One person's experience. So whether this binary holds a working AVC decoder is **unverified**.
- [Chromium's audio/video page](https://www.chromium.org/audio-video/) lists H.264 under codecs "Limited to Google Chrome" (date n/s, **[page, via tool]**).
- Whether the AVC note holds for this build: no source says so or says not.

#### The ffmpeg

- [Playwright's `browser_patches` on main](https://github.com/microsoft/playwright/tree/main/browser_patches) lists firefox, webkit, winldd; no ffmpeg folder (date n/s; the tool warned the list may be incomplete).
- [Commit history of that folder](https://github.com/microsoft/playwright/commits/main/browser_patches/ffmpeg): last commit 2022-08-25, "devops: move to a new infra (#16845)". **[page, via tool]**
- [PR 43021](https://github.com/microsoft/playwright/pull/43021) (merged 2026-10-01) links the newer ffmpeg build to `microsoft/playwright-browsers#2558`. [That repository](https://github.com/microsoft/playwright-browsers) gave HTTP 404. **[page, via tool]**
- **[inference]** The build files moved to a repository that is not public. So the build files of revision 1011 were **not read**.

Last public build files found, tag v1.25.0 (year 2022; **older than revision 1011**), [CONFIG.sh](https://raw.githubusercontent.com/microsoft/playwright/v1.25.0/browser_patches/ffmpeg/CONFIG.sh), [build.sh](https://raw.githubusercontent.com/microsoft/playwright/v1.25.0/browser_patches/ffmpeg/build.sh), [build-mac.sh](https://raw.githubusercontent.com/microsoft/playwright/v1.25.0/browser_patches/ffmpeg/build-mac.sh), all **[page, via tool]**:
- ffmpeg n4.3.1, libvpx v1.9.0, zlib v1.2.11, linked statically.
- `--disable-autodetect --disable-everything`, then a short list (mjpeg, VP8, png, webm, matroska). No `--enable-gpl` and no `--enable-nonfree` in the config. No H.264.
- `build.sh` puts `COPYING.LGPLv2.1` into the zip.
- Sources are fetched from github.com/madler/zlib, chromium.googlesource.com/webm/libvpx and git.ffmpeg.org. Playwright's scripts themselves are Apache-2.0.
- **[inference]** By those files the build was LGPL 2.1 or later. For 1011 this rests on the COPYING file in the folder.

Source offer: I found **no** source archive and no written offer for revision 1011, in the folder (file names only) or on the pages above. The general [FFmpeg legal page](https://www.ffmpeg.org/legal.html) asks distributors to provide matching source **[snippet]**.

The exact version string can be read by running the binary ([an old copy of Playwright's README](https://cdn.jsdelivr.net/npm/playwright-fasttrack@1.8.0-next/third_party/ffmpeg/README.md), third-party mirror, **[page, via tool]**). I ran nothing.

#### What Playwright says

- `driver/package/LICENSE` starts as Apache License 2.0; `NOTICE` names Microsoft and code from Puppeteer. Neither names a browser or ffmpeg. **[file]**
- `ThirdPartyNotices.txt`: the earlier read says it covers npm code and names no browser and no ffmpeg ([page](https://github.com/microsoft/playwright/blob/main/packages/playwright-core/ThirdPartyNotices.txt) not re-read today). My own search tool returns nothing in that ignored folder for some files, so I did not confirm it.
- [Docs on browsers](https://playwright.dev/docs/browsers): no license or terms section. They say Chromium does not have all codecs of Google Chrome, tied to licensing. Date n/s. **[page, via tool]**
- I found no statement of Playwright on the terms of the downloaded browsers or ffmpeg.

#### Linux

- No source says that the terms differ between systems. The Chrome terms speak of the executable version of Chrome and ChromeOS, with no per-system part in the extract. **[page, via tool]**
- The download code treats Linux the same way (`cftUrl`). **[file]**
- Whether the Linux zip holds the same `ABOUT` and `LICENSE.headless_shell`: a packager reports the license file in both CfT zips it checked at 153.0.8010.52 ([PR 718](https://github.com/gominimal/pkgs/pull/718)); `ABOUT` not mentioned. Not checked by me.
- The test on the pull requests downloads its own copy on the runner. **[inference]**

#### Not found or not verified

- Any Google statement that says which terms hold for Chrome for Testing binaries.
- The raw text of any web page; all came through a summarising tool. Key legal quotes should be read in a browser before a decision rests on their exact words.
- The text of `chrome://terms` inside this build, and whether the build serves it or `chrome://credits`.
- Whether this binary decodes H.264; the build arguments of the headless shell.
- Publication dates of the Google blog, the repository pages and the Playwright docs.
- Playwright's current ffmpeg build files (`microsoft/playwright-browsers`: 404; `browser_patches/ffmpeg` at v1.50.0, v1.57.0, `release-1.63`: 404).
- Library versions and options of ffmpeg revision 1011; a source offer for it.
- Issues of Playwright or of Chrome for Testing on the terms (web search only).
- Whether Microsoft has its own permission from Google to serve these builds. No source read says anything.
- The rest of `LICENSE.headless_shell` and `COPYING.LGPLv2.1`; no compiled file was read.

### The second read: the findings, and the license file of the browser

Paths of packages start at `frontend/node_modules/`. "No rating found" is a mark of the
agent: the words grant use, copies, change and distribution, and it found no rating for this
text at the Open Source Initiative, the Free Software Foundation or the Blue Oak Council. Web
pages came through a tool that returns an extract, so none was read in full. In the columns
for a line, "tool" gives the line that ScanCode Toolkit named, where it counts in another way.

#### The 33 files of `findings_outside.json`

| # | File | Lines | Key | What the text is | Result | Case |
|---|---|---|---|---|---|---|
| 1 | `@eslint-community/eslint-utils/index.js` | 1806 | unknown ref | "@author Toru Nagashima ... See LICENSE file in root directory for full license." The package `LICENSE` is MIT | a reference, MIT | 1 |
| 2 | `.../eslint-utils/index.mjs` | 1802 | unknown ref | Same comment | a reference, MIT | 1 |
| 3 | `.../eslint-utils/index.js.map` | 1 (tool: 1803) | unknown ref | Same comment inside the source map | a reference, MIT | 1 |
| 4 | `.../eslint-utils/index.mjs.map` | 1 | unknown ref | Same | a reference, MIT | 1 |
| 5 | `.../eslint-utils/node_modules/eslint-visitor-keys/dist/eslint-visitor-keys.cjs` | 321 | unknown ref | Same comment. `LICENSE` of this inner package is Apache-2.0 | a reference, Apache-2.0 | 1 |
| 6 | `.../eslint-visitor-keys/lib/index.js` (inner) | 3 | unknown ref | Same | a reference, Apache-2.0 | 1 |
| 7 | `eslint-visitor-keys/dist/eslint-visitor-keys.cjs` | 122 | unknown ref | Same comment. `LICENSE` is Apache-2.0 | a reference, Apache-2.0 | 1 |
| 8 | `eslint-visitor-keys/lib/index.js` | 3 | unknown ref | Same | a reference, Apache-2.0 | 1 |
| 9 | `@rolldown/binding-darwin-arm64/rolldown-binding.darwin-arm64.node` | tool: 20106 | gpl-1.0-plus, clue | Compiled file. The match is the bytes `0.gpl` between bytes that are not text (seen with a search that printed only the surroundings; the file was not read) | false alarm | - |
| 10 | `@testing-library/dom/dist/@testing-library/dom.umd.js` | 11966-11969 | wtfpl-2.0 | "Copyright (c) 2013 Pieroxy", "under the terms of the WTFPL, Version 2": copy of `lz-string`, version 1.4.5 by its comment | real: WTFPL | 2 (note A) |
| 11 | `.../dom.umd.js.map` | 1 (tool: 12646) | wtfpl-2.0 | Same notice in the source map | real, same | 2 |
| 12 | `.../dom.umd.min.js.map` | 1 (tool: 12434) | wtfpl-2.0 | Same. A search of `dom.umd.min.js` for `WTFPL` and `lz-string` gave no hit | real, same | 2 |
| 13 | `lz-string/libs/base64-string.js` | 1-4 | wtfpl-2.0 | Pieroxy, WTFPL 2, "For more information see LICENSE.txt". There is no `LICENSE.txt`; `LICENSE` is MIT and `package.json` says MIT | real: WTFPL in the file's own notice | 2 (note A) |
| 14 | `lz-string/libs/lz-string.js` | 1-4 | wtfpl-2.0 | Same notice | real | 2 (note A) |
| 15 | `lz-string/reference/lz-string-1.0.2.js` | 1-4 | wtfpl-2.0 | Same notice, version 1.0.2-rc1 | real | 2 (note A) |
| 16 | `uri-js/LICENSE` | 3-11 | bsd-2-clause-views | "Copyright 2011 Gary Court": two BSD conditions, warranty text, closing sentence on "views and conclusions" | real: BSD-2-Clause-Views | see "The seven packages with a doubt" |
| 17 | `uri-js/dist/es5/uri.all.js` | 1; 715-741 | same | Banner "URI.js v4.4.1 ... License: http://github.com/garycourt/uri-js", then the same text | real, same | as 16 |
| 18 | `uri-js/dist/es5/uri.all.js.map` | 1 (tool: 442-464) | same | Same text in the source map | real, same | as 16 |
| 19 | `uri-js/dist/es5/uri.all.min.js` | 1 | same | Only the banner with the link; the tool takes the link for this license | a reference, to the package `LICENSE` | as 16 |
| 20 | `uri-js/dist/es5/uri.all.min.js.map` | 1 (tool: 581-603) | same | Full text in the source map | real, same | as 16 |
| 21 | `uri-js/dist/esnext/uri.js` | 8-34 | same | Full text as a comment | real, same | as 16 |
| 22 | `ajv/dist/ajv.bundle.js` | 5248; 5962-5988 | same | Copy of `uri-js` 4.4.1 inside the bundle of `ajv`: banner and full text | real: `uri-js` copy | as 16 |
| 23 | `deep-is/README.markdown` | 70 | unknown ref | "Released under the MIT license, see LICENSE for details." `LICENSE` is MIT text | a reference, MIT | 1 |
| 24 | `fsevents/README.md` | 87 | unknown ref | "The MIT License ... see LICENSE file." `LICENSE` is MIT | a reference, MIT | 1 |
| 25 | `which/CHANGELOG.md` | 137 | unknown ref, clue | Changelog line "* isc license" | false alarm | 1 |
| 26 | `jsdom/LICENSE.txt` | 59-95; 108; 117-140 | w3c-software-2023, unknown ref, unicode-v3 | Lines 48-95: W3C Software and Document License (2023) for material from CSS Color Module Level 4 in `lib/jsdom/living/css/utils/color-spaces.js`. Lines 99-140: Unicode License V3 for bidirectional character data of Unicode 17.0.0. Line 108 is that text's title "COPYRIGHT AND PERMISSION NOTICE" | real: two parts; line 108 is a false alarm | W3C 2023: no rating found. Unicode-3.0: 1 (list, part inside a package) |
| 27 | `typescript/ThirdPartyNoticeText.txt` | 3; 10; 23-79; 85-99; 118-165; 172-189 | unknown ref, unicode, w3c, w3c-community-final-spec, khronos | See "The notices of `typescript` 6.0.3" | real: several parts; line 10 refers to an agreement that is not in the file | see "The notices of `typescript` 6.0.3" |
| 28 | `flatted/README.md` | 3 | artistic-2.0 | Badge "License: ISC" linking to opensource.org/licenses/ISC. No word "Artistic" | false alarm | 1 |
| 29 | `electron-to-chromium/package.json` | 14-15 | json | List `files`: "full-chromium-versions.json", "LICENSE". Field `license`: ISC | false alarm | 1 |
| 30 | `hashery/README.md` | 832 | public-domain, clue | A sales point about the hash method FNV1: "**Public Domain** - No licensing restrictions" | false alarm (inference: it speaks of the method, and names no part with terms) | 1 |
| 31 | `json-stable-stringify-without-jsonify/package.json` | 4 | public-domain, clue | Description "with no public domain dependencies". Field: MIT | false alarm | 1 |
| 32 | `property-information/readme.md` | 1006-1011 | cc-by-3.0 | "[MIT] (c) Titus Wormer. Derivative work based on React, licensed under MIT (c) Facebook". No Creative Commons text. Score 12.9 | false alarm | 1 |
| 33 | `tough-cookie/dist/index.cjs.map` | 1 | uoi-ncsa, pi-lab-1.0 | One-line source map. Its copyright lines are of Phil Booth (MIT, "Extracted from check-types.js") and Salesforce.com (BSD, 3 conditions). Search for "Illinois", "NCSA", "Pi-Lab", "Laboratory", "SPDX": no hit | false alarm (inference: the tool matched pieces of the MIT and BSD texts) | 1 |

Counts (33): **false alarm 8** (9, 25, 28-33). **Reference resolved to a license of the list 10** (1-8, 23, 24). **Real part, or reference to a real part under other terms, 15** (10-18, 19-22, 26, 27).

**Note A, WTFPL.** `lz-string/LICENSE` and `package.json` say MIT; the three source files (and the copy in `@testing-library/dom`) say WTFPL 2. The files do not say which holds. WTFPL itself: FSF calls it free ([FSF list](https://www.gnu.org/licenses/license-list.en.html)); Blue Oak rates it "Lead" ([list](https://blueoakcouncil.org/list)).

#### The notices of `typescript` 6.0.3

Read whole (193 lines). Package field and `LICENSE.txt`: Apache-2.0 (a search of `LICENSE.txt` for "Third Party" and "EULA" gave nothing).

**What it says about which terms hold:**
- Line 3 (head of the file): third-party material is below; "the license under which Microsoft received such third party material" is set out; "Microsoft reserves all other rights not expressly granted".
- Line 10, inside the section headed "DefinitelyTyped": the original notices are "provided for informational purposes only. Microsoft, not the third party, licenses the Third Party Code to you under the terms set forth in the EULA for the Microsoft Product."
- Line 12: "This project is licensed under the MIT license ... Provided for Informational Purposes Only", then the MIT text.
- For whom: "to you". The file does not define "you", "EULA" or "Microsoft Product", and the package holds no EULA (search of `*.md`, `*.txt`, `*.json` of the package: the word is only in this file).
- Whether line 10 covers only DefinitelyTyped or all sections after it is **not clear**. It stands inside the first section, and it calls "Third Party Code" the "projects listed below" (inference: it can be read either way).
- Upstream: [microsoft/TypeScript issue #65096](https://github.com/microsoft/TypeScript/issues/65096), opened 2026-11-02, asks exactly this. A maintainer wrote that he had no authoritative answer and offered to forward it to Legal; a bot closed it on 2026-11-05 for inactivity. No answer seen. The same sentence stands in [NOTICE.txt on main](https://raw.githubusercontent.com/microsoft/TypeScript/main/NOTICE.txt).

| Part named | Lines | Terms in the file | Case |
|---|---|---|---|
| DefinitelyTyped | 9-19 | MIT; plus line 10 (Microsoft EULA) | 1 for MIT; **3** for line 10 |
| Unicode data files and software (c) 1991-2017 | 22-79 | Unicode's older license for data files and software | 1 (inference: it is Unicode-DFS-2016, which the list has for a part inside a package) |
| DOM (W3C) | 85-99 | W3C Software and Document License, the 2015 form (OSI approves W3C-20150513, [OSI](https://opensource.org/licenses)) | 2 |
| DOM (WHATWG, 2018) | 103-109 | CC BY 4.0, full text | 1 |
| Web Background Synchronization Specification | 115-165 | "W3C Community Final Specification Agreement": copyright grant with attribution, and patent commitments for implementations of the specification | **3** (an agreement; no rating found; ScanCode's page calls it "Permissive" but says nothing on open source, [page](https://scancode-licensedb.aboutcode.org/w3c-community-final-spec.html)) |
| WebGL, (c) 2018 Khronos | 169-189 | The words of MIT with "Materials" for "Software" | no rating found ([ScanCode page](https://scancode-licensedb.aboutcode.org/khronos.html)) |

#### The seven packages with a doubt

**`uri-js` 4.4.1** (and its copy in `ajv`): BSD-2-Clause-Views. Blue Oak rates it "Silver" ([list](https://blueoakcouncil.org/list)); [SPDX](https://spdx.org/licenses/) marks neither FSF nor OSI. So it is a rated free license. Whether "BSD" without a number in `AGENTS.md` takes in this third form is not said in the file: I record **case 2**, or 1 if "BSD" takes it in.

| Package (no license file) | `package.json` | Readme | Source files | Does that license ask that its text goes with copies? | Case |
|---|---|---|---|---|---|
| `@humanfs/types` 0.15.0 | Apache-2.0 | "Apache 2.0", no text | none found | Yes: "a copy of this License" ([4(a)](https://www.apache.org/licenses/LICENSE-2.0)) | 1 |
| `@rolldown/binding-darwin-arm64` 1.2.19 | MIT | says nothing on terms | only a compiled file, not read | Yes: the notice "shall be included in all copies" ([MIT](https://spdx.org/licenses/MIT.html)) | 1 |
| `esrecurse` 4.3.0 | BSD-2-Clause | **full text** | **full text** at the head of `esrecurse.js` | Yes, conditions 1 and 2 ([BSD-2-Clause](https://spdx.org/licenses/BSD-2-Clause.html)) | 1 |
| `imurmurhash` 0.1.4 | MIT | **full text** | names authors, no terms (first 30 lines) | Yes | 1 |
| `natural-compare` 1.4.0 | MIT | names MIT, with a link | "@license MIT License" | Yes | 1 |
| `saxes` 6.0.0 | ISC | no license sentence; says it is "a fork of sax 1.2.4" | no license sentence found in `saxes.js` | Yes: notices "appear in all copies" ([ISC](https://spdx.org/licenses/ISC.html)) | 1 |

For `saxes`, the notices of `sax` 1.2.4 were not checked.

#### The 38 parts of the browser with terms outside the list

Source: the pieces `part_NNN` of `LICENSE.headless_shell` of `chrome-headless-shell` revision 1243.

| Piece | Part | Terms in plain words | Case |
|---|---|---|---|
| 001 | 2-dim General Purpose FFT (Ooura) | "You may use, copy, modify this code for any purpose and without fee. You may distribute this ORIGINAL package." No word on giving on a changed copy | **4** |
| 008 | Alliance for Open Media Video Codec | BSD 2 conditions, plus "Alliance for Open Media Patent License 1.0": royalty-free patent grant only for encoders and decoders; the licensee must make own necessary patents available, must pass the license on; ends if the licensee sues | **3** (a patent license of an alliance) |
| 016 | Blackmagic DeckLink SDK - Mac | Boost Software License 1.0 form | 2 |
| 056 | dragonbox | Apache-2.0 with LLVM exception, and Boost 1.0 | 2 (Boost) |
| 065 | ffmpeg | LGPL 2.1 or later (full text); some files MIT/X11/BSD, ISC, IJG (credit the IJG with executables). GPL parts "None ... are used by default". Names non-free options (`--enable-nonfree`); whether this build used any option is not said here | 2 |
| 066 | fft (Mark Olesen) | Use, copy, change, distribute "for any purpose without fee", keep the notice. An explaining line adds "provided you don't try to sell it as your own" | no rating found |
| 074 | FreeType | FreeType Project License (2006-01-27): free for any purpose, credit required | 2 (FSF free; Blue Oak Bronze) |
| 077 | General Purpose FFT (Ooura) | "use, copy, modify and distribute this code for any purpose (include commercial use) and without fee" | no rating found |
| 080 | harfbuzz | "Old MIT". Says parts under other licenses are in files named COPYING in subdirectories; **those are not in the license file** | 2 (OSI: MIT-Modern-Variant per SPDX); the other parts: tell |
| 086 | iamf_tools | BSD 3 conditions with "NO EXPRESS OR IMPLIED LICENSES TO ... PATENT RIGHTS" (Clear BSD), plus AOM Patent License 1.0 as above; one web demo file Apache-2.0 | **3** (patent license) |
| 087 | icu | Unicode-3.0; ICU License; BSD 3 for word lists (Google, libtabe, Lao, Burmese, double-conversion); NAIST terms for IPADIC with ICOT terms (distribution must not "contravene any of the laws" of the countries concerned); public domain time zone data; MIT; MIT-old form of M.I.T.; GPL with Autoconf exception for build files "only for ICU4C". A line "Copyright 1996 Chih-Hao Tsai" has no terms of its own | 2 (NAIST-2003 is Blue Oak Lead) |
| 100 | A-law and u-law (G.711), SpanDSP | Author "place[s] this code in the public domain" | 2 |
| 109 | jpeg-encoder | MIT or Apache-2.0, and IJG for two files; the text says the crate ships no IJG file and Chromium added one | 2 |
| 111, 112 | jsoncpp (two) | Public domain or MIT, user's choice | 1 |
| 122 | libjpeg-turbo | IJG (acknowledgment required), BSD 3, zlib | 2 |
| 123 | libm | MIT "as a whole"; portions from musl and others "licensed under extremely permissive terms" | 1 |
| 125 | libusbx | LGPL 2.1 (full text) | 2 |
| 126 | libutf | MIT, and an older Unicode license with a clause to mark changed data | 2 (inference: Unicode-DFS-2015 form, Blue Oak Bronze) |
| 127 | libvpx | BSD 3, plus Google "Additional IP Rights Grant (Patents)": royalty-free, ends if the licensee sues over these implementations | **3** (a patent grant of a company) |
| 129 | libxslt | MIT form with a no-advertising sentence (X11 form) | 2 |
| 140 | llvm-libc | Apache-2.0 with LLVM exception; legacy LLVM license (University of Illinois/NCSA) and MIT | 2 (NCSA) |
| 162 | opus | BSD 3 form, then "Opus is subject to the royalty-free patent licenses" at three IETF pages (see "Web checks on ratings and patent pages"). The patent terms are **not in the file**, and they cover only implementations that follow the Opus specification | **3** |
| 164 | Paul Hsieh's SuperFastHash | "OLD BSD", 3 conditions | 1 |
| 165 | Perfetto | Apache-2.0, BSD 3, BSD 2; one file with the SQLite blessing ("disclaims copyright") | 2 (blessing: Blue Oak Lead) |
| 166 | PFFFT | FFTPACK license of UCAR, 2004: a BSD-like form, redistribution in source and binary with or without change | no rating found (SPDX calls it NCL; no flag seen) |
| 172 | Protocol Buffers | BSD 3, plus a sentence that generated code belongs to the owner of the input | 1 |
| 204 | SMHasher | MurmurHash files public domain; the rest MIT | 2 (public domain) |
| 205 | Snappy | BSD 3; test data: one picture CC BY 3.0 (allows commercial use and changes, [deed](https://creativecommons.org/licenses/by/3.0/)), MIT, CC BY, public domain | 2 |
| 209 | SPIRV-Headers | Khronos form of MIT with "Materials"; jsoncpp as above; CC BY 4.0 for documents | no rating found (Khronos form) |
| 211 | spl sqrt floor | Public domain, by a quoted e-mail of the author | 2 |
| 212 | sqlite | "The author disclaims copyright", blessing | 2 (`AGENTS.md` names SQLite for Python's module only) |
| 238 | ITU G.722 codec | S. Underwood puts "my own contributions" in the public domain. "Based in part on" a codec "Copyright (c) CMU 1993", **with no terms for that part** | **4** |
| 247 | unicode-ident | Apache-2.0 and Unicode-3.0 | 1 (part inside a package) |
| 253 | V8 fork of fdlibm | Sun: "freely granted, provided that this notice is preserved" | 2 (Blue Oak Bronze) |
| 260 | WebKit | "doesn't distribute an explicit license"; terms vary by file: BSD 2 or 3 conditions; full texts of LGPL 2 and 2.1. The `pi-lab` and `proprietary-license` keys stand on BSD-form text: a false alarm | 2 |
| 261 | WebM container parser and writer | BSD 3 plus the Google patent grant | **3** |
| 262 | WebP | BSD 3 plus the Google patent grant | **3** |

**Counts (38):** case 1: **6** (111, 112, 123, 164, 172, 247). Case 2: **24**, of them 4 with no rating found (066, 077, 166, 209). Case 3: **6** (008, 086, 127, 162, 261, 262). Case 4: **2** (001, 238).

Added by `implementer` and the main agent after the review: `reviewer` found that part 087,
`icu`, also holds a text for which no rating is shown, the M.I.T. text of `install-sh`. So
"Result in short" and "For the owner" count five parts of the browser with such a text, and
six texts in all. The counts above stay as `researcher` gave them.

The case 3 of the patent parts is my reading of "an agreement of a company or person". In each, the copyright license itself is BSD (in the list); the patent text **adds** rights and has conditions.

**`intl-messageformat`** (piece 105, not among the 38): BSD 3 of Oath Inc. The line the tool could not follow is "See below for terms", and the terms are below. A false alarm; case 1.

**Unicode-3.0, three of the 25 read** (piece 088 `icu_calendar`, piece 244 `tinystr`, piece 279 `zoneinfo64`): each is "UNICODE LICENSE V3" with "SPDX-License-Identifier: Unicode-3.0". Each adds that portions "may have been adapted from ICU4C and/or ICU4J", with the IBM copyright line and no further text. The other 22 were not read.

#### What the license file of the browser does not cover

| File | What is known | What is not known |
|---|---|---|
| `ABOUT` | "Google Chrome", "Copyright 2026 Google LLC. All rights reserved.", names "Terms of Service at chrome://terms" | The terms (see the first read) |
| `resources/accessibility/.../content.js`, `gdocs_script.js` | "The Chromium Authors", "BSD-style license that can be found in the LICENSE file" | No file of that name in the folder. Inference: the first part of `LICENSE.headless_shell` |
| `reading_mode_gdocs_helper_manifest.json` | A manifest of an extension, version 153.0.8010.12; holds a "key" string; **no terms** | Its terms |
| `PrivacySandboxAttestationsPreloaded/manifest.json` | Name, version 2025.7.18.0; **no terms** | Terms of it and of the `.dat` file next to it |
| `vk_swiftshader_icd.json` | Points to the SwiftShader library; no terms | Inference: the part SwiftShader |
| `v8_context_snapshot.arm64.bin`, three `.pak` files, the attestations `.dat` | Not text; not read | What they hold and their terms. No part is named "V8" (only "V8 fork of fdlibm") |
| Font "SpiderSymbol" (SIL OFL link) and color profile (public domain) in the main program | From the note of the tool work only. I could not check them: compiled file. My search of `LICENSE.headless_shell` for "SpiderSymbol" and "Graeme" gave no hit | Who else notices them; the OFL asks that "each copy contains the above copyright notice and this license" (condition 2, [OFL-1.1](https://spdx.org/licenses/OFL-1.1.html)), which may be metadata inside the font (not checked) |

OFL-1.1: OSI approved and FSF free ([SPDX](https://spdx.org/licenses/)); case 2. The color profile: public domain statement; case 2.

#### `ffmpeg` of the copy for macOS

The folder holds `ffmpeg-mac`, `COPYING.LGPLv2.1` and two empty marker files. A search of `COPYING.LGPLv2.1` for "ffmpeg", "libvpx", "zlib" gave no hit: it names none of them. What the program says of itself (LGPL 2.1 or later for seven libraries; holds `libvpx` 1.14.1 and `zlib` 1.3.1) is from the note; I did not read the program.

| Work | License at its source | Does it ask that the text goes with a compiled copy? |
|---|---|---|
| `libvpx` 1.14.1 | BSD 3 conditions ([LICENSE at v1.14.1](https://raw.githubusercontent.com/webmproject/libvpx/v1.14.1/LICENSE)), plus Google's patent grant in a separate file ([PATENTS](https://raw.githubusercontent.com/webmproject/libvpx/v1.14.1/PATENTS)) | **Yes**: binary redistributions "must reproduce the above copyright notice, this list of conditions" in documentation or other materials |
| `zlib` 1.3.1 | zlib License ([LICENSE at v1.3.1](https://raw.githubusercontent.com/madler/zlib/v1.3.1/LICENSE)) | **No** clause for compiled copies: the notice "may not be removed or altered from any source distribution"; acknowledgment "is not required" |

The folder has no text for either. Both licenses are in the list of `AGENTS.md`. The browser's license file holds texts for both, in another folder.

#### Web checks on ratings and patent pages

- [W3C Software and Document License 2023](https://www.w3.org/copyright/software-license-2023/), in effect since 2023-01-01. No rating found: not on the Blue Oak list; `spdx.org/licenses/W3C-20230101.html` gave 404; the OSI page extract lists only the 2015 form; the FSF extract names a "W3C Software Notice and License" without a year. So no rating found (unverified whether a rating covers 2023).
- [FSF list](https://www.gnu.org/licenses/license-list.en.html): FreeType, IJG, Boost, X11, Clear BSD, LGPL 2.1, NCSA, WTFPL, SIL OFL free.
- [Blue Oak list](https://blueoakcouncil.org/list) (version 16 by the page): WTFPL Lead, BSD-2-Clause-Views Silver, blessing Lead, NAIST-2003 Lead, SunPro Bronze, FTL Bronze, IJG Lead, X11 Bronze, Unicode-DFS-2015 and 2016 Bronze.
- [dtoa](https://spdx.org/licenses/dtoa.html) and [NCL](https://spdx.org/licenses/NCL.html): the pages showed no readable rating flag (unverified).
- Ooura: a web search says a later, wider wording of Ooura's license exists and that Debian treats it as free; I saw only the search result, not the Debian file ([Debian copyright file](http://metadata.ftp-master.debian.org/changelogs/main/t/tensorflow/tensorflow_2.14.1+dfsg-1_copyright), [repository](https://github.com/sinshu/ooura-fft)). **Snippet only; unverified.** It does not change what piece 001 says.
- Opus patent disclosures (claims of the companies; drafts or terms of that time, not checked for later versions):
  - [Xiph.Org, IPR 1524](https://datatracker.ietf.org/ipr/1524/), 2011-03-27: royalty-free; for implementations that follow the specification; ends on a patent suit.
  - [Microsoft, IPR 1914](https://datatracker.ietf.org/ipr/1914/), 2012-11-08: royalty-free for decoder and reference code claims; conditions; ends on a suit or if the licensee seeks royalties.
  - [Broadcom, IPR 1526](https://datatracker.ietf.org/ipr/1526/), 2011-03-29: royalty-free only for products that fully comply with the standard; ends on a suit.

#### What was read, and what was not

**Read:** the note of the tool work (whole); both brief files; `findings_outside.json` (whole). Each of the 33 places at its lines (the compiled file and the long one-line maps by searches that print the surroundings). `ThirdPartyNoticeText.txt` and `jsdom/LICENSE.txt` whole. The license files, readmes and `package.json` named in the tables. Of the pieces of the browser: whole or nearly whole for 001, 008, 016, 066, 074, 077, 080, 086, 088, 100, 105, 111, 122, 123, 126, 127, 129, 162, 164, 166, 172, 204, 205, 211, 212, 238, 244, 253, 279. In part, with searches for the words that matter: 056 (head and end), 065 (lines 1-500, then searches), 087 (lines 56-445 and 530-573, searches for the rest), 109 (from line 200), 112 (search only), 125 (head and search), 140 (head and search), 165 (from line 178), 209 (first 90 lines and search), 247 (from line 178), 260 (first 75 lines and search), 261 and 262 (from line 30). The text files of the browser folder (`gdocs_script.js`: first 10 lines).

**Not read:** the full LGPL texts and most Apache texts in the pieces; the 22 other Unicode-3.0 parts; the 244 other parts of the license file; the compiled files, `.pak`, snapshot and `.dat` files; `ffmpeg-mac`; the lists of words of origin (so copied pieces, such as those from Stack Overflow in `jsdom`, `zod` and `vite`, are **not** judged here); the notices of other packages that the scan found to be of the list.

**Not found or not verified:** the EULA that `typescript` names; a rating for the texts marked "no rating found" and for the AOM and Google patent texts; any dates for the installed files; whether the WTFPL or the MIT of `lz-string` is meant; the notices of `sax` 1.2.4. A search tool of this session skips folders named `dist` in a folder search (seen once), so each `dist` file named here was opened or searched by its own path.

### The third read: the words of origin

Paths start at `frontend/node_modules/`. "Read in file" means that the agent opened the
lines. Web pages came through a tool that gives an extract or a summary, and it showed no
dates of publication.

`implementer` adds two facts. This read puts all parts of the notices of `typescript` under
case 2, by the names in the work with the tools. The second read read that file whole and puts
the W3C Community Final Specification Agreement under case 3. This note follows the second
read. And this read puts the W3C license of 2023 under case 2, while the second read found no
rating for it: it is in "Asked first".

#### Counts and how I sorted

The list `S/lists/words_strong_without_set_phrases.txt`, all 1,383 lines, read in five pieces.

| Sort | Meaning | Lines |
|---|---|---|
| (a) | The line says that code, data or text comes from another work | 135 |
| (b) | No statement of origin | 1,223 |
| (c) | Not clear from the line alone | 25 |

I counted (a) and (c) by hand from the line numbers; (b) is the rest.

- (b) is mostly "based on" in the sense of "by", "same as", "a copy of" an object at run time, "import of" and "support of" (they contain "port of"), license sentences, and test text.
- Lines that speak of a part of the same file or package (`no-multiple-empty-lines.js` 3, `indent.js` 1041, `strict-void-return.js` 155) are (b).
- For (a) and (c) I opened the file. Where several lines are identical copies (CommonJS and ESM builds, `.d.ts` copies, `.ts` sources next to builds) I opened one of each set. For `@typescript-eslint/types/dist/generated/ast-spec.*`, `@typescript-eslint/eslint-plugin` naming of its own lines, `espree/README.md` 543 and `obug` I judged by the line, or by the line and the license file.

#### The parts

Versions are from `.package-lock.json` of `node_modules`. "Notice" says whether a notice of the other work is in the package, as far as I saw.

##### Case 2: free or open-source, not on the list

| Package | File, lines | Deciding words | Other work and terms | Read at |
|---|---|---|---|---|
| micromark-util-html-tag-name 2.0.1 (in the page too) | `index.js` 11-14, 88-89; `index.d.ts`; `readme.md` 85, 98 | "This is copied from" | CommonMark spec 0.30. CC BY-SA 4.0. No notice of the license in the lines read | [spec.commonmark.org/0.30](https://spec.commonmark.org/0.30/) |
| jsdom 31.0.1 | `lib/jsdom/living/css/utils/color-spaces.js` 3-5; `LICENSE.txt` 48-59 | "adapted from CSS Color 4" | W3C `conversions.js`. W3C Software and Document License 2023. Notice kept | `LICENSE.txt` |
| typescript 6.0.3 | `ThirdPartyNoticeText.txt` | "based on or incorporates material" | DefinitelyTyped, Unicode, DOM, Web Background, WebGL. Some of these terms are not on the list (older Unicode, two W3C, W3C Community Final Specification Agreement, Khronos). Notices kept | tool note for the names of the terms; I saw the headings and lines 99-110 |

##### Case 3: an agreement of a company

| Package | File, line | Deciding words | Terms | Read at |
|---|---|---|---|---|
| typescript 6.0.3 | `ThirdPartyNoticeText.txt` 10 | "Microsoft, not the third party, licenses the Third Party Code to you under the terms set forth in the EULA for the Microsoft Product" | Which EULA is not said. The package itself is Apache-2.0 | the line in the list (line 935 of the list) |

##### Case 4: no license named, or not clear which terms hold (to tell, no question)

###### Stack Overflow, in the strong list

No file here names a license. The terms of the site are in "What the web says about Stack Overflow".

| Package | File, lines | Deciding words | Answer or question |
|---|---|---|---|
| jsdom 31.0.1 | `lib/jsdom/living/custom-elements/CustomElementRegistry-impl.js` 35 | "Borrowed from" | a/39336206 (function `isConstructor`) |
| zod 4.6.7 | `v4/core/regexes.js` 97, `regexes.cjs` 130, `v3/types.js` 422, `types.cjs` 431, `src/` | "Adapted from" | a/3143231 (date and time pattern) |
| zod 4.6.7 | `v4/core/regexes.js` 60, `regexes.cjs` 93, `src/v4/core/regexes.ts` 86 | "based on" | q/106179 (host name pattern) |
| vite 8.3.8 | `dist/node/chunks/node.js` 12347 | "Based on this answer on SO" | a/11781404 (`_hasReadPermissions`, code of chokidar) |

###### Stack Overflow, found beside the list (the lines have no strong word)

Found by one search for links to the network in `*.js`, `*.cjs`, `*.mjs`. Other file types were not searched. A link next to code does not say that code was copied: that is my inference in each row.

| Package | File, lines | What stands there | Link |
|---|---|---|---|
| zod | `v3/types.js` 372 | "// from" a link (email pattern) | a/46181 |
| zod | `v3/types.js` 397, `v4/core/regexes.js` 57 | bare link above the base64 pattern | q/7860392 |
| zod | `v3/types.js` 1056 | bare link above `floatSafeRemainder` | q/3966484 |
| jsdom | `lib/jsdom/living/helpers/dates-and-times.js` 186 | bare link above `weekNumberOfLastDay` | a/18538272 |
| jsdom | the same file, 221 | bare link above `parseDateAsWeek` | a/6117889 |
| ajv 6.15.0 | `lib/compile/formats.js` 43-46 | "email (sources from jsen validator)" and a link | q/201323 |
| ajv | the same file, 48-51 | "optimized" and links: a page of "Regular Expressions Cookbook" (a book) for ipv4, Stack Overflow for ipv6 | q/53497 |
| update-browserslist-db 1.4.0 | `utils.js` 4 | link after one line, `regexp.lastIndex = 0` | a/11477448 |
| debug 4.4.3 | `src/browser.js` 130, 134 | links beside browser checks | a/16459606, a/398120 |

Also seen and taken as a reference only: `webidl-conversions/lib/index.js` 50 ("does NOT work"), `@exodus/bytes/fallback/latin1.js` 15, `eslint/lib/shared/serialization.js` 28 ("Inspired by"), `micromark-util-subtokenize`.

###### MDN text in type declarations, not in the strong list

| Package | Files | Fact | Terms |
|---|---|---|---|
| typescript 6.0.3 | `lib/lib.dom.d.ts` (5,900 times "[MDN Reference]"), likely also `lib.webworker.d.ts` | Line 10404 describes `CanvasPattern` with the same sentence as the MDN page (I compared this one sentence only). The header of the file says Apache-2.0. A search of `ThirdPartyNoticeText.txt` for "MDN" gave no hit | MDN prose: CC BY-SA 2.5 or later |
| csstype 3.2.4 | `index.d.ts` (1,064 lines with an MDN link), with prose descriptions | `LICENSE` is MIT. `README.md` 5 says "generated by data from MDN" and links `mdn/data`, which is CC0. That the prose descriptions are MDN page text is my inference; I compared none | `mdn/data`: CC0. MDN prose: CC BY-SA |

Sources: [MDN licensing page](https://developer.mozilla.org/en-US/docs/MDN/Writing_guidelines/Attrib_copyright_license), [CanvasPattern page](https://developer.mozilla.org/en-US/docs/Web/API/CanvasPattern), [mdn/data LICENSE](https://raw.githubusercontent.com/mdn/data/main/LICENSE). `@types/node` also links MDN; I did not check it.

###### Data or text of a source with its own terms, or a source with no terms found

| Package | File, lines | Deciding words | Other work and terms |
|---|---|---|---|
| baseline-browser-mapping 2.11.39 (Apache-2.0) | `README.md` 501-516 | "initial set of version mappings was derived from a bulk export" | useragents.io. Its [terms of use](https://useragents.io/terms-and-conditions) name no free license: a "limited, non-exclusive, revocable, non-transferable right to access and use the Service"; results may be used in applications, attribution "is appreciated"; no resale as a competing service. No notice of terms in the package. **Corrected by `implementer` after the review:** `researcher` wrote that the terms do not speak of passing on the data set. They do: "Attribution to UserAgents.io is appreciated when data or results are redistributed or publicly displayed." They are an agreement of a named person, last updated in May 2026 (read raw by `reviewer` on 2026-12-30). The readme, line 518, speaks of a private API for this module, so it is not clear that they hold for this data. `researcher` had put it here, and as case 3 if the terms are those of the data. It is now under "Asked first" |
| estraverse 5.3.0; esquery 1.7.0 (copy of estraverse) | `estraverse.js` 724; `dist/esquery.js` 719, `esquery.esm.js` 713 | "based on John Freeman's implementation" | A person's code; no link, no terms |
| fast-levenshtein 2.0.6 (MIT) | `levenshtein.js` 15 | "Based on the algorithm at" a Wikipedia page | Wikipedia text is CC BY-SA 4.0 ([page](https://en.wikipedia.org/wiki/Wikipedia:Text_of_the_Creative_Commons_Attribution-ShareAlike_4.0_International_License)). The words speak of the algorithm; whether text was taken is not said |
| cross-spawn 7.0.6 (MIT) | `lib/util/escape.js` 17 | "Algorithm below is based on https://qntm.org/cmd" | A web article. The page answered 404 and a search did not find it; no terms seen |

###### The package names no terms of the other work, and I did not look them up

I expect most to be MIT, but that is unverified, so they stand here.

| Package | File, lines | Deciding words | Other work |
|---|---|---|---|
| vitest 5.1.1 | `dist/chunks/index.C7Nn66Gy.js` 1641 | "largely copied from" | Jest, node environment |
| vitest | `dist/chunks/index.DNcttN5a.js` 783 | "selectively ported from" | jest-extended |
| vitest | the same file, 940 | "lovingly adapted from isEqual" | Underscore |
| vitest | `dist/chunks/run.zBhXlcZQ.js` 3108 | "based on" | unocss |
| vitest | `suppress-warnings.cjs` 1 | "borrowed from tsx" | tsx |
| vitest | `dist/chunks/cli-api.D6E8EtSi.js` 10059 | "formatting based on" | GitHub docs and `actions/toolkit` |
| vite 8.3.8, vitest | `node.js` 21031; `cli-api...js` 325 | "Adapted from" | async-limiter (inside `ws`; `LICENSE.md` names `ws` only, as far as I saw) |
| micromark-util-edit-map 1.0.0 | `index.js` 13, `dev/`, `.d.ts` | "Port of `edit_map.rs`" | markdown-rs |
| fast-deep-equal 3.1.3 | `README.md` 44 | "borrowed from" | react-fast-compare |
| extend 3.0.2 | `README.md` 7; `package.json` | "a port of" | jQuery `extend()` |
| vfile 6.0.3 | `lib/minproc.browser.js` 1-3 | "Somewhat based on" | node-process. The file says one tiny line cannot be copyrighted |

##### Case 1: under a license of the list (one line each)

"Notice kept" means that a notice stands in the package. "Looked up" means that I read the license at the other project.

| Package | Where | Other work, terms, notice |
|---|---|---|
| @babel/runtime 7.29.15 | `regenerator/index.js` 6 | facebook/regenerator, MIT; notice in `helpers/regenerator.js` |
| @eslint/config-array 0.23.6 | `dist/*/std__path/posix.*`, `windows.*` | path-browserify and Deno `std`, MIT; "Copyright" lines kept, no license text |
| @eslint/config-helpers 0.7.0 | `dist/*/index.*` near 591 | the compat package of the same maintainers |
| @testing-library/dom 10.4.2 | `dist/label-helpers.js` 28 and bundles | a pull request of dom-accessibility-api, MIT (installed copy); no notice |
| @types/estree-jsx 1.0.5 | `index.d.ts` 1 | facebook/jsx `AST.md`, CC BY 4.0 ([looked up](https://raw.githubusercontent.com/facebook/jsx/main/README.md)); link only |
| @types/ms 2.1.0 | `index.d.ts` 19 | `ms`@3, MIT (installed `ms`); link only |
| @typescript-eslint/eslint-plugin 8.74.0 | `dist/rules/ban-ts-comment.js` 89; `dist/util/astUtils.js` 71 | TypeScript, Apache-2.0; link only |
| the same | `dist/util/astUtils.js` 47, `getFunctionHeadLoc.js`, `getStaticStringValue.js`, `isStartOfExpressionStatement.js`, `needsPrecedingSemiColon.js` | ESLint, MIT (installed); link only |
| the same | `dist/rules/naming-convention-utils/format.js` 6 | tslint-consistent-codestyle, MIT ([looked up](https://raw.githubusercontent.com/ajafff/tslint-consistent-codestyle/master/LICENSE)); link to license, no copyright line |
| @typescript-eslint/type-utils 8.74.0 | `dist/propertyTypes.js` 23 | TypeScript, Apache-2.0; link only |
| @typescript-eslint/types 8.74.0 | `dist/generated/ast-spec.*` | `ast-spec` of the same project |
| @typescript-eslint/utils 8.74.0 | `dist/json-schema.*` | fork of DefinitelyTyped types, MIT (inference from installed `@types`); link only |
| @vitejs/plugin-react 6.3.0 | `dist/refresh-runtime.js` 4-6 | React, header "Meta Platforms"; MIT by step 1, not read again; no license text at this place |
| the same | the same file, 593 | react-refresh-webpack-plugin, MIT ([looked up](https://raw.githubusercontent.com/pmmmwh/react-refresh-webpack-plugin/main/LICENSE)); no notice |
| @vitest/mocker 5.1.1 | `chunk-hoistMocks.js` 358 | Vite SSR transform, MIT (installed `vite`) |
| @vitest/mocker, vitest | `chunk-mocker.js` 230; `source-map.DPHGMWvM.js` 1652 | error-stack-parser, MIT ([looked up](https://raw.githubusercontent.com/stacktracejs/error-stack-parser/master/LICENSE)); "Credit to" only |
| acorn 8.19.0 (also inside vitest) | generated tables in `dist/acorn.js`; `CHANGELOG.md` 665, 962 | Unicode data. Inference: Unicode license, allowed for a part inside a package; the Unicode terms were not looked up |
| entities 9.0.0 | `dist/decode-codepoint.js` 1 | `he`, MIT ([looked up](https://raw.githubusercontent.com/mathiasbynens/he/master/LICENSE-MIT.txt)); no notice of `he` |
| es-module-lexer 2.3.2 | `lexer.js` 473-615 | Acorn, MIT; notice in the file |
| eslint 10.15.0 | `lib/languages/js/index.js` 164-180 | ESQuery, BSD-3-Clause; notice in the file |
| eslint | `lib/rules/no-magic-numbers.js` 2 | buddy.js, MIT ([looked up](https://raw.githubusercontent.com/danielstjules/buddy.js/master/LICENSE)); link only |
| eslint-scope 9.1.2 | `README.md` 7 | fork of escope; notice kept in `LICENSE` |
| estraverse, esquery | `estraverse.js` 53; `esquery.js` 131 | LLVM libc++ bounds; the comment says "MIT License" |
| hashery 1.5.1 | `dist/node/index.d.ts` 644 | MurmurHash3 by Appleby, public domain ([looked up](https://raw.githubusercontent.com/aappleby/smhasher/master/README.md)) |
| hermes-parser 0.25.1 | `dist/HermesParserDecodeUTF8String.js` 13 | Emscripten, MIT or NCSA ([looked up](https://raw.githubusercontent.com/emscripten-core/emscripten/main/LICENSE)); no notice of Emscripten |
| hermes-parser | `dist/babel/TransformESTreeToBabel.js` 63 | Babel types, MIT (installed); link only |
| html-encoding-sniffer 7.0.0 | `README.md` 52 | code in jsdom, MIT |
| imurmurhash 0.1.4 | `README.md` 4, `imurmurhash.js` 5-10 | Gary Court, MIT ([looked up](https://raw.githubusercontent.com/garycourt/murmurhash-js/master/README.md)); notice in README |
| inline-style-parser 0.2.9 | `README.md` 11 | `css`, MIT; `LICENSE` has TJ Holowaychuk |
| json-stable-stringify-without-jsonify 1.0.1 | `readme.markdown` 3 | fork of json-stable-stringify, same license (MIT) |
| jsdom | `LICENSE.txt` 6-44 | cdoublev/css, CSSTree, webref, node-unicode: "The following MIT license applies"; notices kept |
| jsdom | `living/helpers/dom-tree.js` 3 | SymbolTree, MIT in the header. The header says "see LICENSE.txt", and that file does not name SymbolTree |
| jsdom | `browser/resources/decompress-interceptor.js` 3 | undici, MIT; link only |
| jsdom | `level3/xpath.js` 1449 | Closure library, Apache-2.0 ([looked up](https://raw.githubusercontent.com/google/closure-library/master/LICENSE)); no notice |
| mdast-util-mdx-jsx 3.2.2 | `lib/index.js` 757 | mdast-util-to-markdown, MIT (installed) |
| obug 3.0.0 | `README.md` 230 | fork of debug, MIT; notice kept |
| property-information 7.2.0 | `readme.md` 1010 | React, MIT; named in readme |
| saxes 6.0.0 | `README.md` 5 | fork of sax 1.2.4, ISC plus MIT for one function ([looked up](https://raw.githubusercontent.com/isaacs/sax-js/v1.2.4/LICENSE)); saxes has no license file, so no notice of sax |
| source-map-js 1.2.4 | `lib/base64-vlq.js` 7 | Closure Compiler, BSD; notice in the file |
| source-map-js; undici 8.13.1 | `lib/util.js` 114; `lib/core/util.js` 750 | Node.js code, MIT style ([looked up](https://raw.githubusercontent.com/nodejs/node/main/LICENSE)); link or words only |
| undici-types 6.21.0, undici | `fetch.d.ts`, `file.d.ts`, `formdata.d.ts`, `types/` 1 | undici-fetch and form-data, "(MIT)" in the line |
| vfile | `lib/minpath.browser.js` 1-34 | path-browserify and Node `path`, MIT; notices in the file |
| vite | `node.js` 8348, 15601; `LICENSE.md` 1113 | wmr and create-react-app, MIT with notice in the file; Underscore inside lodash.camelcase, MIT |
| vite, vitest | `node.js` 21557; `cli-api...js` 970 | `utf8_check.c` by Markus Kuhn: his [short code license](https://www.cl.cam.ac.uk/~mgk25/short-license.html), "at the user's choice" among others Apache, BSD, MIT ([file](https://www.cl.cam.ac.uk/~mgk25/ucs/utf8_check.c)) |
| vitest | `cli-api` 6408, 11882; `index.C7Nn66Gy.js` 262; `index.ER9afepi.js` 2073; `moduleSourceMap.Dp1WduWi.js` 4 | Vite, MIT (installed) |
| zod | `v4/core/schemas.js` 512 | valibot, "(MIT)" in the line; no notice |
| zod | `v4/core/visit.js` 1 | a gist by Jaen, "(Apache-2.0)" in the line; no license text of it |

##### Statements of an idea, a behaviour or a specification only (no case given; my inference that no code or text was taken)

| Package | Where | What is named |
|---|---|---|
| acorn, vitest | `acorn.js` 2485 | "loosely based on sweet.js' approach" |
| @isaacs/nonrecursive-glob-match | `README.md` 46 | Thompson's paper of 1968 |
| espree | `lib/token-translator.js` 13 | the class `acorn.Token` as a model for a type |
| picomatch | `README.md` 509 | behaviour and tests "based on Bash's unit tests". No test file is installed |
| rolldown | `binding-*.d.mts` 553, 764 | option names of enhanced-resolve and tsconfig-paths-webpack-plugin |
| rolldown | `experimental-index.*` 256, 332 | "re-export of memfs"; in the file for Node, `memfs = void 0` |
| undici | `lib/web/subresource-integrity/Readme.md` 3 | a W3C Editor's Draft |
| micromark | `lib/compile.js` 53 | allowed link protocols "based on what is allowed on GitHub" |

#### What the web says about Stack Overflow

[stackoverflowteams.com/help/licensing](https://stackoverflowteams.com/help/licensing) (a page of the same company; `stackoverflow.com` and `meta.stackexchange.com` refused the fetch tool). Extract by the tool:

- before 2011-04-08 (UTC): CC BY-SA 2.5
- from 2011-04-08 up to but not including 2018-05-02: CC BY-SA 3.0
- on or after 2018-05-02: CC BY-SA 4.0
- the license of each revision stands on the post's timeline.

A web search gave the same dates and reports that users disputed a 2019 change of the older content to 4.0 (search extract only; [Wikipedia: Stack Exchange](https://en.wikipedia.org/wiki/Stack_Exchange)).

[GNU license list](https://www.gnu.org/licenses/license-list.en.html): CC BY-SA 4.0 is free, but the list says not to use it for software; one-way compatible with GPLv3. The extract was cut and showed no entry for 2.5 or 3.0.

I did not look up the date of any single answer, so the version that holds for each piece is not known.

#### Which packages hold most, and what the word search misses

Most parts: vitest (about 12), jsdom (about 9), zod (about 7), `@typescript-eslint/eslint-plugin` (about 4 rows, 8 places), vite (about 5).

Wordings or ways that the strong words miss, as seen:

- "// from" and a bare link above code (zod, jsdom, ajv, debug).
- "[MDN Reference]" and prose with no word of origin (typescript, csstype).
- "This is simplified pure-js version of" (`refresh-runtime.js` 6, seen only because another line of the file was marked).
- "sources from" (ajv).
- A folder `vendor` with no word and no copyright line: `@babel/core/lib/vendor/import-meta-resolve.js` (7.29.13); Babel's `LICENSE` does not name it (my search showed only Babel's own copyright line).
- Code bundled in a built file with only a header of its own (esquery holds estraverse).
- A whole file with no header: `jsdom/lib/jsdom/level3/xpath.js` shows "yet another implementation of XPath" by an unnamed "I", and the search of the file for "Copyright" and "license" found nothing; `LICENSE.txt` does not name it.
- "backported from" was caught only because it contains "ported from".

**The list above is not claimed to be complete.**

#### What I did not read, look up or verify

- The 17,393 lines of the weak list; the lines that the set-phrase filter took out; source maps; compiled files and WebAssembly; the browser and `ffmpeg`.
- Identical copies of a file beyond one of each set.
- The terms of everything in the table "The package names no terms of the other work"; of the Unicode data; of the book "Regular Expressions Cookbook"; of the jsen and is-my-json-valid validators named in `ajv/lib/compile/formats.js` (the `uri` line 38 names the latter); of GitHub's docs.
- The date and license version of each Stack Overflow piece; `stackoverflow.com` itself.
- The `qntm.org/cmd` page.
- MDN: only one sentence compared; `csstype` and `@types/node` not compared.
- `@exodus/bytes` has tables of text encodings (`fallback/multi-byte.encodings.json`) that may come from the WHATWG Encoding standard: I did not open them.
- Web lookups: about 28 calls, a little over the limit of about 25 (several failed).

### The fourth read: the findings inside npm

Paths start at `/opt/homebrew/lib/node_modules/npm/`. "Extract" means a web page that came
through a tool that gives an extract or a summary. No date of publication was seen.

`implementer` adds one fact. The read counts `node_modules/jsbn/index.js` among the references
to a license of the list. By its own table that file points to the license of `jsbn`, which it
puts under case 2.

#### The 40 files of `node-gyp/gyp`

Two checked: `node_modules/node-gyp/gyp/pylib/gyp/generator/make.py` (lines 1-22) and `node_modules/node-gyp/gyp/data/win/large-pdb-shim.cc` (whole). Both say "Use of this source code is governed by a BSD-style license that can be found in the LICENSE file." `node_modules/node-gyp/gyp/LICENSE` (whole) is a BSD text with three conditions (BSD-3-Clause), Node.js contributors 2020 and Google Inc. 2009. A search of `gyp/pylib/gyp` showed the same first words in the headers there (one is by Ben Noordhuis: `generator/compile_commands_json.py`).

One line for the 40: they are under `gyp/LICENSE`, BSD-3-Clause, case 1 (the other 38 were not opened one by one as the list's 40; inference from the two and the search).

#### The 29 files with a finding in their own text

| # | File (under `/opt/homebrew/lib/node_modules/npm`) | Result | Read |
|---|---|---|---|
| 1 | `LICENSE` | real, see "npm's own `LICENSE`" | whole |
| 2 | `package.json` | real: line 260 `"license": "Artistic-2.0"`, npm's own, case 2 (answered by the owner) | line |
| 3 | `docs/content/configuring-npm/package-json.md` | false alarm: help text on how to write the `license` field, with example names | lines 109-171 |
| 4 | `docs/output/configuring-npm/npm-json.html` | false alarm: the same text | the matched lines |
| 5 | `docs/output/configuring-npm/package-json.html` | false alarm: the same text | the matched lines |
| 6 | `man/man5/npm-json.5` | false alarm: the same text | lines 98-143 |
| 7 | `man/man5/package-json.5` | false alarm: the same text | lines 98-143 |
| 8 | `docs/content/using-npm/config.md` | false alarm: `-gpld` is a group of command flags | lines 119-125 |
| 9 | `docs/output/using-npm/config.html` | false alarm: the same | line 252 |
| 10 | `man/man7/config.7` | false alarm: the same | line 139 |
| 11 | `lib/commands/view.js` | false alarm: code that prints "Proprietary" when a package has no license field | lines 271-281 |
| 12-15 | `LICENSE.md` of `chownr` and `yallist`, inside `node_modules/cacache` and `node_modules/node-gyp` (4 files) | false alarm on the GPL / CDDL key: the text is Blue Oak Model License 1.0.0, with one sentence that code under `src/` follows its own `LICENSE` files. Field BlueOak-1.0.0, case 1. I saw no `src/` folder in these packages | the 64 lines |
| 16 | `node_modules/package-json-from-dist/LICENSE.md` | the same, case 1 | the 64 lines |
| 17 | `node_modules/glob/README.md` | real terms for a logo, lines 860-868: by Tanya Brassie, "Creative Commons Attribution-ShareAlike 4.0 International". The text links to the logo files in the repository of the project; I found no png, svg or jpg in the package. Case 2 | lines |
| 18 | `node_modules/jsbn/LICENSE` | real: MIT text of Tom Wu with one added condition, "All redistributions must retain an intact copy of this copyright notice and disclaimer". SPDX has it as MIT-Wu; Blue Oak rates it (Silver). The package field says MIT. Case 2 (my reading: MIT-Wu is not named in the list) | whole |
| 19 | `node_modules/jsbn/index.js` | reference to that file | lines 1-7, 564-566 |
| 20 | `node_modules/node-gyp/CONTRIBUTING.md` | false alarm: the "Developer's Certificate of Origin 1.1", a statement by contributors | lines 10-34 |
| 21 | `node_modules/node-gyp/README.md` | reference to `node-gyp/LICENSE`, which is MIT (read whole), case 1 | lines 270-273 |
| 22 | `node_modules/node-gyp/gyp/pyproject.toml` | reference to `gyp/LICENSE`, BSD-3-Clause, case 1 | line 13 and the classifier |
| 23 | `node_modules/node-gyp/lib/Find-VisualStudio.cs` | real, a file from outside: "Copyright 2017 - Refael Ackermann / Distributed under MIT style license", with a link to the `LICENSE` of `node4good/windows-autoconf`. That text is not in the package. The linked file (extract) is the MIT text, "Copyright (c) 2017 node4good". Case 1 | lines 1-3 |
| 24 | `node_modules/normalize-package-data/LICENSE` | real: "This package contains code originally written by Isaac Z. Schlueter. Used with permission.", then a BSD text with two conditions. The BSD text: case 1. The "permission" line names no license for that code: case 4 | whole |
| 25 | `node_modules/spdx-correct/index.js` | false alarm: tables and patterns of license names; the file's own header is Apache-2.0 | lines 1-200 |
| 26 | `node_modules/spdx-exceptions/index.json` | false alarm: a list of names of exceptions | the matched lines |
| 27 | `node_modules/spdx-exceptions/package.json` | real: `"license": "CC-BY-3.0"` for the package (data), case 2 | whole |
| 28 | `node_modules/sprintf-js/bower.json` | a statement that does not agree: `BSD-3-Clause-Clear` (this file gives version 1.0.3). `package.json` (1.1.3), the `LICENSE` text and the first line of the two `dist/*.min.js` files say BSD-3-Clause. Both are rated free (Blue Oak: Clear is Bronze). Case 1 by the three places; listed "to tell" because the files disagree. That `bower.json` is a leftover is my inference | whole, `LICENSE` whole |
| 29 | `node_modules/validate-npm-package-license/index.js` | false alarm: code that tests for `LicenseRef` | line 21 |

Counts: 13 false alarms (3-11, 20, 25, 26, 29); 5 false alarms on the key, with real BlueOak-1.0.0 terms (12-16); 3 references to a license of the list (19, 21, 22); 8 real terms or statements (1, 2, 17, 18, 23, 24, 27, 28).

#### The 16 packages

`spdx-exceptions` 2.5.0: field CC-BY-3.0, author "The Linux Foundation". No license file and no README in the folder. Case 2. CC BY 3.0 allows use "for any purpose, even commercially" and adapting (https://creativecommons.org/licenses/by/3.0/, extract, read in the first read, 2026-12-30).

The 15 where the note says that field and file do not agree:

| Package | Field | What the license file says | Case |
|---|---|---|---|
| `@npmcli/redact` 3.0.0 | ISC | MIT text, "Copyright (c) 2024 npm" | 4: two different names; both are in the list |
| `@pkgjs/parseargs` 0.11.0 | MIT | Apache License 2.0 (first 12 lines read) | 4: the same |
| `encoding` 0.1.13 | MIT | MIT wording with no condition after "subject to the following conditions:" (the note reads it as MIT-0) | 1, either name |
| `abbrev` 3.0.0 | ISC | "dual-licensed under the ISC and MIT licenses", "EITHER" | 1 |
| `abbrev` 2.0.0 (inside `nopt`) | ISC | the same | 1 |
| `chownr` 3.0.0, two copies | BlueOak-1.0.0 | Blue Oak 1.0.0 (see the 29 files) | 1: agrees; the tool's key was wrong |
| `yallist` 5.0.0, two copies | BlueOak-1.0.0 | the same | 1 |
| `package-json-from-dist` 1.0.1 | BlueOak-1.0.0 | the same | 1 |
| `normalize-package-data` 7.0.0 | BSD-2-Clause | two conditions, so BSD-2-Clause; plus the "permission" line | 1; the line is case 4 |
| `npm-install-checks` 7.1.1 | BSD-2-Clause | two conditions | 1: agrees by my reading |
| `npm-user-validate` 3.0.0 | BSD-2-Clause | two conditions | 1: agrees by my reading |
| `jsbn` 1.1.0 | MIT | MIT-Wu (see the 29 files) | 2 |
| `qrcode-terminal` 0.12.0 | `licenses`: "Apache 2.0" | Apache 2.0, then "QRCode for JavaScript", Kazuhiko Arase 2009, MIT, in `vendor/QRCode`, "modified"; the header of `vendor/QRCode/index.js` says MIT too. Both name "QR Code" as a trademark of DENSO WAVE | 1 |

The count is 15 with the copies of `chownr` and `yallist` counted one by one. That the tool's BSD-3-Clause key on the three BSD-2 files is wrong is my inference from the two conditions.

#### npm's own `LICENSE` (whole, 235 lines)

| Item | What the text says | Case |
|---|---|---|
| The program | "The npm application", "Copyright (c) npm, Inc. and Contributors", "Licensed on the terms of The Artistic License 2.0"; full text at lines 32-232 | 2; answered by the owner |
| Dependencies | "Copyright (c) their respective copyright owners", "Licensed on their respective license terms" | no terms of its own |
| Registry and website | A separate heading: "The npm public registry ... and the npm website ... Operated by npm, Inc.", "Use governed by terms published on https://www.npmjs.com" | 3 for use of the registry and website (terms of a company). The file says this under the registry and website. It does not say that these terms hold for the program, and it does not say that they do not. I did not read the terms |
| "Node.js" | A trademark line (Joyent, Inc.) and that npm is not affiliated; "The Node.js application" as a project of the Node Foundation | no terms for a part of npm |
| The npm Logo | "Copyright (c) Mathias Pettersson and Brian Hammond"; no license | 4 |
| "Gubblebum Blocky" typeface | "Copyright (c) Tjarda Koster", "Used with permission" | 4: no license named; who has the permission and for what is not said. It could be case 3 if the permission is limited; the file does not show it |

I found no font file (ttf, otf, woff, woff2, eot) in the folder of npm. The only two pictures that the note names in npm are `qrcode-terminal/example/basic.png` and `retry/equation.gif`.

#### Web sources, access date 2026-12-30, all through a tool that gives an extract; no publication date seen

- https://spdx.org/licenses/MIT-Wu.html: the name "MIT Tom Wu Variant" and the added condition. The extract said the page does not show OSI or FSF status.
- https://blueoakcouncil.org/list: MIT-Wu under Silver; BSD-3-Clause-Clear under Bronze.
- https://raw.githubusercontent.com/node4good/windows-autoconf/master/LICENSE: MIT text. It is the `master` branch today, not the text of 2017.

#### What I did not read or could not verify

- Not every line of the 29 files: the column "Read" says which lines. The HTML and man pages were read at the matched lines only.
- The other files among the 40 of `gyp`: a search of their headers for `gyp/pylib/gyp` only; files outside that folder, apart from `large-pdb-shim.cc`, were not opened.
- The 8 packages with no license file: taken from the note, not read by me (except `spdx-exceptions`).
- The other 192 packages that the note says agree: not read.
- Code in `dist` folders was not searched as a whole (the folder search skips `dist`); only files named above.
- The terms on npmjs.com; the terms of the typeface and of the logo.
- Files without any license words that may come from another source: no search for words of origin was made for npm.
- The skipped file `node_modules/sprintf-js/dist/.gitattributes`: not opened.
- OSI and FSF status of MIT-Wu: not checked; only the Blue Oak rating.

## Places that `implementer` opened again

`implementer` opened these places after the reads, on 2026-12-30, and held each against what
`researcher` says. "Holds" means that the file has the words or the fact. The web pages were
not opened.

| Place | What the file holds | Holds? |
|---|---|---|
| `typescript/ThirdPartyNoticeText.txt` 10 | The sentence on the EULA for the Microsoft Product, under the heading "DefinitelyTyped" | yes |
| `lz-string/libs/lz-string.js` 1 to 4, and the folder | Pieroxy, "under the terms of the WTFPL, Version 2", "see LICENSE.txt". The folder has `LICENSE`, with the title "MIT License", and no `LICENSE.txt` | yes |
| `uri-js/LICENSE` | "Copyright 2011 Gary Court", two conditions, and the last sentence on "views and conclusions" | yes |
| The browser, piece 077, the general FFT of Ooura | "use, copy, modify and distribute this code for any purpose (include commercial use) and without fee" | yes |
| The browser, piece 127, `libvpx` | "Additional IP Rights Grant (Patents)": free of charge, and it ends on the day a patent suit is filed | yes |
| The browser, piece 001, the 2-dim FFT of Ooura | "You may distribute this ORIGINAL package." Nothing on a changed copy | yes |
| The browser, piece 238, G.722 | Public domain for "my own contributions", and "Based in part on" a codec "Copyright (c) CMU 1993" with no terms | yes |
| `jsdom/lib/jsdom/living/custom-elements/CustomElementRegistry-impl.js` 35 | "Borrowed from:" and the link, above `isConstructor`. No license there | yes |
| `zod/v4/core/regexes.js` 57, 60 and 97; `zod/v3/types.js` 372 | A bare link; "based on"; "Adapted from"; "from", each with a link to Stack Overflow | yes. The pattern on the line after 60 is a comment. Another pattern for host names follows, and it is in use |
| `vite/dist/node/chunks/node.js` 12347 | "Based on this answer on SO" and the link, above `_hasReadPermissions` | yes |
| `baseline-browser-mapping/README.md` 501 to 516 | "derived from a bulk export in November 2024", from user agent strings of useragents.io. No terms of the source in these lines | yes |
| `typescript/lib/lib.dom.d.ts` 10404 | A sentence that describes `CanvasPattern`, and a link to MDN two lines below. The head of the file names Apache-2.0. "MDN Reference" is on 5,900 lines, and `ThirdPartyNoticeText.txt` does not name MDN. That the sentence is that of MDN was not checked | yes |
| `jsdom/lib/jsdom/level3/xpath.js` 1 to 5 | "yet another implementation of XPath 1.0 in Javascript", by an unnamed "I" | yes |
| `ABOUT` of the browser | The text as it stands above | yes |
| npm, `jsbn/LICENSE` | The MIT text of Tom Wu, then "In addition, the following condition applies: All redistributions must retain an intact copy of this copyright notice and disclaimer" | yes |
| npm, `normalize-package-data/LICENSE` 1 and 2 | "This package contains code originally written by Isaac Z. Schlueter. Used with permission.", then a BSD text with two conditions | yes |
| npm, `sprintf-js`: `bower.json`, `package.json` and `LICENSE` | "BSD-3-Clause-Clear" for version 1.0.3 in the first, "BSD-3-Clause" in the second, and a BSD text in the third, of which only the head was opened | yes |

Not supported by this look: nothing in these places. Where the reads differ or were corrected,
the start of the third and of the fourth read and the row of `baseline-browser-mapping` say so.

## Who read what

- **Read by a tool.** `npm sbom` and `jq` read the lists of packages. ScanCode Toolkit
  read all 9,757 installed files, the 18 files of the browser, the 283 pieces of its
  license file, the two files of `ffmpeg`, and 2,408 of the 2,409 files of npm. `grep`
  searched 8,801 files for words of origin, and `strings` with `grep` the programs of the
  browser and of `ffmpeg`.
- **Read by `implementer` itself.** `ABOUT` whole, and the small files of text of the
  browser but for their long keys. Of `LICENSE.headless_shell`: the headings, and the
  texts of `ffmpeg` in its first 100 lines, `opus`, `WebKit` in part, `Snappy` in part,
  `PFFFT` and "Blackmagic DeckLink SDK - Mac". Of `typescript/ThirdPartyNoticeText.txt`
  the first 30 lines, and of `jsdom/LICENSE.txt` the first 58. `LICENSE` of npm. For every
  finding, the beginning of the text that the tool marked. Of the first list of words, a
  part. After the reads, the places in the table above. `implementer` is an agent.
- **Read by `researcher` itself.** The terms of Google at their source, through a tool that
  gives an extract; the 33 files with a finding; the findings inside npm; the notices of `typescript`; the seven packages with a doubt; the 38 parts of
  the license file of the browser; 1,383 lines with words of origin. Each read says above
  exactly what it read and what it did not. `researcher` is an agent.
- **Read raw by `reviewer`.** On 2026-12-30: the terms of Google, those of useragents.io, and
  several other web pages. `reviewer` is an agent.
- **Not read by anyone.** What "What was not read inside npm" lists; the weak list of words, and the 750 strong
  lines that the help for reading took out; most license files; 22 of the 25 parts under
  Unicode-3.0 and the other 219 parts of the browser; the compiled files and the compiled
  code inside text files. The browser and `ffmpeg` were not started.

## The small files of this read

A restart clears the scratch folder, so the text stands here. The whole paths are
shortened to `F`, `S` and `T`.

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

from license_expression import ExpressionError, get_spdx_licensing

licensing = get_spdx_licensing()


def the_same(one: str, other: str) -> bool:
    if one == other:
        return True
    try:
        return licensing.is_equivalent(licensing.parse(one), licensing.parse(other))
    except ExpressionError:
        return False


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
cd ~/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64; for f in ABOUT LICENSE.headless_shell vk_swiftshader_icd.json PrivacySandboxAttestationsPreloaded/manifest.json resources/accessibility/reading_mode_gdocs_helper_manifest.json resources/accessibility/reading_mode_gdocs_helper/content.js resources/accessibility/reading_mode_gdocs_helper/gdocs_script.js; do mkdir -p T/inputs/browser_text_files/$(dirname $f); cp -p $f T/inputs/browser_text_files/$f; done
cp -cp chrome-headless-shell *.dylib *.pak icudtl.dat v8_context_snapshot.arm64.bin PrivacySandboxAttestationsPreloaded/privacy-sandbox-attestations.dat T/inputs/browser_compiled_files/
cp -p ~/Library/Caches/ms-playwright/ffmpeg-1011/COPYING.LGPLv2.1 T/inputs/ffmpeg_text_files/; cp -cp ~/Library/Caches/ms-playwright/ffmpeg-1011/ffmpeg-mac T/inputs/ffmpeg_compiled_files/
```

The list of the files, and the search for their names. The same first command, in
the folder of `ffmpeg`, gave its list:

```sh
cd ~/Library/Caches/ms-playwright/chromium_headless_shell-1243; find . -type f | sort | while read f; do printf '%s\t%s\t%s\t%s\n' "$f" "$(stat -f %z "$f")" "$(file -b "$f" | tr '\n' ';' | cut -c1-160)" "$(shasum -a 256 "$f" | cut -c1-64)"; done > S/lists/browser_files.tsv
for f in $(cd ~/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64; find . -type f | sed 's#.*/##'); do echo "$f: $(grep -c -i -F -- "$f" ~/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/LICENSE.headless_shell)"; done
strings -a ~/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell | grep -n -i -E 'Graeme W. Gill|scripts.sil.org'
grep -n -i 'graeme\|open font\|scripts.sil\|OFL\|spider\|srgb' ~/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/LICENSE.headless_shell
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

### The parts inside npm

Started in `/opt/homebrew/lib/node_modules`. `compare_terms.py` above got its lines on
`ExpressionError` for this list, because one field is no name that the library can read. For
the packages of the checks the changed file gives the same list, byte for byte.

```sh
find npm -type f | sort > S/lists/npm_files.txt
jq -r '.files[]|select(.type=="file")|.path' T/results/npm_10_9_2.json | sort | comm -3 S/lists/npm_files.txt -
grep -E '^npm/package.json$|/node_modules/(@[^/]+/)?[^/@]+/package\.json$' S/lists/npm_files.txt | while read -r f; do jq -c --arg d "${f%/package.json}" '{($d): {name, version, license: (.license // .licenses // null)}}' $f; done | jq -s '{packages: add}' > S/lists/npm_packages.json
jq '.packages|map_values(.license|if type=="array" then map(.type)|join(" AND ") else . end)' S/lists/npm_packages.json > S/lists/npm_fields.json
jq --slurpfile installed S/lists/npm_packages.json --slurpfile fields S/lists/npm_fields.json -L S/config -f S/config/one_list.jq T/results/npm_10_9_2.json > S/lists/npm_one_list.json
T/env/bin/python -I S/config/compare_terms.py S/lists/npm_one_list.json > S/lists/npm_one_list_with_agreement.jsonl
jq --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json --slurpfile installed S/lists/npm_packages.json -L S/config -f S/config/findings_outside_the_list.jq T/results/npm_10_9_2.json > S/lists/npm_findings_outside.json
jq -c --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json -f S/config/findings_with_their_source.jq T/results/npm_10_9_2.json > S/lists/npm_findings_with_their_source.jsonl
(printf 'file\tlines\tkeys\tscore\ttext stands in\tstart of the text\n'; jq -r '[.path,"\(.start_line)-\(.end_line)",(.keys|join(",")),.score,.text_stands_in,(.text|gsub("\\s+";" ")|.[0:160])]|@tsv' S/lists/npm_findings_with_their_source.jsonl) > S/lists/npm_findings_for_researcher.tsv
find npm -type f -print0 | xargs -0 file --mime-encoding -N | grep -E ': *binary$'
```

`file` calls six files binary: the two pictures, and four files of text that are empty or
hold unusual characters.

`S/config/findings_with_their_source.jq`. It shows for each match the file that its text
stands in:

```jq
# Each match outside the group "allowed", one a line, with the file that its text stands in.
# When a file says "see the LICENSE file", the tool adds the matches of the file that it takes for it.
def keys_of: [scan("[A-Za-z0-9.+_-]+")] | map(select(ascii_downcase | IN("and", "or", "with") | not));
$list[0] as $list
| .files[] | select(.type == "file") | .path as $path
| (.license_detections[].matches[] | . + {place: "detection"}), (.license_clues[] | . + {place: "clue"})
| (.license_expression | keys_of) as $keys | select($keys - $list.allowed != [])
| {path: $path, text_stands_in: (if .from_file == null or .from_file == $path then "this file" else .from_file end),
   keys: ($keys - $list.allowed), place, start_line, end_line, score, text: (.matched_text // "" | .[0:300])}
```

How many files of a scan got a match from another file:

```sh
jq '[.files[]|select(.type=="file")|.path as $p|select([.license_detections[].matches[]?|select(.from_file!=null and .from_file!=$p)]|length>0)]|length' T/results/packages_of_the_checks.json
```

### The counts of the tables

The licenses of the lock file; those of the installed packages; a comparison of the two, which
gave no line; the shortest match in a license file, which has 112 words; and the parts of the
browser in the four groups, 219, 25, 1 and 38:

```sh
jq -r '.packages|to_entries[]|select(.key!="")|.value.license' F/package-lock.json | sort | uniq -c | sort -rn
jq -r '.[]' S/lists/package_fields.json | sort | uniq -c | sort -rn
jq -n -r --slurpfile f S/lists/package_fields.json --slurpfile l F/package-lock.json '$f[0]|to_entries[]|select(.value!=$l[0].packages[.key].license)|.key'
jq -r '.files[]|select(.type=="file" and (.name|test("^(licen[sc]e|copying|notice|third-party|thirdpartynotice|unlicense)|\\.license$";"i")))|[([.license_detections[].matches[].matched_length]|max//0),.path]|@tsv' T/results/packages_of_the_checks.json | sort -n | head -1
jq -s '{only_the_list: map(select(.outside==[] and .only_for_a_part==[]))|length, unicode: map(select(.outside==["unknown-license-reference"] and .only_for_a_part==["unicode-v3"]))|length, only_a_reference: map(select(.outside==["unknown-license-reference"] and .only_for_a_part==[]))|length, other: map(select(.outside-["unknown-license-reference"]!=[]))|length}' S/lists/browser_parts_with_terms.json
```

### Words on limits of use

Started in `F`. The result is described under "Words on limits of use" above:

```sh
tr '\n' '\0' < S/lists/files_for_the_word_search.txt | LC_ALL=C xargs -0 grep -a -H -n -i -E 'non-?commercial|not for commercial|for evaluation|personal use only|proprietary|used with permission|end.user license|terms of use' | cut -c1-260 > S/lists/words_of_limits.txt
```

### Folders named `dist`

```sh
grep -c '/dist/' S/lists/files_before_the_scan.txt
grep -c '/dist/' S/lists/files_for_the_word_search.txt
cut -d: -f1 S/lists/words_strong.txt | grep -c '/dist/'
```

The last command was also run on the shorter strong list and on the weak list.

## New files in the folder of the trial

- `T/scripts/scan_with_times.sh`: the new script. `scan.sh` and `no_network.sb` are
  unchanged.
- `T/inputs/browser_text_files/`, `browser_license_parts/`, `browser_compiled_files/`,
  `ffmpeg_text_files/` and `ffmpeg_compiled_files/`: copies. The packages were scanned
  where they are.
- `T/results/packages_of_the_checks`, `browser_text_files`, `browser_license_parts`,
  `browser_compiled_files`, `ffmpeg_text_files`, `ffmpeg_compiled_files` and
  `npm_10_9_2`, each with `.json` and `.log`. The script also added seven lines to
  `T/results/times.log`.
