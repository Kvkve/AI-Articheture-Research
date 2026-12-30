This note was written by `researcher`, an agent, on 2026-12-30, for the list of step 5 of task 9. The main agent and `implementer` did not check its links. It is kept here as it was, apart from this paragraph. A path inside it that begins with `/private/tmp/` was in a scratch folder that is gone.

# Cross-check with OSADL, four policies, and the OCB license

Access date for every link: 2026-12-30. Not legal advice. No recommendation.

Marks: **[full]** read the page itself. **[extract]** a fetch tool gave a summary with short quotes. Quotes in an extract were not checked against the raw page. **[snippet]** seen only in a search result. **[inference]** my own reading.
Kind of evidence: nothing here is measured data. Policies and license texts are the publisher's own statements. Mailing list and bug messages are one person's statement.

## Result in short

1. OSADL checklists are data under CC-BY-4.0. No checklist read has a case for only running. There is no GFDL checklist.
2. Main gaps in the earlier note: LGPL (a shared library still needs the library source if the library is delivered), GPL-3.0 (no written offer for internet delivery), Artistic-2.0 and MPL-1.1 (extra duties).
3. CNCF: speaks to CNCF projects that release images. Packages from a standard package manager may be in an image. Nothing on people who only build and run.
4. Debian: `main` must follow the DFSG and need nothing outside `main`. 2.3 asks a verbatim copy of the license. Nothing seen on license texts that may not be changed.
5. ASF: Google's patent grant is Category A. Facebook "BSD+Patents" is Category X. A GPL tool in the build is "okay".
6. OpenStack: a test-only tool may be under any OSI license. GPL and AGPL libraries are "incompatible". Their use only in testing is a "gray area".
7. OCB license 1: free patent license for open-source software only, not for hardware or for mixing with closed software.
8. OCB patents: Rogaway wrote on 2021-02-26 that he had abandoned them all. Google Patents shows the four listed US patents as expired for unpaid fees.

## The checklists of OSADL

### Terms of the checklists
- License: CC-BY-4.0. The raw data page names it and gives a credit line that starts "A project by the Open Source Automation Development Lab (OSADL) eG". Copyright "2017 - 2024". Page changed 2024-08-13. [extract] [raw data page](https://www.osadl.org/Access-to-raw-data.oss-compliance-raw-data-access.0.html)
- Copies: "You may maintain a local copy" of the files. The page advises fetching again when the timestamp changes. Same page. [extract]
- Newest license checklist: OLFL-1.3, 2026-10-22. The index files are newer (2026-12-30). [extract] [timestamps](https://www.osadl.org/fileadmin/checklists/alltimestamps.json)
- Scope: the notes assume a user who builds the software into a product and conveys it. Running is not treated. Page changed 2024-01-06. [extract] [editorial notes, expanded](https://www.osadl.org/Editiorial-notes-expanded.oss-checklist-notes-expanded.0.html) (the address is spelled this way)
- The page says the lists "very probably lead to license compliance" if followed. [extract]

### Comparison with the "passing copies on" column of the earlier note
Each checklist is at `https://www.osadl.org/fileadmin/checklists/unreflicenses/<ID>.txt`. All are [extract], made by a small model from a nested list. Nesting can be misread. Dates are from the timestamps file.
"Running" column: **no kind below has a use case for only running.** Display duties for interactive programs sit inside delivery of changed software.

| ID (checklist date) | Result against the earlier note |
|---|---|
| GPL-2.0-only (2026-02-12) | Mostly the same. Checklist adds: provide a warranty disclaimer; source with tool chain information and installation scripts; written offer for any third party, 3 years, no profit; same server for internet delivery; date of changes. It does not show the note's option (c), passing on an offer you received. |
| GPL-2.0-or-later (2026-08-04) | Same as GPL-2.0-only. It does not mention the receiver's right to pick a later version. |
| GPL-3.0-or-later (2026-02-12) | **Differs.** Written offer appears only for a physical medium or a device, not for internet delivery, where source must be online at no charge. The note lists "a written offer" without that limit. Checklist adds: offer lasts 3 years or as long as the product is supported; no suing over circumvention; no sublicensing. It does not show "passing on an offer". |
| LGPL-2.1-or-later (2026-02-12) | **Differs.** (a) Shared library option: the checklist still asks for the library source when the library is delivered. The note says dynamic linking "can meet the condition" and does not say this in that line. (b) Headers over 10 lines: the checklist asks GPL-2.0-or-later and source for library and linked work. The note says only that small header material has lighter duties. This point looks strong; check it in the license text (**unverified**). (c) Adds: a changed library stays a library, with dated change notice. Other options (relinkable work, 3-year offer, same server, check the user has it) match. |
| LGPL-3.0-or-later (2026-02-12) | **Differs.** Shared library path also needs the library source. The note's "either (4d0) ... or (4d1)" does not say so. Checklist adds: a case for a "combined library" (give the library uncombined too); no sublicensing; no suing over circumvention. The same page lists Artistic-2.0 as compatible and incompatible (as extracted). |
| Artistic-1.0-Perl (2026-09-28) | Nearly the same for binaries. Checklist adds: warranty disclaimer; no license fee; "do not promote"; do not misrepresent authorship. For an unchanged binary it asks a reference to the original work. For changes it lists three paths; "use only within your organization" is not one (it is not delivery). |
| Artistic-2.0 (2026-09-28) | **Differs.** Adds: if the source pointer stops working, give a new one on request within 30 days, or stop delivering binaries. Adds a case for linked works: give no interface to the package, or give the source pointer. |
| MPL-1.1 (2026-02-12) | **Differs.** 12 months online, or 6 months after a newer version (note has only 12). Must indemnify other contributors when changing license terms or offering services. In this checklist the duty to provide source sits under "IF Software modification"; for an unchanged binary it asks a notice that points to the source. The note says "Source must be offered" without that condition. |
| EPL-1.0 (2026-07-22) | The same (source or delayed source; own terms with disclaimers; commercial distributor indemnifies). |
| BSD-4-Clause (2022-10-08) | The same for notices, advertising line and name limit. The checklist puts the advertising line inside the delivery cases. It neither supports nor denies the note's [inference] that the line applies without delivery. |
| OpenSSL (2026-02-12) | The same. The OpenSSL credit line is required in every delivery; Eric Young's line when advertising; Tim Hudson's if Windows code is included. Name limits appear under "if modified". |
| Python-2.0 (2023-10-17) | Nearly the same. Checklist asks license text and copyright notices both with the copy **and** in the documentation, a change report if changed, and no promotion. |
| Unicode-DFS-2016 (2025-10-24) | The same (notice with copies or in documentation; no promotion). |
| GFDL-1.3 | **No checklist.** The address returned 404 and the [license index](https://www.osadl.org/fileadmin/checklists/all/unreflicenses.txt) (126 entries, [extract]) lists no GFDL. |

## Four policies

### 1. CNCF container image guidance
[page](https://raw.githubusercontent.com/cncf/foundation/main/policies-guidance/container-image-guidance.md). Version 1.0, 2025-06-04. No license stated on the page or seen in the repository [README](https://raw.githubusercontent.com/cncf/foundation/main/README.md). [extract]
- For whom: "CNCF projects should abide by the following guidelines", on choosing base images and releasing images.
- Content: own source, content that "consists of packages included via a standard package manager for the applicable ecosystems", or exceptional cases, to be documented publicly where possible.
- Operating system packages: not named. [inference] They would fall under the package manager wording.
- Base image: "the most minimal base image reasonably necessary", with a public Dockerfile. Prefer base images that make license notices and source available.
- Notices and source: give what license compliance needs, including "corresponding source code where applicable". Base image details to users, best as an SBOM (a list of parts).
- Binary blobs without source: only under a license that permits free redistribution; where compliance is not possible, review by the CNCF Legal Committee and Governing Board.
- Only build and run, pass to nobody: not addressed.

### 2. Debian Policy, the archive
[chapter](https://www.debian.org/doc/debian-policy/ch-archive.html). Manual version 4.7.4.1. No date and no license seen for the page. [extract]
- 2.2.1 `main`: "Every package in main must comply with the DFSG" (Debian's free software guidelines). It "must not require or recommend a package outside of main for compilation or execution" (with an exception for non-default alternatives). It must also meet the policy.
- 2.2.3 `contrib`: packages that follow the DFSG but go with things outside `main`, for example "wrapper packages or other sorts of free accessories for non-free programs".
- 2.2.4 `non-free`: packages that do not comply with the DFSG, or "are encumbered by patents or other legal issues that make their distribution problematic". (2.2.2 is `non-free-firmware`.)
- 2.3: "Every package must be accompanied by a verbatim copy of its distribution license(s)", at `/usr/share/doc/PACKAGE/copyright`. A footnote says the FTP team decides whether the file is enough.
- A text that may not be changed, such as a license text: the extracts showed no sentence on it. **Unverified** as to the raw page.

### 3. ASF 3rd Party License Policy
[page](https://www.apache.org/legal/resolved.html). No page date; footer 2026; page under Apache-2.0. [extract] It governs what Apache projects may include and distribute.
- Google "Additional IP Rights Grant (Patents)" file: listed in **Category A** (may be included).
- Facebook "BSD+Patents": **Category X** (may not be included), under "Other concerns". The PATENTS file "passes along risk to downstream consumers". BSD-4-Clause is listed there too.
- GPL tool in the build: "using a GPL'ed tool during the build is okay, but including GPL'ed source code is not." It stands in the Category X part, under the question on what may not be distributed.
- Field of use: licenses with "Field of use restrictions" are in Category X under "Not OSD-compliant" (examples: Amazon Software License, Redis Source Available License, Business Source License 1.1).
- CC-BY 2.5, 3.0, 4.0: **Category B** (with conditions): label them and "only include them in binary form".
- CC-BY-SA 2.5, 3.0, 4.0: unmodified media may be included, with the attribution clauses met. "Media" means images, video, audio, not source code. Other CC-SA works: ask Legal PMC.
- Also seen: a prohibited component may be relied on if it is needed only for optional features.

### 4. OpenStack licensing requirements
[page](https://governance.openstack.org/tc/reference/licensing.html), last updated 2025-06-30, CC-BY-3.0. Also read the [source file](https://raw.githubusercontent.com/openstack/governance/master/reference/licensing.rst). [extract]
- Libraries a project uses: "must be licensed under an OSI-approved license" that does not restrict distribution of the project.
- "Licenses considered incompatible with this requirement include GPLv2, GPLv3, and AGPL." LGPL and MPL are among the acceptable examples.
- GPL-family libraries used only for validation or testing: a "gray area", reviewed case by case (legal-discuss list).
- Tools run only for validation or testing, and infrastructure tools such as a linter: any OSI-approved license.

## The OCB license

### What "OCB Patent License 1" says
Title "License for Open Source Software Implementations of OCB", January 9, 2013, two pages. **[full]** [license1.pdf](https://www.cs.ucdavis.edu/~rogaway/ocb/license1.pdf)
- Allows: to practice the patented inventions in any open-source software implementation. No charge, worldwide, perpetual, irrevocable. Not exclusive, not transferable, no sublicensing.
- Open source: the source is published, under a license that lets receivers copy, modify and distribute it without fees, or it is public domain (CC0 counts). OSI and Creative Commons licenses as of that date count.
- Limit 1: software only, on a user-programmable general-purpose computer. Not, for example, ASICs, FPGAs, **embedded systems** or IP cores.
- Limit 2: not covered when the OCB code is combined into a larger program with software that is not open source.
- Ends: automatically, if you or an affiliate sue anyone claiming that a use allowed here infringes another patent.
- No warranty. It is a patent license only.
- The Creative Commons wording includes all CC licenses on that site then, so also non-commercial ones. [inference]

### Are the patents in force?
- Rogaway, mailing list, 2021-02-26 (Pacific; 02-27 UTC): "I can confirm that I have abandoned all OCB patents and placed into the public domain all OCB-related IP of mine." [extract] [CFRG message](https://mailarchive.ietf.org/arch/msg/cfrg/qLTveWOdTJcLn4HP3ev-vrj05Vg/) (one person's statement, the patent holder's)
- His [OCB FAQ](https://www.cs.ucdavis.edu/~rogaway/ocb/ocb-faq.htm), updated 2023-02-21: "I intentionally allowed all of my patents to lapse." No permission or payment is needed to use OCB. [extract]
- His [license page](https://www.cs.ucdavis.edu/~rogaway/ocb/license.htm): he "long ago stopped paying my patent-renewal fees". No date on the page seen. [extract]
- Google Patents (a third-party record, not the patent office): [US 7,046,802](https://patents.google.com/patent/US7046802B2/en) lapsed for unpaid fees, effective 2014-05-16. [US 7,949,129](https://patents.google.com/patent/US7949129B2/en) effective 2019-05-24. [US 7,200,227](https://patents.google.com/patent/US7200227B2/en) "Expired - Fee Related". [US 8,321,675](https://patents.google.com/patent/US8321675B2/en) expired for unpaid fees. [extract]
- Patents of others: the FAQ names patents of Jutla (IBM) and of Gligor and Donescu (VDG). Rogaway "never known" whether their claims read on OCB, and only hopes such claims are invalid, expired or not relevant. [extract]
- `libgcrypt` 1.10.1 [LICENSES](https://raw.githubusercontent.com/gpg/libgcrypt/libgcrypt-1.10.1/LICENSES): says OCB "is covered by several patents but may be used freely by most software" and that license 1 suits Libgcrypt. No word on abandonment seen. The master branch [file](https://raw.githubusercontent.com/gpg/libgcrypt/master/LICENSES) read the same way. [extract]
- Debian [copyright file 1.10.1-3](https://sources.debian.org/src/libgcrypt20/1.10.1-3/debian/copyright/): section "OCB license 1" for `cipher/cipher-ocb.c`, same sentences, nothing on abandonment. [extract] The image's exact Debian revision was not checked.
- [Debian bug 879984](https://bugs.debian.org/879984): filed 2017-10-28 by brian m. carlson; the license text was added to the copyright file (1.7.9-2). He wrote that only license 1 fits, and that license 2 "violates the DFSG". Jan Kiszka wrote on 2017-11-06 that this code "seems to effectively downgrade the lib from LGPL to GPL". No answer to that was seen. [extract] Both predate 2021.

### Does a known body rate the text?
| Body | Found |
|---|---|
| SPDX License List 3.29.0 | No ID or name with "OCB" or "Rogaway" in [licenses.json](https://spdx.org/licenses/licenses.json), read in four parts. [extract] ScanCode, a different project, uses `LicenseRef-scancode-ocb-open-source-2013` and calls it "Proprietary Free" ([entry](https://scancode-licensedb.aboutcode.org/ocb-open-source-2013.html)). [extract] |
| Open Source Initiative | Not on the [approved list](https://opensource.org/licenses). [extract] |
| Free Software Foundation | No rating found. The part of an unofficial [mirror of the license list](https://www.southampton.ac.uk/~qs2g22/mirror/www.gnu.org/licenses/license-list.html) that was read (first 100,000 of 107,498 characters) does not name it. Mirror date unknown. [extract] |
| Fedora | In [Red Hat bug 1552033](https://bugzilla.redhat.com/show_bug.cgi?id=1552033), 2018-03-06, Tom "spot" Callaway wrote "OCB patent license is fine" (package pycryptodomex, for Fedora legal). [extract] The current Fedora lists were blocked, so today's status is **unverified**. |

## Not sure
- The LGPL header rule in the OSADL checklist (GPL-2.0-or-later for headers over 10 lines) may be OSADL's way of putting it or a misread of the nesting. Check the raw file and LGPL 2.1 section 5.
- Extracts cannot prove that something is absent: the "not addressed" findings for CNCF, Debian and `libgcrypt`.
- Whether any patent family member outside the US, or from application 13/669,114, is still alive. The license page's list includes it.
- What an abandonment statement and a lapsed patent mean in a given country. This depends on law.
- Whether the written license 1 still matters, now that the holder says the IP is public domain. The pages read do not say.

## What I did not read
- The raw text of any OSADL checklist, policy page or Debian file. Only the OCB license PDF was read in full.
- OSADL checklists for licenses not in the brief (also GPL-3.0-only, LGPL-2.1-only, LGPL-2.0).
- gnu.org directly (the earlier note reports it refused requests; I used the mirror only).
- Fedora's allowed and not-allowed pages and a Fedora legal list thread: "Access Denied" (bot protection). Fedora license data: page did not load, API address returned 404.
- The first address tried for the Debian bug did not answer; the second did.
- USPTO records. Foreign patents. Rogaway's licenses 2 and 3 in full.
- CNCF's allowed license policy (not asked). Criticism of the four policies and of OSADL's checklists: not searched.
- The fetch tool saved the OCB PDF by itself into its own result folder. I kept no other file.
