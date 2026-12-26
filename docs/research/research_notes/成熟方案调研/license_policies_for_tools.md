# Published policies on the licenses of tools that a project only runs

Written 2026-12-26. All links were read on 2026-12-26.

## How to read this note

- **(unverified)** means the statement rests on a summary, not on the text itself. The fetch tool passes each web page through a small model. So almost every statement here is unverified. Short quotes are as that tool returned them.
- **(search only)** means I saw only a search result summary. It is also unverified.
- **(inference)** is my own reasoning.
- **(read)** means I read the text itself. Only one document is in this group: the CNCF board resolution of 2026-02-13.
- Kind of evidence: each policy is the publisher's own statement of its rule. It is not measured data. Kinds are labelled in the criticism part.
- "Date" is the date of last change where the page gave one.

## Short answer

- The project's rule is closest to **OpenStack**. (inference)
- Most policies split "what we pass on" from "what we only run". OpenStack, Apache, Eclipse and Mozilla say so. (unverified)
- None that I found has a written rule for the parts inside a tool. CNCF has one case decision that looked at them. (inference from what I read)
- The rule is looser than some policy on copyleft parts, on parts with no own notice, on approval, on fonts and content, and on public domain (not clear). Details are in part 9.

## The policies, one by one

The numbers 1 to 7 are the questions of the brief.

### OpenStack, "Licensing requirements"

1. OpenStack Technical Committee. https://governance.openstack.org/tc/reference/licensing.html . Source: https://raw.githubusercontent.com/openstack/governance/master/reference/licensing.rst . Date 2025-06-30. Text license CC BY 3.0. (unverified)
2. Yes. Besides Infrastructure projects, any license approved by the Open Source Initiative (OSI) is allowed for tools that are "run with or on OpenStack projects only during validation or testing phases". The example is a source code linter. (unverified)
3. A GPL or AGPL tool such as a linter falls under "any OSI license". GPL and AGPL **libraries** used in validation or testing are a gray area. Each case is judged, on the legal-discuss list. Libraries that the product depends on must not be GPL or AGPL. (unverified)
4. Nothing on parts inside a dependency. (unverified)
5. Nothing on no license or public domain. (unverified)
6. Nothing on non-commercial terms, fonts, data or Creative Commons. (unverified) A non-commercial license is not OSI approved, so it is not covered by the permission for tools. (inference)
7. OSI. (unverified)

### Apache Software Foundation, third party license policy

1. ASF Legal Affairs. https://www.apache.org/legal/resolved.html . No single date. Footer says 2026. Text license Apache-2.0. (unverified)
2. Yes. "using a GPL'ed tool during the build is okay". Including GPL source is not. A component under a prohibited license may be relied on if its terms do not affect the license of the product. (unverified)
3. GPL, LGPL and AGPL are "Category X". They may not be distributed. Use as a build tool is allowed. A component under such a license is also allowed for an optional feature that the user installs. (unverified)
4. I found no rule on parts inside a dependency of a tool. For releases, license texts and notices of bundled parts are needed. (unverified)
5. Public domain works may be included, with attribution and evidence, such as an author's dedication. CC0 is treated the same way. Unclear cases go to legal-discuss. No statement on works with no license. (unverified)
6. Creative Commons non-commercial terms are Category X. Some fonts (SIL Open Font License, Ubuntu Font License, IPA) may be included only in binary form. CC BY-SA pictures and video may be included unmodified. Data that allows only unchanged copies must not be stored in source, but a build may download it. (unverified)
7. Its own three lists (A, B, X). The base test is the Open Source Definition, and no large restriction beyond Apache-2.0. (unverified)

### Eclipse Foundation

1. Eclipse Foundation.
   - Handbook source, chapter on intellectual property: https://eclipse.googlesource.com/dash/org.eclipse.dash.handbook/+/refs/heads/master/source/chapters/ip.adoc . No date seen. (unverified)
   - Old wiki page: https://wiki.eclipse.org/Development_Resources/IP/Test_and_Build_Dependencies . Date 2018-10-01. Read-only. "All Rights Reserved". (unverified)
   - The published handbook (https://www.eclipse.org/projects/handbook/ , EPL-2.0) is very long. I did not reach the matching passages there. So I cannot say that the source file above matches it.
2. Yes. "Test and build dependencies are those third-party libraries and tools that are considered non-distribution." They may sit on the build server, but not on download or source servers. The project should list them, how they are got, and their licensing. They are declared as "works with" dependencies in one review request, with "various" as the license. The project's management committee approves. (unverified)
3. I found no rule on a GPL tool. Proprietary tools come under a separate board resolution (old wiki), which I did not read. (unverified)
4. For "prerequisites" (needed for core function), the dependencies of a dependency count too, and each license is checked. I found no rule on parts inside a build or test tool. (unverified)
5. For prerequisites, "NOASSERTION", no declared license, or a low score in the ClearlyDefined database leads to a manual review. Whether this applies to build tools is not clear. Nothing seen on public domain. (unverified)
6. Nothing seen on non-commercial terms, fonts or data licenses. (unverified)
7. Its own approved license list. (unverified)

### CNCF (Cloud Native Computing Foundation)

1. CNCF Governing Board. Allowlist policy: https://github.com/cncf/foundation/blob/main/policies-guidance/allowed-third-party-license-policy.md (adopted 2018-05-01). Attribution guidance: https://raw.githubusercontent.com/cncf/foundation/main/policies-guidance/recommendations-for-attribution.md (no date). Text license not found. (unverified)
2. Partly.
   - The attribution guidance says that for build and test tooling, "notice and attribution requirements typically will not apply". (unverified)
   - The allowlist text does not mention tools or distribution. It never defines "dependency" or "component". (unverified)
   - In practice the board grants exceptions that name build and test tooling. Resolution of 2026-02-13, https://www.cncf.io/wp-content/uploads/2026/02/CNCF-GB-Results-of-License-Exception-Email-Vote-2026-Feb-13.pdf : an LGPL part that comes in under a web framework was approved as a build-time, install-time, or build and test tooling dependency, only as part of that framework, unmodified, and not statically linked. (read)
   - So CNCF does ask for approval for some things that are only build or test tooling. (inference)
3. GPL and LGPL are not on the allowlist. They need a board exception. (unverified) The case above is LGPL. (read)
4. No general rule. But the resolution above says that the bundled parts of one library change the license that applies to it. (read)
5. The allowlist page names neither no license nor public domain. (unverified)
6. Nothing seen on non-commercial terms, fonts or content. (unverified) The list includes Unicode-3.0 but not other Unicode licenses. (unverified)
7. Its own list, plus Apache-2.0. A part must also be fetched at install or build time or kept unchanged in a third party folder, and be widely used (language standard library, or 12 months old with 10 stars or forks). (unverified)

### Fedora

1. Fedora Project. The docs site refused the tool with a bot protection page. I did not try to get around it. I used the source files in a GitLab repository, which may be older than the live site: https://gitlab.com/fedora/legal/fedora-legal-docs/-/raw/main/modules/ROOT/pages/license-approval.adoc , and beside it `license-field.adoc`, `allowed-licenses.adoc`, `not-allowed-licenses.adoc`. No date seen. `license-field.adoc` is under CC BY-SA 4.0. (unverified)
2. No separate rule for build or test tools. The standards "apply to everything that is made available by the Fedora Project". The license tag of a package lists only what is copied into the built package. (unverified) Fedora is a distributor, so its tools are packages that it passes on. (inference)
3. GPL is allowed. (unverified)
4. Bundled code must still be acceptable to Fedora. The tag covers all licenses of material copied into the built package. The section on bundling is mostly empty. (unverified)
5. Works clearly marked public domain are treated so unless evidence says otherwise (old wiki, https://fedoraproject.org/wiki/Packaging:LicensingGuidelines ). There is an "allowed" identifier for public domain. No rule seen on no license. (unverified)
6. Creative Commons non-commercial licenses are not allowed. Separate lists exist for documentation, content, fonts and firmware. Content may forbid changes. Fonts may forbid selling the font alone. CC0 is allowed for content, not for new code, because of its patent clause. (unverified)
7. Its own lists. It draws on the Free Software Foundation (FSF) and OSI definitions. (unverified)

### Debian

1. Debian Project. https://www.debian.org/doc/debian-policy/ch-archive.html (Policy 4.7.4.1, no date seen). https://www.debian.org/social_contract (version 1.2, 2022-10-01). https://dfsg-new-queue.debian.org/docs/FAQ/REJECT (no date). Text licenses not seen. (unverified)
2. No. Build dependencies of the main part must be free too. The review team's list says a main package must not depend on "a package which isn't in main too". This also covers tests run during the build. (unverified)
3. GPL is free and allowed. (unverified)
4. Yes. Source and license records cover all files, including copies of other projects held inside. (unverified)
5. Every package must carry its license text. Nothing seen on public domain. (unverified)
6. Non-commercial terms break the Debian Free Software Guidelines (no limit on fields of use). Some Creative Commons documentation is non-free and is removed from the source. (unverified) Non-free material goes to a separate area that is not part of Debian. (unverified)
7. Its own guidelines (DFSG). (unverified)

### Mozilla

1. Mozilla Foundation, Source Code License Policy 4.1. https://www.mozilla.org/en-US/MPL/license-policy/ . No date. Footer 2026. "A Creative Commons license", type not named. (unverified)
2. Yes. Product code is what goes into shipped builds. It excludes tools "used merely to build these products". (unverified)
3. GPL is not compatible for product code. Nothing on GPL tools. (unverified)
4. Nothing seen. (unverified)
5. Some small test code is put in the public domain. Nothing on parts with no license. (unverified)
6. Nothing seen. (unverified)
7. Third party code must have a license that meets the Open Source Definition, and product code one that fits with the Mozilla Public License. Import needs a talk with the licensing team. (unverified)

### Google

1. Google Open Source Programs Office. https://opensource.google/documentation/reference/thirdparty/licenses , https://opensource.google/documentation/reference/thirdparty , https://opensource.google/documentation/reference/using/agpl-policy . Date 2026-11-18. Text license CC BY 4.0. (unverified)
2. The license page speaks of software passed outside. I found no exemption for build or test tools. Tools that are checked into the company's third party folder follow its rules. (unverified)
3. AGPL is banned, also on a work computer: "Do not install AGPL-licensed programs on your workstation", unless authorized. (unverified) GPL is "restricted", mainly for what is shipped. (unverified)
4. A package with several licenses is marked with the most restrictive one. Separable parts are split out. (unverified)
5. All third party code must have a license. Public domain needs a case-by-case review first. (unverified)
6. Any Creative Commons non-commercial license is banned. SIL Open Font License is by exception only, for internal use. CC BY-SA is "restricted". Data follows the same rules as code. (unverified)
7. Its own classes of licenses. (unverified)

### Others looked at

- **OpenChain (ISO/IEC 5230)** is a process standard. It defines "supplied software" as what an organization distributes. I saw nothing on build tools. (search only) https://openchainproject.org/news/2020/12/15/openchain-2-1-is-iso5230 . So it gives no rule to compare.

## Public domain, FSF, OSI and Blue Oak

- FSF list, https://www.gnu.org/licenses/license-list.en.html , updated 2026-04-22, CC BY-ND 4.0. Public domain is "not a license". Such material is compatible with the GPL. Code with no license is non-free, unless it is in the public domain. CC0 is not advised for software, as it grants no patent license. Creative Commons non-commercial is listed as non-free. (unverified)
- OSI FAQ, https://opensource.org/faq , no date. Public domain software is "effectively open source" for most practical purposes, but is not under an open source license. OSI does not recommend CC0 for software. (unverified)
- Blue Oak list, https://blueoakcouncil.org/list , no date seen. CC0-1.0, 0BSD and the Unlicense are rated Bronze. The page says nothing on public domain statements. (unverified)

## 8. Table: the five points against each policy

"Stricter" means the policy is stricter than the project's rule. "Looser" means the policy is looser. "Silent" means I found nothing. **Every cell is my judgement from summaries (inference, unverified).**

Points: (1) what counts as a tool. (2a) license of the tool itself. (2b) reading and recording its parts. (3) when to ask. (4) what counts as free, and files with no notice. (5) check again before passing on.

| Policy | 1 | 2a | 2b | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| OpenStack | Agrees | Looser (any OSI) | Silent | Stricter for GPL/AGPL libraries in tests; silent on the rest | OSI only, so stricter; silent on files | Agrees |
| Apache | Agrees | Looser (GPL tool fine) | Silent for tools | Silent for tools; stricter for what is passed on | Own lists; silent on files | Agrees, stricter |
| Eclipse | Agrees | Not clear | Stricter on listing the tools; silent on parts inside them | Stricter (committee approves each) | Own list; silent on files for tools | Agrees, stricter |
| CNCF | Partly stricter | Stricter (short list, maturity test) | Stricter in one case | Stricter (board vote) | Stricter (own list) | Agrees |
| Fedora | Stricter (no tool class) | Looser (GPL fine) | Stricter (all copied material) | Stricter (not allowed, no asking) | Own lists; looser for content that forbids changes | Agrees |
| Debian | Stricter (build deps count) | Looser (GPL fine) | Stricter (all files) | Stricter (kept out of main) | Stricter (own test, per file) | Agrees |
| Mozilla | Agrees | Silent | Silent | Silent for tools | Open Source Definition only; stricter | Agrees |
| Google | Silent or stricter | Stricter for AGPL | Stricter | Stricter (bans, reviews) | Own classes; stricter | Agrees |

## 9. Closest policy, and where the rule is looser

All of part 9 is inference from unverified summaries.

**Closest: OpenStack.** It has the same two levels. The product has a narrow list. A thing used only in validation or testing may use a wider set of free licenses. Differences:

- OpenStack gives the wide set to the **tool itself**. The project keeps its short list for the tool and gives the wide set to the **parts**. So on the tool itself the project is stricter.
- OpenStack says nothing on parts inside a tool. The match is by analogy.
- For the way of working (list the tools and their licensing, never pass them on), Eclipse is also close.

**Looser than OpenStack:**

- A GPL or AGPL **library** that sits inside a tool passes with no question. OpenStack judges GPL and AGPL libraries used in testing case by case. (OpenStack may not mean libraries bundled inside a tool. That is not said.)
- A license that only the FSF or Blue Oak accepts, and OSI does not (CC0 is one example), passes. OpenStack names OSI only.
- Creative Commons content that allows commercial use and changes passes. OpenStack names no such licenses.
- A file with no notice takes the package license. OpenStack says nothing, so this is not strictly looser.

**What the rule lets through that another policy stops or judges:**

| Passes under the rule with no question | Who stops it or judges it |
|---|---|
| AGPL part inside a tool | Google bans installing AGPL programs. OpenStack and CNCF judge case by case (libraries). |
| GPL or LGPL part inside a tool | CNCF needs a board exception, shown for LGPL in build and test tooling. |
| Font under the SIL Open Font License | Google allows it by exception only, internal use. |
| CC0 part that is code | Fedora does not allow CC0 for new code. OSI and FSF do not advise it. |
| File with no notice inside a licensed package | Debian records licenses for every file. Fedora asks for analysis of the source. |
| A tool that needs no one's approval once its license is on the list and its parts are free | Eclipse has a committee approve each build or test dependency. CNCF also asks for maturity (age and use). |
| Content under a copyleft Creative Commons license (BY-SA) | Google marks it "restricted". This matters mostly when passing on. |

**Places where the text of the rule is not clear:**

- **Public domain.** Point 4 lists license approvals. A public domain statement is not a license (FSF). Read strictly, point 3 applies ("no license is named" or "not clear"), so the owner is asked. Read loosely, it is free. The rule should say which. Google reviews such cases. Apache accepts them with evidence.
- **Things fetched when the tool runs.** Point 2 covers what the files "hold or name". A tool may fetch a model, a browser or a data set at first run without naming it in its files. The rule does not clearly reach that.
- **"Or" between the three bodies.** Approval by any one of them is enough. That is wider than each body alone.

**Places where the rule is stricter than several policies** (for balance): the short list for the tool itself; asking about non-commercial parts inside tools (several policies are silent for tools); reading and recording parts, which OpenStack, Apache and Mozilla do not ask for tools; no license that forbids changes for content.

## 10. Criticism and failure reports

No source that I found attacks a looser rule for tools as such. What I found:

- **Package data misses bundled parts.** A project issue reports that a license checker reads only package data, and gives wheels declared BSD or Apache that carry GPL or LGPL libraries. One person's report. (search only) https://github.com/cloudfeaster/jetstream/issues/202 . No date seen.
- **Scanners drop license texts.** Reports on the tool `pip-licenses`. One person's reports. (search only) https://github.com/raimon49/pip-licenses/issues/71 , https://github.com/raimon49/pip-licenses/issues/469 . No dates seen. This supports reading the files, as point 2 asks. (inference)
- **Declared licenses of data are often wrong.** A large audit of datasets reports many missing or too permissive license labels. Measured data. (search only) https://arxiv.org/abs/2310.16787 (2023-10). This weakens "a file with no notice counts as under its package" for data files. (inference)
- **Exemptions can outlive their reason.** A package exempted as "ships nothing" may later be shipped, or change in a new version. Opinion from project pull requests. (search only) https://github.com/JaaJSoft/workspace/pull/1535 . No date seen. Point 5 covers shipping. The rule does not say that parts are read again on upgrade. (inference)
- **Non-commercial terms limit use, not only passing on.** So "we do not distribute it" is no defence for them. (inference) Point 3 handles this.
- **Policy records can be wrong.** In a CNCF issue a staff member noted that an exception file listed the wrong license for one package. One person's report. (unverified) https://github.com/cncf/foundation/issues/617 (closed 2024-05).
- **Even the publishers lack a simple answer.** OpenStack calls GPL libraries in testing a gray area. (unverified)

## 11. What I could not find or could not read

- **No policy was read in full as original text.** All policy pages came through a summary step. Mark them unverified. A person should open the pages that the decision rests on: OpenStack, Apache, Eclipse and CNCF.
- Fedora's live docs site and its newer forge refused the tool. The GitLab copy may be out of date.
- Eclipse: the matching passages of the published handbook, the board resolution on proprietary tools, and the current approved license list were not read.
- CNCF: the charter's IP section was not read. Whether the allowlist covers every test tool is not written down in what I read.
- Linux Foundation: the address I tried gave "not found". Kubernetes: I found no policy of its own beyond CNCF's.
- OpenChain: the standard's text was not read.
- Debian: the policy's wording on public domain was not found. The older review FAQ address gave "not found".
- Blue Oak and OSI: no full statement on public domain dedications beyond what is above.
- No company policy other than Google's was found and checked.
- I found no published rule that is made for the parts inside a tool. I cannot prove that none exists.
- License of the policy text itself is missing for CNCF, Debian and in part Mozilla and Fedora.
- Tool note: one PDF (the CNCF resolution) was saved by the fetch tool into its own cache folder. I did not ask for a download. I read it there.
- I saw no text on a web page that spoke to an AI model.

## Why this note was made

On 2026-12-26 the owner agreed to a rule for a part inside a tool. The check for hand-made parts read the change that puts the rule into `AGENTS.md`, and marked the rule as hand-made: it is a way of working, and nobody had compared it with published policies. The rule "Use mature outside work first" asks for that comparison before a way of working is made. `researcher` made it on the same day, after the rule was written. The text above is its note, unchanged. The five points that it quotes are the rule as it stood at the first read; two sentences were added afterwards, and the last part of this note names them.

## What the main agent checked

The note says that it read every policy through a tool that sums a page up. So the main agent fetched three of the pages as text on 2026-12-26, with `curl`, and read the text itself.

- OpenStack, the source of "Licensing requirements" (https://raw.githubusercontent.com/openstack/governance/master/reference/licensing.rst, 2,145 bytes), in full. It says what the note says. Libraries that an OpenStack project depends on need a license that the Open Source Initiative approves and that does not restrict the distribution of the project; the GPL and the AGPL are named as not fitting. Libraries under the GPL or the AGPL that are used during validation or testing are "a gray area" and are judged case by case. Projects that run as part of the infrastructure may be under any license that the Open Source Initiative approves, and this includes tools that run only during validation or testing, such as a linter.
- The Apache Software Foundation, the page of its policy (https://www.apache.org/legal/resolved.html), two passages. One answer says that using a tool under the GPL during the build is fine, and that including source code under the GPL is not. The part on public domain says that such works may be included, with attribution, when a public domain mark or a suitable dedication by the authors covers them. A third passage, read after the second read of the change: content under CC-BY 2.5, 3.0 and 4.0 is labelled and included in binary form only, and unmodified media under CC BY-SA 2.5, 3.0 and 4.0 may be included.
- CNCF, the file of its allowlist policy (https://raw.githubusercontent.com/cncf/foundation/main/policies-guidance/allowed-third-party-license-policy.md, 3,900 bytes). A search for the words "tool" and "test" finds neither. A component must be fetched at install or build time, or be kept unchanged; what does not meet the list goes to the board as an exception.
- The list of licenses of the Free Software Foundation (https://www.gnu.org/licenses/license-list.html), the entry on public domain: such a work needs no license, and is as good as under a free license with no copyleft.

Not checked by the main agent: what the note says of Eclipse, Fedora, Debian, Mozilla and Google; the resolution of the board of CNCF; the links of the part on criticism; the dates and the licenses of the texts of the policies.

Not read by anybody: the policy template of the OpenChain project (https://openchainproject.org/news/2025/05/14/openchain-policy-template-updated). The check for hand-made parts named it at its second read; the note above covers only the standard of OpenChain.

## What follows for the rule

- The rule follows the split that most of these policies make: what a project passes on, and what it only runs. Closest is OpenStack.
- No policy that was found has a written rule for the parts inside a tool. So these clauses of the rule are the project's own, with that reason: the read and the record of the parts, the three cases in which the owner is asked, and the clause on a file with no notice of its own.
- Where the rule is stricter than OpenStack: the tool itself needs a license of the project's short list, where OpenStack allows any license that the Open Source Initiative approves.
- Where the rule is looser, in four places, as part 9 above lists them: a part under the GPL or the AGPL inside a tool passes with a record only; a license counts as free when one of three lists has it, where OpenStack names the Open Source Initiative only; content under a Creative Commons license that allows commercial use and changed copies passes, where OpenStack names no such license; and a clear statement of public domain counts as a free license, where OpenStack says nothing of it. The owner was told of all four before the merge.
- Two sentences were added to the rule after the reads. A part inside a tool for which no license is named is the one exception to "Do not use anything that has no license": the owner decides. And a clear statement by the authors or the maintainers of a part that it is in the public domain counts as a free license; the note calls the first form of the rule unclear on this. The list of the Free Software Foundation calls such a work as good as under a free license, and the policy of Apache lets such works in when a mark or a dedication by the authors covers them.
- Two things the rule does not say, and the note names them. What a tool fetches when it runs, such as the browser that Playwright downloads. And a new version of a tool: the main agent reads "before the install" as holding for each new version too.
