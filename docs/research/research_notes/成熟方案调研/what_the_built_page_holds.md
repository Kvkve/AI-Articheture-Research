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
  also MIT, is an inference. An older source of Vite says that the function is
  adapted from `es-module-shims`, also MIT.
- Some source files in the page say in a comment, or in the readme of their
  package, that a part comes from another work. One such part is under terms
  that the list of `AGENTS.md` does not have: two lists of names of HTML tags in
  `micromark-util-html-tag-name`, from the CommonMark specification, under
  CC-BY-SA 4.0. The other works whose terms were read are under MIT.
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
the same sandbox. The call is in "The small files of this read" below.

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
`license_clues`, less the keys that the list allows without a condition. The
filter is in "The small files of this read" below. The option `--license-policy`, which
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

The scan names licenses. It does not say that a part comes from another work when
no license stands next to it: it found no license in
`micromark-util-html-tag-name/index.js`. See "Parts that say that they come from
another source".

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
  one line end at the end of the file (`cmp`). The call is in "The small files of
  this read" below.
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
already. The script is in "The small files of this read" below.

| Where in the script | What stands there |
|---|---|
| Line 1, characters 0 to 696 | Short functions around `Object.create`, `Object.defineProperty` and `exports` |
| Line 1, characters 697 to 1,366 | A function that looks for `link` elements with `modulepreload` and calls `fetch` |
| Line 1, characters 1,367 to 1,379 | The start of the wrapper around the first package, `var u=o((e=>{` |
| Lines 1, 8, 9, 10, 11, 23 and 35, in 31 pieces | Ends and starts of such wrappers, two lists of exported names (`var Me=s({...})`, `var Li=s({...})`), and closing brackets |

Positions count from 0. The section of `researcher` below says which tool these
pieces come from, and under which terms. A map can also give a source to code
that a tool changed or added, and this list would not show it.

## Parts that say that they come from another source

A file can say in a comment that a list or a function comes from another work,
with no license next to it. The scan does not report that. So the main agent
searched the source files by words, and `researcher` read each hit on 2026-12-30.
`implementer` ran the same search again and got the same 81 lines.

**This is a search by words. It is no proof that the list is full.** A part whose
file and readme say nothing of its origin is not found this way.

The 152 source files of packages that the map names, and the search in them. It
was run in the root of the repository:

```sh
jq -r '.sources[]' S/builds/with_source_maps/assets/index-QKemsWiJ.js.map > S/lists/map_sources.txt
sed -n 's#^.*node_modules/#frontend/node_modules/#p' S/lists/map_sources.txt | sort -u > S/lists/package_sources_in_the_page.txt
xargs grep -n -i -E 'copied from|copy of|derivative|derived from|based on|adapted from|ported from|port of|taken from|borrowed from|forked from|fork of|inspired by|originally (from|by|written)|^[ /*]*from:|credit|courtesy|stolen|ripped|lifted from|see https?://|https?://[^ )]*(github|gitlab|stackoverflow|spec\.|w3\.org|whatwg|ecma|unicode\.org|ietf|mozilla)' < S/lists/package_sources_in_the_page.txt
```

It gave 81 hits in 18 packages:

| Group | Hits |
|---|---|
| The lines belong to a statement of a copy or a derivation | 15 |
| Only a link or a mention, such as a link to a specification or the address of a namespace | 63 |
| Not clear | 3 |

`researcher` also searched the readme and license files of the 57 packages. Three
more parts are named only there.

### The parts

Every package here is under MIT by its own `package.json`. "Page" is the line of
the built script where a word of the part was found. The built script holds no
notice of any of these works.

| Part | What it says | The other work and its terms | In the list of `AGENTS.md` | Notice in the package | Page |
|---|---|---|---|---|---|
| `micromark-util-html-tag-name` 2.0.1, `index.js` lines 11 to 12 and 88 to 89: two lists of names of HTML tags | "copied from" | CommonMark specification 0.30, John MacFarlane, **CC-BY-SA 4.0** [1, 2] | **no** | No. It links the section, and names no author and no license | line 11 |
| `micromark-util-edit-map` 1.0.0, `index.js` lines 13 to 14: the class `EditMap` | "Port of" | `edit_map.rs` of `markdown-rs`, MIT, © 2022 Titus Wormer [3] | yes | Its license file names its own author. Inference: the same person, so the same notice | line 11 |
| `vfile` 6.0.3, `lib/minpath.browser.js` lines 1 to 24 | "A derivative work based on" | `path-browserify`, MIT, © 2013 James Halliday [4] | yes | Yes, the whole text in the file | line 23 |
| `vfile` 6.0.3, the same file, lines 25 to 50 | "extracted from" the module `path` of Node.js | Node.js `lib/path.js`, MIT, © Joyent, Inc. and other Node contributors [5] | yes | Yes, the whole text in the file | line 23 |
| `vfile` 6.0.3, `lib/minproc.browser.js` lines 1 to 3: `cwd()` | "Somewhat based on". It adds the author's doubt that one tiny line can be copyrighted | `node-process`, MIT, © 2013 Roman Shtylman [6] | yes | No | line 23 |
| `vfile` 6.0.3, `lib/minurl.shared.js` line 19: `isUrl()` | "From:" | Node.js `lib/internal/url.js`, MIT [5, 7] | yes | None in this file | line 23 |
| `inline-style-parser` 0.2.9, `README.md` line 11 | "copied from" | `css/lib/parse/index.js` of `reworkcss/css` 3.0.0, MIT, © 2012 TJ Holowaychuk [8] | yes | Yes: its license file has this copyright line and the MIT text | lines 10 to 11 |
| `extend` 3.0.2, `README.md` lines 7 and 65 | "a port of the classic extend() method from jQuery" | jQuery, MIT. Today's notice names the OpenJS Foundation and other contributors [9]. The notice of the version that was ported: unverified | yes | No: its license file names only Stefan Thomas | line 23 |
| `property-information` 7.2.0, `readme.md` lines 1010 to 1011 | "Derivative work based on" React | React, MIT, © Facebook, Inc. | yes | Only in the readme | line 10 |

These three are not clear:

| Part | What it says | What is not clear | Terms | Notice in the package | Page |
|---|---|---|---|---|---|
| `inline-style-parser` 0.2.9, `esm/index.mjs` line 2: a pattern for comments | A link to a comment in a pull request of `visionmedia/css-parse` | Whether the pattern was taken from there. The comment was not opened | Not read, so not held against the list | None for this link | line 10 |
| `react-markdown` 10.1.0, `lib/index.js` lines 422 to 424: `defaultUrlTransform` | "Same as:" a line of `micromark-util-sanitize-uri`, without one part | Whether it is a copy, or only does the same | MIT, in the list. That package is in the page itself | None in this file | line 23 |
| `vfile` 6.0.3, `lib/minurl.browser.js` line 5: `urlToPath` and one more function | "See:" Node.js `lib/internal/url.js` | It does not speak of a copy. Inference: the names and the error codes are those of Node.js | MIT, in the list [5, 7] | None in this file | line 23 |

`unified` says in its readme, line 1639, that it is inspired by `ware`. That is no
statement of a copy.

### What CC-BY-SA 4.0 asks

In plain words, from the summary page of the license [10]; the legal text was not
read. Anyone may copy and change the work, also for money. Whoever gives it on
names the author, links the license and says whether something was changed. A
changed version is given on under the same license. No terms or technical locks
may be added that stop others from what the license allows.

The file `LICENSE` of the specification puts its text under CC-BY-SA 4.0 and names
no other terms for the lists [1]. Whether such a list of names is a thing that
copyright covers was not judged.

### The origin of the function for `modulepreload`

This function is code of the build tools and not of the 57 packages. Nothing in
the installed files names its origin. An older source does:

- Vite 5.4.0 says above this function that it is adapted from `es-module-shims`,
  with the whole MIT text, © 2018-2021 Guy Bedford [11]. The license of
  `es-module-shims` is that text [12].
- The function there has the same inner names and the same logic as the one in the
  page, compared by eye.
- The same file at Vite 8.3.8 holds no such function and no such comment [13]. The
  file of Rolldown 1.2.19 that the page gets it from has two comments, and none on
  the origin or the license [14].
- The installed Vite names Guy Bedford only for `es-module-lexer`, another package
  (`LICENSE.md`, lines 607 and 613). The license files of Rolldown and the built
  script do not name him or `es-module-shims`.

### What was read, and what was not

- `researcher` read every hit with the lines around it. It read whole:
  `minproc.browser.js`, `minurl.browser.js` and `minurl.shared.js` of `vfile`, the
  `index.js` of `micromark-util-html-tag-name`, `micromark-util-character`,
  `micromark-util-classify-character` and `is-absolute-url`,
  `hast-util-whitespace/lib/index.js` and the license file of
  `inline-style-parser`; and lines 1 to 80 of `minpath.browser.js`. The built
  script by searches only.
- `implementer` opened the places of the first table in the installed files, but
  for the lines of React, which it had read before. In the built script it found
  all 62 names of the longer list of `micromark-util-html-tag-name`, in the same
  order, and the four names of the shorter one, in line 11; and `cwd()` and
  `isUrl()` in line 23. It did not open the web pages.
- Not read: the 152 source files one by one; the repositories of the 57 packages,
  where a statement of origin may stand that the installed files leave out, as it
  was with Vite; the comment in the pull request of `css-parse`; the project
  `ware`; the second half of the page of the specification; the license of the
  specification 0.31, from which the word `search` in the list may come; versions
  of Vite before 5.4.0.
- `researcher` saw no copy that hides its origin, and did not compare code with
  other works to look for one. It noticed the lists of elements and attributes in
  `rehype-harden` and `property-information`, which name no origin, and did not
  check them.

Web pages, all accessed 2026-12-30 by `researcher`, through a tool that sums a
page up and quotes short parts:

1. <https://github.com/commonmark/commonmark-spec/blob/master/LICENSE>
2. <https://spec.commonmark.org/0.30/>
3. <https://raw.githubusercontent.com/wooorm/markdown-rs/1506572f/license>
4. <https://raw.githubusercontent.com/browserify/path-browserify/master/LICENSE>
5. <https://raw.githubusercontent.com/nodejs/node/main/LICENSE>, the first 100,000
   characters
6. <https://raw.githubusercontent.com/defunctzombie/node-process/master/LICENSE>
7. <https://raw.githubusercontent.com/nodejs/node/6a3403c/lib/internal/url.js>, which
   has no notice near the functions that `vfile` names
8. <https://raw.githubusercontent.com/reworkcss/css/v3.0.0/LICENSE>
9. <https://raw.githubusercontent.com/jquery/jquery/main/LICENSE.txt>
10. <https://creativecommons.org/licenses/by-sa/4.0/deed.en>
11. <https://raw.githubusercontent.com/vitejs/vite/v5.4.0/packages/vite/src/node/plugins/modulePreloadPolyfill.ts>
12. <https://raw.githubusercontent.com/guybedford/es-module-shims/main/LICENSE>
13. <https://raw.githubusercontent.com/vitejs/vite/v8.3.8/packages/vite/src/node/plugins/modulePreloadPolyfill.ts>
14. <https://raw.githubusercontent.com/rolldown/rolldown/v1.2.19/crates/rolldown_plugin_vite_module_preload_polyfill/src/module-preload-polyfill.js>

## For the list of step 5

One part under terms outside the list of `AGENTS.md` was found in the page. It is
the first point. The search for such parts went by words, so there may be more.
All points are facts for that list, with no judgment:

- **CC-BY-SA 4.0, in `micromark-util-html-tag-name` 2.0.1.** Two lists of names of
  HTML tags say that they are copied from the CommonMark specification. They are
  in the built script. The license asks that whoever gives the work on names the
  author, links the license and says what was changed, and that a changed version
  stays under the same license. The file links the
  section of the specification. It names no author and no license. The built
  page holds neither the link nor a notice.
- **Parts from other works under MIT, whose notice is not in the page.** From
  `markdown-rs`, `path-browserify`, Node.js, `node-process`, `reworkcss/css`,
  jQuery and React, in the packages of the table above. For `node-process`,
  jQuery, and the function `isUrl()` from Node.js, no notice was found in the place
  in the package where the part stands or in its license file.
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
- **`es-module-shims`, for the function for `modulepreload`.** Vite 5.4.0 says that
  the function is adapted from it, under MIT, © 2018-2021 Guy Bedford. The
  installed Vite and Rolldown do not say so, and the page does not carry the
  notice.

## What `researcher` read itself

This is its first read. The second one is in "Parts that say that they come from
another source". Date: 2026-12-30. The agent ran on the model `sonnet`, as its
definition `.claude/agents/researcher.md` names it. It ran and installed nothing. `M` stands for `frontend/node_modules`. "Inference" marks a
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
| Characters 697 to 1,366: the function for `modulepreload` | Vite 8.3.8 asks for it, and Rolldown holds the text | The compiled file of Rolldown, lines 1726951 to 1726995. The request: `M/vite/dist/node/chunks/node.js`, lines 31609 to 31632 and 31986 | MIT for both, VoidZero Inc. (`M/rolldown/LICENSE`; `M/vite/LICENSE.md`, lines 1 to 24). For its origin see below |
| From character 1,367 on, and the 31 short pieces | Rolldown: calls of its helpers around the modules of packages | None. Inference: the bundler writes them from the modules | MIT for Rolldown. The names inside the two lists of exports are names of the packages |

- The compiled file is
  `M/@rolldown/binding-darwin-arm64/rolldown-binding.darwin-arm64.node`. It holds
  these texts as readable source. The line numbers count a zero byte as the end
  of a line too. They are those of the search tool of the agent, which is built on
  `ripgrep`; its version was not recorded. They can be found again without it:
  `LC_ALL=C tr '\0' '\n' < <the compiled file> | LC_ALL=C grep -a -n 'function polyfill'`
  gives 1726951. `grep` or `rg -a` on the file itself give other numbers.
- **The origin of the function for `modulepreload`.** Its terms are not only those
  of VoidZero. Vite 5.4.0 says that it is adapted from `es-module-shims`, MIT,
  © 2018-2021 Guy Bedford. The first read missed this, and the second one found
  it: see "The origin of the function for `modulepreload`" above.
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
  Rolldown. The second read looked at them.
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
  for notices and for the names of helpers. It did not open the web pages. What it
  opened of the parts from other works is in that section.
- **Searched by words.** The main agent and `implementer` ran the search for words
  of origin over the 152 source files.
- **Read by `researcher` itself.** The list of the first read is in its section
  above. The list of the second read is in "Parts that say that they come from
  another source".
- **Not read.** No agent has read the rest of the script, or the license files of
  all 57 packages one by one. Most of the 715 files with
  no finding were not opened. The search by words found some copied parts there, and
  a copied part that says nothing of its origin would still not show. The scan covers whole
  packages, and the page holds only a part of their files. The page that the
  image holds was not read; that is step 4.

## The small files of this read

A restart clears the scratch folder, so the text of the small files stands here.
The whole paths are shortened to `F`, `S` and `T`.

### The keys, from the library of ScanCode Toolkit

`S/config/keys_by_spdx_name.py`:

```python
"""Prints the keys that ScanCode Toolkit has for each SPDX name of the list of AGENTS.md."""

from licensedcode.cache import get_licenses_db

SPDX_NAMES = [
    "MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "BlueOak-1.0.0", "Unlicense", "MIT-0",
    "0BSD", "MPL-2.0", "CC-BY-4.0", "ISC", "PSF-2.0", "Zlib", "CC0-1.0", "CNRI-Python",
    "GPL-3.0-or-later", "GCC-exception-3.1", "Unicode-3.0", "Unicode-DFS-2016", "LLVM-exception",
]
licenses = get_licenses_db().values()
for name in SPDX_NAMES:
    keys = [one.key for one in licenses if one.spdx_license_key == name]
    other_keys = [one.key for one in licenses if name in (one.other_spdx_license_keys or [])]
    print(name, keys, "older SPDX name of:", other_keys, sep="\t")
```

The call, from the folder `T`:

```sh
env -i HOME=T/home PATH=/usr/bin:/bin TMPDIR=T/tmp SCANCODE_CACHE=T/cache \
  SCANCODE_TEMP=T/tmp SCANCODE_TMP=T/tmp LANG=en_US.UTF-8 PYTHONDONTWRITEBYTECODE=1 \
  sandbox-exec -f T/scripts/no_network.sb T/env/bin/python S/config/keys_by_spdx_name.py
```

The keys then went by hand into `T/lists/keys_of_the_list_of_AGENTS.json`:

```json
{
  "allowed": ["mit", "apache-2.0", "bsd-simplified", "bsd-new", "blueoak-1.0.0", "unlicense", "mit-0", "bsd-zero", "mpl-2.0", "cc-by-4.0", "isc", "psf-2.0", "zlib", "cc0-1.0", "cnri-python-1.6"],
  "allowed only for a part inside a package": ["gpl-3.0-plus", "gcc-exception-3.1", "unicode-v3", "unicode-dfs-2016", "llvm-exception"]
}
```

### The findings outside the list

`S/config/findings_outside_the_list.jq`:

```jq
# For each file: the keys that the scan found, less the keys of the list of AGENTS.md.
def keys_of: [scan("[A-Za-z0-9.+_-]+")] | map(select(ascii_downcase | IN("and", "or", "with") | not));
$list[0] as $list
| .files[] | select(.type == "file")
| .path as $path
| ([.detected_license_expression // empty] + [.license_clues[]?.license_expression // empty]
   | map(keys_of) | add // [] | unique) as $found
| ($found - $list.allowed) as $outside
| select($outside != [])
| {path: $path,
   outside: ($outside - $list["allowed only for a part inside a package"]),
   only_for_a_part: ($outside - ($outside - $list["allowed only for a part inside a package"])),
   lines: [(.license_detections[].matches[], .license_clues[]?) | "\(.license_expression) \(.start_line)-\(.end_line) score \(.score)"]}
```

```sh
jq --slurpfile list T/lists/keys_of_the_list_of_AGENTS.json -f S/config/findings_outside_the_list.jq T/results/packages_of_the_built_page.json
```

### The one list of packages

`S/lists/map_folders.txt` has the folder of each package. The fields came first,
and then the filter `S/config/one_list.jq`:

```sh
while read -r d; do jq -c '{name,version,license,licenses}' $d/package.json; done < S/lists/map_folders.txt > S/lists/package_fields.jsonl
jq -r --slurpfile packages S/lists/package_fields.jsonl -f S/config/one_list.jq T/results/packages_of_the_built_page.json | sort
```

```jq
# One line for each package: name, version, field, licenses of its license files, of its other files, agreement.
def is_license_file: .name | test("^(licen[sc]e|copying|notice)"; "i");
def licenses: map(.detected_license_expression_spdx // empty) | unique | join("; ");
.files as $files
| $packages[] as $p
| ("packages_of_the_built_page/" + $p.name + "/") as $start
| [$files[] | select(.type == "file" and (.path | startswith($start)))] as $own
| [$own[] | select(is_license_file)] as $license_files
| ($license_files | licenses) as $from_license_files
| [$p.name, $p.version, $p.license,
   ($license_files | map(.path | ltrimstr($start)) | join(", ")),
   $from_license_files,
   ($own - $license_files | licenses),
   (if $license_files == [] then "no license file" elif $from_license_files == $p.license then "yes" else "NO" end)]
| "| " + (map(. // "none named") | join(" | ")) + " |"
```

### The pieces of the script with no source

`S/config/show_code_with_no_source.mjs`, run with `node`:

```js
// Shows the parts of the built JavaScript that the source map gives no source for,
// and the names of helpers that the map holds. It decides nothing.
import { readFileSync, readdirSync } from 'node:fs'
import { decode } from 'F/node_modules/@jridgewell/sourcemap-codec/dist/sourcemap-codec.mjs'

const folder = 'S/builds/with_source_maps/assets/'
const builtFile = readdirSync(folder).find((name) => name.endsWith('.js'))
const lines = readFileSync(folder + builtFile, 'utf8').split('\n')
const map = JSON.parse(readFileSync(folder + builtFile + '.map', 'utf8'))
const usedNames = new Set()
decode(map.mappings).forEach((segments, line) => {
  if (segments.length === 0 && lines[line]) console.log(`line ${line + 1}: no segment, ${lines[line].length} characters: ${lines[line].slice(0, 100)}`)
  if (segments.length > 0 && segments[0][0] > 0) console.log(`line ${line + 1}: first segment at ${segments[0][0]}`)
  segments.forEach((segment, index) => {
    if (segment.length === 5) usedNames.add(map.names[segment[4]])
    if (segment.length !== 1) return
    const end = segments[index + 1]?.[0] ?? lines[line].length
    console.log(`line ${line + 1}, columns ${segment[0]} to ${end}: ${lines[line].slice(segment[0], end)}\n`)
  })
})
console.log('names that start with two underscores:')
for (const name of map.names.filter((n) => n.startsWith('__'))) console.log(name, usedNames.has(name) ? 'used by a segment' : 'used by no segment')
```

### The project's own style sheet through `lightningcss`

`S/config/minify_own_style_sheet.mjs`, run with `node`:

```js
// Passes the project's own style sheet through lightningcss alone, with nothing of Vite.
import { readFileSync, writeFileSync } from 'node:fs'
import { transform } from 'F/node_modules/lightningcss/node/index.mjs'

const code = readFileSync('F/src/styles.css')
const result = transform({ filename: 'styles.css', code, minify: true })
writeFileSync('S/lists/own_style_sheet_minified.css', result.code)
```

```sh
cmp S/lists/own_style_sheet_minified.css S/builds/plain/assets/index-DaJv5Vau.css
```

`S/config/read_terms.py`, run with `T/env/bin/python`, which has the library
`license-expression`. It read the terms of the one finding that joins two
licenses, and the two terms of the fields:

```python
"""Reads the two kinds of terms of the scan with license-expression."""

from license_expression import get_spdx_licensing

licensing = get_spdx_licensing()
for terms in ["(CC-BY-3.0 AND MIT) AND MIT", "MIT", "ISC"]:
    parsed = licensing.parse(terms, validate=True)
    print(terms, "->", parsed.simplify(), "| names:", sorted(licensing.license_keys(parsed)))
```

## New files in the folder of the trial

- `T/inputs/packages_of_the_built_page/`: the copies of the 57 folders.
- `T/results/packages_of_the_built_page.json` and `.log`: the result. The script
  also added one line to `T/results/times.log`.
- `T/lists/keys_of_the_list_of_AGENTS.json`: the keys of the table above.

The builds, the lists and the small files that made them are in `S`,
`/private/tmp/claude-501/s/210312928201/scratchpad/task9_step1`. A restart of the
computer clears `S` and `T`.
