This note was written by `researcher`, an agent, on 2026-12-30, for the list of step 5 of task 9. The main agent and `implementer` did not check its links. It is kept here as it was, apart from this paragraph. A path inside it that begins with `/private/tmp/` was in a scratch folder that is gone.

# Ratings of 123 license and exception names

Access date for every source: 2026-12-30.

## Sources

| Source | Link | Date or version shown | How it was read |
|---|---|---|---|
| SPDX License List, table | https://spdx.org/licenses/ | 3.29.0, 2026-09-16 | Through a web tool, in batches |
| SPDX License List, data file | https://spdx.org/licenses/licenses.json | 3.29.0, 2026-09-16 | Through a web tool, in parts |
| SPDX exceptions index | https://spdx.org/licenses/exceptions-index.html | same list | Through a web tool |
| SPDX page of one license or exception | https://spdx.org/licenses/(identifier).html | same list | Through a web tool |
| Blue Oak Council, permissive list | https://blueoakcouncil.org/list and https://blueoakcouncil.org/list.json | version 16, no date seen | Through a web tool |
| Blue Oak Council, copyleft list | https://blueoakcouncil.org/copyleft | version 11, no date seen | Through a web tool |
| Free Software Foundation (GNU) license list | https://www.gnu.org/licenses/license-list.html | no date read | First 100,000 of 107,312 characters |

The kind of evidence: these are ratings that the bodies (or the SPDX project, for the two columns) publish. They are not measured data. The web tool gives extracts, not the raw page. So "read in full" does not strictly apply to any long page here.

## What the columns mean

- **OSI**: "Approved by the Open Source Initiative" as the SPDX list records it. "no" means the SPDX list does not mark it as approved.
- **FSF**: "yes" means the SPDX list marks it as free. "yes (gnu.org)" means the SPDX cell is empty, but the Free Software Foundation's own page calls it free. "no" means **not marked as free**. It does not mean that the Foundation calls it non-free. Only two names here are called non-free: `JSON` and `Artistic-1.0` (marked "non-free" in the remark).
- **Blue Oak**: a grade from the permissive list, or "copyleft" with the family, or "not listed".

## Result in short

123 names: 110 licenses and 13 exceptions. The counts below are over the 110 licenses. They are my own count of the table.

| Question | Count |
|---|---|
| Approved by the Open Source Initiative | 38 |
| Free by the Free Software Foundation, as the SPDX list marks it | 40 |
| The same, plus 2 that only gnu.org shows clearly (`Python-2.0.1`, `Unicode-3.0`) | 42 |
| Grade of the Blue Oak Council | 49 (Model 0, Gold 0, Silver 7, Bronze 27, Lead 15) |
| On the Blue Oak copyleft page | 15 (8 weak, 7 strong) |
| On neither Blue Oak page | 46 |
| Exceptions (no rating of their own) | 13 |
| Licenses that nobody rates (not OSI, not FSF, not on either Blue Oak page) | 36 |

Also: `JSON` has no approval and no grade, and the Free Software Foundation calls it non-free. It is not counted in the 36.

The 36 that nobody rates: `AMD-newlib`, `Advanced-Cryptics-Dictionary`, `Artistic-dist`, `BSD-2-Clause-first-lines`, `BSD-3-Clause-Tso`, `BSD-3-Clause-acpica`, `BSD-3-Clause-flex`, `BSD-4.3TAHOE`, `Brian-Gladman-2-Clause`, `CC-BY-3.0`, `CC-BY-SA-2.5`, `CC-BY-SA-3.0`, `CC-PDDC`, `CMU-Mach`, `CMU-Mach-nodoc`, `FSFAP-no-warranty-disclaimer`, `FSFULLRWD`, `HP-1986`, `HPND-Intel`, `HPND-Markus-Kuhn`, `HPND-SMC`, `HPND-export-US-acknowledgement`, `HPND-export-US-modify`, `HPND-export2-US`, `HPND-sell-variant`, `Inner-Net-2.0`, `Latex2e`, `MIT-Khronos-old`, `NCL`, `OpenVision`, `SMAIL-GPL`, `TTWL`, `X11-distribute-modifications-variant`, `dtoa`, `libselinux-1.0`, `metamail`.

"Nobody rates" means: not in the places that I read. It does not mean that a text is not free.

## Table

The order is the order of the input file. No name in the table is marked as deprecated (data file for licenses, exceptions index for exceptions). "Goes with" for an exception comes from its own SPDX page.

| SPDX identifier | Full name | License or exception | OSI | FSF | Blue Oak | Remark |
|---|---|---|---|---|---|---|
| AMD-newlib | AMD newlib License | license | no | no | not listed | |
| Advanced-Cryptics-Dictionary | Advanced Cryptics Dictionary License | license | no | no | not listed | |
| Apache-1.1 | Apache License 1.1 | license | yes | yes | Bronze | |
| Apache-2.0 | Apache License 2.0 | license | yes | yes | Silver | |
| Artistic-1.0 | Artistic License 1.0 | license | yes | no | Lead | non-free (data file says false; gnu.org lists it as nonfree) |
| Artistic-1.0-Perl | Artistic License 1.0 (Perl) | license | yes | no | Lead | gnu.org lists "Artistic License 1.0" as nonfree, and the Perl terms as "Artistic 1.0 or GPL". My inference: the FSF does not count this text alone as free |
| Artistic-2.0 | Artistic License 2.0 | license | yes | yes | Bronze | |
| Artistic-dist | Artistic License 1.0 (dist) | license | no | no | not listed | |
| Autoconf-exception-2.0 | Autoconf exception 2.0 | exception | exception | exception | exception | Goes with GPL 2.0 (only or later), per page note |
| Autoconf-exception-3.0 | Autoconf exception 3.0 | exception | exception | exception | exception | Goes with GPL 3.0 |
| Autoconf-exception-generic | Autoconf generic exception | exception | exception | exception | exception | Goes with the GPL; no version named |
| Autoconf-exception-generic-3.0 | Autoconf generic exception for GPL-3.0 | exception | exception | exception | exception | Goes with GPL 3.0 |
| Autoconf-exception-macro | Autoconf macro exception | exception | exception | exception | exception | Goes with the GPL; no version named |
| BSD-2-Clause | BSD 2-Clause "Simplified" License | license | yes | yes | Silver | |
| BSD-2-Clause-Views | BSD 2-Clause with views sentence | license | no | no | Silver | gnu.org calls a "FreeBSD license" (2 clauses) free. My inference that it may be this text. Not confirmed |
| BSD-2-Clause-first-lines | BSD 2-Clause - first lines requirement | license | no | no | not listed | |
| BSD-3-Clause | BSD 3-Clause "New" or "Revised" License | license | yes | yes | Bronze | |
| BSD-3-Clause-Clear | BSD 3-Clause Clear License | license | no | yes | Bronze | |
| BSD-3-Clause-Open-MPI | BSD 3-Clause Open MPI variant | license | yes | no | Bronze | |
| BSD-3-Clause-Tso | BSD 3-Clause Tso variant | license | no | no | not listed | |
| BSD-3-Clause-acpica | BSD 3-Clause acpica variant | license | no | no | not listed | |
| BSD-3-Clause-flex | BSD 3-Clause Flex variant | license | no | no | not listed | |
| BSD-4-Clause | BSD 4-Clause "Original" or "Old" License | license | no | yes | Bronze | |
| BSD-4-Clause-UC | BSD-4-Clause (University of California-Specific) | license | no | no | Bronze | The SPDX page of BSD-4-Clause says that license "was rescinded by the author on 22 July 1999". How this bears on the UC text: not checked |
| BSD-4.3TAHOE | BSD 4.3 TAHOE License | license | no | no | not listed | |
| BSD-Source-Code | BSD Source Code Attribution | license | no | no | Bronze | |
| BSL-1.0 | Boost Software License 1.0 | license | yes | yes | Silver | |
| Barr | Barr License | license | no | no | Bronze | |
| Beerware | Beerware License | license | no | no | Lead | |
| Bison-exception-2.2 | Bison exception 2.2 | exception | exception | exception | exception | Goes with GPL 2.0 or 3.0 (only or later), per page note |
| Brian-Gladman-2-Clause | Brian Gladman 2-Clause License | license | no | no | not listed | |
| CC-BY-3.0 | Creative Commons Attribution 3.0 Unported | license | no | no | not listed | gnu.org names version 4.0 as free; I saw nothing on 3.0 there. AGENTS.md has its own rule for Creative Commons |
| CC-BY-SA-2.5 | Creative Commons Attribution Share Alike 2.5 Generic | license | no | no | not listed | Same as above |
| CC-BY-SA-3.0 | Creative Commons Attribution Share Alike 3.0 Unported | license | no | no | not listed | Same as above |
| CC-BY-SA-4.0 | Creative Commons Attribution Share Alike 4.0 International | license | no | yes | not listed | gnu.org: free for art and educational works, not for software |
| CC-PDDC | Creative Commons Public Domain Dedication and Certification | license | no | no | not listed | |
| CMU-Mach | CMU Mach License | license | no | no | not listed | |
| CMU-Mach-nodoc | CMU Mach - no notices-in-documentation variant | license | no | no | not listed | |
| EPL-1.0 | Eclipse Public License 1.0 | license | yes | yes | copyleft (weak) | |
| FSFAP | FSF All Permissive License | license | no | yes | Lead | |
| FSFAP-no-warranty-disclaimer | FSF All Permissive License (without Warranty) | license | no | no | not listed | |
| FSFULLR | FSF Unlimited License (with License Retention) | license | no | no | Lead | |
| FSFULLRWD | FSF Unlimited License (With License Retention and Warranty Disclaimer) | license | no | no | not listed | |
| FTL | Freetype Project License | license | no | yes | Bronze | |
| GCC-exception-3.1 | GCC Runtime Library exception 3.1 | exception | exception | exception | exception | Goes with GPL 3.0 |
| GFDL-1.1-or-later | GNU Free Documentation License v1.1 or later | license | no | yes | not listed | A license for documents |
| GFDL-1.2-only | GNU Free Documentation License v1.2 only | license | no | yes | not listed | A license for documents |
| GFDL-1.2-or-later | GNU Free Documentation License v1.2 or later | license | no | yes | not listed | A license for documents |
| GFDL-1.3-only | GNU Free Documentation License v1.3 only | license | no | yes | not listed | A license for documents |
| GFDL-1.3-or-later | GNU Free Documentation License v1.3 or later | license | no | yes | not listed | A license for documents |
| GPL-1.0-only | GNU General Public License v1.0 only | license | no | no | copyleft (strong) | SPDX marks neither column. I saw nothing on version 1 at gnu.org |
| GPL-1.0-or-later | GNU General Public License v1.0 or later | license | no | no | copyleft (strong) | Same as above. "or later" lets a user pick GPL 2.0 or 3.0 (my inference) |
| GPL-2.0-only | GNU General Public License v2.0 only | license | yes | yes | copyleft (strong) | |
| GPL-2.0-or-later | GNU General Public License v2.0 or later | license | yes | yes | copyleft (strong) | |
| GPL-3.0-only | GNU General Public License v3.0 only | license | yes | yes | copyleft (strong) | |
| GPL-3.0-or-later | GNU General Public License v3.0 or later | license | yes | yes | copyleft (strong) | |
| Google-Patent-WebM | Google Additional IP Rights Grant (Patents) - WebM | exception | exception | exception | exception | A patent grant for the WebM codecs. The license it goes with is not named on the SPDX page. gnu.org says WebM is under the Modified BSD license plus a patent license, and calls all of it free |
| HP-1986 | Hewlett-Packard 1986 License | license | no | no | not listed | |
| HPND | Historical Permission Notice and Disclaimer | license | yes | yes | Lead | |
| HPND-Intel | Historical Permission Notice and Disclaimer - Intel variant | license | no | no | not listed | |
| HPND-Markus-Kuhn | Historical Permission Notice and Disclaimer - Markus Kuhn variant | license | no | no | not listed | |
| HPND-SMC | Historical Permission Notice and Disclaimer - SMC variant | license | no | no | not listed | |
| HPND-export-US-acknowledgement | HPND with US Government export control warning and acknowledgment | license | no | no | not listed | `HPND-export-US` (a different name, not in the input) is Lead. The name speaks of export control; I did not read the text |
| HPND-export-US-modify | HPND with US Government export control warning and modification rqmt | license | no | no | not listed | Same as above |
| HPND-export2-US | HPND with US Government export control and 2 disclaimers | license | no | no | not listed | Same as above |
| HPND-sell-variant | Historical Permission Notice and Disclaimer - sell variant | license | no | no | not listed | |
| ICU | ICU License | license | yes | no | Bronze | |
| IJG | Independent JPEG Group License | license | no | yes | Lead | |
| Inner-Net-2.0 | Inner Net License v2.0 | license | no | no | not listed | |
| JSON | JSON License | license | no | no | not listed | non-free (data file says false; gnu.org lists it as nonfree) |
| Kazlib | Kazlib License | license | no | no | Lead | |
| LGPL-2.0-only | GNU Library General Public License v2 only | license | yes | no | copyleft (weak) | |
| LGPL-2.0-or-later | GNU Library General Public License v2 or later | license | yes | no | copyleft (weak) | "or later" lets a user pick 2.1 or 3.0, which are marked free (my inference) |
| LGPL-2.1-only | GNU Lesser General Public License v2.1 only | license | yes | yes | copyleft (weak) | |
| LGPL-2.1-or-later | GNU Lesser General Public License v2.1 or later | license | yes | yes | copyleft (weak) | |
| LGPL-3.0-only | GNU Lesser General Public License v3.0 only | license | yes | yes | copyleft (weak) | |
| LGPL-3.0-or-later | GNU Lesser General Public License v3.0 or later | license | yes | yes | copyleft (weak) | |
| LLVM-exception | LLVM Exception | exception | exception | exception | exception | Goes with Apache-2.0 |
| Latex2e | Latex2e License | license | no | no | not listed | |
| Libtool-exception | Libtool Exception | exception | exception | exception | exception | The text says "exception to the GNU Lesser General Public License" |
| Linux-syscall-note | Linux Syscall Note | exception | exception | exception | exception | A note of the Linux kernel. The text speaks of GPL version 2 only |
| MIT | MIT License | license | yes | yes | Silver | |
| MIT-CMU | CMU License | license | no | no | Bronze | |
| MIT-Khronos-old | MIT Khronos - old variant | license | no | no | not listed | |
| MIT-Modern-Variant | MIT License Modern Variant | license | yes | no | Silver | |
| MPL-1.1 | Mozilla Public License 1.1 | license | yes | yes | copyleft (weak) | |
| MS-PL | Microsoft Public License | license | yes | yes | Silver | |
| NAIST-2003 | Nara Institute of Science and Technology License (2003) | license | no | no | Lead | |
| NCL | NCL Source Code License | license | no | no | not listed | |
| NCSA | University of Illinois/NCSA Open Source License | license | yes | yes | Bronze | |
| NGPL | Nethack General Public License | license | yes | no | not listed | |
| NOSL | Netizen Open Source License | license | no | yes | not listed | |
| NTP | NTP License | license | yes | no | Bronze | |
| OLDAP-2.8 | Open LDAP Public License v2.8 | license | yes | no | Bronze | gnu.org calls version 2.7 free; it did not name 2.8 in what I read |
| OpenSSL | OpenSSL License | license | no | yes | Bronze | |
| OpenVision | OpenVision License | license | no | no | not listed | |
| PCRE2-exception | PCRE2 exception | exception | exception | exception | exception | Page note: "has been used with BSD-3-Clause" |
| Python-2.0 | Python License 2.0 | license | yes | yes | Bronze | |
| Python-2.0.1 | Python License 2.0.1 | license | yes | yes (gnu.org) | not listed | gnu.org: "License of Python 2.0.1, 2.1.1, and newer versions" is free |
| RSA-MD | RSA Message-Digest License | license | no | no | Lead | |
| SMAIL-GPL | SMAIL General Public License | license | no | no | not listed | |
| Sleepycat | Sleepycat License | license | yes | yes | copyleft (strong) | |
| Spencer-86 | Spencer License 86 | license | no | no | Lead | |
| Spencer-94 | Spencer License 94 | license | no | no | Lead | |
| SunPro | SunPro License | license | no | no | Bronze | |
| TCL | TCL/TK License | license | no | no | Bronze | |
| TTWL | Text-Tabs+Wrap License | license | no | no | not listed | |
| Texinfo-exception | Texinfo exception | exception | exception | exception | exception | Goes with GPL 3.0 |
| Unicode-3.0 | Unicode License v3 | license | yes | yes (gnu.org) | Bronze | gnu.org lists "Unicode License v3" as free |
| Unicode-DFS-2015 | Unicode License Agreement - Data Files and Software (2015) | license | no | no | Bronze | gnu.org calls a "Unicode, Inc. License Agreement for Data Files and Software" free; the extract gave no year |
| Unicode-DFS-2016 | Unicode License Agreement - Data Files and Software (2016) | license | yes | no | Bronze | Same as above |
| Vim | Vim License | license | no | yes | Lead | |
| WTFPL | Do What The F*ck You Want To Public License | license | no | yes | Lead | |
| X11 | X11 License | license | no | yes | Bronze | |
| X11-distribute-modifications-variant | X11 License Distribution Modification Variant | license | no | no | not listed | |
| ZPL-2.1 | Zope Public License 2.1 | license | yes | yes | Bronze | |
| Zlib | zlib License | license | yes | yes | Bronze | |
| blessing | SQLite Blessing | license | no | no | Lead | |
| bzip2-1.0.6 | bzip2 and libbzip2 License v1.0.6 | license | no | no | Bronze | |
| curl | curl License | license | yes | no | Bronze | |
| dtoa | David M. Gay dtoa License | license | no | no | not listed | |
| libselinux-1.0 | libselinux public domain notice | license | no | no | not listed | The SPDX name says "public domain notice". AGENTS.md counts a clear public domain statement of the authors as free; I did not read the text |
| metamail | metamail License | license | no | no | not listed | |

## How I read

Access date: 2026-12-30.

**First read, SPDX table.** Batches of about 20 names, in the order of the input file, with the exceptions left out of the batches: `AMD-newlib` to `BSD-4.3TAHOE` (20); `BSD-Source-Code` to `GFDL-1.2-only` (20); `GFDL-1.2-or-later` to `ICU` (20); `IJG` to `NCSA` (20); `NGPL` to `Vim` (20); `WTFPL` to `metamail` (11). `Google-Patent-WebM` was "not on this page", because it is an exception.

**Second read, SPDX data file.** The same names, read from parts of the file that start at characters 0, 90000, 100000, 190000, 200000, 290000 and 300000. The tool gives at most 100,000 characters at a time, and some entries fell outside an answer. I read more parts until each of the 110 licenses had been read in the data file. So the second read covers all 110 licenses, not only a sample.

**Third place, pages of single licenses (29 names).** `Artistic-1.0`, `Artistic-2.0`, `BSD-2-Clause-first-lines`, `BSD-3-Clause-Clear`, `BSD-3-Clause-Open-MPI`, `BSD-4-Clause`, `CC-BY-3.0`, `CC-BY-SA-4.0`, `CMU-Mach`, `FTL`, `GFDL-1.2-only`, `GPL-1.0-only`, `ICU`, `IJG`, `JSON`, `LGPL-2.0-only`, `LGPL-2.1-or-later`, `LGPL-3.0-only`, `MIT-Modern-Variant`, `NAIST-2003`, `NOSL`, `OpenSSL`, `Python-2.0.1`, `Unicode-3.0`, `Vim`, `WTFPL`, `X11-distribute-modifications-variant`, `blessing`, `curl`.
These pages turned out to be weak as a check. The tool showed no label for the approval value, only a bare "true" or "false" on some pages, and no statement about the Free Software Foundation at all. Where a bare "true" appeared, the name was one that both other reads mark as approved. I did not count these pages as a second read of either column.

**Exceptions.** The exceptions index, two reads (12 names, then `Google-Patent-WebM`), and the page of each of the 13 exceptions.

**Blue Oak.** The permissive list was read twice (web page and `list.json`). The copyleft page was read once.

**gnu.org.** Read for doubts. One read of the names and their classes, and one read of selected entries.

### Where two reads differed

- **SPDX table against SPDX data file: no difference** on either column for any of the 110 licenses. (An empty table cell matches "false" or a missing field.)
- **Blue Oak web page against `list.json`:** the lists of names were the same. The tool's own counts differed (Silver 31 and 30, Bronze 130 and 121, Lead 76 and 72). The counts come from the tool, not from the source. The counts in this file are my own.
- **SPDX column against gnu.org:** this is a real difference between sources. The SPDX cell is empty for `Python-2.0.1` and `Unicode-3.0`, but gnu.org calls both free. It may also be so for `Unicode-DFS-2015`, `Unicode-DFS-2016`, `BSD-2-Clause-Views` and `OLDAP-2.8` (see the remarks). So do not read an empty SPDX cell as "the FSF says it is not free".
- One data file answer listed `HPND-export-US`, which is not an input name. I did not use it.
- Two requests to gnu.org and one of them at a second address failed with "429 Too Many Requests". A later request worked.

## What I did not read

- The last 7,312 characters of the gnu.org license list. An FSF rating of a name could be there.
- I did not compare every name with gnu.org. The page uses its own names, not SPDX identifiers. The links between the two that I give in remarks are my own matching.
- The website of the Open Source Initiative (opensource.org). The approval column rests on the SPDX list alone (table and data file, which are not independent of each other: one project publishes both). The same holds for the FSF column, apart from the gnu.org read.
- What the Blue Oak grades mean, and the rules behind them. I read only which names are under which heading.
- The full texts of the licenses. I did not check whether the scanner gave the right name to a text.
- Whether a newer SPDX list or Blue Oak list exists than the versions above.
- A publication date for the two Blue Oak pages and for the gnu.org page: none was read.
