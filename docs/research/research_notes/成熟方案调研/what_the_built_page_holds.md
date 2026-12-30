# What the built page holds

Step 1 of task 9. Date: 2026-12-30. The plan is in `docs/tasks.md`.

This note has two parts of work. `implementer` did the work with the tools.
`researcher` then read the built files and the installed files of the build
tools. What `researcher` found has a section of its own near the end.

## Result in short

- Three builds gave the same three files, byte for byte: one page, one script
  and one style sheet.
- 57 packages of npm have code in the script. The list of Vite and the list
  from the source map are equal.
- By their `package.json`, 56 are under MIT and one, `@ungap/structured-clone`,
  is under ISC. For all 57, the scan of the license file agrees.
- The scan gave one finding outside the list of `AGENTS.md`: CC-BY-3.0 in the
  readme of `property-information`. The lines name MIT and not CC-BY-3.0. Two
  agents read them, and both take the finding for a false alarm.
- No style sheet, font or picture of a package is in the built files.
- The build tools put code of their own into the script: ten helpers of
  Rolldown, and a function for `modulepreload` that Vite asks for and Rolldown
  holds. Both tools are under MIT. That the helpers are derived from esbuild,
  also MIT, is an inference.
- The three built files hold no license notice.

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
What `researcher` read on the notice of React is in its section below.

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

Positions count from 0. The section of `researcher` below says which tool these
pieces come from, and under which terms. A map can also give a source to code
that a tool changed or added, and this list would not show it.

## For the list of step 5

No part under terms outside the list of `AGENTS.md` was found in the page. These
points are facts for that list, with no judgment:

- **The built files hold no license notice**, neither for the 57 packages nor
  for the build tools. The licenses ask for it:
  - MIT, in `react/LICENSE`, lines 12 and 13: the copyright notice and the
    permission notice "shall be included in all copies or substantial portions of
    the Software".
  - ISC, in `@ungap/structured-clone/LICENSE`, lines 5 to 7: use is allowed
    provided that both notices "appear in all copies".
- **The list that `build.license` writes holds license texts.** It has one text
  for each of the 57 packages. It has no entry for Vite, Rolldown or esbuild, and
  it does not hold the notice of Facebook for the part of `property-information`.
- **The product does not ship that list today.** `frontend/vite.config.ts` does
  not set the option, and the plain build wrote only the three files. The
  `Dockerfile` runs `npm run build` and copies only `frontend/dist` of that stage
  into the image. The image itself was not read. The plan says that keeping such
  a list with each build is a design choice of its own, for which the owner is
  asked.
- **The notice of React for a part of `property-information`.** The readme says
  that the package is a derivative work based on React, under MIT, © Facebook,
  Inc. The license file of the package does not name Facebook or Meta.
- **esbuild, an inference.** If the helpers of Rolldown are derived from esbuild,
  the MIT notice of Evan Wallace belongs to them too.

## What `researcher` read itself

Date: 2026-12-30. The agent ran on the model Claude Sonnet 5.6. It ran and
installed nothing. `M` stands for `frontend/node_modules`. "Inference" marks a
conclusion of the agent that no file states. `implementer` opened the lines of
the installed files that are named here, and found one statement to correct; it
is marked below.

It found no part whose terms limit who may use it or for what, and none under an
agreement of a company or a person.

### Code that the build tools put into the page

All of it is in line 1 of the script, but for the short pieces. None was found in
the style sheet or in `index.html`.

| Code | Tool | Installed file with the text | Terms |
|---|---|---|---|
| Characters 0 to 696: the ten helpers whose names are listed above | Rolldown 1.2.19, its runtime | The compiled file of Rolldown, lines 1733537 to 1733606 | MIT, © VoidZero Inc. and contributors (`M/rolldown/LICENSE`) |
| Characters 697 to 1,366: the function for `modulepreload` | Vite 8.3.8 asks for it, and Rolldown holds the text | The compiled file of Rolldown, lines 1726951 to 1726995. The request: `M/vite/dist/node/chunks/node.js`, lines 31609 to 31632 and 31986 | MIT for both, VoidZero Inc. (`M/rolldown/LICENSE`; `M/vite/LICENSE.md`, lines 1 to 24) |
| From character 1,367 on, and the 31 short pieces | Rolldown: calls of its helpers around the modules of packages | None. Inference: the bundler writes them from the modules | MIT for Rolldown. The names inside the two lists of exports are names of the packages |

- The compiled file is
  `M/@rolldown/binding-darwin-arm64/rolldown-binding.darwin-arm64.node`. It holds
  these texts as readable source. The line numbers are those of `ripgrep`, which
  counts a zero byte as the end of a line too. `grep` gives other numbers.
- The page and the source texts were compared by eye. The logic is the same, in
  a shorter form. This is no comparison byte for byte.
- **Corrected by `implementer`.** `researcher` wrote that the JavaScript files of
  Rolldown gave no match for the names of the helpers. They do. For example,
  `M/rolldown/dist/shared/rolldown-runtime-DYf_mQCB.mjs` holds all ten, and
  `M/rolldown/dist/experimental-runtime.mjs` holds nine, without `__commonJSMin`,
  under a comment that names `runtime-base.js`. The tool and the terms stay the
  same.
- A search for other helpers, such as `__require`, `__name`, `__toCommonJS`,
  `regeneratorRuntime`, `$RefreshReg` and `__vite`, found none in the script. So
  no code of `@vitejs/plugin-react` was seen.

### Rolldown and esbuild

- `M/rolldown/LICENSE` says in its last line that parts of Rolldown are derived
  from outside libraries. `M/rolldown/THIRD-PARTY-LICENSE` holds two MIT texts:
  one of the contributors of Rollup, © 2017, and one of Evan Wallace, © 2020. It
  does not say which parts come from which.
- A comment in the runtime speaks of esbuild (lines 1733664 to 1733669 of the
  compiled file). It stands at `__require`, which is not in the page.
- The file `runtime-base.js` of Rolldown at the tag v1.2.19 names no copyright,
  license or origin
  (<https://raw.githubusercontent.com/rolldown/rolldown/v1.2.19/crates/rolldown/src/runtime/runtime-base.js>,
  accessed 2026-12-30, through a tool that sums a page up).
- esbuild has helpers named `__commonJS`, `__copyProps` and `__toESM` that do the
  same work
  (<https://raw.githubusercontent.com/evanw/esbuild/main/internal/runtime/runtime.go>,
  accessed 2026-12-30, short extracts only, through the same tool).
- **Inference:** the helpers in the page are derived from esbuild, whose author
  is Evan Wallace. No file that was read says this of these helpers directly.

### Comments and banners

`researcher` searched the three built files, without regard to case, for
`@license`, `@preserve`, `copyright`, `(c)`, `license`, `licence`, `©`, `/*!`,
`/**`, `/*#` and `//#`. The only hits are `(c)` in the script. Those whose text
it saw are calls of a function with the argument `c`. So it found no license
notice and no banner.

### Style sheets, fonts and pictures

`researcher` found none of a package either. It read the style sheet and
`index.html` whole. In the script it searched for `data:` addresses, `<svg`, long
runs of base64 and names of files. Two `@font-face` in line 32 of the script are
strings that the code compares with, and no font.

### CC-BY-3.0 in the readme of `property-information`

`researcher` read lines 995 to 1019 of the readme and the link definitions at
lines 1047, 1057, 1059, 1067 and 1073. No line that it read names CC-BY-3.0.
Inference: the tool took the link to a guide for contributors, near the heading
"License", for a sign of that license. The guide was not opened. The readme is
not in the built page.

### The notice of React in `property-information`

- `M/property-information/license` is an MIT text with the copyright of Titus
  Wormer only. The readme, lines 1010 and 1011, names React, MIT and
  "© Facebook, Inc.", with a link to the license of React.
- `lib/hast-to-react.js` has no notice, and the readme is not in the page. So the
  built files carry neither notice.
- The license of React at the commit that the readme links has the same title,
  copyright line and condition as `M/react/LICENSE`, which names "Meta Platforms,
  Inc. and affiliates"
  (<https://raw.githubusercontent.com/facebook/react/4632e36/LICENSE>, accessed
  2026-12-30, through a tool that sums a page up).
- The readme links the file `possibleStandardNames.js` of React (line 1057). It
  does not say which file of the package is derived from it. Inference: it is
  `lib/hast-to-react.js`, a table of 17 names in the spelling of React, which is
  in line 10 of the script.

### Exactly what `researcher` read

- This note as it was after the work with the tools.
- `S/lists/code_with_no_source.txt`, whole.
- `index.html` and the style sheet of the plain build, whole. The script by
  searches only.
- The map: one search, for `hast-to-react` and `"sources"`.
- The compiled file of Rolldown: searches, and lines 1726951 to 1726995 and
  1733537 to 1733679.
- `M/rolldown/LICENSE`, `M/rolldown/THIRD-PARTY-LICENSE`, `M/react/LICENSE`,
  `M/property-information/license` and its `lib/hast-to-react.js`, whole.
- `M/vite/LICENSE.md`, lines 1 to 30 and its headings.
- `M/vite/dist/node/chunks/node.js`, lines 31605 to 31686 and hits of searches.
- The name, version and license in the `package.json` of `rolldown`, `vite`,
  `@rolldown/binding-darwin-arm64`, `@rolldown/pluginutils`,
  `@vitejs/plugin-react`, `lightningcss` and `lightningcss-darwin-arm64`.
- The readme lines named above, and the three web pages.

### What `researcher` did not read or could not verify

- The whole script and the whole map. A helper that has a source in the map, or
  none of the names that were searched, would not be found this way.
- That the helpers derive from esbuild, and which file of `property-information`
  derives from React. Both are inferences.
- The license files of `@vitejs/plugin-react`, `@rolldown/pluginutils` and
  `lightningcss`. No code of these was seen in the page.
- The other parts that the compiled file of Rolldown holds.
- The sources of the `modulepreload` function in the repositories of Vite and
  Rolldown, which may name an older origin.
- The page of the image. That is step 4.

## Who read what

- **Read by a tool.** Vite and the source map gave the packages. `jq` read the
  fields and compared the keys. ScanCode Toolkit read all 929 files of the 57
  package folders.
- **Read by `implementer` itself.** The built `index.html`, the built style
  sheet, the pieces of the script with no source, and lines 1000 to 1016 of the
  readme of `property-information`. Later, to check the read of `researcher`: the
  lines of the compiled file of Rolldown and of Vite that it names, the license
  files that it names, and `lib/hast-to-react.js`. It also repeated the searches
  for notices and for the names of helpers. It did not open the web pages.
- **Read by `researcher` itself.** The list is in its section above.
- **Not read.** No agent has read the rest of the script, or the license files of
  all 57 packages one by one. The 715 files with no finding were not opened, so a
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
