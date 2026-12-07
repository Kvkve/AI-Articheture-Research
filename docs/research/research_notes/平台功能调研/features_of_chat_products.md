# The features of chat products, and what an internal platform can learn from them

Researcher 8, round 2, second pass. Access date for every source: 2026-12-07.

## Method note

- How I read. My fetch tool passes each page through a small model first. Numbers, dates and quotes below may be slightly off. Treat each as "as reported by the tool". For anything that matters, open the source again.
- Tags. READ means I opened the page or file. SNIPPET means I saw only a search result summary. INFERENCE is my own reasoning. Evidence kinds: MEASURED, VENDOR CLAIM, ONE ACCOUNT.
- Second pass (this version). I filled the "Not read" cells of the first version where one good page settled them. New in this pass: the columns ChatGPT and Claude of table 1.1; the feedback buttons of ChatGPT, Claude, Gemini and Copilot (section 2.10); the administrator rows of ChatGPT Enterprise and Claude Enterprise (table 1.2), now from the vendors' help pages; the cells of Open WebUI and LibreChat in table 1.3; the date of the latest release of the six platforms; spelled-out abbreviations. The takeaways, section 5 and the last section are updated.
- Read in full or in large part (READ): the release notes of ChatGPT Business (first 100,000 of 123,154 characters) and the general release notes of ChatGPT (first 100,000 of 286,977 characters); help pages of OpenAI on custom instructions, shared links, data use, projects, search, data analysis, agent, file uploads, identity, the admin quickstart, retention, and the Compliance API; help pages of Claude on chat search and memory, model choice, upload, voice, images, single sign-on, provisioning, audit logs, custom retention, feedback settings, and the privacy page on training; the changelog of Claude (Nov 24 to Dec 4, 2026 only); the overview page of Microsoft Copilot on Learn and the first 100,000 of 1,071,102 characters of its release notes; the Gemini app admin page and the Workspace overview; the web search page of Anthropic and the Foundry web search page (grep of a saved copy); parts of the Foundry image generation page; the Azure Speech overview; the Anthropic post on its research system; the OpenAI post "How people are using ChatGPT"; the DWP evaluation of Copilot; documentation pages of Open WebUI (chat features, history search, automations, data controls, analytics, folders, web search, features); code of Open WebUI (`models/feedbacks.py`, `routers/evaluations.py`, `RateComment.svelte`, `LICENSE`); code of LibreChat (`schema/message.ts`, `data-provider/src/feedback.ts`, `routes/messages.js`); the LICENSE files of LobeChat, Dify and Onyx; the repository pages and the releases pages of the six platforms.
- Only a snippet (SNIPPET): ChatGPT memory help; ChatGPT edit and branch (forum posts and staff replies); ChatGPT export and canvas; the retention minimum of ChatGPT Enterprise (an OpenAI Academy page); Claude sharing, Cowork, Claude in Chrome, file creation, export, web search and the privacy rules for feedback on commercial plans (search summaries of help pages); Copilot memory admin pages, Copilot chat history, Researcher, Analyst and Notebooks; Gemini Vault, NotebookLM audit logs and the privacy hub; the UK government trials other than DWP; the security advisories of Open WebUI and LibreChat; the Azure guides for Open WebUI and LibreChat; the LibreChat documentation pages for insights and forking.
- Could not open: `anthropic.com/claude/enterprise` (404); `claude.com/product/team` (404); the page on evaluation of Open WebUI at `docs.openwebui.com/features/evaluation/` (404); the Microsoft pages on Copilot memory and on the Copilot chat FAQ (404); `support.google.com/gemini/answer/13278668` (it covers sign-in only). The fetch of `chatgpt.com/business/enterprise` worked but named no SSO or SCIM.
- Still not read: the Claude "Cowork" and "Claude in Chrome" pages themselves (search summaries only); AnythingLLM, LobeChat, Onyx and Dify in depth (further from this product); the full release notes of Copilot after Sep 23, 2026.
- The notes of round 1 on feedback (`cache_feedback_and_learning.md`, section 3) are not repeated. I only add products that it did not read.
- Two readings of the owner's words apply to this file only lightly. "Agent file" and "local files" belong to Researchers 6 and 7. I use the first reading (a file that defines an agent) only in the row "custom agents".
- Checked by the main agent on 2026-12-07:
  - The latest releases, through GitHub's public interface, which gives the full date. Open WebUI v0.13.5 on 2026-11-25. LibreChat v0.8.9 on 2026-11-17, marked pre-release, as is v0.8.8 of 2026-10-01. AnythingLLM v1.20.0 on 2026-11-17. LobeChat v2.3.7 on 2026-12-03. Dify 1.20.0 on 2026-11-18. For Onyx the newest four entries are chart releases of 2026-12-03, so "v5.2.0" rests on the researcher's read. The year is 2026 in every case. The star counts hold. Two repositories have a new address, and the old one redirects: LibreChat is now `LibreChat-AI/LibreChat`, and LobeChat is now `lobehub/lobehub`.
  - The license file of Open WebUI, read as a raw file. The exception is for a deployment where the number of end users "does not exceed fifty (50) within any rolling thirty (30) day period". That is 50 or fewer. So the file and the documentation say the same. The main agent corrected "fewer than 50" in takeaway 7 and in section 4.
  - The public record of the fault in LibreChat, CVE-2026-32625, read through the public interface of the National Vulnerability Database of the United States (published 2026-06-02). The score is 9.6. It affects versions up to and including 0.8.3 and is fixed in 0.8.4-rc1. Any signed-in user could save a setting for a tool server that made the LibreChat server send its own secrets to an outside server, among them the address of the database and the keys behind the sign-in tokens. So this record is no longer a search summary only.
  - Two pages that the main agent opened itself: the Claude privacy page on training [58] and the OpenAI page on the use of data [43]. Section 2.10 holds for both products.
- Added by the main agent on 2026-12-07, from the notes of Researcher 6 (`agent_definitions.md`) and its own read of the page https://help.openai.com/en/articles/20001519-custom-gpt-retirement-and-migration-faq (no date): custom GPTs are being retired. The standard date is 2026-12-11, and their makers are asked to move them to plugins. The row "Custom agents" of table 1.1 names only "workspace agents". The page on the retirement does not mention them, and how the two relate was not found. The share "about 20% of messages go through a custom GPT or a project" in section 3 is of 2025-12, before this change.

### Words used in this file

- Single sign-on (SSO): the user signs in once with the work account, and the product trusts the company's identity system instead of its own password.
- SAML and OpenID Connect (OIDC): two standard ways for a product to ask the company's identity system "who is this person". SAML is older and uses signed XML. OIDC is newer and is built on OAuth.
- SCIM (System for Cross-domain Identity Management): a standard by which the company's user directory creates, changes and removes users in a product by itself. Just-in-time provisioning (JIT) is the weaker kind: the account is created at the first sign-in, and nothing removes it later.
- Identity provider (IdP): the company's system that holds the users, for example Microsoft Entra ID or Okta.
- LDAP: an older directory protocol for looking up users and checking passwords.
- Role-based access control (RBAC): rights are given to roles, and people get roles.
- Model Context Protocol (MCP): an open standard by which a model application calls tools and reads data from separate small servers.
- Retrieval-augmented generation (RAG): the application finds the best pieces of text for a question and puts them into the prompt.
- Data loss prevention (DLP): rules and tools that stop sensitive data from leaving the organization.
- CVE and CVSS: a public number for a known security fault (CVE), and a score from 0 to 10 for how bad it is (CVSS, Common Vulnerability Scoring System).
- Elo score: a rating that goes up when a model wins a comparison and down when it loses, as in chess.
- ACP (Agent Client Protocol): the repository page of Open WebUI says it supports agents "via Agent Client Protocol". I did not read what this protocol does, so I do not describe it further (not verified).
- Compliance API: an interface that lets the organization's own archive and review tools pull chat logs from a vendor.
- Purview: the product of Microsoft for rules on data: labels, retention, audit, and the search of records for legal cases (eDiscovery).
- Langfuse: an open-source tool that records the calls to a model and the scores given to answers.
- DWP: the Department for Work and Pensions, a ministry of the United Kingdom. NBER: the National Bureau of Economic Research, a research organization in the United States.

## Takeaways

1. The one feature that every commercial product and most open-source platforms have, and that this product lacks, is memory plus a way to see and delete it. Memory is also where the administrators' controls are weakest: Claude owners cannot read a user's memory; Microsoft says there is no retention control for Copilot memory (SNIPPET); OpenAI keeps saved memories after a chat is deleted (SNIPPET). Plan the delete function with the memory, not after it.
2. Most of what makes these products "feel big" is a small set of patterns: a model that calls tools (search, fetch, code), a side panel for output, a store of saved facts, a list of past chats, and a project or agent that holds instructions and files. The engineering posts I found show no exotic parts. Anthropic's research feature is one lead agent that plans and spawns parallel workers, and it uses about 15 times the tokens of a chat (READ, vendor engineering post, 2025-06-13).
3. The products that matter to an organization are changing fast. OpenAI's "agent mode" is gone and replaced by "Work", an agent that uses a cloud browser, and on the desktop app local files with permission (READ, OpenAI help). Claude has scheduled tasks that run in the cloud (SNIPPET). Microsoft Copilot Cowork can use the user's Edge browser (READ, release notes, 2026-11-04). Features of this kind come with their own admin switches in every product I read. For this product, the lesson is the switch, not the feature.
4. Feedback buttons are a data question as much as a quality question. In ChatGPT Business and Enterprise, a thumb does not allow training (READ, OpenAI help), and an admin can turn response feedback off. On Claude Team and Enterprise, a thumb may allow Anthropic to use the whole conversation for training and keep it up to 5 years, unless an owner turns off the "Rate chats" setting (READ, Claude privacy page). In ChatGPT personal plans, a thumb can make a chat eligible for training even if the user opted out. Any feedback feature in this product needs a written rule on who can read the comment and whether the chat is attached.
5. Evidence on what workers use is thin and mostly from vendors. The best public study I read is the trial of Copilot at the Department for Work and Pensions of the United Kingdom, DWP below (READ, UK government, 2026-01-29): most common uses were meeting notes, searching for information and summaries. 65% of users said they used it daily. The report itself says the results may overstate the benefit.
6. Sharing needs a decision before it is built. ChatGPT "discoverable" shared links of personal accounts were indexed by Google and the option was removed in August 2025 (SNIPPET of several news reports). The managed plans are stricter: links of ChatGPT Business and Enterprise open only for members of the same workspace (READ), and Claude Team and Enterprise members cannot make public links; the owner has three switches (SNIPPET). A snapshot copy and who may open it are the two choices.
7. Open WebUI is no longer plain open source. Its license (READ, repository file) bars changing the "Open WebUI" branding unless the deployment has 50 or fewer end users in 30 days, or has written permission or an enterprise license. LobeChat's license also needs a commercial license to distribute a derivative work. Dify bars a multi-tenant service without written permission. LibreChat and AnythingLLM are MIT, and Onyx is MIT except its `ee` folders.
8. The open-source platforms with large user groups have had access-control faults in 2026 (SNIPPET): many broken-access-control advisories for Open WebUI, and a 9.6 rated information leak through the MCP setting for LibreChat versions up to 0.8.3. A platform of this kind is a large code base to patch, not only to install. Open WebUI releases about every one to two weeks (v0.13.5 on 25 Nov), which means patching is a regular job.
9. Web search is a decision about where data goes, not about code. The Anthropic web search tool runs on Anthropic's side, costs $10 per 1,000 searches, and lists Claude Haiku 5.5 as supported (READ, vendor docs). Whether the Copilot SDK passes this tool to the Anthropic provider is not tried. The Foundry web search tool sends data outside the Azure compliance boundary, and the Data Protection Addendum does not apply to it (READ, Microsoft Learn, updated 2026-11-24). Image generation on Azure has a request step for older models (READ).
10. For this product, the small features (copy and download, regenerate, a feedback row with an admin off-switch, temporary chats, an export) need only backend and database work. The medium ones (memory, search of past chats, web search, sharing) need a design decision on data and a written approval. The large ones (scheduled tasks, deep research, connectors with each user's own rights, an agent that acts on a computer) need new running parts, and with one replica today, a second kind of process.

## 1. The inventory

Reading the tables. "Yes" means the source says the product has it. "Partly" means something near it. "Not found" means I tried two searches or pages and found nothing. "Not read" means I did not check. The sources are the numbered list in section 7. Plans: ChatGPT Business and Enterprise; Claude Team and Enterprise; Microsoft 365 Copilot with Copilot Chat; Gemini for Google Workspace with NotebookLM (also called Gemini Notebook in the Google pages). Every cell is VENDOR CLAIM unless it says otherwise, because it comes from the vendor's own pages.

### 1.1 The four commercial products

| Feature | ChatGPT (Business, Enterprise) | Claude (Team, Enterprise) | Microsoft 365 Copilot and Copilot Chat | Gemini for Workspace and NotebookLM |
|---|---|---|---|---|
| Projects or workspaces | Yes. Projects with files and instructions; 40 files per project on Business and Enterprise; sharing with workspace members since 2025-09-25; sources from apps added 2026-02-25 [1][44] | Yes. Projects with caching and a retrieval mode for more files [2]; "Projects in beta" for Team and Enterprise, parallel threads (2026-11-30) [3] | Partly. Notebooks (needs a SharePoint or OneDrive license), Pages [4][5] | Partly. Notebooks (NotebookLM) with uploaded sources; Gems [6][7] |
| Custom instructions | Yes. A text field in Settings > Personalization; up to 5,000 characters on Business and Enterprise (1,500 on Free and Go). No admin control described [40] | Yes. Account-wide instructions under Settings, "Your Claude"; skills load only when relevant (SNIPPET) [66b] | Yes. Part of the "enhanced personalization" control [8] | Not found. Gems hold instructions [7]. A search result says the admin has no control over custom instructions (SNIPPET) [75b] |
| Memory | Yes. Business memory with a summary and a way to correct it (2026-06-25) [1]; saved memories and chat history [9] | Yes. Per project and per account; the owner can switch it off, cannot read it [10] | Yes. Admin control "Enhanced personalization"; no retention rule for memory [8] | Not found. The admin page lists only conversation history (3, 18 or 36 months) [75] |
| Search over past chats (a search box) | Yes. "Search across chats, projects, and files" (2026-07-14); search also matches folders and titles (2026-08-07) [42] | Yes. A tool call over past chats; not across projects; paid plans [10] | Partly. Conversation history is kept for 18 months and a chat can be deleted from the list; a search box not found (SNIPPET) [74] | Not found |
| Sharing a conversation | Yes. A link to a whole chat or one answer. In Business, Enterprise and Edu only members of the same workspace can open it. Enterprise admins can turn sharing off. Links can be deleted in Settings; deleting the chat removes its link [41] | Yes. A snapshot. Team and Enterprise members cannot make public links. Owner settings: "Share chats", "Share chats with everyone in your organization" (on by default), "Share chats externally" (off by default) (SNIPPET) [60] | Yes. A link to a whole chat or to one answer; a shared link is a snapshot (SNIPPET) [74] | Yes for Gems and notebooks; admin controls for sharing [7][12] |
| Edit a sent message, branches, regenerate | Partly. Editing an earlier message makes a new branch (staff reply); the retry button is called "Try again". Version arrows have been reported broken by users (SNIPPET, forum posts) [46] | Not found. Only Claude Code (a coding tool) has rewind, branch and fork [help search] | Partly. "Try Again" and "Switch Model" for an alternative answer (release notes, 2026-10-06) [73] | Not found |
| Choose the model | Yes. Model picker; automatic switch from Instant to Thinking was removed for Plus and Pro (2026-09-14); a slider for how much thought a response gets (2026-08-06) [42] | Yes. Click the model name; "More models"; effort levels from Low to Max; on Enterprise an admin may hide models or effort levels and set the default [67] | Yes. Auto, Quick response, Think deeper [4] | Yes. Pro, Thinking, Fast and others; access and limits vary by edition [75] |
| Upload files and images (row only; limits are in Researcher 7's notes) | Yes. Documents, spreadsheets, presentations, images; 512 MB per file, images 20 MB; 80 files every 3 hours; 25 GB per user [52] | Yes. 500 MB per file, up to 20 files per chat; project files 30 MB each [68] | Yes. Upload a file with a prompt [4] | Yes. Listed in the admin page (shown for Education users) [75] |
| Image generation | Yes. ChatGPT Images 2.5 (2026-09-08) and 2.6 (2026-11-04); the DALL-E GPT retired 2026-08-30 [42] | No. Claude cannot produce photos or illustrations; it draws diagrams and charts in HTML and SVG (beta) [65] | Yes. Admin can turn it off [4] | Yes. Daily limits by edition, no admin switch [75] |
| Voice | Yes. A voice model (GPT-Live); the older Advanced and Standard voice retire on 2026-12-11; voice can use plugins (2026-09-23) [42] | Yes. All plans, mobile, desktop, web and Apple Watch; counts toward usage; a workspace admin cannot turn it off, only a request to Support for Enterprise [66] | Not found. Only a voice profile for Teams meetings in the release notes [73] | Yes. "Gemini Live" is listed (shown for Education users) [75] |
| Web search with sources | Yes. On all plans; "View sources" or a Sources button; in a managed workspace the admin enables it by role [49] | Yes. The owner enables it for the workspace in Capabilities; the user turns it on per chat; every response has citations (SNIPPET) [64] | Yes. Admin policy "Allow web search in Copilot" [4] | Not found for the Gemini app. A privacy page mentions "grounding" generally; not read |
| Deep research | Yes. "Deep research" exists; an old mode was removed 2026-03-26 [1] | Yes. "Research" counts toward limits [2] | Yes. Researcher: up to 25 combined queries a month with Analyst (SNIPPET) [5] | Yes. Deep Research, 1 to 5 reports per 4 hours by edition [75] |
| Code execution, data analysis | Yes. Python in a stateful notebook, interactive tables and charts, no outside web calls. Scanned tables are unreliable (OpenAI's own words) [50] | Yes. "Code execution and file creation": makes xlsx, pptx, docx and pdf. On by default for Team, and for new Enterprise organizations; network access off by default (SNIPPET) [62] | Partly. Analyst agent (SNIPPET) [5] | Not found |
| Side panel (artifacts, canvas) | Yes. Canvas opens for output over about 10 lines or on request; edits a highlighted part; web and desktop (SNIPPET) [48] | Yes. Artifacts; can be installed as a desktop app (beta, 2026-11-24); an admin guide for Team and Enterprise [3][62] | Partly. Pages [5] | Yes. Canvas, not in the Workspace mobile app [75] |
| Connectors to organization data | Yes. Synced connectors, "company knowledge" with cited results (2025-10-23); write actions off by default (2026-03-13) [1] | Yes. Connectors, an auto-connect setting for admins (2026-12-01) [3] | Yes. Microsoft Graph and "Work IQ" in the paid license [4] | Yes. Only content the user may open; an admin switch for Google app connections [6][75] |
| MCP | Yes. Custom MCP connectors with search and fetch (2025-11-19); developer mode (2025-10-17) [1] | Yes. MCP skills and background tasks (beta, 2026-11-24) [3] | Yes. Admins can create and deploy custom MCP connectors in the admin center (2026-10-27) [73] | Not found |
| Custom agents | Yes. Workspace agents, generally available 2026-05-21 [1]. Custom GPTs are retired on 2026-12-11 (addition of the main agent in the method note) | Partly. Plugins page for Team (2026-11-30) [3] | Yes. Agents; custom ones are pay-as-you-go in Copilot Chat [4] | Yes. Gems; "Gemini Enterprise" for agents [6][7] |
| Scheduled tasks | Yes. Scheduled tasks (2026-07-09), webhooks (2026-08-25) [1] | Yes. In Cowork: type /schedule; runs in the cloud, so the computer need not be on; a connector set to "Always ask" can stall a run (SNIPPET) [61] | Partly. "AI Workflows" in the Teams Workflows app give scheduled prompts, off by default (2026-11-04); "Autopilot" runs recurring tasks (Frontier preview) [4][73] | Yes. Scheduled actions, at most 10 active [7][75] |
| Agent in a browser or on a computer | Yes. "Work" uses a cloud browser; on the desktop app it may use local files and apps with permission. Admins set Work Cloud, Work Local and browser use separately; the old "agent mode" is gone [51] | Yes. Claude in Chrome and Cowork; on Enterprise an owner must enable them; owners can turn off web search for them (SNIPPET) [61] | Yes. Copilot Cowork can use the user's Edge browser in a separate tab, with the user's sign-ins (2026-11-04) [73] | Not found |
| Feedback buttons | Yes. Thumbs; admins can turn response feedback on or off. Details in section 2.10 [43][53] | Yes. Thumbs; owners can turn it off ("Rate chats"). Details in section 2.10 [58][59] | Yes. Thumbs; six admin policies [14] | Yes. Thumbs, an optional issue category and a comment (SNIPPET) [76] |
| How sources are shown | Yes. Citations; "View sources" [49] | Yes. Citations on web search and on connector answers (SNIPPET) [64] | Not found | Not found |
| Temporary conversations | Yes. Temporary chats skip memory [9] | Yes. Incognito chats; still in organization exports on Team and Enterprise [10] | Yes. Temporary chat is not in history, but may stay under the organization's retention policy (SNIPPET) [74] | Partly. An admin help article "Control temporary chats and chat deletion" exists; its content not read [75b] |
| Export | Partly. Self-service export is not available on Business and Enterprise; requests go to the workspace owner (SNIPPET) [47]. The Compliance API gives logs [17] | Yes. The Primary Owner exports organization data (not the files Claude created); members may export their own chats if the owner turns that on (SNIPPET) [63] | Not found. Copilot Analytics can export adoption numbers [73] | Partly. Notebooks can be exported with Google Takeout; chat export not found (SNIPPET) [75b] |

### 1.2 Administrator features of the four

| Feature | ChatGPT Enterprise | Claude Enterprise | Microsoft 365 Copilot | Gemini for Workspace |
|---|---|---|---|---|
| Single sign-on | Yes. Business and Enterprise; protocol not named on the page (READ) [54] | Yes. SAML and OpenID Connect through WorkOS; Team, Enterprise and Console; DNS TXT record to verify the domain; option "Require SSO for Claude" (READ) [69] | Through Microsoft Entra | Through Google identity |
| Automatic provisioning | Yes. SCIM for Enterprise and Edu; not on standalone Business (READ) [54] | JIT for Team and Enterprise; SCIM sync for Enterprise only. JIT never removes members (READ) [70] | Through Entra | Through Google identity |
| Roles | Yes. Custom roles for users or groups ("Create groups and assign RBAC") (READ) [55] | Yes. Groups, roles, custom roles (SNIPPET and the SCIM page) [16][70] | AI Administrator role [4] | Admin console privileges [12] |
| Audit logs | Yes. Compliance Logs Platform: 30 days kept; the old stateful route removed 2026-06-05 [17] | Yes. Enterprise only. "Export logs" gives the last 180 days: sign-ins, project, conversation and file events with ids; titles and content are not in the file. Customer-managed keys must use the Compliance API (READ) [71] | Audit through Purview; memory actions make no audit entries (SNIPPET) [8] | Yes for notebooks since 2026-09-03; BigQuery export off by default (SNIPPET) [12] |
| Statistics of use | Yes. Workspace analytics and impact surveys (READ, admin quickstart section 9) [55] | Analytics API (SNIPPET) [16] | Usage reports with daily active users, prompts, per-user detail [4] | Not found |
| How long data is kept | Partly. Chats are kept until deleted or removed by a workspace policy; deleted chats go within 30 days (READ) [56]. A minimum of 90 days for a custom policy (SNIPPET, one OpenAI Academy page) [57] | Yes. Enterprise only. Minimum 30 days, no maximum stated; default is indefinite; covers chats, projects and artifacts; not covered: Claude Design, Claude Tag, Managed Agents, cloud sessions started outside a chat (READ) [72] | Purview retention; not for memory (SNIPPET) [8]. Chat history is kept 18 months (SNIPPET) [74] | Yes. The admin sets auto-delete after 3, 18 or 36 months or turns history off (READ); Vault retention and holds (SNIPPET) [7][75] |
| Where data is stored | Data residency in some regions, for example Japan (2026-04-22) [1]; residency is a setup step (READ) [55] | Not read | EU Data Boundary [4] | Notebook data stored globally, no regional choice (SNIPPET) [12] |
| Promise on training | Business, Enterprise and Edu data is not used by default; feedback does not allow training unless the organization has a separate agreement (READ) [43] | Not used by default; the thumbs feedback is an exception unless the owner turns it off (READ) [58] | Enterprise Data Protection, same terms as Exchange mail [4] | Not used for training; for NotebookLM, except feedback (SNIPPET) [6][12][76] |
| Compliance and data loss prevention | Compliance API; partners include Purview and others [17] | Compliance API exists (two help pages named, not opened) [80]; Purview sensitivity labels blocked in the Microsoft 365 connector (2026-12-02) [3] | Purview, restricted discovery in SharePoint [4] | Data loss prevention and eDiscovery [6] |
| Spending limits | Yes. Token agreements: a monthly budget in USD with alerts; credit workspaces: an overage limit (READ) [55] | Yes. Group spend limits and pooled group budgets on Enterprise; usage credits on Team (help page titles only, not opened) [80][2] | Usage-based billing with spending policy [4] | Not found |

### 1.3 The six open-source platforms

Open WebUI and LibreChat are the two closest to this product, so they are read more deeply. AnythingLLM, LobeChat, Onyx and Dify were not read in depth because they are further from this product; their cells are as in the first pass.

| Feature | Open WebUI | LibreChat | AnythingLLM | LobeChat | Onyx | Dify |
|---|---|---|---|---|---|---|
| License (repository page, read today) | Open WebUI License, with a branding condition [19] | MIT [20] | MIT [21] | LobeHub Community License, based on Apache 2.0 with extra conditions [22] | MIT, except `ee` folders [23] | Dify Open Source License: Apache 2.0 plus conditions [24] |
| Latest release on GitHub (year not shown on the page; I read it as 2026) | v0.13.5, 25 Nov [79] | v0.8.9, 17 Nov, marked pre-release [79] | v1.20.0, 17 Nov [79] | v2.3.7, 3 Dec 2026 [79] | v5.2.0, 3 Dec [79] | v1.20.0, 18 Nov [79] |
| Projects or folders | Yes. A folder is a project: a system prompt, knowledge, a default model for all chats in it. Sharing with users or groups needs a permission that is off by default; no public sharing (READ) [77] | Not found. Presets (a saved model, prompt and settings) and agents with files (READ) [26][78] | Workspaces [21] | Resource library [22] | Not read | Not read |
| Memory | Yes. A "Memory and personalization" page exists [77] | Yes, viewable and editable [26] | Not read | Yes, "structured memory" [22] | Not read | Not read |
| Search past chats | Yes. A search window: every word, any order, titles and message text; filters for tag, folder, pinned, archived and shared (READ) [77] | Yes. Message search through Meilisearch (a search engine that runs next to the database) [26][78] | Not read | Not read | Not read | Not read |
| Edit, branches, regenerate | Yes. Edit a prompt and resend: a new version, with arrows to switch. Regenerate in single-model chats. "Fork chat" copies a chat up to a message and needs the `chat.import` permission (READ) [77] | Yes. Message actions copy, edit, rerun, fork, quote and rate; a fork copies a conversation up to or from a message (SNIPPET) [20][78] | Not read | Not read | Not read | Not read |
| Web search with sources | Yes. 28 providers, among them Exa, Tavily, Brave, Serper, Kagi, SearXNG and Bing; admin sets engine, limits and a domain filter; an option makes the user confirm before a query leaves. How sources show: not described on the page (READ) [77] | Yes. Built-in web search; agent search tools include Tavily, Google Search and Azure AI Search, each with its own key (SNIPPET); cited pages [26][78] | Agent can browse [21] | Search through SearXNG in the compose file [22] | Yes [23] | Not read |
| Deep research | Not found. Only a how-to for a research assistant with the Open Terminal add-on (title of a page) [77] | Not found | Not read | Not read | Yes [23] | Not read |
| Code execution | Yes. Python in the browser or through Open Terminal [25] | Yes, sandbox [26] | Not read | Not read | Yes, sandbox [23] | Agent sandbox [24] |
| Side panel | Yes. A page on artifacts exists [77] | Yes. Artifacts (React, HTML, Mermaid) [20][26] | Not read | Pages [22] | Yes. Artifacts [23] | Not read |
| Connectors to data | Knowledge bases | File search with a separate RAG API (retrieval service) [26] | Documents | Not read | Yes. 50+ connectors that sync [23] | Knowledge pipeline [24] |
| MCP | Yes [19] | Yes [26] | Yes [21] | Marketplace of MCP servers [22] | Yes [23] | Yes [24] |
| Custom agents | Yes, via ACP [19] | Yes. No-code agents, subagents, skills [20][26] | Yes [21] | Yes. Teams of agents [22] | Yes [23] | Yes [24] |
| Scheduled tasks | Yes. "Automations": once, hourly, daily, weekly, monthly or a custom repeat rule (RRULE, the calendar repeat format); also by webhook. Each run uses the creator's rights. Needs the "Automations" permission; admins can cap the number, the minimum interval and parallel runs; `ENABLE_AUTOMATIONS` switches it off. Admins cannot pause another user's automation in the interface (READ) [77] | Not found | Not read | Yes. Tasks with schedule [22] | Not read | Not read |
| Voice | Yes. Speech to text, text to speech, hands-free calls [25] | Yes [20] | Not read | Not read | Yes [23] | Not read |
| Image generation | Yes. GPT-Image, Gemini, ComfyUI [25] | Yes [20] | Not read | Not read | Not read | Not read |
| Feedback buttons | Yes (section 2.9) | Yes (section 2.9) | Not read | Not read | Not read | Yes. An API to submit message feedback exists (SNIPPET of a docs page) |
| Single sign-on and provisioning | OAuth, OIDC, "trusted header" sign-in, LDAP and SCIM 2.0; a guide for Entra ID group name sync (READ page titles and features page) [25][77] | OIDC, OAuth, SAML, LDAP, email; Entra page; optional Graph people search (READ) [26][78] | Multi-user mode, Docker only [21] | Not read | Not read | Not read |
| Roles | Roles, groups, per-resource rights [25] | Admin panel for users, groups, roles and permissions; access control for who may see and edit shared agents, prompts and MCP servers (SNIPPET) [26][78] | Multi-user permissions [21] | Not read | Not read | Workspace per tenant [24] |
| Audit logs | Not found. A logging page only; the analytics page is aggregate numbers (READ) [77] | Partly. A `read:audit_log` right covers only a log of permission grants; append-only (SNIPPET) [78] | Not read | Not read | Not read | Monitoring of logs [24] |
| Statistics of use | Yes. Admin analytics: tokens, responses, chats and users per period; per model; per user; filters by group; a per-chat view with tool calls only if admin chat access is on (READ) [77] | Yes. "Admin Insights": conversations, users, messages, tokens; off by default; it shows names, email addresses and the first message of recent chats; a Prometheus exporter is a separate tool (SNIPPET) [78] | Not read | Not read | Not read | Not read |
| Retention settings | Not found. The data controls page has archive and restore; no automatic delete setting (READ) [77] | Partly. A temporary chat is deleted automatically after a set time (period not read); a "forced retention" step runs when feedback is saved (code) (SNIPPET) [78] | Not read | Not read | Not read | Not read |
| Export | Yes for a user's own chats; the feedback export for admins (section 2.9). Admin export of all chats: not found on the page (READ) [77] | Per conversation, one at a time; no admin bulk export found (SNIPPET) [78] | Not read | Not read | Not read | Not read |
| Data store | SQLite by default; a database and Redis for many copies [25][27] | MongoDB (message schema is Mongoose), Meilisearch, a RAG API [code][78] | Not read | PostgreSQL, Redis, S3-style storage [22] | Vector and keyword index, Redis, MinIO [23] | Not read |

## 2. How the features that matter most are built, as far as public

Each paragraph says what the source shows. The vendor's code is closed for the four commercial products, so most of what follows is documentation or an outside person's tests.

### 2.1 Memory

- OpenAI (SNIPPET of a help page): two parts. "Saved memories" are facts the user asks it to keep. "Chat history" lets it use past chats. Saved memories live apart from chats, so deleting a chat does not delete the memory. Temporary chats skip both. The Business release notes of 2026-06-25 add a summary, a "Sources" view and a way to correct memories [1].
- How it works inside: the only public descriptions are two reverse-engineering posts by individuals (SNIPPET). They disagree. One says no vector store and no search over history, only saved facts plus a short summary of recent chats. The other says three systems and reports few checks for duplicates or contradictions. ONE ACCOUNT each. Not confirmed by OpenAI.
- Claude (READ, help page, no date): memory is stored as topics during chats. Sensitive topics (health, politics) are stored only if the user opts in. A periodic pass merges duplicates and moves old items to a "History" section. Each project has its own memory. Owners can switch memory off for the organization, but cannot view or edit a person's memories. Memory entries are in the history export [10].
- Microsoft (SNIPPET): the control is "Enhanced personalization", on by default. Turning it off does not delete anything. Admins can find users' memory with Purview eDiscovery. No admin retention rule for memory. Memory actions make no Purview audit entry [8].
- Open source: Open WebUI and LibreChat have "memory" pages in their feature lists [25][26]. I did not read how they store or inject it.
- INFERENCE for this product: the common shape is "a short list of saved facts per user, put into the prompt, with a page to view, edit and delete". Two items repeat as complaints in the sources: admins cannot read or limit it, and delete rules do not reach it.

### 2.2 Projects

- Claude (READ, help page of plans, no date): documents uploaded to a project are cached, and a retrieval mode (RAG, search over chunks) holds more files than fit in the prompt [2]. A project has its own memory and its own chat search; searches never cross projects [10].
- ChatGPT (READ, release notes and help): a project holds files and instructions, can be shared with workspace members (2025-09-25), keeps project memory inside the project, takes sources from apps (2026-02-25), and holds 40 files on Business and Enterprise [1][44].
- Open WebUI (READ, docs): a folder is a project. A system prompt for every chat in it, knowledge bases and files, a default model. Sharing needs a permission that is off by default, with read or write access, and "clone only" by default [77].
- Reading: a project is "a folder with instructions, files, a memory and a list of chats". That is a table of projects plus a link from each conversation. INFERENCE.

### 2.3 Search over past conversations

- Claude (READ): the search is retrieval over past chats, shown as a tool call in the current chat. Incognito chats are skipped. Paid plans only [10]. This is the clearest public description: the model gets a search tool, and the app decides what the tool can reach (not across projects).
- ChatGPT (READ, release notes): a search box over chats, projects and files (2026-07-14), later also folders and titles (2026-08-07) [42].
- Open WebUI (READ, docs): a plain text search over titles and message text with filters; it covers only the user's own chats [77]. LibreChat uses Meilisearch [78].
- INFERENCE: for this product, the first version of "search my chats" is a SQL search over the stored message text. Today the text is only in SDK session files [from the brief], so the first step would be to store text in the database.

### 2.4 Web search

- Claude API (READ, vendor docs, 2026): a server tool. The API runs the searches and returns results with citations. $10 per 1,000 searches plus the tokens of the results. An organization admin can switch it off in the Console and limit domains. It lists Claude Haiku 5.5 among supported models. It is eligible for zero data retention only with the older version of the tool or with `allowed_callers` set to "direct" (the newer versions use code execution to filter results). On Microsoft Foundry, deployments hosted on Azure support only the basic version [13].
- Microsoft Foundry (READ, Learn, updated 2026-11-24): two paths. A prompt agent uses "Web IQ" directly; a toolbox uses Grounding with Bing Search. Both can cost money and send data outside the Azure compliance boundary. The Data Protection Addendum does not apply to Grounding with Bing, and the page says its use waives elevated government-cloud commitments [28].
- Products: ChatGPT enables web search by role in a managed workspace [49]; Claude owners enable it for the workspace and users turn it on per chat (SNIPPET) [64]; Copilot has an admin policy [4]; Open WebUI lets the admin choose among 28 providers and require a user confirmation before a query leaves [77].
- Whether the Copilot SDK 2.0.1 passes an Anthropic server tool such as `web_search` through the provider: not tried. I did not read the SDK source for this. Researcher 7 or round 1 holds the SDK notes.

### 2.5 Long research tasks ("deep research")

- Anthropic engineering post (READ, 2025-06-13, vendor): a lead agent plans, saves the plan to memory, spawns sub-agents that search in parallel, and a separate agent adds citations. The lead was Claude Opus 4 and the workers Claude Sonnet 4. Agents use about 4 times the tokens of chat, multi-agent systems about 15 times. Token use alone explained 80% of the variance on a browsing benchmark. Early failures: 50 sub-agents for a simple query, endless search for sources that do not exist, a taste for search-optimized content farms. Running state needs checkpoints and retries [29]. MEASURED by its own vendor.
- Limits on the products: Copilot Researcher is capped at 25 combined queries a month with Analyst (SNIPPET); Gemini lists 1 to 5 reports per 4 hours by edition (READ) [5][75]. Limits like these suggest the cost per run is high. INFERENCE.
- Open source: Onyx lists "Deep Research" as a multi-step flow [23]. Not read in depth. For Open WebUI and LibreChat I found no deep research feature.

### 2.6 Connectors to the organization's data

- ChatGPT (READ, release notes): two kinds. "Synced" connectors copy and index content (Notion, Linear, Asana and others). "Company knowledge" searches connected tools (Slack, SharePoint, Google Drive) and gives cited results. Custom MCP connectors with `search` and `fetch` work in company knowledge (2025-11-19). Write actions for Microsoft and Google apps are off until an admin turns them on (2026-03-13). Slack actions have OAuth scope approvals (2026-06-19) [1].
- Claude (READ, changelog): admins can enable auto-connect for matching members; Microsoft Purview sensitivity labels can block content from the Microsoft 365 connector (2026-12-02) [3].
- Microsoft: access scoped by the user's permissions; "Work IQ" and Graph only in the paid license; a free Copilot Chat user must paste or upload content [4].
- Shared pattern (INFERENCE): the connector runs with the signed-in user's own rights, or with a synced copy that carries the permission lists. Both need an app registration and often an administrator's consent. Round 1 and the Azure report list the identity side; I do not repeat it.

### 2.7 Scheduled tasks

- ChatGPT (READ, release notes): tasks that run once, repeat, or watch for changes (2026-07-09); triggered by webhooks from Gmail, Slack, GitHub and shareable inside a workspace (2026-08-25) [1]. On Enterprise, event-triggered tasks must be enabled by an admin first [51].
- Claude (SNIPPET): in Cowork, `/schedule`; runs on Anthropic's servers so the computer need not be on; a connector tool set to "Always ask" can stall an unattended run [61].
- Gemini (READ): at most 10 active actions on higher tiers [75].
- Microsoft: "AI Workflows" in Teams give scheduled prompts, off by default, admins control access (2026-11-04); "Autopilot" is a preview billed by use [4][73].
- Open WebUI (READ, docs): the only one with a public design. Automations are saved prompts run through the normal chat pipeline. Every run uses the creator's account, so the creator's rights decide what it can do. A run can start a new chat each time, continue one chat, file into a folder or post into a channel. Admins can cap counts, interval and parallel runs. A person whose permission is removed gets "Owner no longer permitted to run automations" [77]. This is the best public example of the hard part: whose rights run the job when the person is away.
- INFERENCE for the other products: a store of jobs with a schedule, a worker that wakes up, runs the agent with stored user rights, and writes the result back.

### 2.8 Sharing

- ChatGPT, personal plans (SNIPPET of several news reports, 2025-07-31 to 2025-08-05): a shared link made a copy of the chat. A checkbox "make discoverable" let search engines index the copy. More than 4,500 links were reported in Google, some with personal data. OpenAI removed the checkbox and called it a "short-lived experiment". Deleting the chat did not delete the shared copy; each link had to be removed on its own page. ONE ACCOUNT per report, but many outlets agree.
- ChatGPT, managed plans (READ, help page): links of Business, Enterprise and Edu open only for members of the same workspace, and workspace links can include messages added after sharing. A personal link is a snapshot. Enterprise admins can turn sharing off; deleting a chat removes its link [41].
- Claude (SNIPPET): a snapshot; no public links on Team and Enterprise; three owner switches [60].
- Gemini (SNIPPET): sharing of Gems follows the Drive sharing settings; admins can turn it off for a domain, unit or group [7]. For notebooks the admin has separate sharing options since 2026-09 [12].
- Open WebUI (READ): sharing locally or through the Open WebUI Community; with "Allow replies" a recipient can write into the chat [77].
- INFERENCE: three decisions come first: a link is a copy or a live view; who can open it (signed-in colleagues only, a named group); what happens to the copy when the original is deleted.

### 2.9 Feedback buttons in Open WebUI and LibreChat

I did not repeat the round 1 table. Round 1 read neither platform's code.

**Open WebUI.** READ, code in the repository `open-webui/open-webui`, branch main, read 2026-12-07.
- File `backend/open_webui/models/feedbacks.py`: a table `feedback` with columns `id`, `user_id`, `version`, `type`, `data`, `meta`, `snapshot` (the last three are JSON), `created_at`, `updated_at` (epoch seconds). Inside `data`: `rating` (text or number), `model_id`, `sibling_model_ids`, `reason`, `comment`. Inside `meta`: `strategy`, `chat_id`, `message_id`, `tags`. Inside `snapshot`: a copy of the chat. The form ignores any id or timestamp sent by the browser.
- File `src/lib/components/chat/Messages/RateComment.svelte`: after a thumb, the user can give a score from 1 to 10 (thumb up allows 6 to 10, thumb down 1 to 5), one reason from a fixed list (for thumb down: style, too verbose, not helpful, not factually correct, did not follow instructions, refused when it should not have, lazy, other), a free comment, and tags. A check that would force a reason is commented out.
- File `backend/open_webui/routers/evaluations.py`: for an administrator: a leaderboard of models with an Elo score and top tags, a history per model by day, a paged list of all feedback, an export of all feedback (optionally for one model), and delete of all. A user can read, change and delete only their own rows; an admin can change any row. Note that the `snapshot` copies the chat into the feedback row, so an exported file can hold conversation text. INFERENCE from the field names.
- The analytics page of the docs (READ) says each model's detail view shows "feedback history and common tags" [77].
- Not read: whether the snapshot is made by default.

**LibreChat.** READ, code in `danny-avila/LibreChat`, branch main, read 2026-12-07.
- File `packages/data-schemas/src/schema/message.ts`: no separate table. The message document has an optional `feedback` object: `rating` (`thumbsUp` or `thumbsDown`), `tag` (any type) and `text`. The messages are in MongoDB through Mongoose; the collection name is not stated in this file, so I only infer it is the message collection.
- File `packages/data-provider/src/feedback.ts`: tags are a fixed list that must match the rating. Thumbs down: not matched, inaccurate, bad style, missing image, unjustified refusal, not helpful, other. Thumbs up: accurate and reliable, creative solution, clear and well written, attention to detail. The text is at most 1,024 characters.
- File `api/server/routes/messages.js`: the route `PUT /:conversationId/:messageId/feedback` needs a signed-in user and a setting that turns feedback on. It writes the `feedback` object into the user's own message, or sets it to null to clear it. For endpoints that are not the "Assistants" kind, it also sends a score to Langfuse, on a best-effort basis. It calls a "forced retention" step after saving. The file shows no route for an administrator to list or export feedback.
- Documentation (SNIPPET, librechat.ai Langfuse page): the Langfuse score is true or false, with the tag and comment included. Viewing and filtering then happen in Langfuse. The "Admin Insights" page (SNIPPET) counts conversations, users, messages and tokens, and I saw no mention of feedback in its summary. I could not confirm an in-app view of ratings; treat "none found" as not proven.

Difference, in one line: Open WebUI stores feedback in its own table with a snapshot and gives the administrator a list, an export and a model leaderboard; LibreChat stores it on the message and leaves the viewing to a tool such as Langfuse.

### 2.10 Feedback buttons in ChatGPT, Claude, Gemini and Copilot

What a user can enter, what happens to the rated chat, and what an administrator sees.

| Product | What the user can enter | What happens to the rated conversation | Admin: switch and visibility | Evidence |
|---|---|---|---|---|
| ChatGPT | A thumb. After a thumb down, a menu "Select an issue"; the only issue named on the help page I read is "Safety or Legal concern". Whether a free-text box exists: not stated. A separate "Report" flag exists [53] | Personal plans: sending feedback can make the whole chat eligible for training even if the user opted out. Business, Enterprise and Edu: feedback does not permit training unless the organization has a separate agreement [43] | Admins can turn response feedback on or off in the Admin Console. Whether admins can see the ratings: not found [43] | READ, OpenAI help, no date |
| Claude | A thumb. Whether a reason or text can be added: not stated on the pages I read [59] | Rating sends the whole related conversation (custom styles and preferences included; raw connector content such as Drive or MCP data is left out). Stored up to 5 years; de-linked from the user and customer ids; not combined with the user's other chats. On Team and Enterprise, chats are not used for training by default, but thumbs feedback may be used to train [58] | Primary Owners and Owners can turn off feedback for members with "Rate chats" in Organization settings, Data and Privacy [59][58]. Whether admins can see ratings: not stated | READ, Claude help and privacy pages, no date. One summary says the consumer page covers the 5-year rule and the commercial page repeats it |
| Gemini in Workspace | A thumb, an optional issue category and an open-text comment [76] | Workspace chats and files in the Gemini app are not reviewed by humans or used for training without permission; for Gemini Notebook the page says content is not reviewed even when the user gives thumbs feedback. Consumer users may be reviewed [76] | A switch to turn off feedback collection: not found [76] | SNIPPET of Google pages, no date |
| Microsoft 365 Copilot | Thumbs; with the policy on: comments, screenshots, logs and content samples [14] | Goes to Microsoft; the admin can turn off sending, and the logs and samples [14] | Six policies, default on [14] | READ, Learn, updated 2026-11-16 (from round 1) |

Reading (INFERENCE): all four give an administrator a switch, and none of the four public pages promises that an administrator can read each rating. The two open-source platforms differ here: Open WebUI gives the administrator a list and an export. The data rule that decides whether feedback may carry the chat is set by the vendor in the products and has to be set by the organization in this product.

## 3. What people use

Evidence is thin. Most of it is from vendors or from consumer products.

- OpenAI, "How people are using ChatGPT" (READ, 2025-09-15, vendor, with an outside economist; an NBER working paper): 1.5 million conversations, sorted by automatic tools, consumer plans only. About 30% of use is work and 70% is not. Three quarters of conversations are practical guidance, seeking information and writing. By intent, "asking" is 49%, "doing" 40%, "expressing" 11%. Limits: no business data, automatic labels, and the publisher sells the product.
- Microsoft Copilot Usage Report (SNIPPET, 2025-12, preprint, consumer traffic only, 37.5 million conversations): on desktop, work and technical topics dominate during business hours; on mobile, health leads. Not about use inside a company.
- OpenAI "State of Enterprise AI" (SNIPPET of the report and of news, 2025-12): about 20% of messages in ChatGPT Enterprise go through a custom GPT or a project, and weekly users of these grew about 19 times in the year. VENDOR CLAIM. An outside article gave "70% inside projects"; the report pages I saw did not support it, so I drop it.
- DWP trial of Microsoft 365 Copilot (READ, UK government, 2026-01-29): 3,549 licenses, 1,716 survey answers. Most common uses: meeting notes, searching for information, summaries, then emails and Teams messages. Least used: data analysis. 65% said daily use. 90% said it saved time; a model estimate gave 19 minutes a day over eight routine tasks, largest for searching for information (26), writing emails (25) and summaries (24). Barriers: trust in accuracy and citations, worry about entering confidential data, search returned documents that matched words but not the need, and prompt quality. 89% learned by themselves; users asked for short role-specific training and prompt lists. MEASURED by the government's analysts, but self-reported, licenses not random, no baseline; the report says results may overstate.
- Criticism (SNIPPET): a separate three-month trial at the Department for Business and Trade found no clear productivity gain; some tasks were faster and others slower because the quality was lower; satisfaction was 72%. The cross-government trial (about 20,000 staff) reported 26 minutes a day, self-reported (SNIPPET).
- What I did not find: a study that ranks features (memory, projects, connectors, side panel) by their effect on adoption. The "custom GPT and project" share above is the closest, and it is a vendor number.
- Reading (INFERENCE): at work, the used tasks are reading and writing (summaries, drafts, notes, finding information). The features that serve them are file upload, connectors to where the documents are, and a place to keep instructions (a project or an agent). The DWP barriers are trust and data caution, which point to citations and clear data rules, not to more features.

## 4. Open-source platforms as a reference or a base

Facts below come from the repository pages and files read today (READ) unless marked. Stars are as shown by the page. The release dates come from each repository's releases page; the pages show a day and month without a year, so I read them as 2026.

| Platform | License | Size and activity | What it needs to run | Known security problems | Notes |
|---|---|---|---|---|---|
| Open WebUI | Open WebUI License. Keep the branding, unless 50 or fewer end users in 30 days, or written permission, or an enterprise license. Earlier code keeps older terms (LICENSE_HISTORY). The clause started with v0.6.6 in April or May 2025 (SNIPPET; sources differ on the date) | About 160k stars, 23k forks; latest release v0.13.5 on 25 Nov, before it v0.13.4 on 17 Nov and v0.13.3 on 8 Nov | Official guide for Azure Container Apps (SNIPPET): a separate migration job, sticky sessions, one stable secret key on all copies, external database and Blob storage; SQLite is the default and is unsuitable for many copies (third-party write-up, ONE ACCOUNT) | Many access-control advisories from Nov 2025 to Jun 2026 (SNIPPET): cross-user file read, knowledge-base bypass, an unguarded backend address; one disputed record | The lead is confirmed: the branding condition exists. The documentation says "50 or fewer". The file says "does not exceed fifty (50)", which is the same (corrected by the main agent, which read the file) |
| LibreChat | MIT | About 48k stars, 9.9k forks; latest release v0.8.9 on 17 Nov, marked pre-release (the page marks v0.8.8 of 1 Oct as pre-release too) | MongoDB; community Terraform for Container Apps and Cosmos DB for MongoDB (SNIPPET, not checked); Entra sign-in page exists | CVE-2026-32625, rated 9.6: a user-made MCP setting could make the server connect to an attacker's server and send data; fixed in 0.8.4-rc1 (read by the main agent in the public record; see the method note). Other 2026 items | Closest to this product's shape (agents, MCP, artifacts, memory) |
| AnythingLLM | MIT | About 69k stars; latest v1.20.0 on 17 Nov | Desktop app, or Docker; multi-user only in Docker | Not searched | Not read in depth |
| LobeChat (now "LobeHub") | LobeHub Community License: Apache 2.0 plus extra conditions; a derivative work that is developed and distributed needs a commercial license; the README also shows an Apache badge, which conflicts (the LICENSE file wins) | About 86k stars; latest v2.3.7 on 3 Dec 2026, with nightly builds the same day | Compose with PostgreSQL, Redis, S3-style storage, SearXNG | Not searched | Has moved to "agent teams" and chat-app bots |
| Onyx | MIT, except code in the `ee` folders under a separate enterprise license; terms not read | About 34k stars; latest v5.2.0 on 3 Dec | Standard mode: vector and keyword index, Redis, MinIO, workers, inference servers; Lite mode under 1 GB and no document index | Not searched | Strong on connectors and permission-aware search |
| Dify | Apache 2.0 with conditions: no multi-tenant service without written permission (one tenant is one workspace); keep the logo and copyright when you use its frontend | About 163k stars; latest v1.20.0 on 18 Nov | Not read | Not searched | A builder of workflows and apps, not a chat product |

Options for this product, with the cost of each. I do not decide.

1. Keep building, and study one platform per feature. Cost: no license or patch burden; each feature is written by hand; owner stays in control of the design. The features most worth reading in code: Open WebUI's feedback and evaluation tables (section 2.9) and its automations design (section 2.7, where each run uses the creator's rights), LibreChat's message schema and its fork, search and artifact code. License check first: MIT code of LibreChat may be borrowed with a record in `docs/sources.md`; Open WebUI's license is not on the allowed list, so ask the owner before copying any of it. Reading is not copying.
2. Build on one platform (for example LibreChat, MIT) and drop the own frontend. Cost: the own agent layer (the Copilot SDK in `backend/app/agent.py`) would have to be fitted behind it, probably as an endpoint that speaks the OpenAI-style API; the project's learning goal is partly lost; the project then follows an upstream that had a critical flaw in 2026 and many releases. The platform also needs MongoDB and, for many copies, more parts than today's one container. INFERENCE.
3. Use one platform only as a test bed to see features, not as the base. Cost: a short setup; no code in the product. It helps to see how people react to memory or artifacts before building them. INFERENCE.

Not found: any account of an organization that ran Open WebUI or LibreChat for hundreds of users on Azure and said what went wrong. Researcher 9 covers published accounts of organizations.

## 5. Candidate features for this product (INFERENCE, not from a source)

The product today: React and TypeScript frontend, FastAPI backend, streaming by Server-Sent Events, two tables, one container with one replica, the Copilot SDK with no tools. The sizes below are my estimate of work, not a measured one. The second pass changed these rows: feedback (an admin off-switch and a rule on the chat copy), sharing (two plan-level models), export, scheduled tasks (the Open WebUI design), and a new row "Admin switches".

### Small

| Feature | Backend | Frontend | Contract of the API | Database | Azure and requests |
|---|---|---|---|---|---|
| Copy button, download an answer as Markdown | None | A button, a file download | None | None | Nothing |
| Regenerate the last answer | A route that re-runs the last user message; needs the SDK to allow it (not checked). ChatGPT and Open WebUI keep the old answer as a version; Copilot offers "Try Again" and "Switch Model" | A button; version arrows are optional | A new route | Maybe a version marker per answer | Nothing |
| Feedback on an answer | A route to save a rating; a configuration flag that turns the buttons off for everyone (all four commercial products have such a switch) | Thumb buttons, a short reason list (Open WebUI and LibreChat use fixed lists) | A route and a message id on each answer | Table with rating, reason, comment, message id, user id, and which prompt version was used (round 1 gives a design). Decide first whether the chat is copied into the row (Open WebUI does; Claude sends the whole chat) | Nothing on Azure; a written approval to store chat text and comments, and a rule on who reads them |
| Temporary chat (not kept, no memory) | A flag that skips storing | A toggle | A field on create | A flag, or no row | Nothing. Note: in Claude on Team and Enterprise, incognito chats still follow retention and export; decide whether a temporary chat here may be logged |
| Export my chats | A route that builds a file | A button | A route | Needs the text in the database (today it is in SDK session files) | Nothing. ChatGPT Business hides self-export and Claude lets owners decide; decide who may export |
| Rename, delete a chat | Small routes | Menu | Routes | Existing table | Nothing |

### Medium

| Feature | Backend | Frontend | Contract of the API | Database | Azure and requests |
|---|---|---|---|---|---|
| Store message text in the database | Write each turn | Show history from the database | History route | Table `messages` | A written approval on keeping chat text; later retention rules (Claude Enterprise: 30 days minimum; ChatGPT: 90 days minimum for a custom policy, per one page) |
| Search my past chats | A search route | Search box | A route | SQL search first; full-text index later (Azure SQL has full-text search; not checked for the trial tier) | Same approval |
| Memory (saved facts per user) | A tool or a step that saves facts; put them in the prompt; a view and a delete route | A page for memory | Routes | Table `user_memory` with a delete flag | Approval on what may be stored, and delete rules; admin cannot read (an option to decide) |
| Projects (instructions and files per group of chats) | Load project text into the prompt | A project list | Routes | Tables `projects`, link from conversations | File storage if files are used (Researcher 7) |
| Web search | A tool, either the provider's server tool or an own tool calling a search service | A "sources" list under an answer | New stream events for sources | Optional log of searches | Section 6 below |
| Share a chat with colleagues | A read-only route and a rule on who may open it | A share dialog | Routes | `shares` table with the group allowed; a snapshot copy column | Needs single sign-on in place first. Two models exist: ChatGPT managed plans (same workspace only) and Claude (snapshot, three owner switches) |
| Choose a model | Allow a list from configuration; an admin list of hidden models (Claude Enterprise does this) | A dropdown | A field on create | Store the model per conversation | May need more model deployments or keys |
| Admin switches in configuration | A settings table or file for feature flags (web search, sharing, feedback, memory) | None, or a small admin page | Routes | Settings table | Every product read has such switches; the roles to use them come from Entra groups |
| Admin page for usage statistics | A route that counts | A page | Routes | Counts from messages | Roles (Entra groups) |

### Large

| Feature | Backend | Frontend | Contract of the API | Database | Azure and requests |
|---|---|---|---|---|---|
| Deep research | A background job, many tool calls, long runs, progress events, a cost cap | Progress view, report view | Job routes or a long stream | Jobs and results tables | A worker process or Container Apps job; quota for tokens; heavy cost (15 times a chat, vendor figure) |
| Scheduled tasks | A scheduler and a worker that run the agent without the user present; stored rights. Open WebUI's design: the run uses the creator's rights, an admin can cap counts and interval and switch it off | A list of tasks | Routes | `scheduled_tasks`, runs | A second kind of process; with one replica, a guard against double runs; a decision on whose rights run the job |
| Connectors to the user's own data (SharePoint, mail) | OAuth on behalf of the user; token store | Consent screens, a connection list | Routes | Token storage, or only Key Vault | Entra app registration, delegated Graph permissions, administrator consent |
| Side panel for documents (artifacts) | Stream a document as a separate part | A panel with versions, safe rendering in a sandboxed frame | A new event type for a document | Versions table | Nothing on Azure; safe rendering is the risk |
| Voice input and output | Token route for the speech service | Microphone code | A route | None | Speech resource (below) |
| Agent that acts in a browser or on a computer | A sandbox, a browser tool | A view of the session | Many | Many | A closed place to run it; strong review. ChatGPT, Claude and Copilot all give admins separate switches for it. Not recommended early. INFERENCE |

Not in this list because they belong to others: file and image upload, edit of documents (Researcher 7); agent definitions (Researcher 6).

## 6. What must be requested

Rows for features that need something on Azure or from an organization. The two earlier reports are `Azure 部署调研.md` and `知识库调研.md`. I name only the sections that the brief names (5.11 single sign-on; 6 lists of what a deployment needs; section 6 of the knowledge report) and I did not re-read every row of them. "New" means I did not see it named there, but I did not check every line.

| Item | What it is | Which approach needs it | When | Rough cost | Who usually approves (INFERENCE) | Cannot change after creation | Earlier reports |
|---|---|---|---|---|---|---|---|
| Web search enabled in the model provider's console | An admin setting in the Anthropic Console. It is on unless an administrator turned it off; domains can be limited (READ [13]) | Provider server tool for web search | With the first build of search | $10 per 1,000 searches plus tokens of results (READ [13]) | Owner of the provider account; security for the data question | Nothing | New |
| A Foundry resource with web search or a Bing connection | Foundry web search: direct "Web IQ" or Bing grounding through a toolbox. A Bing Custom Search setup needs the Contributor role, activated just in time (READ [28]) | Search by Microsoft instead of the provider | If the provider's tool is refused | Not read (the Bing price page was not opened) | Cloud admins; privacy and legal, because the Data Protection Addendum does not apply (READ [28]) | The data path | New |
| A legal answer on search | Written approval that search queries and results may leave the Azure boundary | Either web search path | Before any web search | 0 | Privacy, legal, security | A promise to users | New |
| Image model deployment | A deployment of a `gpt-image` model in Foundry. Newer ones are generally available; older ones need a limited-access application (READ [30]) | Image generation | Later | Not read | Cloud admins; Microsoft for the application | Region and model choice per deployment | New |
| Content filter change | An application to change filters or to allow photorealistic images of minors; enterprise customers auto-approved (READ [30]) | Image generation, only if default filters block real use | Later | 0 | Microsoft | n/a | New |
| Azure Speech resource | A Foundry resource that gives speech to text, text to speech and translation, with keys or sign-in by Microsoft Entra (READ [31]; the sign-in point is a guess from other Azure services) | Voice | Later | Not read | Cloud admins | Region | New |
| A browser microphone and its policy | Browsers ask the user for the microphone; some organizations block it by policy | Voice | With the first voice build | 0 | Desktop and security teams | n/a | New; INFERENCE |
| Written approval to store chat text, feedback comments and memory | A yes from privacy or legal, with a life span, who may read, and whether a rated chat is copied into the feedback row | Memory, search of chats, feedback, sharing | Before the first stored text | 0 | Privacy, legal, sometimes staff representatives | A promise to users | Round 1 notes (feedback file) list it; same item; the question on copying the chat is new |
| Single sign-on with groups | An Entra app registration, group claims for roles and sharing | Sharing, roles, usage page | Before sharing | 0 | Identity team | Redirect addresses | Azure report section 5.11 |
| A second kind of process | A Container Apps job or a worker app for scheduled tasks and long research; the trial uses exactly one replica | Scheduled tasks, deep research | Later | Small to medium; not priced | Cloud admins | Name of the app | New (the deployment report fixes one replica) |
| Delegated Graph permissions and administrator consent | Rights to read a user's files or mail through the app, granted by an administrator | Connectors | Later | 0 | Identity team, security | Permission names are fixed once consented | Named in the brief for Researcher 7; not re-read |
| Quota of tokens and rate limits | A higher limit at the model provider or at Foundry | Deep research, many users | Later | Not read | Provider account owner | n/a | Not checked |
| MongoDB or PostgreSQL service | A new data store only if an open-source platform is used as a base | Option 2 in section 4 | At the start of that option | Not priced | Cloud admins, database owner | Engine choice | New |
| A patch routine for an open-source base | Someone who reads advisories and upgrades; Open WebUI shipped about one release a week in Nov 2026 | Option 2 in section 4 | From the start of that option | Staff time | Product owner, security | n/a | New; INFERENCE |

## 7. Sources

READ unless marked. All accessed 2026-12-07. "Date" is the date on the page or "no date".

1. ChatGPT Business release notes, OpenAI help center, entries from 2025-09 to 2026-08 (first 100,000 of 123,154 characters read). https://help.openai.com/en/articles/11391654-chatgpt-business-release-notes
2. Which Claude plans offer Team and Enterprise features, Claude help, no date. https://support.claude.com/en/articles/9797557-which-claude-plans-offer-team-and-enterprise-features
3. Claude changelog, entries 2026-11-24 to 2026-12-04. https://claude.com/changelog
4. What is Microsoft Copilot, Microsoft Learn, updated 2026-11-30. https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-365-copilot-overview
5. SNIPPET. Microsoft Copilot Researcher, Analyst, Notebooks: search result summaries (Microsoft blog 2025-03-25, support pages, tech community 2026). https://microsoft.com/en-us/microsoft-365/blog/2025/03/25/introducing-researcher-and-analyst-in-microsoft-365-copilot
6. Gemini for Google Workspace overview, Google, no date. https://workspace.google.com/solutions/ai/
7. SNIPPET. Google Workspace updates on Gems sharing, Deep Research limits, Canvas, scheduled actions, Vault for the Gemini app (2026-06). https://workspaceupdates.googleblog.com/2026/06/google-vault-now-supports-retention-rules-and-litigation-holds-for-Gemini-app.html
8. SNIPPET. Copilot memory controls and limits: Microsoft Learn page on personalization and memory, no date. https://learn.microsoft.com/en-us/microsoft-365/copilot/copilot-personalization-memory
9. SNIPPET. ChatGPT memory help page, no date. https://help.openai.com/en/articles/8590148-memory-faq (reverse-engineering notes by individuals: https://www.gigazine.net/gsc_news/en/20251226-reverse-engineered-chatgpt-memory-system, 2025-12-26)
10. Use Claude's chat search and memory, Claude help, no date. https://support.claude.com/en/articles/11817273-use-claude-s-chat-search-and-memory-to-build-on-previous-context
11. SNIPPET. News on ChatGPT shared links in Google: https://techcrunch.com/2025/07/31/your-public-chatgpt-queries-are-getting-indexed-by-google-and-other-search-engines (2025-07-31); https://searchengineland.com/chatgpt-kills-google-indexable-chats-459874 (2025-08-01).
12. SNIPPET. NotebookLM admin pages and update posts: https://workspaceupdates.googleblog.com/2026/08/introducing-comprehensive-audit-logs-for-Gemini-Notebook-in-the-Workspace-Admin-console.html (2026-09-03); https://support.google.com/a/answer/15239506
13. Web search tool, Anthropic platform docs, no date (lists model `claude-sonnet-5-5` and `claude-haiku-5-5`). https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool
14. Feedback for agents of Microsoft 365 Copilot, Microsoft Learn, updated 2026-11-16 (via round 1). https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/declarative-agent-enable-feedback
15. SNIPPET. ChatGPT Enterprise admin quickstart search summary, OpenAI help, no date (now read, see 55). https://help.openai.com/en/articles/20001264-chatgpt-enterprise-admin-quickstart
16. SNIPPET. Claude Enterprise plan, Claude help and enterprise pages, no date. https://support.claude.com/en/articles/9797531-what-is-the-enterprise-plan
17. Compliance API for ChatGPT Enterprise, Edu and Business, OpenAI help, no date. https://help.openai.com/en/articles/9261474-compliance-api-for-chatgpt-enterprise-edu-and-business
18. ChatGPT Enterprise page, OpenAI, no date. https://chatgpt.com/business/enterprise
19. Open WebUI repository and LICENSE. https://github.com/open-webui/open-webui ; https://raw.githubusercontent.com/open-webui/open-webui/main/LICENSE
20. LibreChat repository, MIT. https://github.com/danny-avila/LibreChat
21. AnythingLLM repository, MIT. https://github.com/Mintplex-Labs/anything-llm
22. LobeChat repository and LICENSE. https://github.com/lobehub/lobe-chat ; https://raw.githubusercontent.com/lobehub/lobe-chat/main/LICENSE
23. Onyx repository and LICENSE. https://github.com/onyx-dot-app/onyx ; https://raw.githubusercontent.com/onyx-dot-app/onyx/main/LICENSE
24. Dify repository and LICENSE. https://github.com/langgenius/dify ; https://raw.githubusercontent.com/langgenius/dify/main/LICENSE
25. Open WebUI features page. https://docs.openwebui.com/features/
26. LibreChat features page. https://www.librechat.ai/docs/features
27. SNIPPET. Open WebUI on Azure Container Apps. https://docs.openwebui.com/deployment/azure-container-apps
28. Use web search tool in Foundry Agent Service, Microsoft Learn, updated 2026-11-24 (grep of a saved copy). https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/web-search
29. How we built our multi-agent research system, Anthropic engineering, 2025-06-13. https://www.anthropic.com/engineering/multi-agent-research-system
30. How to use image generation models from OpenAI, Microsoft Learn, updated 2026-11-24 (parts). https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/dall-e
31. What is Azure Speech, Microsoft Learn, updated 2026-11-30. https://learn.microsoft.com/en-us/azure/ai-services/speech-service/overview
32. How people are using ChatGPT, OpenAI, 2025-09-15. https://openai.com/index/how-people-are-using-chatgpt/
33. An evaluation of DWP's Microsoft 365 Copilot trial, UK government, 2026-01-29. https://www.gov.uk/government/publications/an-evaluation-of-dwps-microsoft-copilot-365-trial/an-evaluation-of-dwps-microsoft-365-copilot-trial
34. SNIPPET. Copilot Usage Report 2025, Microsoft, 2025-12. https://news.microsoft.com/source/emea/2025/12/its-about-time-the-copilot-usage-report-2025/ ; paper https://arxiv.org/pdf/2512.11879v1
35. SNIPPET. The State of Enterprise AI 2025, OpenAI, 2025-12. https://openai.com/index/the-state-of-enterprise-ai-2025-report/
36. SNIPPET. UK government trials: https://www.gov.uk/government/publications/microsoft-365-copilot-experiment-cross-government-findings-report ; https://www.theregister.com/2025/09/04/m365_copilot_uk_government (2025-09-04).
37. SNIPPET. Open WebUI advisories 2026 (for example https://advisories.gitlab.com/pypi/open-webui/CVE-2026-54010/ ); LibreChat CVE-2026-32625 (https://nvd.nist.gov/vuln/detail/CVE-2026-32625). Several aggregator pages are AI-written; check the GitHub advisories before use.
38. SNIPPET. Open WebUI license discussion: https://docs.openwebui.com/license/ ; third-party explainers (for example https://aliteq.com/open-webui-license-explained-2026).
39. Code read for section 2.9: `https://raw.githubusercontent.com/open-webui/open-webui/main/backend/open_webui/models/feedbacks.py`, `.../routers/evaluations.py`, `.../src/lib/components/chat/Messages/RateComment.svelte`; `https://raw.githubusercontent.com/danny-avila/LibreChat/main/packages/data-schemas/src/schema/message.ts`, `.../packages/data-provider/src/feedback.ts`, `.../api/server/routes/messages.js`. No date (main branch on 2026-12-07). LibreChat Langfuse page (SNIPPET): https://www.librechat.ai/docs/configuration/langfuse
40. ChatGPT custom instructions, OpenAI help, no date. https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions
41. ChatGPT shared links FAQ, OpenAI help, no date. https://help.openai.com/en/articles/7925741-chatgpt-shared-links-faq
42. ChatGPT release notes (general), OpenAI help, entries 2026-07 to 2026-12-01 (first 100,000 of 286,977 characters read). https://help.openai.com/en/articles/6825453-chatgpt-release-notes
43. How your data is used to improve model performance, OpenAI help, no date. https://help.openai.com/en/articles/5722486-how-your-data-is-used-to-improve-model-performance
44. Projects in ChatGPT, OpenAI help, no date. https://help.openai.com/en/articles/10169521-using-projects-in-chatgpt
46. SNIPPET. Forum threads and staff replies on edit, branch and "Try again": https://community.openai.com/t/chatgpt-web-update-removed-message-version-arrows-cannot-access-edited-message-history/1374666 (no date seen). User reports, not official documentation.
47. SNIPPET. Exporting your ChatGPT history and data, OpenAI help, no date. https://help.openai.com/articles/7260999
48. SNIPPET. What is canvas, OpenAI help, no date. https://help.openai.com/en/articles/9930697-what-is-canvas
49. ChatGPT search, OpenAI help, no date. https://help.openai.com/en/articles/9237897-chatgpt-search
50. Data analysis with ChatGPT, OpenAI help, no date. https://help.openai.com/en/articles/8437071-data-analysis-with-chatgpt
51. ChatGPT agent (now says agent mode is replaced by "Work"), OpenAI help, no date. https://help.openai.com/en/articles/11752874-chatgpt-agent
52. File uploads FAQ, OpenAI help, no date. https://help.openai.com/en/articles/8555545-file-uploads-faq
53. How to report a violation (thumbs-down flow), OpenAI help, no date. https://help.openai.com/en/articles/10245791-how-to-report-a-violation
54. Identity and provisioning in ChatGPT Enterprise and Edu, OpenAI help, no date. https://help.openai.com/en/articles/9672121-getting-started-with-identity-and-provisioning-in-chatgpt-enterprise-edu-and-chatgpt-for-teachers
55. ChatGPT Enterprise admin quickstart, OpenAI help, no date (read for sections 4, 8 and 9). https://help.openai.com/en/articles/20001264-chatgpt-enterprise-admin-quickstart
56. Chat and file retention in ChatGPT, OpenAI help, no date. https://help.openai.com/en/articles/8983778-chat-and-file-retention-in-chatgpt
57. SNIPPET. Data governance and compliance, OpenAI Academy, no date (the 90-day minimum). https://academy.openai.com/public/clubs/admins-6o6xf/resources/data-governance-and-compliance
58. Is my data used for model training, Claude privacy center, no date. https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training
59. Manage user feedback settings on Team and Enterprise plans, Claude help, no date. https://support.claude.com/en/articles/10504844-manage-user-feedback-settings-on-team-and-enterprise-plans
60. SNIPPET. Share and unshare chats; Share a chat with specific people, Claude help, no date. https://support.claude.com/en/articles/10593882-share-and-unshare-chats
61. SNIPPET. Schedule recurring tasks in Claude Cowork; Get started with Claude in Chrome, Claude help, no date. https://support.claude.com/en/articles/13854387-schedule-recurring-tasks-in-claude-cowork ; https://support.claude.com/en/articles/12012173-get-started-with-claude-in-chrome
62. SNIPPET. Create and edit files with Claude; Artifacts admin guide, Claude help, no date. https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude
63. SNIPPET. Export your organization's data, Claude help, no date. https://support.claude.com/en/articles/13346720-export-your-organization-s-data
64. SNIPPET. Enable and use web search, Claude help, no date. https://support.claude.com/en/articles/10684626-enable-and-use-web-search
65. Can Claude produce images, Claude help, no date. https://support.claude.com/en/articles/9002504-can-claude-produce-images
66. Use voice mode, Claude help, no date. https://support.claude.com/en/articles/11101966-use-voice-mode . 66b: SNIPPET, Understanding Claude's personalization features, https://support.claude.com/en/articles/10185728-understanding-claude-s-personalization-features
67. Change the model, effort and thinking settings, Claude help, no date. https://support.claude.com/en/articles/8664678-change-the-model-effort-and-thinking-settings
68. Upload files to Claude, Claude help, no date. https://support.claude.com/en/articles/8241126-upload-files-to-claude
69. Set up single sign-on, Claude help, no date. https://support.claude.com/en/articles/13132885-set-up-single-sign-on-sso
70. Set up JIT or SCIM provisioning, Claude help, no date. https://support.claude.com/en/articles/13133195-set-up-jit-or-scim-provisioning
71. Access audit logs, Claude help, no date. https://support.claude.com/en/articles/9970975-access-audit-logs
72. Configure custom data retention controls for Enterprise plans, Claude help, no date. https://support.claude.com/en/articles/10440198-configure-custom-data-retention-controls-for-enterprise-plans
73. Microsoft 365 Copilot release notes, Microsoft Learn, entries through 2026-11 (first 100,000 of 1,071,102 characters read). https://learn.microsoft.com/en-us/microsoft-365/copilot/release-notes
74. SNIPPET. How Microsoft 365 Copilot Chat history works; conversation history in Microsoft Copilot, Microsoft Support, no date. https://support.microsoft.com/en-gb/topic/how-microsoft-365-copilot-chat-history-works-6ea899e3-3bb1-450a-a2ae-220341ac193a
75. Gemini app admin page, Google Workspace Help, no date (75b: SNIPPET, a search over the Workspace admin pages on temporary chats, export and custom instructions). https://knowledge.workspace.google.com/admin/generative-ai/gemini-app
76. SNIPPET. Generative AI in Google Workspace Privacy Hub; Privacy and Terms of Use in Gemini Notebook, Google, no date. https://support.google.com/a/answer/15706919?hl=en ; https://support.google.com/gemininotebook/answer/17004255?hl=en
77. Open WebUI documentation pages (READ): chat features https://docs.openwebui.com/features/chat-conversations/chat-features ; history search .../chat-features/history-search ; automations .../chat-features/automations ; folders and projects .../chat-features/conversation-organization ; data controls .../features/chat-conversations/data-controls ; web search .../features/chat-conversations/web-search ; analytics https://docs.openwebui.com/features/administration/analytics ; page index https://docs.openwebui.com/llms.txt (titles of SSO, SCIM, RBAC, artifacts, memory, logging pages: titles only). No dates.
78. SNIPPET. LibreChat documentation pages: Admin Insights https://www.librechat.ai/docs/features/insights ; access control https://www.librechat.ai/docs/configuration/access_control ; import https://www.librechat.ai/docs/features/import_convos ; features overview https://www.librechat.ai/docs/features ; Azure Entra https://www.librechat.ai/docs/configuration/authentication/OAuth2-OIDC/azure . No dates.
79. GitHub releases pages (READ, the pages show day and month only): https://github.com/open-webui/open-webui/releases ; https://github.com/danny-avila/LibreChat/releases ; https://github.com/Mintplex-Labs/anything-llm/releases ; https://github.com/lobehub/lobe-chat/releases ; https://github.com/onyx-dot-app/onyx/releases ; https://github.com/langgenius/dify/releases
80. Claude help center index (READ, titles only): https://support.claude.com/llms.txt . It lists "Access the Compliance API", "Manage groups and group spend limits on Enterprise plans", "Manage pooled group budgets on Enterprise plans" and "Manage usage credits for Team and seat-based Enterprise plans". I did not open these pages.

## What others do

| Who | What they built | What they chose | What went wrong or changed | Kind of evidence | Link and date |
|---|---|---|---|---|---|
| OpenAI (ChatGPT) | Shared links, with a "discoverable" box | Public copy of a chat | Indexed by search engines; box removed; deleting the chat did not remove the copy. Managed plans now restrict links to the workspace | ONE ACCOUNT per report; many outlets agree | TechCrunch 2025-07-31; Search Engine Land 2025-08-01 (SNIPPET); help page (READ) |
| OpenAI (ChatGPT) | "Agent mode" | Replaced by "Work" with separate admin switches for cloud, local and browser use | The old mode is no longer available | VENDOR CLAIM | OpenAI help, no date (READ) |
| Anthropic (Claude) | Memory and chat search | Memory as topics, per project; chat search as a tool call; owners cannot read memories | Not stated | VENDOR CLAIM | Claude help, no date (READ) |
| Anthropic | Feedback on Team and Enterprise | Thumbs may let the vendor use the chat for training; an owner switch "Rate chats" | Consumer and commercial pages are not fully consistent | VENDOR CLAIM | Claude privacy page, no date (READ) |
| Anthropic | Research feature | Lead agent plus parallel workers plus a citation agent | Early runs spawned too many workers, chose content farms; cost 15 times a chat | MEASURED by its own vendor | Engineering post, 2025-06-13 (READ) |
| Microsoft | Copilot memory and feedback | Admin switch "enhanced personalization"; six feedback policies | No retention rule for memory; no audit entry for memory actions (SNIPPET) | VENDOR CLAIM | Learn pages, 2026 |
| Open WebUI | Feedback, a model leaderboard, scheduled automations | Own table with a chat snapshot; an Elo score; automations run with the creator's rights | Not stated | Code and docs (READ) | `models/feedbacks.py`, docs, main branch |
| LibreChat | Feedback on each message | Thumb, tag, text on the message; score to Langfuse | No administrator view found | Code (READ) | `schema/message.ts`, main branch |
| UK DWP | Copilot trial, 3,549 licenses | Licenses with training by self-study | Barriers: trust, confidential data, prompt quality | MEASURED, self-reported | gov.uk, 2026-01-29 (READ) |
| UK Dept for Business and Trade | Copilot trial | Three months | No clear productivity gain | SNIPPET of news and report | The Register, 2025-09-04 |
| Open WebUI project | License change | Branding condition from v0.6.6 | Community concern (SNIPPET) | ONE ACCOUNT mix | Open WebUI docs and forums, 2025 |

## What this means for this product

Options for the memory-and-history group, the first decision. I give the cost; the owner decides.

- A. Keep chat text only in SDK session files, add only small features (copy, regenerate, thumbs). Cost: low. But feedback, memory and search of chats need text in the database, so the cost comes back later.
- B. Store message text in Azure SQL now, with a retention setting and a delete route. Cost: one table, routes, and the written approval to store text (the slow part). It unlocks feedback, search of chats, export, and memory. Backend, database and the history route change; the frontend shows history from the database. This looks the best base from the evidence, because every feature that users of other products rate highly sits on stored text. INFERENCE.
- C. Build on an open-source platform. Cost in section 4.

For web search: the provider's tool (simple, per-search price, data goes to the provider, Haiku 5.5 is listed, passing through the SDK not tried), Foundry web search (an Azure resource, Bing terms, outside the compliance boundary), or an own search tool (most code, most control). The choice rests on the legal answer first.

For feedback and sharing, the products show the same pattern: each feature comes with an administrator switch and a plain rule on what happens to the chat. Whatever is built, build the switch and write the rule in the same change.

## What can only be learned by trying

- Whether the Copilot SDK 2.0.1 passes the Anthropic `web_search` server tool to the provider, and whether the stream can show its citations.
- Whether Haiku 5.5 uses a search tool well; the Anthropic post says small models and vague tasks gave duplicated or poor searches (for the research system).
- How many users turn memory on, and whether they trust it.
- Whether the feedback buttons get used at all, with a small team.
- Whether a second kind of process (scheduled tasks) fits the trial's one-replica setup.
- The real run cost of a deep research run with a small model.

## Not found or not verified

1. Claude: edit a sent message, branches and regenerate in the chat product. Two searches of the help center returned only Claude Code and API pages. Not found.
2. The exact thumbs-down menus of ChatGPT and Claude: whether a free-text box exists, and the full list of reasons. The ChatGPT help page names only "Safety or Legal concern"; the Claude pages say nothing. I did not open the products. Whether administrators of either can see ratings: not stated on the pages read.
3. Gemini cells marked "Not found": memory, search over past chats, edit and regenerate, web search in the Gemini app, code execution, MCP, browser agent, how sources are shown, spending limits. I tried the Gemini app admin page, the Workspace overview and two searches of the admin pages.
4. Copilot cells marked "Not found": voice chat, code execution in Copilot Chat, how sources are shown, chat export, a search box over chats. I tried the Learn overview, the release notes (first 100,000 of 1,071,102 characters) and one search of Microsoft pages. The Copilot memory page and chat FAQ returned 404.
5. Any study that ranks chat features by effect on adoption at work. Only vendor shares and one government trial.
6. The year of the release dates of the six platforms: the pages show day and month only (LobeChat shows 2026). I read them as 2026. Settled by the main agent through GitHub's public interface: the year is 2026 (see the method note).
7. Open WebUI: the admin page that shows feedback, and whether the chat snapshot is made by default; any deep research feature; an audit log; any setting for automatic deletion of chats; an admin export of all chats. None found on the pages read, which is not proof that they are absent. The documentation page on evaluation returned 404.
8. LibreChat: whether any administrator view of feedback exists; deep research; scheduled tasks; projects (only presets and agents found); the period of the automatic deletion of temporary chats; the roles and permission model in detail. Documentation pages came from search summaries, not from full reads.
9. Prices: Bing grounding, Azure Speech, GPT-Image, Foundry web search. Not read.
10. Whether the Copilot SDK 2.0.1 supports regenerate, provider server tools, or a second connection for a worker. Not read here.
11. The Claude pages on the Compliance API, group spend limits and pooled budgets were seen as titles only. The sharing, Cowork, Claude in Chrome, file creation, export and web search help pages came from search summaries. The Claude changelog read covers only 2026-11-24 to 2026-12-04.
12. The retention minimum of ChatGPT Enterprise (90 days) rests on one OpenAI Academy page seen as a snippet; the help page I read gives no period. The SCIM status of ChatGPT Enterprise is now READ (available on Enterprise and Edu, not on standalone Business); no label "generally available" or "beta" on the page.
13. Security records of AnythingLLM, LobeChat, Onyx and Dify. Not searched. The Open WebUI and LibreChat records are from aggregator pages, some AI-written.
14. The exact terms of the Onyx `ee` license and whether any feature of the platform needs it.
15. AnythingLLM, LobeChat, Onyx and Dify cells marked "Not read" in table 1.3: left as they are, on purpose, because they are further from this product.
16. Section numbers of the earlier reports: I used only the ones the brief names, and I did not compare each "What must be requested" row against all rows of them.
