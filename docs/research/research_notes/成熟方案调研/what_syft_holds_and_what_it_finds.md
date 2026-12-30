# What Syft holds and what it finds

Step 4 of task 9, part C. Date: 2026-12-30. The plan is in `docs/tasks.md`.

**This note has the first half only: what is inside Syft itself. Syft has not run.** `AGENTS.md` asks that the
parts inside a tool are read and recorded before its first run, and that the owner is asked first when terms of
a certain kind are found. Such terms were found, so the work stopped here. The second half comes after the
owner's answer.

`implementer` did this work with tools, on files that the main agent had fetched. `researcher` read four modules at
their sources and compared the ways to find a license. Nobody judged what follows from a license.

## Result in short

- Syft 1.58.0 is under Apache-2.0, by its file `LICENSE`. That is in the list of `AGENTS.md`.
- The program is made of 273 modules of Go, of Syft itself and of the standard library of Go. The program and the list
  of parts of the maker name the same ones.
- The files of the tool name a license for the standard library only. So two public services were asked, with the
  owner's yes. deps.dev names a license for 272 of the 273, and ClearlyDefined had data for 157.
- 235 modules are plain: deps.dev names one license, it is in the list, and ClearlyDefined names the same one or
  has no data. 38 modules are not plain. An agent read four of these 38 at their sources. For the other 34, and for the 235
  plain ones, the terms are as the services name them, and nobody read the files.
- **For the owner, asked first: a patent text of Google in four modules**, `golang.org/x/exp`, `golang.org/x/time`,
  `golang.org/x/xerrors` and `google.golang.org/protobuf`. The license of their code is BSD-3-Clause. The patent text
  gives more rights, free of charge, and it ends when the user sues over patents. The note of step 2 counts the same kind
  of text in the browser and in `ffmpeg` as terms for which the owner is asked first. So it counts here too.
- No other part of the program is known to limit who may use it or for what. Some files of tests in the source of the modules may have such terms.
  They are not in the program, by inference.
- To tell, with no question: six points, such as a line "borrowed from cespare" in `xxhash`. See "For the owner".
- **Not done: the image, the packages of Debian against `dpkg-query -W`, and the compiled files.**

## The programs

| Program | Version | What for |
|---|---|---|
| Syft, for macOS on ARM | 1.58.0, by the names of the files and by the list of modules inside the program | **not run** |
| ScanCode Toolkit (`scancode-toolkit-mini`) | 33.0.0 | the three files of text of the archive, and the texts of four licenses from its own data |
| `jq`, of macOS | 1.7.1 | the list of parts, and the answers of the two services |
| `curl`, of macOS | 8.7.1 | the downloads and the requests, by the main agent |
| `shasum`, `tar`, `file`, `strings`, `grep`, `awk`, `cut`, `sort`, `comm`, `cmp`, `join` | as macOS 15.7.8 has them | |

In this note `W` is the folder of the repository, `Y` the scratch folder of Syft, and `T` the folder of the trial of ScanCode
Toolkit. A restart of the computer clears `Y` and `T`.

- `Y`: `/private/tmp/claude-501/s/676557744641/scratchpad/syft`
- `T`: `/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial`

## Syft itself

### The files

The main agent fetched three files of the release `v1.58.0` of `anchore/syft` on GitHub, with `curl -L`, on 2026-12-30.
The owner had said yes to the archive, and in a second question dialog to the other two.

| File | Bytes | SHA-256 |
|---|---|---|
| `syft_1.58.0_darwin_arm64.tar.gz` | 28,497,959 | `24818be31c9473ad791e80802412e0942da8a2747facb53432b0c3053a699053` |
| `syft_1.58.0_darwin_arm64.sbom` | 281,196 | `8ffc8087ab9cd679e071095188ba4cec085249d7156c9503fda84c9571b4c6b1` |
| `syft_1.58.0_checksums.txt` | 2,690 | `a94f819d0e94353788e5bb7e2db941e65feba80d418d6ac6a2b0964e7c5a63cd` |

```sh
cd Y/download && shasum -a 256 --ignore-missing -c syft_1.58.0_checksums.txt
tar -tzvf Y/download/syft_1.58.0_darwin_arm64.tar.gz
file Y/unpacked/syft
# for each of the four files <name>
tar -xOzf Y/download/syft_1.58.0_darwin_arm64.tar.gz <name> | cmp - Y/unpacked/<name>
```

- `shasum` says "OK" for the archive and for the list of parts.
- **This shows that the three files belong together, and not who made them.** The release has a signature of the file of
  checksums. It was not fetched, because the check of it needs another tool.
- The archive holds four files, and the unpacked ones are the same: `CHANGELOG.md` (5,609 bytes), `LICENSE` (11,357), `README.md` (6,730)
  and the program `syft` (85,193,494). `file` says "Mach-O 64-bit executable arm64".
- There is no notice file and no list of licenses in the archive.

### The license of Syft

```sh
zsh T/scripts/scan_with_times.sh syft_text_files 600 T/inputs/syft_text_files
```

Three files, 6 seconds, no error. The scan ran in the sandbox that refuses every connection.

| File | What the scan found |
|---|---|
| `LICENSE` | Apache-2.0, lines 1 to 201, score 100 |
| `README.md` | Apache-2.0 at lines 13 and 91; CC-BY-4.0 at line 92, for the logo of Syft. The logo is not in the archive |
| `CHANGELOG.md` | nothing |

Apache-2.0 is in the list of `AGENTS.md`. So is CC-BY-4.0.

### The modules

Go writes the list of the modules of a build into the program, as plain text. The program does not have to start for it.

```sh
LC_ALL=C grep -a -o -E $'(dep|mod|path|=>)\t[^\t\n]+(\t[^\t\n]+)?' Y/unpacked/syft > Y/part_c/buildinfo.txt
awk -F'\t' '$1=="dep"{print $2"\t"$3}' Y/part_c/buildinfo.txt | LC_ALL=C sort -u > Y/part_c/dep.tsv
jq -r '.artifacts[]|[.name,.version]|@tsv' Y/download/syft_1.58.0_darwin_arm64.sbom | LC_ALL=C sort > Y/part_c/sbom.tsv
comm -3 Y/part_c/dep.tsv Y/part_c/sbom.tsv
jq -c '.artifacts[]|select(.licenses|length>0)|[.name,.version,[.licenses[].value]]' Y/download/syft_1.58.0_darwin_arm64.sbom
```

- 546 lines `dep`: 273 modules, each two times. No line `=>`, so no module was replaced by another one.
- The list of parts of the maker has 275 entries, all of the kind `go-module`. `comm` shows two that the 273 do not have:
  `github.com/anchore/syft` v1.58.0 and `stdlib` go1.27.5.
- **One of the 275 has a license in the list: `stdlib`, BSD-3-Clause.** The files of the tool name no terms for the 273 modules.
- The maker made the list with Syft 1.57.2, by the field `descriptor`.
- `strings` finds many texts of licenses in the program. One of its modules, `github.com/google/licensecheck`, is a tool that knows licenses by their
  texts, and ClearlyDefined names a license for over 1,700 of its files. So a license text in the program is no sign that a part is under
  it. That the texts come from this module is an inference.
- What the program may hold besides modules, such as tables of data, is named in no file of the tool.

### How the licenses were found

`researcher` compared seven ways on 2026-12-30. Each page came through a web tool that gives an extract. The marks are those of `researcher`:
"my view" is its own inference, and "search" is a search result only, unverified.

| Way | Terms | How it finds the license | What speaks against it |
|---|---|---|---|
| [deps.dev](https://docs.deps.dev/api/v3/), Google. **Taken** | [Google APIs Terms of Service](https://developers.google.com/terms), terms of a company. Clients may cache the data. Generated data is under CC-BY-4.0 | `google/licensecheck`, for the exact version | It names no file. It does not say whether two licenses are a choice or both hold ([issue 62](https://github.com/google/deps.dev/issues/62)) |
| [ClearlyDefined](https://docs.clearlydefined.io/docs/resources/faq), a project of the Open Source Initiative. **Taken** | Data under CC0-1.0, code under MIT, and [terms of use](https://docs.clearlydefined.io/docs/legal/terms) of the project | ScanCode, Licensee and REUSE, for the exact version | Gaps: no data for a version that it has not worked on |
| [pkg.go.dev](https://pkg.go.dev/api), the Go team at Google | General terms of Google (my view); no terms for its API were found | `google/licensecheck`; it gives the file and the text | The same finder as deps.dev, so no second opinion |
| The [REST API of GitHub](https://docs.github.com/en/rest/licenses/licenses) | Terms of GitHub | Licensee | 60 requests an hour with no account; only modules on GitHub |
| [`go-licenses`](https://raw.githubusercontent.com/google/go-licenses/master/README.md) 2.0.1 | Apache-2.0 | `google/licenseclassifier`, which is archived | It needs Go, the source and a download of every module |
| Syft's own search, `golang.search-remote-licenses` | Apache-2.0 | `google/licensecheck` | Syft would run before its parts are recorded |
| The check of the maker, [`.bouncer.yaml`](https://github.com/anchore/syft/blob/v1.58.0/.bouncer.yaml) | Apache-2.0 | A classifier of Google | It gives no license for each module. A sign, not a record. Whether it passed for this release was not seen |

**The choice.** Both services, because each finds the license in another way, and neither needs an account, an install or a download of the modules.

**The owner's yes.** In a question dialog on 2026-12-30, to the use of the two services. deps.dev is under terms of a company. What left the
computer: 273 public names and versions, and the address of the computer.

**The source of the data.** The licenses in the column "deps.dev" below come from [deps.dev](https://deps.dev), asked on 2026-12-30. Those in the column
"ClearlyDefined" come from [ClearlyDefined](https://clearlydefined.io), asked on the same day.

By the read of `researcher`, the finder of deps.dev has no pattern for the Business Source License. It says that no answer that is empty or
"non-standard" may be read as "fine". One answer is empty, and none is "non-standard".

### The answers

deps.dev answered all 273 requests with the code 200. ClearlyDefined answered 264 with 200 and 9 with 404, "not found"; 107 of the 264 have no data.

deps.dev, by license:

| License | Modules |
|---|---|
| Apache-2.0 | 100 |
| MIT | 87 |
| BSD-3-Clause | 40 |
| MPL-2.0 | 9 |
| BSD-2-Clause | 5 |
| ISC, CC0-1.0, 0BSD | 1 each |
| more than one license | 28 |
| none | 1 |

Every license in this table that stands alone is in the list of `AGENTS.md`.

ClearlyDefined, by license:

| License | Modules |
|---|---|
| no data, or not found | 116 |
| MIT | 67 |
| Apache-2.0 | 42 |
| BSD-3-Clause | 20 |
| MPL-2.0 | 6 |
| BSD-2-Clause | 4 |
| ISC, CC0-1.0 | 1 each |
| a name that begins with `LicenseRef` | 9 |
| other expressions with more than one license | 7 |

Of the 157 modules with data, 137 have the same license in both answers.

### The 38 modules that are not plain

**An answer of deps.dev with more than one license does not say whether it is a choice or all of them hold.** The names are written here with a
semicolon between them. For ClearlyDefined, "AND" is its own word, and `LicenseRef-scancode-` is left out of four names: `google-patent-license-golang`,
`dco-1.1`, `unknown-license-reference`, and the two on the public domain.

"Read" says whether an agent read the module at its source. **Where it says "no", the terms are as the two services name them, and nobody read the files.**

| Module | Version | deps.dev | ClearlyDefined | Read |
|---|---|---|---|---|
| `cloud.google.com/go` | `v0.123.0` | Apache-2.0; BSD-3-Clause | Apache-2.0 | no |
| `github.com/OneOfOne/xxhash` | `v1.2.8` | Apache-2.0 | Apache-2.0 AND ImageMagick | yes |
| `github.com/andybalholm/brotli` | `v1.2.8` | MIT; BSD-3-Clause | no data | no |
| `github.com/apparentlymart/go-textseg/v15` | `v15.0.0` | MIT; Apache-2.0; Unicode-DFS-2016 | MIT | no |
| `github.com/aws/aws-sdk-go-v2` | `v1.48.0` | Apache-2.0; BSD-3-Clause | no data | no |
| `github.com/aws/smithy-go` | `v1.28.9` | Apache-2.0; BSD-3-Clause | no data | no |
| `github.com/cyphar/filepath-securejoin` | `v0.7.0` | BSD-3-Clause; MPL-2.0 | BSD-3-Clause AND MPL-2.0 | no |
| `github.com/docker/cli` | `v29.10.1+incompatible` | Apache-2.0; BSD-3-Clause | no data | no |
| `github.com/emirpasic/gods` | `v1.18.1` | BSD-2-Clause; ISC | BSD-2-Clause AND ISC | no |
| `github.com/fatih/color` | `v1.19.0` | MIT | unknown-license-reference AND MIT | yes |
| `github.com/go-jose/go-jose/v4` | `v4.1.7` | Apache-2.0; BSD-3-Clause | no data | no |
| `github.com/google/pprof` | `v0.0.0-20261016150608-1facf8f91b50` | Apache-2.0; BSD-3-Clause | no data | no |
| `github.com/klauspost/compress` | `v1.20.5` | BSD-3-Clause; Apache-2.0; MIT | no data | no |
| `github.com/mikelolasagasti/xz` | `v1.0.1` | 0BSD | 0BSD AND public-domain | no |
| `github.com/minio/minlz` | `v1.0.1` | Apache-2.0; MIT; BSD-3-Clause | Apache-2.0 | no |
| `github.com/opencontainers/go-digest` | `v1.0.0` | Apache-2.0; CC-BY-SA-4.0 | Apache-2.0 AND CC-BY-SA-4.0 | no |
| `github.com/opencontainers/image-spec` | `v1.1.1` | Apache-2.0 | Apache-2.0 AND dco-1.1 AND MIT | no |
| `github.com/opencontainers/runtime-spec` | `v1.3.0` | Apache-2.0 | Apache-2.0 AND dco-1.1 | no |
| `github.com/pelletier/go-toml` | `v1.9.5` | MIT; Apache-2.0 | Apache-2.0 AND MIT | no |
| `github.com/sorairolake/lzip-go` | `v0.3.8` | Apache-2.0; MIT | Apache-2.0 AND CC-BY-4.0 AND MIT | no |
| `github.com/spdx/tools-golang` | `v0.6.0-rc4` | Apache-2.0; GPL-2.0; CC-BY-4.0 | no data | yes |
| `github.com/vbatts/go-mtree` | `v0.7.0` | BSD-3-Clause; Apache-2.0 | BSD-3-Clause | no |
| `github.com/xi2/xz` | `v0.0.0-20171230120015-48954b6210f8` | **none** | public-domain-disclaimer | yes |
| `go.opentelemetry.io/contrib/detectors/gcp` | `v1.45.0` | Apache-2.0; BSD-3-Clause | no data | no |
| `go.opentelemetry.io/contrib/instrumentation/google.golang.org/grpc/otelgrpc` | `v0.72.0` | Apache-2.0; BSD-3-Clause | no data | no |
| `go.opentelemetry.io/contrib/instrumentation/net/http/otelhttp` | `v0.72.0` | Apache-2.0; BSD-3-Clause | no data | no |
| `go.opentelemetry.io/otel` | `v1.47.0` | Apache-2.0; BSD-3-Clause | no data | no |
| `go.opentelemetry.io/otel/log` | `v1.47.0` | Apache-2.0; BSD-3-Clause | no data | no |
| `go.opentelemetry.io/otel/metric` | `v1.47.0` | Apache-2.0; BSD-3-Clause | no data | no |
| `go.opentelemetry.io/otel/sdk` | `v1.47.0` | Apache-2.0; BSD-3-Clause | no data | no |
| `go.opentelemetry.io/otel/sdk/metric` | `v1.47.0` | Apache-2.0; BSD-3-Clause | no data | no |
| `go.opentelemetry.io/otel/trace` | `v1.47.0` | Apache-2.0; BSD-3-Clause | no data | no |
| `go.yaml.in/yaml/v3` | `v3.0.6` | MIT; Apache-2.0 | no data | no |
| `golang.org/x/exp` | `v0.0.0-20260410095643-746e56fc9e2f` | BSD-3-Clause | BSD-3-Clause AND google-patent-license-golang | no |
| `golang.org/x/time` | `v0.16.0` | BSD-3-Clause | BSD-3-Clause AND google-patent-license-golang | no |
| `golang.org/x/xerrors` | `v0.0.0-20231012003039-104605ab7028` | BSD-3-Clause | BSD-3-Clause AND google-patent-license-golang | no |
| `google.golang.org/protobuf` | `v1.36.12` | BSD-3-Clause | BSD-3-Clause AND google-patent-license-golang | no |
| `howett.net/plist` | `v1.0.1` | BSD-2-Clause-Views; BSD-3-Clause | BSD-2-Clause-Views AND BSD-3-Clause | no |

By kind:

- **28 with more than one license.** For 18 of them ClearlyDefined has no data. For five it names the same licenses. For four it names fewer: `cloud.google.com/go`,
  `go-textseg`, `minlz` and `go-mtree`. For `lzip-go` it names one more, CC-BY-4.0.
- **9 with a name that begins with `LicenseRef`**: the patent text of Google for four, a text on the origin of contributions for two, a statement of
  public domain for two, and an unknown reference for one.
- **1 with no license at deps.dev**: `xi2/xz`. It is also one of the nine.
- **1 with ImageMagick** at ClearlyDefined: `xxhash`.

Licenses in these rows that the list of `AGENTS.md` does not have, next to the patent text: GPL-2.0 (one of three names for `tools-golang`), CC-BY-SA-4.0
(`go-digest`), ImageMagick (`xxhash`), and the public domain. The list has Unicode-DFS-2016 (`go-textseg`) for a part inside a compiled file only. It has "BSD", and
whether that word covers BSD-2-Clause-Views (`plist`) is not said there. For a part inside a tool the list does not apply.

The saved answers of ClearlyDefined name a file for most of these findings:

| Module | File | What ClearlyDefined names there |
|---|---|---|
| `golang.org/x/exp`, `golang.org/x/time`, `google.golang.org/protobuf` | `PATENTS` | the patent text of Google |
| `golang.org/x/xerrors` | `PATENTS` | "NOASSERTION": it could not name the text. Its answer for the whole module has the patent text |
| `image-spec`, `runtime-spec` | `README.md` | the text on contributions, next to Apache-2.0 |
| `go-digest` | `LICENSE.docs`, and `README.md` | CC-BY-SA-4.0. By the name of the file it is for the documentation. That is an inference |
| `lzip-go` | `README.md` and other files of text; a page of its manual; `testdata/test.txt` | CC-BY-4.0; also CPAL-1.0; GPL-2.0 |
| `mikelolasagasti/xz` | seven files `dec_*.go` and `reader.go`, tests and the readme | public domain, next to 0BSD for the module |
| `plist` | `LICENSE` | BSD-2-Clause-Views, BSD-3-Clause, and something that it could not name |

### The four modules that `researcher` read

By the read of `researcher`, on 2026-12-30, through a web tool that gives extracts. "Inference" is its own mark.

| Module | What it found | Links |
|---|---|---|
| `xi2/xz` | The authors say that all files "have been put into the public domain". The heads of seven source files say so too. It is a translation of XZ Embedded, whose page says that the older versions are in the public domain. The test data come from XZ Utils and are less clear; they are not in the program (inference) | [LICENSE](https://github.com/xi2/xz/blob/48954b6210f8/LICENSE), [XZ Embedded](https://tukaani.org/xz/embedded.html) |
| `spdx/tools-golang` | A choice: the source code is under Apache-2.0 or GPL-2.0-or-later, "at your option". CC-BY-4.0 is for the documentation. One source file was opened, and its head says the same | [LICENSE.code](https://raw.githubusercontent.com/spdx/tools-golang/v0.6.0-rc4/LICENSE.code), [README](https://raw.githubusercontent.com/spdx/tools-golang/v0.6.0-rc4/README.md) |
| `OneOfOne/xxhash` | Apache-2.0. No file read names ImageMagick; ClearlyDefined took it from the file `LICENSE`, and `researcher` takes it for a false match, because the two texts are close (inference). The Blue Oak Council rates ImageMagick "Silver". **In `xxhash.go`, the words "borrowed from cespare" stand above the function `round64`**, with no license named. `cespare/xxhash` is under MIT today | [LICENSE](https://raw.githubusercontent.com/OneOfOne/xxhash/v1.2.8/LICENSE), [xxhash.go](https://raw.githubusercontent.com/OneOfOne/xxhash/v1.2.8/xxhash.go), [cespare](https://raw.githubusercontent.com/cespare/xxhash/master/LICENSE.txt), [Blue Oak](https://blueoakcouncil.org/list) |
| `fatih/color` | MIT. The unknown reference is on `README.md` only, which says "see `LICENSE.md`" (inference) | [LICENSE.md](https://raw.githubusercontent.com/fatih/color/v1.19.0/LICENSE.md) |

### The patent text of Google

ScanCode Toolkit has the text under the key `google-patent-license-golang`, in the category "Patent License". `implementer` read it there. The files `PATENTS` of the
four modules were not opened by anyone. That they hold this text is the word of ClearlyDefined.

What the text says, in plain words: Google gives everyone the right to use, change and pass on this implementation of Go under the patents of Google, free of charge
and with no end. It does not cover patents that are touched only because somebody changed the code. The right ends for a user who starts a patent suit about this
implementation of Go.

- The code of the four modules is under BSD-3-Clause, by both services. The patent text adds rights and has conditions.
- It names no group of users and no purpose. `researcher` found no rating for the patent text of Google that comes with `libvpx`, which is a text of the same kind and
  title. For this one nobody looked.
- **Why it is counted as "asked first".** In `what_the_packages_of_the_checks_and_the_browser_hold.md`, "Asked first" has a row for `libvpx` in the browser: "A
  patent grant of Google that ends when the taker sues". `researcher` read such texts as an agreement of a company. Point 39 of `docs/status.md`
  counts the seven parts with a patent text among those for which `AGENTS.md` asks for the owner's answer. The same kind of text gets the same case here.
- One thing is different. Those tools were in use before the text was found, and an exception of the owner covers them until step 5. Syft has not run yet.
- **There may be more modules with it.** deps.dev does not name the text for the four, so its silence says nothing about others. ClearlyDefined has no data for eight more
  modules of `golang.org/x`: `crypto`, `mod`, `net`, `sync`, `sys`, `term`, `text` and `tools`. For `golang.org/x/oauth2` it has data and names BSD-3-Clause only.
  The list of parts names only BSD-3-Clause for the standard library. Whether these have a file `PATENTS` is unverified.

### What else the answers name, file by file

A module can be plain and still hold a file under other terms. The saved answers of ClearlyDefined name a license for 4,912 files of 155 modules. These are the files in
**plain** modules with a license that the list of `AGENTS.md` does not have, or with a name that needs a look. `licensecheck` is left out: its files are texts of licenses.
**Nobody opened these files.** Files of tests, readmes and scripts are not compiled into a program of Go. That is an inference from their names.

| Module | File | What ClearlyDefined names there |
|---|---|---|
| `github.com/piprate/json-gold` | 17 files in `ld/testdata/` | licenses of the W3C, one of them for its test suite |
| `github.com/saintfish/chardet` | `LICENSE` and `icu-license.html`; two files in `testdata/` | ICU, next to MIT; CC-BY-3.0 or CC-BY-4.0 |
| `github.com/dsnet/compress` | `bzip2/prefix.go` | bzip2-1.0.6, next to BSD-3-Clause |
| `github.com/diskfs/go-diskfs` | two programs in `testdata/tools/` | GPL-2.0-or-later |
| `github.com/anchore/go-lzo` | `DEVELOPING.md`; `CONTRIBUTING.md` | GPL; the text on contributions |
| `github.com/therootcompany/xz` | seven source files, tests and the readme | "NOASSERTION". The module is under CC0-1.0 by both services. The files have the names of those in `xi2/xz` |
| `github.com/rivo/uniseg` | twelve files with tables and tests, such as `wordproperties.go` | "NOASSERTION" |
| `github.com/go-restruct/restruct` | `expr.go` | "NOASSERTION" |
| `dario.cat/mergo` | `mergo_test.go` | the JSON license, in a test |
| `github.com/nix-community/go-nix` | `test/testdata/big.narinfo` | two license names in a file of data. By the kind of file it looks like a false alarm. That is an inference |
| `github.com/envoyproxy/protoc-gen-validate` | `Makefile`; `python/setup.cfg` | Python-2.0; an unknown reference |
| ten modules | `CONTRIBUTING.md` and files such as `DCO` | agreements and texts on contributions, or "NOASSERTION" |

The ten: `cloud.google.com/go`, which is one of the 38, `nvdtools`, `go-cmp`, `go-containerregistry`, `enterprise-certificate-proxy`, `levenshtein`, `go-rpmutils`, `distribution/reference`, `go-units` and
`google/uuid`. Ten more files, all readmes, examples and tests, have "NOASSERTION". Two settings files `.bouncer.yaml` name OpenSSL. The list is made again with `files_with_licenses.sh`, below.

**Two of these texts may limit the use**: the JSON license, which asks for use "for Good, not Evil" (own knowledge, unverified), and the license of the W3C for a test suite,
which nobody read here. Both stand on files of tests only. So they are not counted as parts of the program. That rests on the inference above.

For the 116 modules with no data at ClearlyDefined there is no such list. For these the one line of deps.dev is all that is known, and it shows no file.

### What follows by the rule for a part inside a tool

The rule in `AGENTS.md` has three kinds of parts that are not under a license of the list. This is a record, and no judgment beyond the rule.

| Kind | Parts |
|---|---|
| Terms that limit who may use a part or for what, or that are no free or open-source license: **the owner is asked first** | The patent text of Google in four modules, for the reason above |
| No license named, or not clear which terms hold: **the owner is told** | The six points under "To tell, no question" |
| A free or open-source license that the list does not have: recorded | `xi2/xz`: public domain, by a clear statement of its authors. `go-digest`: CC-BY-SA-4.0, which `AGENTS.md` counts as free for a text. ImageMagick for `xxhash`, if it is no false match. GPL-2.0-or-later for `tools-golang` as one side of a choice |

## Not done

Nothing below has been started. No small trial, no script for the sandbox and no list of the readers was made either.

- How Syft runs in the sandbox, and what shows that it makes no connection.
- The image: the packages of Debian against `dpkg-query -W`, with `libcrypt1` and `perl-base`; the packages of Python; other packages.
- The compiled files: the two packages of npm, the browser, `ffmpeg` and the wheels.
- The list of what is left unseen.

So the sections "What part C adds" of the notes of part A and part B still hold: Syft has not run.

## For the owner

### Asked first

| Part | The fact that decides it |
|---|---|
| Syft 1.58.0: `golang.org/x/exp`, `golang.org/x/time`, `golang.org/x/xerrors` and `google.golang.org/protobuf` | A patent text of Google next to BSD-3-Clause. It gives rights free of charge, and it ends when the user starts a patent suit about the code. More modules of `golang.org/x` may have it |

### To tell, no question

| Part | The fact that decides it |
|---|---|
| `github.com/OneOfOne/xxhash` | One function says "borrowed from cespare" and names no license. `cespare/xxhash` is under MIT today |
| 27 of the 28 modules with more than one license at deps.dev | The answer does not say whether it is a choice or all of them hold. For `tools-golang` it was read: a choice. Each license that is named is a free one, by the list or by the table above; for BSD-2-Clause-Views nobody looked up a rating |
| `github.com/mikelolasagasti/xz` and `github.com/therootcompany/xz` | One license for the module, and other words in the heads of the source files, by ClearlyDefined |
| `image-spec` and `runtime-spec` | Their readme holds a text on contributions, the Developer Certificate of Origin. It says of itself that it may be copied and not changed. It is about those who give code to the project, and not about the user |
| The files of the table "What else the answers name" | Other terms, or terms that the service could not name. Most are tests and readmes. Two texts on tests may limit the use |
| Data that the program may hold besides modules | No file of the tool names any |

## For the list of step 5

The patent text of Google in the modules of Go inside Syft, next to the seven patent texts of step 2.

## Who read what

- **Read by a tool.** ScanCode Toolkit read the three files of text of the archive. `grep` took the modules out of the program, and `strings` its text. `jq` read the list of parts and the
  546 saved answers. The two services had read the files of the modules before, with their own tools.
- **Read by `implementer` itself.** The lines of `README.md` on licenses. The texts of the patent license and of the Developer Certificate of Origin, in the data of ScanCode Toolkit. The rows of the 38
  modules. The list of files with licenses, but for those of `licensecheck`. `implementer` is an agent.
- **Read by `researcher`.** Four modules at their sources, in part, and the pages on the seven ways.
- **Not read by anyone.** The files of the other 269 modules. The files `PATENTS`. The code of the program.

## The small files of this read

The main agent wrote the first three scripts, in `Y/scripts/`. Its second run of the first and the third on 2026-12-30 gave the same four files, and `cmp` of `implementer` saw it too.
`lookup.sh` was not run again.

```sh
zsh Y/scripts/make_addresses.sh Y/lists/dep_from_program.tsv > Y/lists/lookup_addresses.tsv
zsh Y/scripts/lookup.sh Y/lists/lookup_addresses.tsv Y/lookups/depsdev Y/lookups/clearlydefined Y/lookups/status.tsv
zsh Y/scripts/make_license_lists.sh Y/lookups Y/lookups
zsh Y/part_c/not_plain.sh Y/lookups/joined.tsv > Y/part_c/not_plain.tsv
zsh Y/part_c/rows.sh Y/part_c/not_plain.tsv > Y/part_c/rows.md
zsh Y/part_c/files_with_licenses.sh Y/lookups/clearlydefined > Y/part_c/cd_files.tsv
cut -f4 Y/lookups/depsdev_licenses.tsv | sort | uniq -c | sort -rn
cut -f2 Y/lookups/clearlydefined_licenses.tsv | sort | uniq -c | sort -rn
cut -f4,5 Y/lookups/status.tsv | sort | uniq -c
```

The whole table of the 273 modules is `Y/lookups/joined.tsv`: the number, the module, the version, the licenses at deps.dev, those at ClearlyDefined, its score and its tools. **A restart of the
computer clears it.** The scripts make it again, with new requests to the two services.

`make_addresses.sh`:

```sh
#!/bin/zsh
# Writes, for each module version of a list, the address to ask at deps.dev and at ClearlyDefined.
# Use: make_addresses.sh <list with two columns: module, version>  >  <addresses.tsv>
# ClearlyDefined splits a module into a namespace and a name at the last "/".
set -eu
jq -Rr 'split("\t") | . as [$m,$v] | ($m | split("/")) as $p
  | [ $m, $v,
      "https://api.deps.dev/v3/systems/go/packages/\($m|@uri)/versions/\($v|@uri)",
      "https://api.clearlydefined.io/definitions/go/golang/\($p[0:-1]|join("/")|@uri)/\($p[-1]|@uri)/\($v|@uri)" ]
  | @tsv' "$1"
```

`lookup.sh`:

```sh
#!/bin/zsh
# Asks two public services for the license of each module version of a list.
# Use: lookup.sh <addresses.tsv> <folder for deps.dev> <folder for ClearlyDefined> <status log>
# The list has four columns: module, version, address at deps.dev, address at ClearlyDefined.
set -u
list=$1; dd=$2; cd_=$3; log=$4
n=0
: > "$log"
while IFS=$'\t' read -r module version a1 a2; do
  n=$((n+1)); id=$(printf '%03d' $n)
  # ClearlyDefined writes "-" for a module with no namespace.
  a2=${a2/\/golang\/\//\/golang\/-\/}
  c1=$(curl -sS -m 30 --retry 2 -o "$dd/$id.json" -w '%{http_code}' "$a1")
  c2=$(curl -sS -m 60 --retry 2 -o "$cd_/$id.json" -w '%{http_code}' "$a2")
  printf '%s\t%s\t%s\t%s\t%s\n' "$id" "$module" "$version" "$c1" "$c2" >> "$log"
  sleep 0.2
done < "$list"
echo "finished: $n" >> "$log"
```

`make_license_lists.sh`:

```sh
#!/bin/zsh
# Takes the licenses out of the saved answers of the two services, and puts them side by side.
# Use: make_license_lists.sh <folder with depsdev/ and clearlydefined/> <folder for the three lists>
# An answer of ClearlyDefined that is no JSON is the text "not found" of the service.
set -u
in=$1; out=$2
for f in $in/depsdev/*.json; do id=${f:t:r}
  jq -r --arg id "$id" '[$id, .versionKey.name, .versionKey.version, (.licenses // [] | join(" | "))] | @tsv' $f 2>/dev/null || echo "$id	PARSE-ERROR"
done > $out/depsdev_licenses.tsv
for f in $in/clearlydefined/*.json; do id=${f:t:r}
  jq -r --arg id "$id" '[$id, (.licensed.declared // "(no data)"), (.licensed.score.total // "" | tostring), ([.described.tools[]?] | join(","))] | @tsv' $f 2>/dev/null || echo "$id	(not found)		"
done > $out/clearlydefined_licenses.tsv
join -t$'\t' -j1 <(sort $out/depsdev_licenses.tsv) <(sort $out/clearlydefined_licenses.tsv) > $out/joined.tsv
```

`not_plain.sh`:

```sh
#!/bin/zsh
# not_plain.sh <joined.tsv>: the modules that are not plain. Columns: number, module, version, deps.dev, ClearlyDefined, its score.
# Plain: deps.dev names one license, and ClearlyDefined names the same one or has no data.
# Every license that deps.dev names alone is in the list of AGENTS.md: see the counts.
set -eu
jq -Rr 'split("\t") | select((.[3]=="") or (.[3]|contains("|")) or ((.[4]!="(no data)") and (.[4]!=.[3]))) | .[0:6] | @tsv' "$1"
```

`rows.sh`:

```sh
#!/bin/zsh
# rows.sh <not_plain.tsv>: the rows of the table in the note. researcher read four modules at their sources.
set -eu
jq -Rr 'split("\t") | .[1] as $m
  | (["github.com/xi2/xz","github.com/spdx/tools-golang","github.com/OneOfOne/xxhash","github.com/fatih/color"] | index($m)) as $read
  | "| `\($m)` | `\(.[2])` | \(if .[3]=="" then "**none**" else (.[3]|gsub(" \\| ";"; ")) end) | \(.[4]|gsub("[()]";"")|gsub("LicenseRef-scancode-";"")) | \(if $read != null then "yes" else "no" end) |"' "$1"
```

`files_with_licenses.sh`:

```sh
#!/bin/zsh
# files_with_licenses.sh <folder clearlydefined/>: one line for each file of a module for which ClearlyDefined names a license.
# Columns: number, license, path. An answer that is no JSON is the text "not found" of the service.
set -u
for f in $1/*.json; do
  jq -r --arg id "${f:t:r}" '.files[]? | select(.license != null) | [$id, .license, .path] | @tsv' $f 2>/dev/null
done
```

The texts of the licenses, from the installed data of ScanCode Toolkit:

```sh
env -i HOME=T/home PATH=/usr/bin:/bin TMPDIR=T/tmp SCANCODE_CACHE=T/cache SCANCODE_TEMP=T/tmp SCANCODE_TMP=T/tmp LANG=en_US.UTF-8 PYTHONDONTWRITEBYTECODE=1 \
  sandbox-exec -f T/scripts/no_network.sb T/env/bin/python -I Y/part_c/license_texts.py google-patent-license-golang dco-1.1 imagemagick bsd-2-clause-views > T/results/syft_license_texts.txt
```

```python
"""Prints what the installed data of ScanCode Toolkit says of each license key that is named: the category, the SPDX name and the text."""
import sys

from licensedcode.cache import get_licenses_db

licenses = get_licenses_db()
for key in sys.argv[1:]:
    license = licenses[key]
    print("=====", key, "|", license.category, "|", license.spdx_license_key, "|", license.name)
    print(license.text)
```

## New files in the scratch folders

- In `T`: `inputs/syft_text_files/` with three files, `results/syft_text_files.json` and `.log`, `results/syft_license_texts.txt`, and one more line in `results/times.log`. No script of `T` was changed.
- In `Y/part_c/`: the scripts `not_plain.sh`, `rows.sh`, `files_with_licenses.sh` and `license_texts.py`, and the lists that they and the commands above write.
