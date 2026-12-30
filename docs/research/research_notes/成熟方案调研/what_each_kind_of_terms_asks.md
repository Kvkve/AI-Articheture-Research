This note was written by `researcher`, an agent, on 2026-12-30, for the list of step 5 of task 9. The main agent and `implementer` did not check its links. It is kept here as it was, apart from this paragraph. A path inside it that begins with `/private/tmp/` was in a scratch folder that is gone.

# What each kind of license terms asks

Access date for every link: 2026-12-30.

## How to read this

- This is not legal advice. It records what the texts ask. Where the answer depends on the law of a country, it says so and stops.
- Web pages came through a fetch tool that returns a summary with short quotes, not the raw page. The full license texts were not read word for word by me. Every statement below rests on that extract. Check the text itself before relying on a detail.
- Marks: **[text]** = what the license text says (from the extract). **[steward]** = what the publisher or a distribution says about it. **[snippet]** = seen only in a search result. **[mirror]** = read on an unofficial copy of a gnu.org page. **[inference]** = my own reading. None of this is measured data.
- Publication dates: the pages did not show one unless it is given below. The version of a license is named instead.
- "Passes on" means giving a copy to someone else. Every sentence in column e is an **[inference]** from column b. It treats a public image registry, or giving the tool to a person, as passing copies on.

## Result in short

| Kind | a. Only runs | b. Passes copies on | c. Limits who or what | d. Patents; end | e. If passed on |
|---|---|---|---|---|---|
| 1. GPL 1, 2, 3 | Nothing | License text, notices, source or (2, 3) written offer; changes and whole work under GPL | No | 3: patent grant. 2: no patent grant, patents can block passing on. 1: silent. Ends on breach; 3 can be cured | Source or offer duty starts |
| 2. LGPL 2.0, 2.1, 3.0 | Nothing | Library source; linked program under own terms if user can swap the library | No | As GPL 2 or 3 | Library source and relinking duties start |
| 3. GFDL 1.1-1.3 | No technical locks on copies made | License text, notices; transparent copy above 100; changes under GFDL | No | No patent clause; ends on breach; 1.3 can be cured | Notices and license go with manuals |
| 4. Artistic 1.0 (Perl), 2.0 | Nothing (1.0: rules for changed copies) | Notices; source or where to get it; rules for changes | No field limit; no fee for the package itself | 1.0: neither. 2.0: patent grant, ends if you sue | Say where the source is |
| 5. MPL 1.1 | Nothing [inference] | Source of covered files, change notes, notices | No | Patent grant; ends on breach (30 days to cure) or patent suit | Source must be offered |
| 6. EPL 1.0 | Nothing | Offer source; license terms; disclaimers | No; extra duty for commercial distributors | Patent grant; ends on breach or patent suit | Source must be offered |
| 7. CC BY 3.0, BY-SA 2.5, 3.0, 4.0 | Nothing for private use | Credit, license link, changes marked; SA: adaptations under same license | No | 4.0: patents not licensed. Ends on breach; 4.0 can be cured | Credit and link go with it |
| 8. BSD 4-clause | Credit line if you advertise it | Notices and disclaimer | **Yes: credit line in advertising** | Silent | Notices go with it |
| 9. OpenSSL | Credit line if you advertise it | Notices, credit lines, name limits | **Yes: credit line in advertising** | Silent | Notices and credits go with it |
| 10. Python stack | Nothing; text says use means agreement | Keep license and notices; summarize changes | No field limit | No patent clause; ends on material breach | Keep license texts |
| 11. Short permissive | Nothing (see section) | Mostly text and notice; Sleepycat: source | No field limit; name limits | Mostly silent; MS-PL: patent grant | Sleepycat: source duty |
| 12. JSON | **Must be used for good** | Notice | **Yes: "Good, not Evil"** | Silent | Limit goes with it |
| 13. Unicode | Nothing | Notice with copies or in documentation | No; name limit | Silent | Notice goes with it |
| 14. WTFPL etc. | Nothing | Nothing or keep notice | No | Silent | Keep notice where asked |

## 1. GNU General Public License

Texts: [GPL-1.0](https://spdx.org/licenses/GPL-1.0-only.html), [GPL-2.0](https://spdx.org/licenses/GPL-2.0-only.html), [GPL-3.0](https://spdx.org/licenses/GPL-3.0-only.html) (all [text]).

**a. Only runs**
- Version 3, section 2: "unlimited permission to run the unmodified Program". One may also make and run changed works that are not passed on. Section 9: no need to accept the license to receive or run.
- Version 2, section 0: running "is not restricted". Section 5: acceptance comes from modifying or distributing.
- Version 1: no separate sentence on running. It sets out duties for copying, changing and distributing. Its section 4 speaks of ending "your rights to use the Program" for copying or distributing outside the license.
- Inside one organization [steward][mirror]: the FAQ says this is not distribution: "the organization is just making the copies for itself" ([FAQ mirror, InternalDistribution](https://www.southampton.ac.uk/~qs2g22/mirror/www.gnu.org/licenses/gpl-faq.html)). The same page says changed versions need not be released (GPLRequireSourcePostedPublic).

**b. Passes copies on**
- All versions [text]: unchanged source may be passed on with notices and a copy of the license. Changed versions carry change notices and go out under the GPL. In versions 2 and 3 this covers the whole work based on the program (v2 section 2; v3 section 5: "the entire work, as a whole"). No extra restrictions may be added (v1 and v2 section 6; v3 section 10).
- Compiled form, version 1 (section 3): with the source, a written offer, or information on where to get it.
- Compiled form, version 2 (section 3): (a) the source with it, or (b) a written offer "valid for at least three years", or (c) passing on the offer you got, only for noncommercial distribution. If the copy is offered from "a designated place", equivalent access to source "from the same place" counts.
- Compiled form, version 3 (section 6): source on a physical medium, a written offer, passing on an offer (occasional and noncommercial), access from the same place, or peer-to-peer. For access from a place, the source "may be on a different server (operated by you or a third party)", with clear directions next to the object code. For "User Products" also information needed to install changed versions.

**c. Who or what**: no limit found. The FAQ says commercial distribution is allowed [mirror, DoesTheGPLAllowMoney].

**d. Patents and end**
- Version 1: no mention of patents. Ends on breach (section 4).
- Version 2: no express patent grant in the extract [inference]. Section 7: if patent or court terms prevent meeting the license, one may not distribute. Section 4: ends automatically on breach; the extract shows no cure.
- Version 3: section 11 gives a "royalty-free patent license" from contributors. Section 8: ends on breach; restored if the breach stops and the holder gives no notice within 60 days, or for a first notice cured within 30 days.

**"Only" and "or later"**: v1 section 7, v2 section 9, v3 section 14. If a program says "or any later version", the receiver may pick that or a later one. If it names no version, the receiver may pick any published version. "Only" means that one version ([v2](https://spdx.org/licenses/GPL-2.0-only.html), [v3](https://spdx.org/licenses/GPL-3.0-only.html)).

**e.** Passing a binary on brings in the source duty (or offer), the license text and notices.

### Additions to the GPL

- [GCC Runtime Library Exception 3.1](https://spdx.org/licenses/GCC-exception-3.1.html): compiled output that combines the GCC runtime library with independent modules may be passed on under terms of your choice that fit those modules. Condition: it was built by an "Eligible Compilation Process" (GCC, alone or with GPL-compatible software).
- [Autoconf exception 2.0](https://spdx.org/licenses/Autoconf-exception-2.0.html): the generated configure scripts may be copied, changed and passed on without following the GPL for them. [Autoconf exception 3.0](https://spdx.org/licenses/Autoconf-exception-3.0.html): the same for Autoconf's output under GPL 3; it is lost for a changed Autoconf that copies more of itself into the output.
- [Bison exception 2.2](https://spdx.org/licenses/Bison-exception-2.2.html): a larger work containing the parser skeleton may go out under your own terms, unless that work is itself a parser generator using the skeleton.
- [Libtool exception](https://spdx.org/licenses/Libtool-exception.html): the Libtool file may go out under the same terms as the program built with it.
- [Linux-syscall-note](https://spdx.org/licenses/Linux-syscall-note.html): programs that only use kernel services through "normal system calls" are not treated as derived works of the kernel.

## 2. GNU Lesser General Public License

Texts [text]: [2.0](https://spdx.org/licenses/LGPL-2.0-only.html) (named "Library General Public License", June 1991), [2.1](https://spdx.org/licenses/LGPL-2.1-only.html), [3.0](https://spdx.org/licenses/LGPL-3.0-only.html).

**a.** Versions 2.0 and 2.1, section 0: running a program that uses the library "is not restricted". Version 3.0 builds on GPL 3 ("incorporates the terms and conditions of version 3"), so section 1 a applies.

**b. Passing the library itself**: as the GPL, with the library and its changes staying under the LGPL. Version 2.0 and 2.1 also let one move a copy to GPL 2 (2.1 section 3).

**b. A program that only links to the library**
- Before linking it is a "work that uses the Library" and on its own is outside the license (2.1 section 5). The linked whole that is passed on is covered.
- It may go out under your own terms, if they allow the customer to change it for own use and to reverse engineer to debug those changes. Give a prominent notice and the license text.
- **Version 2.0** (section 6): also (a) the library source and, for executables, the program's object or source code for relinking, or (b) a three-year written offer, or (c) access from the same place, or (d) check that the user already has them. No shared-library option appears.
- **Version 2.1** (section 6): the same, plus the option of "a suitable shared library mechanism": the program uses a copy of the library already on the user's system and works with a changed, compatible one. So dynamic linking of that kind can meet the condition. Static linking cannot use this option.
- **Version 3.0** (section 4): notice; copies of GPL and LGPL; library notice where the program shows notices; either (4d0) source of the library parts and program code in relinkable form, or (4d1) the shared library mechanism; installation information where GPL 3 would require it.
- The FAQ [mirror, LGPLStaticVsDynamic]: with static linking "you must also provide your application in an object" form or source.
- Small header material only (2.1 section 5; 3.0 section 3) has lighter or no duties.

**c.** No limit found.

**d.** 2.0 and 2.1: end on breach (section 8), no cure shown; patent terms can block distribution (section 11); no express grant [inference]. 3.0: GPL 3 patent and termination rules [inference from the incorporation sentence].

**e.** Source of the library (or an offer) and the relinking condition would apply to the copies passed on.

## 3. GNU Free Documentation License 1.1, 1.2, 1.3

Texts [text]: [1.1](https://spdx.org/licenses/GFDL-1.1-only.html), [1.2](https://spdx.org/licenses/GFDL-1.2-only.html), [1.3](https://spdx.org/licenses/GFDL-1.3-only.html).

- **a.** Version 1.3 section 2 covers copies you make as well as ones you pass on: no technical measures to control "reading or further copying". Its section 1 says acceptance comes from copying, changing or distributing in a way that needs permission.
- **b.** Verbatim copies: keep license and notices, add no conditions. More than 100 copies (section 3 speaks of cover texts and of "Opaque" copies): cover texts, and for opaque copies a "Transparent" (editable) copy with them or at a network place for at least one year. Changed versions: same license, new title, history and notices kept, "Invariant Sections" (parts that may not be changed) left as they are (section 4).
- **c.** No field-of-use limit.
- **d.** No patent clause found (1.3). Ends on breach (section 9). 1.3 lets a breach be cured (60 days, or 30 days after first notice); 1.1 and 1.2 showed no cure. 1.3 adds section 11, on relicensing wiki-type collections to CC BY-SA.
- **e.** License text and notices go with the manuals; above 100 copies the section 3 rules may apply.
- [steward] Debian treats GFDL text with no invariant sections as meeting its free-software guidelines, and otherwise not ([Debian wiki](https://wiki.debian.org/DFSGLicenses)).

## 4. Artistic License

Texts [text]: [Artistic-1.0-Perl](https://spdx.org/licenses/Artistic-1.0-Perl.html), [Artistic-2.0](https://spdx.org/licenses/Artistic-2.0.html).

**1.0 (Perl form)**
- **a.** Running: no duty found. Changing one's own copy (clause 3): mark each changed file and do one of: publish the changes; use them "only within your corporation or organization"; rename changed programs and document; or agree otherwise with the holder.
- **b.** Unchanged source with notices (clause 1). Binaries (clause 4): with the standard version and where to get it, or with source, or renamed with documentation, or by agreement.
- **c.** Reasonable copying and support fees are allowed, but no fee "for this Package itself" (clause 5). It may be bundled with commercial software, not advertised as your own product. Holder's name not for endorsement.
- **d.** No patent clause, no termination clause.
- **e.** Source, or where to get the standard version, goes with the binaries.

**2.0**
- **a.** Use and private change "for any purpose without restriction". Clause 10: using, changing or distributing means acceptance.
- **b.** Keep notices. Changed versions: document differences and meet one of three conditions (give back, rename, or compatible terms). Compiled forms: give instructions for getting the source.
- **c.** No field limit. No license fee for the package itself when bundled or linked.
- **d.** Patent grant (clause 13). The license ends if you sue claiming the package infringes a patent.
- **e.** Instructions for getting the source go with it.

**Perl's usual choice** [steward]: "GPL ... either version 1, or (at your option) any later version" or the "Artistic License" ([dev.perl.org](https://dev.perl.org/licenses/)). The receiver picks one of the two.

[steward][mirror] The FSF does not count Artistic 1.0 as free on its own, "because it is too vague" ([license list](https://www.southampton.ac.uk/~qs2g22/mirror/www.gnu.org/licenses/license-list.html)). Debian still counts the original as meeting its guidelines ([Debian wiki](https://wiki.debian.org/DFSGLicenses)).

## 5. Mozilla Public License 1.1, against 2.0

Sources: [MPL 1.1](https://www.mozilla.org/en-US/MPL/1.1/) [text], [MPL 2.0](https://www.mozilla.org/en-US/MPL/2.0/) [text], [2.0 FAQ](https://www.mozilla.org/en-US/MPL/2.0/FAQ/) [steward].

- **a.** No use limit or duty on mere use found in 1.1 [inference]. The FAQ on the MPL (written for 2.0): duties arise only for distribution "outside your organization".
- **b.** 1.1: source copies carry the license (3.1); modified source stays available to those who get the executable, by electronic means "at least twelve (12) months" (3.2); changes and dates documented (3.3); a "LEGAL" file for known third-party claims (3.4); notice in each file (3.5); executables only if these are met, with word of where the source is (3.6); larger works allowed (3.7).
- **c.** No limit on who or what. Section 10 sets terms for U.S. government users.
- **d.** 1.1: patent grant from developer and contributors (section 2). Ends if a breach is not cured within 30 days; patent suits can end rights (section 8).
- **Differences in 2.0**: simpler source duty (tell recipients how to get it, at no more than distribution cost, section 3.2); a built-in way to combine with GPL-family code (3.3), which 1.1 code lacks unless dual licensed; cure rules of 60 and 30 days (section 5); patent suit ends the patent grants (5.2). The 2.0 extract showed no 12-month rule, LEGAL file or per-change record [inference].
- **e.** Source of the covered files must be offered with the executable.

## 6. Eclipse Public License 1.0

[Text](https://spdx.org/licenses/EPL-1.0.html).

- **a.** No duty on use alone found. Users take responsibility for their own use.
- **b.** Source goes out under the EPL with a copy of it. Object code may use your own terms if they fit the EPL, disclaim warranty and liability for contributors, and say source is available (section 3).
- **c.** No use limit. Section 4: someone who puts it in a commercial product must defend other contributors against claims caused by that distribution (not IP claims).
- **d.** Patent grant (section 2). A patent suit over the program ends the patent license; an uncured material breach ends all rights (section 7).
- **e.** Source must be offered and the terms of section 3 met.

## 7. Creative Commons

Texts [text]: [BY 3.0](https://creativecommons.org/licenses/by/3.0/legalcode.en), [BY-SA 2.5](https://creativecommons.org/licenses/by-sa/2.5/legalcode), [BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/legalcode.en), [BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en). [FAQ](https://creativecommons.org/faq/) [steward].

- **a.** FAQ: for personal use, with nothing made available to others, no attribution is needed. ShareAlike applies only if the work "is modified and if the work is shared publicly".
- **b.** All four: credit the author, keep notices, give the license or its link, add no terms or technical locks that take rights away. 4.0 also asks to mark changes. **ShareAlike**: a shared adaptation goes out under the same license, a later version with the same elements, or a listed compatible one. 3.0 says a mere collection that holds the work unchanged is not an adaptation. 4.0 section 4 also covers database rights: a database that takes in a substantial part counts as adapted material. Whether database rights exist depends on the law of the country.
- **c.** No limit on who or what. 3.0 (BY and BY-SA) forbids distorting the work in a way that harms the author's honor or reputation, unless the license or law allows it.
- **d.** 4.0: "Patent and trademark rights are not licensed". 2.5 and 3.0: no patent mention. All end on breach; 4.0 restores rights if cured within 30 days of discovery.
- **Software** [steward]: "We recommend against using Creative Commons licenses for software." CC0 is named as an exception.
- **e.** Credit, license link and (if changed) ShareAlike apply to the shared copies.

## 8. BSD with four clauses

[BSD-4-Clause](https://spdx.org/licenses/BSD-4-Clause.html), [BSD-4-Clause-UC](https://spdx.org/licenses/BSD-4-Clause-UC.html) [text].

- **a.** Use is allowed under the conditions. The advertising clause is not tied to passing copies on: advertising that mentions features or use "must display" a credit line [inference on the scope].
- **b.** Keep notice, conditions and disclaimer in source; reproduce them in documentation for binaries. No name use for endorsement.
- **c.** Yes, one duty: the credit line in advertising. No limit on field of use.
- **d.** Nothing on patents or termination in the extract.
- **1999**: a letter of 22 July 1999 from UC Berkeley says licensees "are no longer required to include the acknowledgement", and deletes that paragraph from the affected BSD Unix files ([copy of the letter at SPEC](https://www.spec.org/hpg/hpc2021/Docs/licenses/BSD-Change-1999.txt), read). This speaks for the University's code. That it does not remove the clause from other authors' four-clause files is [inference]. (The SPDX BSD-4-Clause page carries a note that "the author" rescinded it; read that as the University.)
- [steward][mirror] FSF: the clause is a flaw, "not fatal"; the license is still free.
- **e.** Notices go into the documentation of the copies.

## 9. OpenSSL and SSLeay licenses

[Text](https://spdx.org/licenses/OpenSSL.html). Both sets of conditions apply together.

- **a.** Advertising that mentions the software must carry the OpenSSL Project credit and the Eric Young credit.
- **b.** Keep notices; reproduce them with binaries; redistributions "of any form" keep the OpenSSL acknowledgment; credit Eric Young as author of parts used; Windows code from the apps directory needs a Tim Hudson credit. The code may not be put under other terms, the GPL included.
- **c.** Yes: advertising credit lines; "OpenSSL" not in the name of a derived product without permission; names not used for promotion. No field limit.
- **d.** Nothing on patents or termination.
- [steward][mirror] FSF: free, but "incompatible with the GNU GPL".
- **e.** Notices and acknowledgments go with the copies.

## 10. Python license stack

[docs.python.org/3/license.html](https://docs.python.org/3/license.html) [text].

- **a. Agreeing by use**: yes. PSF clause 8: "By copying, installing or otherwise using Python, Licensee agrees to be bound". BeOpen has the same kind of sentence. CNRI names clicking "ACCEPT" or copying, installing or using. CWI has none. By the words of the text, running Python counts as agreement. Whether that binds depends on the law of a country. No duty on a mere user was found beyond the terms themselves.
- **b.** Keep the license and copyright notices (PSF clause 2). A changed version made available to others includes a brief summary of changes (PSF clause 3; CNRI too).
- **c.** No limit on who or what. No use of PSF trademarks or names to endorse; CWI names not in publicity.
- **d.** No patent clause found. PSF, BeOpen and CNRI end "upon a material breach". Choice of law: BeOpen names California; CNRI names U.S. federal law and Virginia.
- **e.** License texts and notices go with the copies.

## 11. Short permissive licenses

All [text], from SPDX. "Silent" means the extract showed no clause.

| License | b. Passing on | c. Who or what | d. Patents; end |
|---|---|---|---|
| [ZPL-2.1](https://spdx.org/licenses/ZPL-2.1.html) | Text and notice; **mark changed files with dates** | No field limit; no endorsement names; no trademarks | Silent |
| [Sleepycat](https://spdx.org/licenses/Sleepycat.html) | **More than a notice**: information on how to get complete source of the DB software "and any accompanying software that uses it"; source included or at cost; freely redistributable. Also UC and Harvard BSD-type notices | No field limit; name limit | Silent |
| [MS-PL](https://spdx.org/licenses/MS-PL.html) | Keep notices; source only under MS-PL with its text; compiled form under terms that comply | No field limit; no trademarks. Says: do not use if you do not accept | Patent grant; a patent suit ends that contributor's patent license |
| [Vim](https://spdx.org/licenses/Vim.html) | Unchanged: include license. **Changed: more** (one of five ways, e.g. send changes to the maintainer on request, or GPL 2 or later; mark it in the version screen; keep contact data) | No field limit in the SPDX text | Silent |
| [BSL-1.0](https://spdx.org/licenses/BSL-1.0.html) | Notice; not needed for copies only in compiled object code | No | Silent |
| [NCSA](https://spdx.org/licenses/NCSA.html) | Notice and disclaimer, in documentation for binaries | Name limit | Silent |
| [OLDAP-2.8](https://spdx.org/licenses/OLDAP-2.8.html) | Notices; verbatim copy of the license | Name limit | Silent |
| [curl](https://spdx.org/licenses/curl.html) | Notice | "for any purpose"; name limit | Silent |
| [TCL](https://spdx.org/licenses/TCL.html) | Keep notices; include the notice verbatim | "for any purpose"; U.S. government gets only "Restricted Rights" | Silent |
| [IJG](https://spdx.org/licenses/IJG.html) | Source: include README unaltered, mark changes. **Binary: documentation says it is based in part on the work of the Independent JPEG Group.** A plain-words line also asks an acknowledgement if used in a program | "for any purpose"; no names in advertising | Notes on JPEG patents, no grant; end: silent |
| [FTL](https://spdx.org/licenses/FTL.html) | **Credit in documentation** (required); source keeps license file, changes noted | "for any purpose"; names not for advertising. Says use means acceptance | Patents silent; grant called "irrevocable" |
| [bzip2-1.0.6](https://spdx.org/licenses/bzip2-1.0.6.html) | Keep notice in source; mark altered versions | Name limit | Author's remark on patents, no grant; end: silent |
| [NTP](https://spdx.org/licenses/NTP.html) | Notice in all copies and supporting documentation | "for any purpose"; name limit | Silent |
| [HPND](https://spdx.org/licenses/HPND.html) | Notice in copies and supporting documentation | "for any purpose"; name limit | Silent |
| [X11](https://spdx.org/licenses/X11.html) | Notice | Name of X Consortium not in advertising | Silent |

**HPND export forms** [text]: [HPND-export-US](https://spdx.org/licenses/HPND-export-US.html) adds that export from the United States "may require a specific license" and that the exporter must get it first; permission is given "within that constraint" ([export2](https://spdx.org/licenses/HPND-export2-US.html) words it so). Variants add duties: [-modify](https://spdx.org/licenses/HPND-export-US-modify.html) asks to label changed versions; [-acknowledgement](https://spdx.org/licenses/HPND-export-US-acknowledgement.html) asks to credit the University of Southern California. What export law asks depends on the law of the country.

**a. for this group**: no duty on a mere user was found, apart from the IJG and FTL wording above on acknowledgement ([FTL](https://spdx.org/licenses/FTL.html) says one "must acknowledge somewhere in your documentation").

**e.** For most: keep the text and notice with the copies. Sleepycat, Vim (changed), ZPL (changed), IJG and FTL ask for more, as above.

## 12. JSON License

[Text](https://spdx.org/licenses/JSON.html): an MIT-like grant and notice duty, plus "The Software shall be used for Good, not Evil." No patent or termination clause.

- **a.** The sentence is about use, so it reaches someone who only runs it [inference]. What "Good" and "Evil" mean is not defined in the extract.
- **b.** Keep the copyright and permission notice.
- **c.** Yes: it limits what the software may be used for.
- **d.** Silent.
- **e.** The limit goes to the receiver with the copy.
- **FSF** [mirror]: nonfree, because the rule restricts use ([license list](https://www.southampton.ac.uk/~qs2g22/mirror/www.gnu.org/licenses/license-list.html)).
- **Debian** [steward]: listed as incompatible with its guidelines, with work to remove it ([wiki](https://wiki.debian.org/DFSGLicenses)). A debian-legal post of 1 May 2015 by one participant (Ben Finney) calls the clause a clear violation of guideline 6 ([post](https://lists.debian.org/debian-legal/2015/04/msg00035.html)).
- **Fedora** [snippet]: the JSON License is on the [Not-Allowed Licenses](https://docs.fedoraproject.org/en-US/legal/not-allowed-licenses/) page. The page itself was blocked, so the reason was not read.

## 13. Unicode licenses

[DFS-2015](https://spdx.org/licenses/Unicode-DFS-2015.html), [DFS-2016](https://spdx.org/licenses/Unicode-DFS-2016.html), [Unicode-3.0](https://spdx.org/licenses/Unicode-3.0.html) [text].

- **a.** No duty on use alone. 3.0 says that downloading, installing, copying or using means you accept.
- **b.** 2015: notice with all copies **and** in associated documentation, and clear notice in each modified file. 2016 and 3.0: notice with all copies **or** in documentation.
- **c.** No field limit; holder's name not used to promote.
- **d.** No patent grant, no termination clause.
- **e.** The notice goes with the copies.

## 14. One line each

- [WTFPL](https://spdx.org/licenses/WTFPL.html): do what you want; no other condition on the software.
- [Beerware](https://spdx.org/licenses/Beerware.html): keep the notice; the beer is a wish, not a duty.
- [blessing](https://spdx.org/licenses/blessing.html): "The author disclaims copyright"; SQLite says its code and documentation are dedicated to the public domain ([sqlite.org](https://sqlite.org/copyright.html)) [steward].
- [FSFAP](https://spdx.org/licenses/FSFAP.html): copy and pass on, changed or not, keeping the copyright notice and this notice.
- [FSFULLR](https://spdx.org/licenses/FSFULLR.html): unlimited copying and passing on, changed or not, as long as the notice is kept.

## What I did not read

- **gnu.org**: every direct request returned "429 Too Many Requests" (license texts, FAQ, license list). License texts were read at SPDX. FAQ and license list were read on an unofficial [University of Southampton mirror](https://www.southampton.ac.uk/~qs2g22/mirror/www.gnu.org/licenses/), whose date is unknown. The mirror pages were read only up to the tool's first 100,000 characters.
- The raw, full wording of any license. Only extracts.
- FSF, Debian and Fedora views on most licenses other than those named above. OSI pages: not read.
- Fedora's page and reason for JSON (blocked); Fedora's license data file (not found).
- The Creative Commons FAQ does not, in the parts read, say how CC 2.5 or 3.0 treat patents.
- The FAQ answer on commercial use beyond the one line quoted, and on private modification under Artistic or CC beyond the above.
- A termination cure rule for GPL 1, 2, LGPL 2.x, GFDL 1.1, 1.2: none showed in the extracts. Absence in an extract is weaker than absence in the text.
- Criticism and failure reports beyond the FSF, Debian and Fedora remarks above: not searched.
- Vim's own "charityware" request: not in the SPDX text read.
- How any court in any country reads these terms: not researched.
