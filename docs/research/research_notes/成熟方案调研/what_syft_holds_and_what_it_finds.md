# What Syft holds and what it finds

Step 4 of task 9, part C. Date: 2026-12-30. The plan is in `docs/tasks.md`.

The note has two halves. The first is the record of what is inside Syft itself. `AGENTS.md` asks that the parts inside a
tool are read and recorded before its first run. The second half is what Syft found.

`implementer` did this work with tools, on files that the main agent had fetched. `researcher` read four modules at
their sources, compared the ways to find a license, and read the patent text of Google at its sources. Nobody judged
what follows from a license.

## Result in short

- Syft 1.58.0 is under Apache-2.0, by its file `LICENSE`. That is in the list of `AGENTS.md`.
- The program is made of 273 modules of Go, of Syft itself and of the standard library of Go. The program and the list
  of parts of the maker name the same ones.
- The files of the tool name a license for the standard library only. So two public services were asked, with the
  owner's yes. deps.dev names a license for 272 of the 273, and ClearlyDefined had data for 157.
- 235 modules are plain: deps.dev names one license, it is in the list, and ClearlyDefined names the same one or
  has no data. For 137 of them both services name the same license. **The other 98 rest on deps.dev alone.** 38 modules are not plain. An agent read four of these 38 at their sources, and in four more
  the file `PATENTS`, and for two of these, `xerrors` and `protobuf`, the file `LICENSE` too. For all others the terms are as the services name them, and nobody read their license files, but for the file `PATENTS` of eight plain modules.
- **Asked first, and answered: a patent text of Google** in the standard library of Go and in 12 modules, next to BSD-3-Clause. It gives
  the use of patents free of charge and for good. It names no group of users and no purpose. It ends only for one who starts a patent suit about
  this implementation of Go. **The owner agreed on 2026-12-30 that Syft runs in the sandbox.** The text goes into the list of step 5.
- No other part of the program is known to limit who may use it or for what. Some files of tests in the source of the modules may have such terms.
  They are not in the program, by inference.
- To tell, with no question: six points, such as a line "borrowed from cespare" in `xxhash`. See "For the owner".
- **Syft ran for the first time after this record was written, only in the sandbox that refuses every connection.** No run said that it could not reach a server.
- **What had to stay unread stayed unread.** Syft met 8,303 of the 8,398 files of the image. The 95 that it did not meet are the 82 files of the runtime of the SDK and the 13
  compiled files of the ODBC driver of Microsoft, and no other.
- **The packages of Debian: the same 103 as `dpkg-query -W`,** with the same versions and architectures. No difference.
- **The licenses of Debian from Syft are not usable as a record.** The report of the first word holds in 1.58.0: of 390 lines `License:` with more than one word, in 33 packages, only the first word is kept.
  For 18 packages, `libcrypt1` among them, Syft names no license and gives only a hash of the file.
- The packages of Python: the same 41 and `pip`. Next to them Syft names Python 3.13.18 itself and six small programs for Windows in `pip`.
- **No compiled file that Syft read holds a list of its parts.** This covers the two files `.node` of npm, the five wheels with Rust, the browser, `ffmpeg` and the image. A made-up file with such a list was found, so the reader works.
- **Left unseen: the inside of 826 compiled files of the image and of 389 of the checks,** and the folder of the runtime.

## The programs

| Program | Version | What for |
|---|---|---|
| Syft, for macOS on ARM | 1.58.0, commit `0849d9ac0695f61ecbfa508ae7371db90d35ddea`, built 2026-12-16 with go1.27.5, by `syft version` | the packages of the image, and the lists of parts inside compiled files |
| ScanCode Toolkit (`scancode-toolkit-mini`) | 33.0.0 | the three files of text of the archive, and the texts of four licenses from its own data |
| `jq`, of macOS | 1.7.1 | the list of parts, and the answers of the two services |
| `debian-inspector`, which came with ScanCode Toolkit. Apache-2.0, BSD-3-Clause and MIT, by `scancode_trial.md` | 31.1.1 | the names of the licenses in the copyright files of Debian |
| `curl`, of macOS | 8.7.1 | the downloads and the requests, by the main agent |
| `shasum`, `tar`, `file`, `strings`, `grep`, `awk`, `cut`, `sort`, `comm`, `cmp`, `join` | as macOS 15.7.8 has them | |

In this note `W` is the folder of the repository, `Y` the scratch folder of Syft, `T` the folder of the trial of ScanCode
Toolkit, `A` and `B` the scratch folders of part A and part B, and `I` the unpacked image. `L` is `Y/part_c/second_half`. A restart of the computer clears all but `W`.

- `Y`: `/private/tmp/claude-501/s/676557744641/scratchpad/syft`
- `T`: `/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial`
- `A`: `/private/tmp/claude-501/s/676557744641/scratchpad/task9_step4`
- `B`: `/private/tmp/claude-501/s/676557744641/scratchpad/task9_step4_b`
- `I`: `A/volume/amd64-task9-f4e2631`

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
mkdir -p T/inputs/syft_text_files && cp Y/unpacked/LICENSE Y/unpacked/README.md Y/unpacked/CHANGELOG.md T/inputs/syft_text_files/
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

Of the 157 modules with data, 137 have the same license in both answers. These are 137 of the 235 plain modules. The other 98 plain modules have no data at ClearlyDefined, so they rest on deps.dev alone:

```sh
jq -Rr 'split("\t") | select((.[3]=="") or (.[3]|contains("|")) or ((.[4]!="(no data)") and (.[4]!=.[3])) | not) | if .[4]=="(no data)" then "deps.dev alone" else "the same in both" end' Y/lookups/joined.tsv | sort | uniq -c
```

### The 38 modules that are not plain

**An answer of deps.dev with more than one license does not say whether it is a choice or all of them hold.** The names are written here with a
semicolon between them. For ClearlyDefined, "AND" is its own word, and `LicenseRef-scancode-` is left out of four names: `google-patent-license-golang`,
`dco-1.1`, `unknown-license-reference`, and the two on the public domain.

"Read" says whether an agent read the module at its source. **Where it says "no", the terms are as the two services name them, and nobody read the files.**
A name of a file in this column means that only this file was read. These four cells were written by hand, after the script had made the rows.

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
| `golang.org/x/exp` | `v0.0.0-20260410095643-746e56fc9e2f` | BSD-3-Clause | BSD-3-Clause AND google-patent-license-golang | `PATENTS` |
| `golang.org/x/time` | `v0.16.0` | BSD-3-Clause | BSD-3-Clause AND google-patent-license-golang | `PATENTS` |
| `golang.org/x/xerrors` | `v0.0.0-20231012003039-104605ab7028` | BSD-3-Clause | BSD-3-Clause AND google-patent-license-golang | `PATENTS`, `LICENSE` |
| `google.golang.org/protobuf` | `v1.36.12` | BSD-3-Clause | BSD-3-Clause AND google-patent-license-golang | `PATENTS`, `LICENSE` |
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
| `go-textseg` | `LICENSE` | Apache-2.0, MIT, and "NOASSERTION": something that it could not name. deps.dev names Unicode-DFS-2016 for the module |
| `filepath-securejoin` | `pathrs-lite/internal/gocompat/README.md` | an unknown reference to a license |

### The four modules that `researcher` read

By the read of `researcher`, on 2026-12-30, through a web tool that gives extracts. "Inference" is its own mark.

| Module | What it found | Links |
|---|---|---|
| `xi2/xz` | The authors say that all files "have been put into the public domain". The heads of seven source files say so too. It is a translation of XZ Embedded, whose page says that the older versions are in the public domain. The test data come from XZ Utils and are less clear; they are not in the program (inference) | [LICENSE](https://github.com/xi2/xz/blob/48954b6210f8/LICENSE), [XZ Embedded](https://tukaani.org/xz/embedded.html) |
| `spdx/tools-golang` | A choice: the source code is under Apache-2.0 or GPL-2.0-or-later, "at your option". CC-BY-4.0 is for the documentation. One source file was opened, and its head says the same | [LICENSE.code](https://raw.githubusercontent.com/spdx/tools-golang/v0.6.0-rc4/LICENSE.code), [README](https://raw.githubusercontent.com/spdx/tools-golang/v0.6.0-rc4/README.md) |
| `OneOfOne/xxhash` | Apache-2.0. No file read names ImageMagick; ClearlyDefined took it from the file `LICENSE`, and `researcher` takes it for a false match, because the two texts are close (inference). The Blue Oak Council rates ImageMagick "Silver". **In `xxhash.go`, the words "borrowed from cespare" stand above the function `round64`**, with no license named. `cespare/xxhash` is under MIT today | [LICENSE](https://raw.githubusercontent.com/OneOfOne/xxhash/v1.2.8/LICENSE), [xxhash.go](https://raw.githubusercontent.com/OneOfOne/xxhash/v1.2.8/xxhash.go), [cespare](https://raw.githubusercontent.com/cespare/xxhash/master/LICENSE.txt), [Blue Oak](https://blueoakcouncil.org/list) |
| `fatih/color` | MIT. The unknown reference is on `README.md` only, which says "see `LICENSE.md`" (inference) | [LICENSE.md](https://raw.githubusercontent.com/fatih/color/v1.19.0/LICENSE.md) |

### The patent text of Google

**What was known before the question.** ClearlyDefined names the text for four modules: `golang.org/x/exp`, `golang.org/x/time`, `golang.org/x/xerrors` and
`google.golang.org/protobuf`. ScanCode Toolkit has the text under the key `google-patent-license-golang`, in the category "Patent License". `implementer` read it there.

**What `researcher` read at the sources, on 2026-12-30.** This is its read, and `implementer` opened none of the pages. Each page came through a web tool with a small model in between. For some files
it gave the exact text, and for others a summary. "Inference" is the mark of `researcher`.

A file `PATENTS` is at the root of 13 of the 15 things that it looked at. All 13 are the same file, byte for byte: the lists of the files at GitHub give the same hash
`733099041f84fa1e58611ab2e11af51c1f26d1d2`, and 1,303 bytes. **So the standard library and 12 modules have it, and not only the four.** The versions are those that are in Syft.

| Module | Version read | `PATENTS` at the root | Text seen as | Links |
|---|---|---|---|---|
| Go standard library | `go1.27.5` | yes | read in full | [tree](https://api.github.com/repos/golang/go/git/trees/go1.27.5), [file](https://go.googlesource.com/go/+/refs/tags/go1.27.5/PATENTS) |
| `golang.org/x/exp` | commit `746e56fc9e2f` | yes | read in full | [tree](https://api.github.com/repos/golang/exp/git/trees/746e56fc9e2f), [file](https://github.com/golang/exp/blob/746e56fc9e2f/PATENTS) |
| `golang.org/x/time` | `v0.16.0` | yes | read in full | [tree](https://api.github.com/repos/golang/time/git/trees/v0.16.0), [file](https://github.com/golang/time/blob/v0.16.0/PATENTS) |
| `golang.org/x/xerrors` | commit `104605ab7028` | yes | read in full, but for the title line, which the web tool left out | [tree](https://api.github.com/repos/golang/xerrors/git/trees/104605ab7028), [file](https://go.googlesource.com/xerrors/+/104605ab7028/PATENTS) |
| `google.golang.org/protobuf` | `v1.36.12` | yes | read in full | [tree](https://api.github.com/repos/protocolbuffers/protobuf-go/git/trees/v1.36.12), [file](https://github.com/protocolbuffers/protobuf-go/blob/v1.36.12/PATENTS) |
| `golang.org/x/crypto` | `v0.59.0` | yes | read in full | [tree](https://api.github.com/repos/golang/crypto/git/trees/v0.59.0), [file](https://go.googlesource.com/crypto/+/refs/tags/v0.59.0/PATENTS) |
| `golang.org/x/mod` | `v0.43.0` | yes | read in full | [tree](https://api.github.com/repos/golang/mod/git/trees/v0.43.0), [file](https://raw.githubusercontent.com/golang/mod/v0.43.0/PATENTS) |
| `golang.org/x/net` | `v0.63.0` | yes | read in full | [tree](https://api.github.com/repos/golang/net/git/trees/v0.63.0), [file](https://github.com/golang/net/blob/v0.63.0/PATENTS) |
| `golang.org/x/sync` | `v0.25.0` | yes | summary only; the hash is the same | [tree](https://api.github.com/repos/golang/sync/git/trees/v0.25.0), [file](https://github.com/golang/sync/blob/v0.25.0/PATENTS) |
| `golang.org/x/sys` | `v0.50.0` | yes | read in full | [tree](https://api.github.com/repos/golang/sys/git/trees/v0.50.0), [file](https://github.com/golang/sys/blob/v0.50.0/PATENTS) |
| `golang.org/x/term` | `v0.48.0` | yes | summary only; the hash is the same | [tree](https://api.github.com/repos/golang/term/git/trees/v0.48.0), [file](https://github.com/golang/term/blob/v0.48.0/PATENTS) |
| `golang.org/x/text` | `v0.44.0` | yes | read in full | [tree](https://api.github.com/repos/golang/text/git/trees/v0.44.0), [file](https://raw.githubusercontent.com/golang/text/v0.44.0/PATENTS) |
| `golang.org/x/tools` | `v0.53.0` | yes | read in full | [tree](https://api.github.com/repos/golang/tools/git/trees/v0.53.0), [file](https://github.com/golang/tools/blob/v0.53.0/PATENTS) |
| `golang.org/x/oauth2` | `v0.37.0` | **no** | `LICENSE` only | [tree](https://api.github.com/repos/golang/oauth2/git/trees/v0.37.0) |
| `google.golang.org/api` | `v0.299.0` | **no** | `LICENSE` only | [tree](https://api.github.com/repos/googleapis/google-api-go-client/git/trees/v0.299.0) |

The same text is at [go.dev/PATENTS](https://go.dev/PATENTS). Every link of this section was opened on 2026-12-30.

What the text says, and the words that decide it, from the [file at go1.27.5](https://go.googlesource.com/go/+/refs/tags/go1.27.5/PATENTS):

- **Who gets what.** Google gives "You" a patent license to make, use, sell, change and pass on the contents of this implementation of Go. It is "no-charge, royalty-free" and
  "perpetual, worldwide, non-exclusive". The file does not define "You".
- **What it covers.** Only patent claims that Google can license and that this implementation necessarily infringes. A claim that is infringed only because somebody changed the code is not
  covered. "This implementation" means "the copyrightable works distributed by Google as part of the Go project". The file does not say whether protobuf-go, which is in another
  organization at GitHub, is a part of that project (inference).
- **Limits on users or on purposes.** None was found. The limits are on which patent claims are covered.
- **When it ends.** For one who starts, orders or agrees to a patent suit that says that this implementation of Go infringes a patent, "as of the date such litigation is filed". Others keep
  their rights (inference). Only "any patent rights granted to you under this License" end. So the license of the code, BSD-3-Clause, does not end by it (inference from both files). "this License" is not
  defined in the file.
- **What a user must do.** No step of acceptance, no signature and no notice was found. The words are "Google hereby grants to You".
- **The file `LICENSE`** has no word on patents. It was read in full for [Go](https://raw.githubusercontent.com/golang/go/go1.27.5/LICENSE), [xerrors](https://raw.githubusercontent.com/golang/xerrors/104605ab7028/LICENSE)
  and [protobuf-go](https://raw.githubusercontent.com/protocolbuffers/protobuf-go/v1.36.12/LICENSE). The other ten have the same `LICENSE` as Go, by its hash.

How others rate it:

- **No rating of this text was found** at the [Open Source Initiative](https://opensource.org/licenses), the [Free Software Foundation](https://www.gnu.org/licenses/license-list.html) or the
  [Blue Oak Council](https://blueoakcouncil.org/list). The Free Software Foundation has an entry for WebM, another project of Google with a patent text built alike, and calls all of its license free. That is not a rating of the text of Go (inference).
- SPDX has no name for it, in the [licenses](https://spdx.org/licenses/) and in the [exceptions](https://spdx.org/licenses/exceptions-index.html). It has one for the text of WebM. ScanCode has a [key of its own](https://scancode-licensedb.aboutcode.org/google-patent-license-golang.html).
  A thread on the legal list of SPDX spoke of such an exception (a search result only; the page gave an error).
- Debian has Go in its area `main`, and its [copyright file of Go 1.24](https://sources.debian.org/src/golang-1.24/1.24.4-1/debian/copyright/) holds an older wording of the grant (inference: older). [Its rule](https://www.debian.org/doc/debian-policy/ch-archive.html) is that every package in `main` is free by the
  guidelines of Debian. The file for [`golang.org/x/sys`](https://sources.debian.org/src/golang-golang-x-sys/0.50.0%2Bdfsg-1/debian/copyright/) names BSD-3-Clause, and no mention of `PATENTS` was found in it.
- Fedora names [Go](https://packages.fedoraproject.org/pkgs/golang/golang/) as "BSD-3-Clause AND LicenseRef-Fedora-Public-Domain", with no word on the patent text.
- No criticism of the text was found, by two searches and these pages.

**What `researcher` did not read.** The exact words of the files of `x/sync` and `x/term`. Files `PATENTS` in folders below the root, which matters most for the two modules with none at the root. The modules as they are
built into Syft: it read the sources at the same versions. Other modules of Syft, outside these 15. The mailing lists of the Open Source Initiative and of the Free Software Foundation, the thread at SPDX, and the
table of allowed licenses, the legal mailing list and the build file of `golang` at Fedora. The copyright file of Debian for a newer Go than 1.24.

**Why the owner was asked first.** In `what_the_packages_of_the_checks_and_the_browser_hold.md`, "Asked first" has a row for `libvpx` in the browser: "A
patent grant of Google that ends when the taker sues". Point 39 of `docs/status.md` counts the seven parts with a patent text among those for which `AGENTS.md` asks for the owner's answer. The same
kind of text gets the same case here. One thing was different: those tools were in use before the text was found, and Syft had never run. So the work stopped before the first run.

**The owner's answer, of 2026-12-30, in the question dialog.** As the main agent handed it on:

- The question, in short: the standard library of Go and 12 modules of Google inside Syft carry a patent text of Google. It gives the use of patents free of charge and for good, with no limit on who uses the
  software or for what, and it ends only for one who starts a patent suit over this code of Go. Syft has never run. May it run in the sandbox that refuses every connection, to finish the two reads of step 4 that are left?
- The three options: agree to the run, which was the recommendation; do not run it, and record the two criteria as gaps; or set it aside until the list of step 5.
- **The answer: "同意运行 (Recommended)".** The text of that option: Syft reads the unpacked image and the compiled files in the sandbox, and the patent text goes into the list of step 5 as usual, where the owner decides on it
  with the other terms.
- **What it covers:** the patent text of Google in the standard library of Go and in the modules of Go inside Syft, for this run. **What it does not cover:** any other part under terms that limit who may use it or for what, or
  under no free or open-source license, and any other tool.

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
| Terms that limit who may use a part or for what, or that are no free or open-source license: **the owner is asked first** | The patent text of Google in the standard library of Go and in 12 modules. The owner was asked, and agreed to the run |
| No license named, or not clear which terms hold: **the owner is told** | The six points under "To tell, no question" |
| A free or open-source license that the list does not have: recorded | `xi2/xz`: public domain, by a clear statement of its authors. `go-digest`: CC-BY-SA-4.0, which `AGENTS.md` counts as free for a text. ImageMagick for `xxhash`, if it is no false match. GPL-2.0-or-later for `tools-golang` as one side of a choice. By the answers of the services only: the source files of `mikelolasagasti/xz`, public domain; ICU, next to MIT, in the file `LICENSE` of `saintfish/chardet`; bzip2-1.0.6 for `bzip2/prefix.go` of `dsnet/compress`; and BSD-2-Clause-Views for `plist`, if the word "BSD" in the list does not cover it |

## How Syft was run

`T/scripts/syft_in_sandbox.sh` starts the program. It uses the sandbox of ScanCode Toolkit, `T/scripts/no_network.sb`, which refuses every connection and every write outside `T`. The text of each script is
under "The small files of this read".

```sh
zsh T/scripts/syft_in_sandbox.sh syft_version version
zsh T/scripts/syft_in_sandbox.sh syft_help_scan scan --help
zsh T/scripts/syft_in_sandbox.sh syft_settings_default config
zsh T/scripts/syft_in_sandbox.sh syft_catalogers_all cataloger list -o json
zsh T/scripts/syft_in_sandbox.sh syft_catalogers_image cataloger list -o json --override-default-catalogers image
zsh T/scripts/syft_in_sandbox.sh syft_catalogers_directory cataloger list -o json --override-default-catalogers directory
zsh T/scripts/syft_in_sandbox.sh syft_catalogers_directory_npm cataloger list -o json --override-default-catalogers directory --select-catalogers +javascript-package-cataloger
```

### No connection

Two things show it:

- **The sandbox.** It refuses every connection. The trial of ScanCode Toolkit tried that with a small script. So Syft could not have made one, whatever its settings are.
- **The settings.** Every run over a folder had `-vv`, and then the log begins with the settings that hold. They were the same in each run: `check-for-app-update: false`, `enrich: []`, and no value (`null`) for
  `golang.search-remote-licenses`, `javascript.search-remote-licenses`, `python.search-remote-licenses`, `java.use-network` and `cpp.vcpkg-allow-git-clone`. The output of `syft config` says "By default all enrichment is disabled". The look for a new version is on by default, and
  the script switches it off. No option that switches one of the others on was given.

`grep` for `dial tcp`, `no such host`, `operation not permitted` and `connection` in the logs of all runs finds nothing. So no run printed that it could not reach a server. Syft made empty folders for its cache in `T/cache/syft`.

### The readers

Syft calls a reader a "cataloger". It has 71. For an image it takes 38, and for a folder 61. With the reader for packages of npm it is 62.

- For the image: `alpm-db`, `apk-db`, `apple-app-bundle`, `binary-classifier`, `bitnami`, `cargo-auditable-binary`, `conan-info`, `dotnet-deps-binary`, `dotnet-packages-lock`, `dpkg-db`, `elf-binary-package`, `file-content`, `file-digest`, `file-executable`, `file-metadata`, `gguf`, `go-module-binary`, `graalvm-native-image`, `homebrew`, `java-archive`, `java-jvm`, `javascript-package`, `linux-kernel`, `lua-rock`, `nix`, `pe-binary-package`, `perl-cpan-installed`, `php-composer-installed`, `php-interpreter`, `php-pear-serialized`, `portage`, `python-installed-package`, `r-package`, `rpm-db`, `ruby-installed-gemspec`, `safetensors`, `snap`, `wordpress-plugins`.
- For the other folders: `alpm-db`, `apk-db`, `apple-app-bundle`, `binary-classifier`, `cargo-auditable-binary`, `cocoapods`, `conan`, `conda-meta`, `dart-pubspec`, `dart-pubspec-lock`, `deb-archive`, `dotnet-deps-binary`, `dotnet-packages-lock`, `dpkg-db`, `elf-binary-package`, `elixir-mix-lock`, `erlang-otp-application`, `erlang-rebar-lock`, `file-content`, `file-digest`, `file-executable`, `file-metadata`, `gguf`, `github-action-workflow-usage`, `github-actions-usage`, `go-module-binary`, `go-module-file`, `graalvm-native-image`, `haskell`, `homebrew`, `java-archive`, `java-gradle-lockfile`, `java-jvm`, `java-pom`, `javascript-lock`, `linux-kernel`, `lua-rock`, `nix`, `opam`, `pe-binary-package`, `perl-cpan-installed`, `perl-cpan-meta`, `php-composer-lock`, `php-interpreter`, `php-pear-serialized`, `portage`, `python-installed-package`, `python-package`, `r-package`, `rpm-archive`, `rpm-db`, `ruby-gemfile`, `ruby-gemspec`, `rust-cargo-lock`, `safetensors`, `snap`, `swift-package-manager`, `swipl-pack`, `terraform-lock`, `vcpkg-manifest`, `wordpress-plugins`.

Both have the four readers for compiled files: `cargo-auditable-binary`, `elf-binary-package`, `binary-classifier` and `go-module-binary`. The first one reads the list that a file built from Rust can carry.

### The small trial

A folder of made-up files, in `T/inputs/syft_trial/`, tried the patterns and the links first. It has made-up packages of Python in a folder that stands for the runtime and in one next to the driver, files such as `libexample-1.2.so.3.4` and
`example.rll`, and four links that lead out of the folder, two with an absolute target and two with `../`. All four lead to a thing that is there.

| Run | What the result named |
|---|---|
| With no pattern and no `--base-path` | every file of the folder, also those that stand for the runtime and the driver. Nothing behind a link |
| With the four patterns and `--base-path` | no file of the two groups. Nothing behind a link. The `.dist-info` folders, the readme and `mssql_py_core/example.abi3.so` were still there |

- The first run shows that the trial can see a file that is not left out.
- `./product/copilot-runtime` leaves out the folder and all below it. The longer form with `/**` was not needed.
- **On links.** The help says of `--base-path`: "no links will be followed above this directory". In the trial Syft did not follow the links without it either: it takes the target of a link as a path below the folder. The option was given in every real run.
- By default Syft writes only the files of a package into its result. The setting `file.metadata.selection: all` in `T/scripts/syft_settings.yaml` makes it write every file that it met. So the result can prove what was not met.

A second trial tried the reader for Rust. `make_file_with_list.py` writes a tiny made-up file with a list of two parts, as `cargo auditable` puts it: packed JSON in a section `.dep-v0`. **Syft named both parts, with `cargo-auditable-binary-cataloger`.** So when it finds none
in a real file, that is not because the reader does not work. The form of such a list is published: [`PARSING.md` of `cargo-auditable`](https://github.com/rust-secure-code/cargo-auditable/blob/master/PARSING.md) names the section `.dep-v0`, and JSON in it that is packed with zlib.
`reuse-checker` read that page on 2026-12-30, through a tool that gives an extract.

**Why this script is the project's own.** It is for this one trial: the reader needs a file in which a list is known to be, and no such file was known on the computer. `reuse-checker` names two ready ways. Nobody tried them:

- `cargo auditable` makes a real program with such a list. It was not taken because it is a download, and the owner would be asked first. By `reuse-checker`: 0.7.8 of 2026-11-25, 386,700 bytes for macOS on ARM. Its license was not checked, nor whether Rust 1.67.1, which is on the computer, is new enough.
- `llvm-objcopy --add-section` puts a section into a file that exists. It is on the computer, in LLVM 19.1.7 of Homebrew. It was not taken because LLVM is under Apache-2.0 with the LLVM exception. `AGENTS.md` accepts that for a part inside a package and not for a tool itself, so the owner would be asked first.

## The image

```sh
zsh T/scripts/syft_in_sandbox.sh syft_image scan dir:I --base-path I -c T/scripts/syft_settings.yaml --override-default-catalogers image \
  --exclude './product/copilot-runtime' --exclude '**/site-packages/mssql_python_odbc/**/*.so*' \
  --exclude '**/site-packages/mssql_python_odbc/**/*.rll' --exclude '**/site-packages/mssql_python/**/*.so*' -vv -o json
```

2 seconds, no error. The result is `T/results/syft_image.json`, in the JSON form of Syft.

**Why the folder and not an archive.** By the read of `reuse-checker` of the code of Syft 1.58.0, Syft loads a whole image first and applies `--exclude` after that. Then its loader would handle the bytes of the runtime of the SDK. Over a folder, a path that is left out is passed by. The main agent chose
the folder for this. An archive of `docker save` was not tried.

### What was left out, and the proof

| Left out | Files | Why |
|---|---|---|
| `product/copilot-runtime` | 82 | The plan: the binary of the runtime is not opened. A pattern cannot bring one file back, so `LICENSE.md` is left out too. ScanCode Toolkit read it in part A |
| `mssql_python/ddbc_bindings.*.so` | 4 | They belong to one of the two packages for the ODBC driver of Microsoft, whose terms forbid to take the software apart |
| `mssql_python_odbc/libs/linux/`: `libmsodbcsql-18.6.so.2.1`, `libodbcinst.so.2` and `msodbcsqlr18.rll`, three copies each | 9 | the same |

```sh
P=product/backend/.venv/lib/python3.13/site-packages; J=T/results/syft_image.json
mkdir -p L
(cd I; find product/copilot-runtime -type f; find $P/mssql_python $P/mssql_python_odbc -type f \( -name '*.so*' -o -name '*.rll' \)) | LC_ALL=C sort > L/left_out.txt
(cd I; find . -type f | sed 's|^\./||') | LC_ALL=C sort > L/image_all_files.txt
jq -r '.files[]|select(.metadata.type=="RegularFile")|.location.path|ltrimstr("/")' $J | LC_ALL=C sort > L/image_files_met.txt
jq -r '.artifacts[].locations[]|.path,.accessPath' $J | sed 's|^/||' | LC_ALL=C sort -u > L/image_locations.txt
LC_ALL=C comm -12 L/left_out.txt L/image_files_met.txt
LC_ALL=C comm -12 L/left_out.txt L/image_locations.txt
LC_ALL=C comm -23 L/image_all_files.txt L/image_files_met.txt | diff - L/left_out.txt
LC_ALL=C comm -23 L/image_locations.txt L/image_all_files.txt
jq -r '.files[]|select(.metadata.type=="SymbolicLink")|.metadata.linkDestination' $J | grep -v '^I'
```

- The two `comm -12` print nothing: none of the 95 is in `.files[]` or in a location of a package.
- **The files on the disk that Syft did not meet are the 95, and no other.** `diff` prints nothing. 8,398 less 95 is 8,303, the number of files in the result. The log says the same: "file digests cataloger processed 8303 files".
- No location lies outside the folder. The fourth `comm` prints three paths, the copyright files of `libgcc-s1`, `libstdc++6` and `libncursesw6`. Their folders are links inside the image, and Syft gives the real path next to them.
- All 842 links are in the result as links only, and the target that Syft gives for each lies below the folder.
- **The names of the 13 files do stand in the result**, in the records of the two packages of Python. Syft copies the lines of the file `RECORD`, which is text. The files were not opened.

### The packages of Debian

```sh
jq -r '.artifacts[]|select(.type=="deb")|[.name,.version,.metadata.architecture]|@tsv' T/results/syft_image.json | LC_ALL=C sort > L/debian_syft.tsv
LC_ALL=C sort A/lists/debian_true.tsv | LC_ALL=C comm -3 - L/debian_syft.tsv
```

**`comm` prints nothing. Syft names the same 103 packages as `dpkg-query -W`, with the same version and architecture.** So there is no difference to explain. Both read the same record: each of the 103 has the location `/var/lib/dpkg/status`.

ScanCode Toolkit has one more, `debian`, from an example file in `ca-certificates`. It takes each path `debian/copyright` for the record of a package, and Syft takes its packages from the file `status`.

**One package shows only with another setting.** The log says that `elf-binary-package-cataloger` found one package. It is not in the result, because Syft leaves out a compiled file that a package of Debian owns. With `exclude-binary-overlap-by-ownership: false`, in a second run named `syft_image_overlap`, it is `systemd` 252.39-1~deb12u2, of
the type `deb`, from a note inside `libsystemd.so.0.35.0` and `libudev.so.1.7.5`. `systemd` is the name of the source package. The packages in the image are `libsystemd0` and `libudev1`, and both are in the 103.

### The licenses of the packages of Debian

**The report of the first word holds in Syft 1.58.0.** `debian-inspector`, the library that came with ScanCode Toolkit, reads the copyright files: `is_machine_readable_copyright` says which files are machine-readable, and `DebianCopyright.from_file` gives the name in each field `License:`. The first word of each name was held against the names that Syft gives.

```sh
jq -r '.artifacts[]|select(.type=="deb")|[.name,(.locations[]|select(.path|endswith("/copyright"))|.path)]|@tsv' T/results/syft_image.json > L/copyright_files.tsv
env -i HOME=T/home PATH=/usr/bin:/bin TMPDIR=T/tmp LANG=en_US.UTF-8 sandbox-exec -f T/scripts/no_network.sb T/env/bin/python -I -B T/scripts/debian_license_names.py L/copyright_files.tsv I > L/license_names.tsv
awk -F'\t' '{split($2, words, " "); print $1"\t"words[1]}' L/license_names.tsv | LC_ALL=C sort -u > L/first_words.tsv
jq -r '.artifacts[]|select(.type=="deb")|.name as $n|.licenses[]|select(.type=="declared")|[$n,.value]|@tsv' T/results/syft_image.json | LC_ALL=C sort -u > L/syft_words.tsv
LC_ALL=C comm -23 L/first_words.tsv L/syft_words.tsv    # three lines, see below
# the machine-readable files, the names, the names with more than one word, and the packages that have such a name
cut -f1 L/license_names.tsv | sort -u | wc -l
wc -l < L/license_names.tsv
awk -F'\t' '$2 ~ / /' L/license_names.tsv | wc -l
awk -F'\t' '$2 ~ / / {print $1}' L/license_names.tsv | sort -u | wc -l
# what only Syft has, and whether the same copyright file points to /usr/share/common-licenses/<name>
LC_ALL=C comm -13 L/first_words.tsv L/syft_words.tsv > L/only_syft_words.tsv
while IFS=$'\t' read -r package name; do grep -q -F "/usr/share/common-licenses/$name" I/usr/share/doc/$package/copyright && echo yes || echo no; done < L/only_syft_words.tsv | sort | uniq -c
# the packages whose file is not machine-readable, those for which Syft names no license, and how many of the files point to common-licenses
cut -f1 L/license_names.tsv | LC_ALL=C sort -u | LC_ALL=C comm -13 - <(cut -f1 L/copyright_files.tsv | LC_ALL=C sort) > L/not_machine_readable.txt
jq -r '.artifacts[]|select(.type=="deb" and ([.licenses[]|select(.type=="declared" and (.value|startswith("sha256:")|not))]|length)==0)|.name' T/results/syft_image.json | LC_ALL=C sort | diff - L/not_machine_readable.txt
while read -r package; do grep -l -F /usr/share/common-licenses/ I/usr/share/doc/$package/copyright; done < L/not_machine_readable.txt | wc -l
```

**The number that this note keeps is 390 names in 33 packages.** The library counts 391 in 34. The one more is in `liblzma5`: the field `License:` in the head of that file has no name on its line, and prose stands below it, "Different licenses apply to different files in this package. Here". The
library takes the first line of the prose for the name. It is no name of a license, so it is not counted. For the same reason the library gives 472 pairs of a package and a first word, and this note has 471. The first pass had read the files with `sed` and `grep`, in a small script `first_words.sh`. The
library takes its place: `reuse-checker` found the script hand-made. Apart from this one line the 471 pairs are the same, by `diff`.

- 85 of the 103 packages have a machine-readable copyright file, with a line `Format:`. These have 1,643 lines `License:`. **390 of them, in 33 packages, have more than one word, and Syft keeps the first word only.** No name of a license in the result has a blank in it.
- Of the 471 pairs of a package and a first word, Syft has 469. The first command with `comm` prints three lines: the word "Different" of the prose in `liblzma5`, and two more. The two others: `none` for `liblzma5`, which names no license, and `CC0-1.0` for `perl-base`. In that file the two lines are "License:  CC0-1.0", with two blanks. **Syft misses such a line.** That the second blank is the reason is an inference.
- Syft has 132 more pairs. Each of them is a name such as `GPL-2` for which the same file points to `/usr/share/common-licenses/`. A search for each of the 132 found that path.
- **18 packages have no line `Format:`, and for exactly these Syft names no license.** It gives the SHA-256 of the copyright file in the place of a name: `base-files`, `debian-archive-keyring`, `gcc-12-base`, `libc-bin`, `libc6`, `libcrypt1`, `libgcc-s1`, `libgcrypt20`, `libgnutls30`, `libgssapi-krb5-2`, `libk5crypto3`, `libkrb5-3`,
  `libkrb5support0`, `libselinux1`, `libsemanage-common`, `libsemanage2`, `libstdc++6` and `libtasn1-6`. All 18 files point to `/usr/share/common-licenses/`, and Syft does not use that for them.

| Package | ScanCode Toolkit, in part A | Syft |
|---|---|---|
| `libcrypt1`, from `libxcrypt` | A whole expression: LGPL-2.1 or later, BSD, 0BSD, public domain, GPL with exceptions, and `fsf-ap` | **No name.** `sha256:5a5e7ca0e9f3f9679977e3a3e9ede45ad92885a3297ea78e766979f9866c5a16`, which is the hash of the copyright file. The file is not machine-readable |
| `perl-base` | A whole expression with the choices, such as `gpl-1.0-plus OR artistic-perl-1.0`. The terms of `REGCOMP` are found by their text | 25 single names with no word on how they go together. Line 107, "REGCOMP, and GPL-1+ or Artistic", gives `REGCOMP,` with the comma. The 165 lines "GPL-1+ or Artistic" give `GPL-1+`, so the choice is lost. `Artistic` is there from other lines. `CC0-1.0` is missing |

**So for the terms of the packages of Debian the record stays that of ScanCode Toolkit and of the read of `researcher`.** Syft is a check of the names and versions only.

### The other packages

```sh
jq -r '.artifacts[]|select(.type=="python")|[.name,.version]|.[0]|=(ascii_downcase|gsub("[-_.]+";"-"))|@tsv' T/results/syft_image.json | LC_ALL=C sort > L/python_syft.tsv
jq -Rr 'split("\t")|[(.[1]|ascii_downcase|gsub("[-_.]+";"-")),.[2]]|@tsv' A/lists/python_amd64-task9-f4e2631.tsv | LC_ALL=C sort > L/python_true.tsv
LC_ALL=C comm -3 L/python_true.tsv L/python_syft.tsv
jq -c '.artifacts[]|select(.type!="deb" and .type!="python")|[.name,.version,.foundBy,[.locations[].path]]' T/results/syft_image.json
```

- **Python: 42 packages, the 41 of part A and `pip` 26.2.2. `comm` prints nothing.** Syft writes names in small letters with `-`, such as `pyjwt` for `PyJWT`, so both lists were brought to that form first.
- The copies of other packages inside `pip/_vendor` are not in the result. They have no `.dist-info` folder with a file `METADATA`, and that file is what the reader looks for.
- Licenses: for 40 of the 42 Syft takes the name from the metadata. For `microsoft-copilot-sdk` it gives MIT, from the line that ScanCode Toolkit missed. For `pwdlib` it takes MIT from the text of the license file. **For `mssql-python`, whose metadata names no license, it gives only a hash of the file `LICENSE`.** That
  file has the terms of Microsoft next to MIT, by part A. For `mssql-python-odbc` it gives "Other/Proprietary License".
- For `mssql-python-rs` it gives MIT, and does not say that there is no license file.

| Another package | Reader | File | Why `dpkg-query` and the metadata of Python do not have it |
|---|---|---|---|
| `python` 3.13.18 | `binary-classifier`, which knows some programs by a pattern in their text | `usr/local/bin/python3.13` and `libpython3.13.so.1.0` | It is built from source in the base image, and no record of a package names it. Part A has it. No license is named |
| `Simple Launcher` 1.1.0.14, six times | `pe-binary-package`, which reads the version inside a program for Windows | six files `.exe` in `pip/_vendor/distlib/` | They are files of `pip`. No license is named. The note of part B has such six files of `pip` 25.0, with no terms named |

With the setting of the second run the `binary-classifier` also names `bash` 5.2.15, `gzip` 1.12, `krb5` 1.20.1, `openssl` 3.0.22 and `util-linux` 2.38.1. Each is a file of a package of Debian that is in the 103, so the first run leaves them out. There is no package of npm, Go or Rust in the result.

## The compiled files

```sh
# for each <name> and <folder>; for the two packages of npm also: --select-catalogers '+javascript-package-cataloger'
zsh T/scripts/syft_in_sandbox.sh <name> scan dir:<folder> --base-path <folder> -c T/scripts/syft_settings.yaml -vv -o json
find B/unpacked/scan B/browser B/ffmpeg B/npm/*_unpacked -name '*msodbc*' -o -name '*odbcinst*' -o -name '*ddbc*' -o -iname '*mssql*'
```

`find` printed nothing: no file of the two packages of Microsoft is in these folders. So no pattern was needed.

| Run | Folder | Files | Compiled files that Syft knows | Packages that Syft names | List of parts inside a file |
|---|---|---|---|---|---|
| `syft_npm_rolldown` | `B/npm/rolldown_unpacked` | 3 | 1 | `@rolldown/binding-linux-x64-gnu` 1.2.19, MIT, by `javascript-package`, from `package.json` | **none** |
| `syft_npm_lightningcss` | `B/npm/lightningcss_unpacked` | 4 | 1 | `lightningcss-linux-x64-gnu` 1.33.0, MPL-2.0, by the same reader, from `package.json` | **none** |
| `syft_browser` | `B/browser` | 287 | 5 | none | **none** |
| `syft_ffmpeg` | `B/ffmpeg` | 2 | 1 | none | **none** |
| `syft_wheels` | `B/unpacked/scan` | 5,621 | 376 | the 26 wheels, by `python-installed-package`, from `METADATA`; and `node` 24.21.0, by `binary-classifier`, from `playwright/driver/node`, with no license | **none** |
| `syft_image` | the image | 8,303 | 812 | see above | **none** |

**The files of Rust.** In each run the log says "discovered 0 packages" for `cargo-auditable-binary-cataloger`:

| File | A list inside? | A list next to it, in the wheel? |
|---|---|---|
| `rolldown-binding.linux-x64-gnu.node` | no | no |
| `lightningcss.linux-x64-gnu.node` | no | no |
| `tiktoken` | no | no. By part B, its text names eleven packages of Rust |
| `ast_serialize`, `jiter`, `rpds_py`, `ruff` | no | yes: 96, 47, 17 and 330 parts, read with `jq` in part B |
| in the image: `cryptography`, `pydantic_core`, `mssql_py_core.abi3.so` | no | yes: read with `jq` in part A |

**A second look, with another tool.** `grep` searched the name of the section, `.dep-v0`, in the 389 compiled files of the checks and in the 813 of the image that were not left out. **No file has it.** In the made-up file it finds it. This also covers six files that Syft does not take for a program: `python.o` in the image, two files
`.obj` of `greenlet`, two files `.a` of `numpy`, and `webp_codec.wasm` of `playwright`.

```sh
# L/grep_files.txt: the 381 compiled files of the wheels, the two .node, and the programs of the browser and of ffmpeg that Syft met
{ cut -d'|' -f1 B/lists/compiled_files_wheels.txt | sed "s#^#B/unpacked/scan/#"; ls B/npm/*_unpacked/package/*.node; for run in ffmpeg browser; do jq -r --arg folder B/$run '.files[]|select(.executable)|$folder+.location.path' T/results/syft_$run.json; done; } > L/grep_files.txt
tr '\n' '\0' < L/grep_files.txt | LC_ALL=C xargs -0 grep -l -a -F '.dep-v0'
LC_ALL=C comm -13 L/left_out.txt A/lists/compiled_files.txt > L/image_compiled_read.txt
(cd I; tr '\n' '\0' < L/image_compiled_read.txt | LC_ALL=C xargs -0 grep -l -a -F '.dep-v0')
```

The command that makes `L/grep_files.txt` was written after the review by `reviewer`. It gives the same 389 names as the list that was searched, in another order. The search itself was not run again.

## What is left unseen

For none of these files did ScanCode Toolkit or Syft give a list of the parts inside. What they hold is not guessed here.

| Where | Files | Count |
|---|---|---|
| The image | of packages of Debian | 717 |
| The image | of Python itself: 78 modules, `libpython3.13.so.1.0`, `libpython3.so`, `python3.13` and `python.o` | 82 |
| The image | of six packages of Python: `charset-normalizer` and `mssql-python-rs` two each, `argon2-cffi-bindings`, `cffi`, `cryptography` and `pydantic_core` one each | 8 |
| The image | the programs for Windows in `pip` | 6 |
| The image | left out: of `mssql-python` and `mssql-python-odbc` | 13 |
| **The image, together** | | **826** |
| The image | the folder of the runtime of the SDK: 82 files, and nobody counted which are compiled | not counted |
| The checks | of the 26 wheels, 233 of them of `mypy`, 45 of `pandas`, 40 of `pyarrow` and 22 of `numpy` | 381 |
| The checks | the two files `.node` of npm | 2 |
| The checks | the browser and its four libraries | 5 |
| The checks | `ffmpeg-linux` | 1 |
| **The checks, together** | | **389** |

The split of the 813 files of the image that were not left out, 717, 82, 8 and 6:

```sh
cut -f1 A/lists/owner_by_dpkg.tsv | LC_ALL=C sort -u | LC_ALL=C comm -12 - L/image_compiled_read.txt > L/of_debian.txt; wc -l < L/of_debian.txt
LC_ALL=C comm -23 L/image_compiled_read.txt L/of_debian.txt | sed -E 's#^product/backend/\.venv/.*#packages of Python#; s#^usr/local/lib/python3\.13/site-packages/pip/.*#pip#; s#^usr/local/.*#Python itself#' | sort | uniq -c
```

- For seven wheels a list of parts lies next to the file: `cryptography`, `pydantic_core` and `mssql-python-rs` in the image, and `ast_serialize`, `jiter`, `rpds_py` and `ruff` in the checks. It says what the makers name, and not what is in the file.
- For the browser and for some wheels, such as `numpy` and `pyarrow`, a license file names parts. The notes of part A and part B have them.
- Syft gives a name and a version for `python3.13` and `node`. That is no list of their parts.
- The compiled files of the eight wheels that the image and the checks share are counted in the image only.
- The plan names `cargo-about` as the reserve for the parts of Rust. Rust 1.67.1 is on the computer, at `/usr/local/bin/cargo`: `reuse-checker` found it, and `ls -l` shows a link into the folder of Homebrew for that version. `cargo-about` itself is a download, so the owner is asked first. It was not used.

## For the owner

### Asked first, and answered

| Part | The fact that decides it | The answer |
|---|---|---|
| Syft 1.58.0: the standard library of Go; `crypto`, `exp`, `mod`, `net`, `sync`, `sys`, `term`, `text`, `time`, `tools` and `xerrors` of `golang.org/x`; and `google.golang.org/protobuf` | A patent text of Google next to BSD-3-Clause. It gives rights free of charge, limits no user and no purpose, and ends for one who starts a patent suit about this implementation of Go. No rating was found | On 2026-12-30: Syft may run in the sandbox. The text itself waits for the list of step 5 |

### To tell, no question

| Part | The fact that decides it |
|---|---|
| `github.com/OneOfOne/xxhash` | One function says "borrowed from cespare" and names no license. `cespare/xxhash` is under MIT today |
| 27 of the 28 modules with more than one license at deps.dev | The answer does not say whether it is a choice or all of them hold. For `tools-golang` it was read: a choice. Each license that is named is a free one, by the list or by the table above; for BSD-2-Clause-Views nobody looked up a rating |
| `github.com/mikelolasagasti/xz` and `github.com/therootcompany/xz` | One license for the module, and other words in the heads of the source files, by ClearlyDefined |
| `image-spec` and `runtime-spec` | Their readme holds a text on contributions, the Developer Certificate of Origin. It says of itself that it may be copied and not changed. It is about those who give code to the project, and not about the user |
| The files of the table "What else the answers name" | Other terms, or terms that the service could not name. Most are tests and readmes. Two texts on tests may limit the use |
| Data that the program may hold besides modules | No file of the tool names any |

From the runs of Syft, also with no question:

| Part | The fact that decides it |
|---|---|
| `rolldown-binding.linux-x64-gnu.node`, `lightningcss.linux-x64-gnu.node` and the compiled file of `tiktoken` | Built from Rust, with no list of parts inside or next to them. What is built into the first two stays unseen |
| The six programs for Windows in `pip` 26.2.2 in the image, `Simple Launcher` 1.1.0.14 | Syft names no license for them |

### The work went beyond its brief in one place

`implementer` ran one `grep` for the name of the section `.dep-v0` over the 389 compiled files of the checks and the 813 of the image. The brief of part C asked only for Syft on a compiled file. That went beyond the brief. Nothing was started. The search did not touch the folder of the
runtime of the SDK or the 13 compiled files of the two packages of Microsoft.

## For the list of step 5

Everything under "For the owner" goes into it: the patent text of Google in the standard library of Go and in 12 modules inside Syft, next to the seven patent texts of step 2, and the points to tell. Among these are the two texts on tests that may limit the use, the JSON license and the license of the W3C for a test
suite, and `Simple Launcher`, for which no license is named.

The free or open-source licenses, by their names, that the list of `AGENTS.md` does not have. For a part inside a tool the list does not apply, so this is a record:

| License | Part | Who says so |
|---|---|---|
| Public domain | `xi2/xz`, the whole module | Its authors, by the read of `researcher` |
| Public domain | `mikelolasagasti/xz`, seven source files, tests and the readme. The module is under 0BSD | ClearlyDefined |
| ICU | `saintfish/chardet`, the file `LICENSE`, next to MIT, and `icu-license.html` | ClearlyDefined |
| bzip2-1.0.6 | `dsnet/compress`, `bzip2/prefix.go`: a source file, and no test | ClearlyDefined |
| BSD-2-Clause-Views | `plist`, next to BSD-3-Clause. The list says "BSD" with no more words | both services |
| GPL-2.0-or-later | `spdx/tools-golang`, as one side of a choice. The other side is Apache-2.0 | `researcher`, at the source |
| CC-BY-SA-4.0 | `go-digest`, for the documentation, by inference | both services |
| ImageMagick | `OneOfOne/xxhash`, if it is no false match. `researcher` takes it for one, by inference | ClearlyDefined |
| Unicode-DFS-2016 | `go-textseg`. The list has it only for a part inside the installed files of a package | deps.dev |

More names stand only on files of tests, documents and settings, by ClearlyDefined. That such files are not in the program is an inference: GPL-2.0-or-later (`go-diskfs`), the GPL (`go-lzo`), GPL-2.0 and CPAL-1.0 (`lzip-go`), CC-BY-3.0 as one side of a choice (`chardet`), W3C (`json-gold`), Python-2.0
(`protoc-gen-validate`) and OpenSSL (the two files `.bouncer.yaml`). Apart from ImageMagick, nobody looked up here how these licenses are rated.

From the runs of Syft: no new part under other terms. What is left unseen is above.

## Who read what

- **Read by a tool.** ScanCode Toolkit read the three files of text of the archive. `grep` took the modules out of the program, and `strings` its text. `jq` read the list of parts and the
  546 saved answers. The two services had read the files of the modules before, with their own tools.
  `debian-inspector` read the copyright files of Debian.
  Syft read the image, the two packages of npm, the browser, `ffmpeg` and the 26 wheels. `grep` searched the compiled files for the name of one section.
- **Read by `implementer` itself.** The lines of `README.md` on licenses. The texts of the patent license and of the Developer Certificate of Origin, in the data of ScanCode Toolkit. The rows of the 38
  modules. The list of files with licenses, but for those of `licensecheck`. `implementer` is an agent.
- **Read by `researcher`.** Four modules at their sources, in part, and the pages on the seven ways. The file `PATENTS` of 12 more modules and of the standard library, three files `LICENSE`, and pages on how others rate the text.
- **Read by `reuse-checker`.** The code and the documentation of Syft 1.58.0, in extracts. What this note takes from it: the order in which Syft loads an image and leaves out files. In its check before the merge, in extracts too: `PARSING.md` and the list of releases of `cargo-auditable`.
- **Read by `reviewer`.** The change of part C, on the commit `9b194bb`. After it `implementer` added what was missing, and wrote the commands that had not been kept. No finding changed.
- **Not read by anyone.** The inside of the compiled files under "What is left unseen". The files of the other 257 modules. For two of them, `golang.org/x/oauth2` and `google.golang.org/api`, `researcher` saw the names of the files at the root. The code of the program.

## The small files of this read

The main agent wrote the first three scripts, in `Y/scripts/`. Its second run of the first and the third on 2026-12-30 gave the same four files, and `cmp` of `implementer` saw it too.
`lookup.sh` was not run again. The main agent had given `make_addresses.sh` a list of its own, `Y/lists/dep_from_program.tsv`. `Y/part_c/dep.tsv` has the same bytes, by `cmp`, and gives the same addresses.

```sh
zsh Y/scripts/make_addresses.sh Y/part_c/dep.tsv > Y/lists/lookup_addresses.tsv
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

### The runs of Syft

`syft_in_sandbox.sh`:

```sh
#!/bin/zsh
# syft_in_sandbox.sh <name> <arguments of Syft>: starts Syft in the sandbox that refuses every connection and every write outside T.
# The output goes to results/<name>.json, and what Syft says about its work to results/<name>.log.
set -eu
T=/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial
Y=/private/tmp/claude-501/s/676557744641/scratchpad/syft
name=$1; shift
start=$(date +%s)
# The folder of T is also the working folder, so that Syft finds no settings file of the owner.
cd $T/tmp
env -i HOME=$T/home PATH=/usr/bin:/bin TMPDIR=$T/tmp XDG_CACHE_HOME=$T/cache XDG_CONFIG_HOME=$T/home/.config \
  LANG=en_US.UTF-8 SYFT_CHECK_FOR_APP_UPDATE=false \
  sandbox-exec -f $T/scripts/no_network.sb $Y/unpacked/syft "$@" > $T/results/$name.json 2> $T/results/$name.log
echo "$name: ended without error, $(( $(date +%s) - start )) seconds" | tee -a $T/results/times.log
```

`syft_settings.yaml`:

```yaml
# Syft writes every file that it met into the result, and not only the files of a package. So the result shows which files it did not meet.
file:
  metadata:
    selection: all
```

`syft_settings_overlap.yaml`:

```yaml
# As syft_settings.yaml, and Syft also keeps the compiled programs that it knows when a package of Debian owns the same file.
file:
  metadata:
    selection: all
package:
  exclude-binary-overlap-by-ownership: false
```

`make_syft_trial.sh`:

```sh
#!/bin/zsh
# make_syft_trial.sh: a small folder of made-up files that tries the patterns and the links before the real runs.
# Each place holds a made-up package of Python, so that a file that is read shows in the result by its name.
set -eu
T=/private/tmp/claude-501/s/644203369904/scratchpad/scanner_trial
F=$T/inputs/syft_trial/folder
O=$T/inputs/syft_trial/outside
S=$F/product/backend/.venv/lib/python3.13/site-packages
package() { # <folder> <name>
  mkdir -p $1/$2-1.0.dist-info
  printf 'Metadata-Version: 2.1\nName: %s\nVersion: 1.0\nLicense: MIT\n' $2 > $1/$2-1.0.dist-info/METADATA
}
mkdir -p $F/product/copilot-runtime/inner $S/mssql_python $S/mssql_python_odbc/libs/linux/rhel/x86_64/lib $S/mssql_python_odbc/libs/linux/rhel/x86_64/share $S/mssql_py_core $O $F/etc
package $S mssql_python_odbc; package $S mssql_python; package $S kept
package $F/product/copilot-runtime/inner in_the_runtime
package $O behind_absolute_link; package $O behind_relative_link
echo runtime > $F/product/copilot-runtime/runtime.node
echo license > $F/product/copilot-runtime/LICENSE.md
echo library > $S/mssql_python_odbc/libs/linux/rhel/x86_64/lib/libexample-1.2.so.3.4
echo messages > $S/mssql_python_odbc/libs/linux/rhel/x86_64/share/example.rll
echo text > $S/mssql_python_odbc/libs/linux/rhel/readme.txt
echo module > $S/mssql_python/example.cpython-313.so
echo kept > $S/mssql_py_core/example.abi3.so
echo 'file outside' > $O/outside.txt
ln -s $O/behind_absolute_link-1.0.dist-info $S/behind_absolute_link-1.0.dist-info
ln -s $O/outside.txt $F/etc/absolute
ln -s ../../../../../../../outside/behind_relative_link-1.0.dist-info $S/behind_relative_link-1.0.dist-info
ln -s ../../outside/outside.txt $F/etc/relative
```

`make_file_with_list.py`:

```python
"""Writes a tiny made-up ELF file that carries a list of parts as `cargo auditable` puts it: zlib-packed JSON in the section `.dep-v0`.

It is no program and is never started. It tries whether the reader of Syft finds such a list.
Use: make_file_with_list.py <new file>
"""
import json
import struct
import sys
import zlib
from pathlib import Path

parts = {"packages": [
    {"name": "made-up-part", "version": "1.2.3", "source": "crates.io", "kind": "runtime", "dependencies": []},
    {"name": "made-up-program", "version": "0.1.0", "source": "local", "kind": "runtime", "dependencies": [0], "root": True},
]}
packed = zlib.compress(json.dumps(parts).encode())
names = b"\0.dep-v0\0.shstrtab\0"
header_size, section_size = 64, 64
packed_at = header_size
names_at = packed_at + len(packed)
sections_at = names_at + len(names)

# The head: 64 bits, little endian, a shared object for x86-64, with three sections. The third holds the names.
head = b"\x7fELF" + bytes([2, 1, 1, 0]) + bytes(8)
head += struct.pack("<HHIQQQIHHHHHH", 3, 62, 1, 0, 0, sections_at, 0, header_size, 0, 0, section_size, 3, 2)


def section(name_at, kind, start, size):
    return struct.pack("<IIQQQQIIQQ", name_at, kind, 0, 0, start, size, 0, 0, 1, 0)


sections = section(0, 0, 0, 0) + section(names.index(b".dep-v0"), 1, packed_at, len(packed)) + section(names.index(b".shstrtab"), 3, names_at, len(names))
Path(sys.argv[1]).write_bytes(head + packed + names + sections)
```

`T/scripts/debian_license_names.py`:

```python
"""debian_license_names.py <list with a tab: package, copyright file> <folder of the image>: package and license name of each field "License:" of each machine-readable copyright file, as `debian_inspector` reads it."""
import sys
from pathlib import Path

from debian_inspector.copyright import DebianCopyright, is_machine_readable_copyright

for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    package, file = line.split("\t")
    location = sys.argv[2] + file
    if not is_machine_readable_copyright(Path(location).read_text(encoding="utf-8", errors="replace")):
        continue
    for paragraph in DebianCopyright.from_file(location).paragraphs:
        license = getattr(paragraph, "license", None)
        if license and license.name:
            print(package, license.name, sep="\t")
```

The two trials. `F` is `T/inputs/syft_trial/folder`, and `G` is `T/inputs/syft_trial_list`:

```sh
zsh T/scripts/make_syft_trial.sh
zsh T/scripts/syft_in_sandbox.sh syft_trial_control scan dir:F -c T/scripts/syft_settings.yaml --override-default-catalogers image -vv -o json
# syft_trial: the same with --base-path F and the four --exclude of the image
jq -r '.artifacts[]|.name+"  "+([.locations[].path]|join(" "))' T/results/syft_trial.json; jq -r '.files[]?.location.path' T/results/syft_trial.json
mkdir -p G
uv run --no-sync --project W/backend python T/scripts/make_file_with_list.py G/made_up.so
zsh T/scripts/syft_in_sandbox.sh syft_trial_list scan dir:G --base-path G -c T/scripts/syft_settings.yaml -vv -o json
```

`syft_image_overlap` is the run over the image with `syft_settings_overlap.yaml` in the place of `syft_settings.yaml`.

## New files in the scratch folders

- In `T`: `inputs/syft_text_files/` with three files, `results/syft_text_files.json` and `.log`, `results/syft_license_texts.txt`, and one more line in `results/times.log`.
- In `Y/part_c/`: the scripts `not_plain.sh`, `rows.sh`, `files_with_licenses.sh` and `license_texts.py`, and the lists that they and the commands above write.
- From the runs, in `T`: `scripts/syft_in_sandbox.sh`, `syft_settings.yaml`, `syft_settings_overlap.yaml`, `make_syft_trial.sh` and `make_file_with_list.py`; `inputs/syft_trial/` and `inputs/syft_trial_list/`; in `results/`, a file `.json` and a file `.log` for each run named
  above, and for `syft_help`, `syft_help_cataloger` and `syft_help_config`; more lines in `results/times.log`; and the empty cache of Syft in `cache/syft/`. No script that was there before was changed.
- After the review: `T/scripts/debian_license_names.py`, and `Y/part_c/fix_round/` with the lists that were made again. No older list was written over.
- From the runs, in `Y`: `part_c/second_half/`, with `first_words.sh`, which the library has replaced, the lists that the commands above write, and the scripts that put the text into the documents.
