# What the built page holds

Step 1 of task 9. Date: 2026-12-30. The plan is in `docs/tasks.md`.

This note records the work with the tools, done by `implementer`. The read of
the built files by `researcher` comes next, and so the note does not yet give
the terms of the code that the build tools put in.

## Result in short

- Three builds gave the same three files, byte for byte: one page, one script
  and one style sheet.
- 57 packages of npm have code in the script. The list of Vite and the list
  from the source map are equal.
- By their `package.json`, 56 are under MIT and one, `@ungap/structured-clone`,
  is under ISC. For all 57, the scan of the license file agrees.
- The scan gave one finding outside the list of `AGENTS.md`: CC-BY-3.0 in the
  readme of `property-information`. It is a false alarm; the lines name MIT.
- No style sheet, font or picture of a package is in the built files.
- The source map gives no source for the first 1,380 characters of the script,
  and for 31 short pieces after them. That code is listed below for
  `researcher`.

## What built the page

| Program | Version |
|---|---|
| Vite | 8.3.8 |
| Rolldown | 1.2.19 |
| `@vitejs/plugin-react` | 6.3.0 |
| `lightningcss` | 1.33.0 |
| Node.js | 23.9.0 |

The system was macOS on an ARM processor. `frontend/.nvmrc` and the
`Dockerfile` name Node.js 22, so the image builds with another version of
Node.js and on Linux. Step 4 of the plan holds the page of the image against
the hashes below.

## The three builds

`F` stands for the folder `frontend/` of the repository, `S` for the scratch
folder of this step, and `T` for the folder of the trial of ScanCode Toolkit.
The commands were run with the whole paths.

```sh
F/node_modules/.bin/vite build F --outDir S/builds/plain
F/node_modules/.bin/vite build F --config S/config/with_license_list.mjs --outDir S/builds/with_license_list
F/node_modules/.bin/vite build F --sourcemap hidden --outDir S/builds/with_source_maps
```

The configuration file of the second build:

```js
import frontendConfig from 'F/vite.config.ts'

export default {
  ...frontendConfig,
  build: { license: { fileName: 'licenses-of-the-bundle.json' } },
}
```

- This way was not tried before. It worked the first time: Vite read the
  configuration of the frontend by its whole path, and `F` was the root.
- Each build ended without an error and named 195 modules.
- `npm run build` of the project runs `tsc -b` before Vite. These builds left
  it out.
- `git status --short` showed no change after the builds, and the folder
  `F/node_modules/.vite-temp` was empty.

## The hashes

From `shasum -a 256`, run in each folder.

| File | Bytes | SHA-256 | In which builds |
|---|---|---|---|
| `index.html` | 402 | `d93df5411ba10ea2118865f647e8fbc4889af27d8eba4bfb400bb334327106da` | the same in all three |
| `assets/index-QKemsWiJ.js` | 404,286 | `910cb5a059b1b0edcf7acfe46e4070794f44a3e462edad1f9dfe8f895e89947b` | the same in all three |
| `assets/index-DaJv5Vau.css` | 2,664 | `ccbe57bd9bfa7cc8a1bbeb86ed56db2731ba8308440693a2e21f21b447647b36` | the same in all three |
| `licenses-of-the-bundle.json` | 69,448 | `a98c071b3b04238cced40d01a09e36e294d35ca3bd43390022057893f4640ddd` | only the build with the list |
| `assets/index-QKemsWiJ.js.map` | 2,138,272 | `0b2cd515bbc1bacb49b77b920b2029e1201e966daa85ddd4a06ae7eeec81e25c` | only the build with the map |

The map holds relative paths from the scratch folder to `F`. A build into
another folder can give the map another hash.

## The two lists of packages

The list of Vite:

```sh
jq -r '.[]|"\(.name) \(.version)"' licenses-of-the-bundle.json | sort
```

The folders of the packages in the source map. The pattern takes the last
`node_modules/` of a path, so a package inside another one keeps its own
folder:

```sh
jq -r '.sources[]|select(contains("node_modules/"))|capture("^(?<up>.*)node_modules/(?<p>(@[^/]+/)?[^/]+)/")|"\(.up)node_modules/\(.p)"' index-QKemsWiJ.js.map | sort -u
```

The name and the version then came from the `package.json` of each folder, with
`jq -r '"\(.name) \(.version)"'`.

| List | Packages |
|---|---|
| `build.license` of Vite | 57 |
| `sources` of the source map | 57 |

`comm -3` and `diff` over the two sorted lists showed no line. There is no
difference to explain. No package is there in two versions, and none of the 57
lies inside the folder of another package. The packages are in the table below.

The map has 165 sources: 152 files of packages and 13 files of `frontend/src`.
The style sheet has no map.

## The scan

The 57 folders were copied to `T/inputs/packages_of_the_built_page`. `diff -rq`
showed no difference from `frontend/node_modules`. Then:

```sh
zsh T/scripts/scan.sh packages_of_the_built_page 1800 T/inputs/packages_of_the_built_page
```

ScanCode Toolkit 33.0.0 read 929 files in 51 seconds, with no error. The script
starts it in the sandbox that refuses every connection. Neither the script nor
the profile of the sandbox was changed. The sandbox itself was not tested again.
In 214 files the scan found a license, and in 715 it found none. The tool called
none of the 929 files binary.

### The keys

ScanCode Toolkit has its own names for licenses. Its program
`scancode-license-data` did not start: it needs the module `distutils`, which
Python 3.13 does not have. Nothing was installed for it. The keys came from the
tool's own library instead, with `get_licenses_db()` of `licensedcode.cache`, in
the same sandbox.

| Name in the list of `AGENTS.md` | Key of ScanCode Toolkit |
|---|---|
| MIT | `mit` |
| Apache-2.0 | `apache-2.0` |
| BSD, as BSD-2-Clause | `bsd-simplified` |
| BSD, as BSD-3-Clause | `bsd-new` |
| BlueOak-1.0.0 | `blueoak-1.0.0` |
| Unlicense | `unlicense` |
| MIT-0 | `mit-0` |
| 0BSD | `bsd-zero` |
| MPL-2.0 | `mpl-2.0` |
| CC-BY-4.0 | `cc-by-4.0` |
| ISC | `isc` |
| PSF-2.0 | `psf-2.0` |
| Zlib | `zlib` |
| CC0-1.0 | `cc0-1.0` |
| CNRI-Python | `cnri-python-1.6` |
| Only for a part inside a package: GPL-3.0-or-later | `gpl-3.0-plus` |
| Only for a part: GCC Runtime Library Exception 3.1 | `gcc-exception-3.1` |
| Only for a part: Unicode-3.0 | `unicode-v3` |
| Only for a part: Unicode-DFS-2016 | `unicode-dfs-2016` |
| Only for a part: the LLVM exception | `llvm-exception` |

`AGENTS.md` says "BSD" with no number. This table takes the two common forms.
Any other form would have been listed as outside. None was found.

### Findings outside the list

`jq` took the keys of each file, from `detected_license_expression` and
`license_clues`, less the keys of the table. The option `--license-policy`, which
the plan names, was not used. It marks the keys that are in its file and puts
nothing on a key that is not, so it cannot find what is outside
(`reuse-checker` read this in the plugin on 2026-12-30).

| File | Key | Lines | What the lines say |
|---|---|---|---|
| `property-information/readme.md` | `cc-by-3.0`, in "cc-by-3.0 AND mit" | 1004 to 1008, score 12.9 of 100 | A link to a guide for contributors, the heading "License", and MIT with the name of the author |

- `implementer` read these lines. They do not name CC-BY-3.0. The low score
  fits a false alarm.
- No file has a key for an unknown reference, and `license_clues` is empty in
  every file.
- No file has a key that the list allows only for a part inside a package.

The next two lines of that readme, 1010 and 1011, say that the package is a
derivative work based on React, under MIT, © Facebook, Inc. The license file of
the package names only its own author. The source map shows
`lib/hast-to-react.js` of this package in the page. The terms are in the list.
Whether the notice of React covers this part too is for `researcher` to read.

## The packages in the page

How the columns were made:

- "Field" is the field `license` of the `package.json`.
- "License files" are the files named `LICENSE*`, `LICENCE*`, `COPYING*` and
  `NOTICE*`, in any case of letters. No package has a `NOTICE` file.
- "Other files" are all other files of the package. `package.json` is one of
  them, so this column does not count for the agreement.
- "Agree" compares the field with the finding in the license files, as the same
  SPDX name.
- No field and no license file has terms joined by "and" or "or", so nothing had
  to be weighed there. The one joined finding is in the readme above. The library
  `license-expression` reads it as "CC-BY-3.0 AND MIT".
- Every package has a license file.

| Package | Version | Field | License file | Scan of the license files | Scan of the other files | Agree |
|---|---|---|---|---|---|---|
| @ungap/structured-clone | 1.4.0 | ISC | LICENSE | ISC | ISC | yes |
| bail | 2.0.2 | MIT | license | MIT | MIT | yes |
| comma-separated-tokens | 2.0.3 | MIT | license | MIT | MIT | yes |
| decode-named-character-reference | 1.3.0 | MIT | license | MIT | MIT | yes |
| devlop | 1.1.0 | MIT | license | MIT | MIT | yes |
| estree-util-is-identifier-name | 3.0.0 | MIT | license | MIT | MIT | yes |
| extend | 3.0.2 | MIT | LICENSE | MIT | MIT | yes |
| hast-util-is-element | 3.0.0 | MIT | license | MIT | MIT | yes |
| hast-util-to-jsx-runtime | 2.3.7 | MIT | license | MIT | MIT | yes |
| hast-util-whitespace | 3.0.0 | MIT | license | MIT | MIT | yes |
| html-url-attributes | 3.0.1 | MIT | license | MIT | MIT | yes |
| inline-style-parser | 0.2.9 | MIT | LICENSE | MIT | MIT | yes |
| is-absolute-url | 4.0.1 | MIT | license | MIT | MIT | yes |
| is-plain-obj | 4.1.0 | MIT | license | MIT | MIT | yes |
| mdast-util-from-markdown | 2.1.0 | MIT | license | MIT | MIT | yes |
| mdast-util-to-hast | 13.2.2 | MIT | license | MIT | MIT | yes |
| mdast-util-to-string | 4.0.0 | MIT | license | MIT | MIT | yes |
| micromark | 4.0.3 | MIT | license | MIT | MIT | yes |
| micromark-core-commonmark | 2.0.4 | MIT | license | MIT | MIT | yes |
| micromark-factory-destination | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-factory-label | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-factory-space | 2.1.0 | MIT | license | MIT | MIT | yes |
| micromark-factory-title | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-factory-whitespace | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-util-character | 2.1.1 | MIT | license | MIT | MIT | yes |
| micromark-util-chunked | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-util-classify-character | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-util-combine-extensions | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-util-decode-numeric-character-reference | 2.0.2 | MIT | license | MIT | MIT | yes |
| micromark-util-decode-string | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-util-edit-map | 1.0.0 | MIT | license | MIT | MIT | yes |
| micromark-util-html-tag-name | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-util-normalize-identifier | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-util-resolve-all | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-util-sanitize-uri | 2.0.1 | MIT | license | MIT | MIT | yes |
| micromark-util-subtokenize | 2.1.0 | MIT | license | MIT | MIT | yes |
| property-information | 7.2.0 | MIT | license | MIT | (CC-BY-3.0 AND MIT) AND MIT; MIT | yes |
| react | 19.3.1 | MIT | LICENSE | MIT | MIT | yes |
| react-dom | 19.3.1 | MIT | LICENSE | MIT | MIT | yes |
| react-markdown | 10.1.0 | MIT | license | MIT | MIT | yes |
| rehype-external-links | 3.0.0 | MIT | license | MIT | MIT | yes |
| rehype-harden | 1.1.12 | MIT | LICENSE.md | MIT | MIT | yes |
| remark-parse | 11.0.0 | MIT | license | MIT | MIT | yes |
| remark-rehype | 11.1.2 | MIT | license | MIT | MIT | yes |
| scheduler | 0.28.0 | MIT | LICENSE | MIT | MIT | yes |
| space-separated-tokens | 2.0.2 | MIT | license | MIT | MIT | yes |
| style-to-object | 2.0.2 | MIT | LICENSE | MIT | MIT | yes |
| trim-lines | 3.0.1 | MIT | license | MIT | MIT | yes |
| trough | 2.2.0 | MIT | license | MIT | MIT | yes |
| unified | 11.0.5 | MIT | license | MIT | MIT | yes |
| unist-util-is | 6.0.1 | MIT | license | MIT | MIT | yes |
| unist-util-position | 5.0.0 | MIT | license | MIT | MIT | yes |
| unist-util-stringify-position | 4.0.0 | MIT | license | MIT | MIT | yes |
| unist-util-visit | 5.2.0 | MIT | license | MIT | MIT | yes |
| unist-util-visit-parents | 6.1.0 | MIT | license | MIT | MIT | yes |
| vfile | 6.0.3 | MIT | license | MIT | MIT | yes |
| vfile-message | 4.0.4 | MIT | license | MIT | MIT | yes |

## Style sheets, fonts and pictures

The built files by type: one `.html`, one `.js`, one `.css`. There is no file of
a font or a picture.

- The built style sheet has no `url(`, no `@import` and no `@font-face`.
- The built style sheet holds only the project's own rules.
  `frontend/src/styles.css` was passed through `lightningcss` alone, with
  `minify` on. The result equals the built style sheet byte for byte, but for
  one line end at the end of the file (`cmp`).
- In `frontend/src`, the only import of a style sheet is `./styles.css` in
  `main.tsx`.
- `frontend/` has no folder `public`, from which Vite would copy files.
- The script has no address that begins with `data:` and a type, and no name of
  a file with a common ending of a font or a picture.

So no style sheet, font or picture of a package was found in the built files.

## Code that no list names

The `sources` of the map hold only files of packages and files of
`frontend/src`. No helper of Vite or Rolldown is a source there. Two other
places show that there is such code. All of it is in
`assets/index-QKemsWiJ.js`.

**Names in the map.** The field `names` holds ten names that begin with two
underscores: `__create`, `__defProp`, `__getOwnPropDesc`, `__getOwnPropNames`,
`__getProtoOf`, `__hasOwnProp`, `__commonJSMin`, `__exportAll`, `__copyProps`
and `__toESM`. No piece of the map uses them.

**Code with no source.** The map marks 32 pieces of the script as having no
source, 1,928 characters together. They were read out with
`@jridgewell/sourcemap-codec` 1.6.0 (MIT), which is in `frontend/node_modules`
already.

| Where in the script | What stands there |
|---|---|
| Line 1, characters 0 to 696 | Short functions around `Object.create`, `Object.defineProperty` and `exports` |
| Line 1, characters 697 to 1,366 | A function that looks for `link` elements with `modulepreload` and calls `fetch` |
| Line 1, characters 1,367 to 1,379 | The start of the wrapper around the first package, `var u=o((e=>{` |
| Lines 1, 8, 9, 10, 11, 23 and 35, in 31 pieces | Ends and starts of such wrappers, two lists of exported names (`var Me=s({...})`, `var Li=s({...})`), and closing brackets |

Positions count from 0. This note does not say which tool each piece comes from,
or under which terms. `researcher` reads that. A map can also give a source to
code that a tool changed or added, and this list would not show it.

## For the list of step 5

No part under terms outside the list of `AGENTS.md` was found by the tools.
Two things are open until `researcher` has read them:

- The code with no source, above: its origin and its terms.
- The part of `property-information` that comes from React: the terms are MIT,
  and the notice is the question.

## What `researcher` read itself

This read comes next.

## Who read what

- **Read by a tool.** Vite and the source map gave the packages. `jq` read the
  fields and compared the keys. ScanCode Toolkit read all 929 files of the 57
  package folders.
- **Read by an agent itself.** `implementer` read the built `index.html`, the
  built style sheet, the pieces of the script with no source, and lines 1000 to
  1016 of the readme of `property-information`.
- **Not read.** No agent has read the rest of the script, or the license files of
  the 57 packages one by one. The 715 files with no finding were not opened, so a
  copied part with no notice of its own would not show. The scan covers whole
  packages, and the page holds only a part of their files. The page that the
  image holds was not read; that is step 4.

## New files in the folder of the trial

- `T/inputs/packages_of_the_built_page/`: the copies of the 57 folders.
- `T/results/packages_of_the_built_page.json` and `.log`: the result. The script
  also added one line to `T/results/times.log`.
- `T/lists/keys_of_the_list_of_AGENTS.json`: the keys of the table above.

The builds, the lists and the small files that made them are in `S`,
`/private/tmp/claude-501/s/210312928201/scratchpad/task9_step1`. A restart of the
computer clears `S` and `T`.
