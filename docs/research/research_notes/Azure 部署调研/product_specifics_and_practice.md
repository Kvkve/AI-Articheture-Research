# Azure deployment research: the parts specific to this product, and what others do

Researcher 3 of 3. Access date for all sources: 2026-12-06 (US Eastern Time).

This is not legal advice. This is not a tested result: nothing was run, installed or created.

## Method note

- About 42 pages were fetched and 14 searches were run.
- Every fetch went through a tool that returns a model-written summary of the page, not the raw page. So READ means "fetched, summary read". Quotes are as close as the summary gave them. The license text came back only in pieces under 125 characters each.
- Labels: READ = I fetched the page. SNIPPET = seen only in a search result. INFERENCE = my own reasoning.
- Kinds of evidence: VENDOR = vendor claim (docs by the maker). MEASURED = measured data. ONE PERSON = one person's experience.
- Pages on `learn.microsoft.com` show a page date (`ms.date` or `updated_at`) in the fetch. Raw GitHub docs show none: I write "undated".
- The changelog file of the SDK (`CHANGELOG.md`) is stale again: its newest entry is v1.0.14 (2026-09-16), so I could not read what changed from v2.0.1 to v2.0.8.

## Takeaways

1. The vendor's own guide for a hosted app with many users prefers a standalone runtime server over the in-process runtime. This product uses in-process. The in-process page says "no crash isolation". (READ, VENDOR)
2. Use a glibc image (Debian slim), not Alpine. The vendor's own example Dockerfile is `debian:bookworm-slim`. The vendor gives no guidance on non-root users, writable folders or memory. (READ, VENDOR; INFERENCE for the advice)
3. The runtime license allows "install and run" and allows redistribution only unmodified, with a copy of the license, inside an application with "material functionality beyond the Software itself". The text I read does not say that a Copilot subscription is needed to run it. It does not speak of cloud hosting or organizations. This is my reading only. (READ, VENDOR; INFERENCE)
4. Claude models are offered in Microsoft Foundry, at an address like `https://<resource>.services.ai.azure.com/anthropic`. Haiku 5.5 and Sonnet 5.5 are "Hosted on Azure" and GA. Token prices equal Anthropic's own. (READ, VENDOR)
5. Big blocker for a personal trial: Claude in Foundry needs a paid subscription with a pay-as-you-go method. Free trial, student and credit-only accounts are "not supported", and the Free Trial default quota is 0. Pay-as-you-go default for Haiku 5.5 is only 40 requests per minute and 40,000 uncached input tokens per minute. (READ, VENDOR)
6. Nobody has shown that the SDK's `anthropic` provider works against the Foundry address or with Entra sign-in. The docs show Foundry only with provider type `openai` and the `/openai/v1/` path. One open issue says Claude models on a Foundry account worked, but does not say with which provider type. This needs a trial. (READ; INFERENCE)
7. A Copilot subscription is not a way to serve many users. The vendor's way is: each user signs in with GitHub and has their own Copilot subscription. (READ, VENDOR)
8. For serving the page: Azure Container Apps now has path-based routing in one environment (`httpRouteConfigs`, READ). FastAPI can also serve the built files itself (`app.frontend()`, READ). Azure Static Web Apps with a linked backend is out: 45 seconds per API request. (READ, VENDOR)
9. Microsoft's reference architectures and samples all use Azure OpenAI or Foundry models, an app host, a container registry, managed identity, Application Insights or Log Analytics, and Bicep with `azd`. The production versions add private networking, Application Gateway with a firewall, Azure Firewall and Cosmos DB. Microsoft itself says the samples are not for production. (READ, VENDOR)
10. Independent reports of trouble that I found are few and old (2023 to 2024). They are about streaming that did not arrive, a proxy that needed a `Host` header, and slow cold starts. (READ and SNIPPET, ONE PERSON)

---

## 1. The runtime of the Copilot SDK in a Linux container (main)

**Takeaway.** The vendor gives one Dockerfile (Debian slim, root user, standalone server mode) and says "test on every OS and architecture that you deploy". It gives nothing on non-root users, folders that must be writable, memory or an official image. Most of what the image needs is my inference and must be tried.

### Vendor guidance that exists

- The files in `docs/setup/` today: `README.md`, `azure-managed-identity.md`, `backend-services.md`, `bundled-cli.md`, `choosing-a-setup-path.md`, `github-oauth.md`, `in-process-runtime.md`, `local-cli.md`, `multi-tenancy.md`, `scaling.md`. The page said the list may be longer. READ, VENDOR, undated. [folder](https://github.com/microsoft/copilot-sdk/tree/main/docs/setup)
- `in-process-runtime.md`: "The native runtime bundle must match the host operating system, CPU architecture, and, on Linux, C library." And "Unsupported hosts fail during runtime resolution or startup instead of falling back to a child process." It names no glibc, musl, arm64 or amd64 and has nothing on containers, folders, memory or health checks. For Python it says: pre-download with `python -m copilot download-runtime --in-process`. It advises a smoke test: "Start at least one session and complete a model turn in a deployment smoke test." READ, VENDOR, undated. [page](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/in-process-runtime.md)
- `choosing-a-setup-path.md`: for "Hosted web app with many users: Use a standalone runtime server rather than in-process hosting, since in-process hosting provides no isolation." "Docker/containers: The docs don't include container-specific instructions." READ, VENDOR, undated (summary). [page](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/choosing-a-setup-path.md)
  - INFERENCE: this is a design point. The product runs the runtime in-process, which the vendor advises against for many users. For one replica and a trial it is a risk, not a block. The earlier note (`copilot_sdk_multi_user.md`) listed the same shapes.
- `backend-services.md` (the standalone server): "There is no official pre-built Docker image for the Copilot runtime." The Dockerfile uses `debian:bookworm-slim`, installs `ca-certificates` and `wget`, maps Debian `amd64` to `x64` and `arm64` to `arm64`, downloads `github-copilot-<version>-linux-<arch>.tgz` from the release page of the Copilot CLI repository, unpacks it into `/opt/copilot`, and starts `copilot-runtime --server`. It sets no `USER`. The Compose example mounts the session volume at `/root/.copilot/session-state`. The server "must bind to 0.0.0.0". READ, VENDOR, undated. [page](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/backend-services.md)
- Health: the guide shows a ping with `client.getStatus()` and no Docker `HEALTHCHECK`. Same page. `scaling.md` also has no probes in its Kubernetes and Azure Container Instances manifests. READ, VENDOR. [scaling.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/scaling.md)
- `python/README.md`: `download-runtime --in-process` "downloads the platform release package and checks it against the release's checksum file". Cache on Linux: `~/.cache/copilot-sdk/cli/<version>/prebuilds/<platform>/`. Variables: `COPILOT_CLI_PATH` (use this binary), `COPILOT_CLI_EXTRACT_DIR` (override the cache folder), `COPILOT_SKIP_CLI_DOWNLOAD=1` (no auto-download), `COPILOT_CLI_DOWNLOAD_BASE_URL` (override the release URL). "Published wheels pin the runtime version." The page does not list platforms and says nothing about musl or Docker. If you skip the command, the SDK does the same on first use. READ, VENDOR, undated. [page](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/python/README.md)
- The PyPI wheel `microsoft_copilot_sdk-2.0.8-py3-none-any.whl` is 1.4 MB, universal, with no platform tag. So the 196 MB runtime always comes from a separate download. READ, measured metadata, 2.0.8 released 2026-12-04. [PyPI](https://pypi.org/project/microsoft-copilot-sdk/)

### Answers to the brief's questions

| Question | Finding | Label |
|---|---|---|
| glibc or musl | The vendor example is Debian (glibc). Musl builds exist for the Copilot CLI (npm packages `@github/copilot-linuxmusl-x64` and `-arm64`). An open report from a mirror site says that on Alpine the CLI's auto-update fetched the glibc package and then failed with "Native addon 'runtime' not found". The v2.0.8 release notes say "musl Linux remains unsupported" for Computer Use only. | READ vendor docs; SNIPPET for musl packages and the Alpine report (one person); READ for the release note |
| Advice | Use a Debian or Ubuntu based image (for example a `-slim` Python image). Do not start with Alpine. | INFERENCE |
| CPU type and the Mac | The runtime bundle must match the CPU. The Dockerfile has both `x64` and `arm64`. A Mac with an Apple chip builds `arm64` images by default. Azure Container Apps and App Service run `amd64` ("x64") by default, as far as I know. Not verified on a page I read. Result: build the image for `linux/amd64` (for example `docker build --platform linux/amd64`, or build in the cloud with `az acr build`, which runs on Azure's own machines). Run the download step during that build, so the right bundle is fetched. If you build `arm64` and run `amd64`, it fails at start. | INFERENCE; the arm64 and amd64 support is READ |
| Base image | `python:3.x-slim` (Debian). The runtime wants `ca-certificates`. Python 3.11 or newer is required. | READ (3.11+), INFERENCE |
| Download during build | `python -m copilot download-runtime --in-process` in the build, after the package install. Then set `COPILOT_SKIP_CLI_DOWNLOAD=1` at run time, so that start needs no internet access. Put the cache folder somewhere the run user can read (`COPILOT_CLI_EXTRACT_DIR`). The build needs to reach GitHub release files. | READ the command and variables; INFERENCE for the order |
| Non-root user | Not covered by the vendor. The example runs as root. Needed: the user's `HOME` (or `COPILOT_HOME`) must be writable, because the runtime keeps its state under `~/.copilot` by default, and the session files go to the folder the product names (`POC_SESSION_DIRECTORY`). Which other folders the runtime writes is unknown. | READ (defaults); INFERENCE (the rest); not verified |
| Folders to write | `~/.copilot` or `COPILOT_HOME` (config, and the SDK's own state). Session folder. Cache folder only if the download is not done at build. An issue says the bundled CLI keeps a SQLite "session store" (the cross-session store for search). In mode "empty" the SDK sets it off by default. | SNIPPET (PR #1822 summary), INFERENCE |
| Image size | The runtime is about 196 MB unpacked (the project's own number). A Debian slim Python image plus dependencies is a few hundred MB more. So the image is likely 0.5 GB to 1 GB. The Azure docs say big images slow a cold start. | INFERENCE |
| Memory | No vendor number for one idle runtime. One person measured about 3 times the size of `events.jsonl` in extra memory per resume of a large session (issue #2889, 2026-11-01, open). The earlier note holds the vendor's claim of 126 MB for 10 clients (vendor claim, benchmark, unverified). | READ (#2889, measured, one setup); see earlier notes |
| Health check | The product's `GET /health` answers without touching the runtime. INFERENCE: it would not show a dead runtime. The vendor's own check is `getStatus()`. Container Apps adds a liveness probe by itself when ingress is on. | READ, INFERENCE |

### Reports of trouble

- #1958 (opened 2026-07-09, open, `ai-triaged` on 2026-12-02): in the .NET SDK 1.0.6, `CreateSessionAsync` hangs in a Linux container on Kubernetes with the in-process transport. The same code works locally. The workaround was to use a child process over stdio. A maintainer asked whether it happens on Linux without Kubernetes and got no answer. READ, ONE PERSON. [issue](https://github.com/microsoft/copilot-sdk/issues/1958). Not Python, and an older version, but it is the closest report to "in-process runtime in a cloud container".
- #1814 (opened 2026-06-26, closed 2026-07-31): in a Linux container on AKS, one request per container, the bundled CLI failed at times with "database is locked" on its session SQLite database. The workaround was to switch off the session store and infinite sessions. The fix was a documentation change (PR #1822). READ, ONE PERSON. [issue](https://github.com/microsoft/copilot-sdk/issues/1814). INFERENCE: if the runtime's own state folder were on a network share, this could get worse. The brief's SQLite question is for Researcher 2.
- #2652 (closed, 2026-10-26): "CopilotClient fails with a 'No GitHub OAuth token' error on Linux only". Title only. SNIPPET (in an issue list). #2249 (closed, 2026-08-04): a fine-grained token worked on Windows and not on Debian. Title only. SNIPPET. Both are about GitHub sign-in, which this product does not use.
- #2713 (closed, 2026-11-04): the in-process runtime file `runtime.node` was no longer published to npm from CLI 1.0.85. Node only. Title only. SNIPPET.
- Earlier note, Alpine-like issue: #2897 (VS Code snap, glibc mismatch). See `copilot_sdk_basics.md`.

### Newer versions than 2.0.1

- PyPI today: 2.0.8, released 2026-12-04. READ, measured. [PyPI](https://pypi.org/project/microsoft-copilot-sdk/)
- GitHub releases page, as shown on 2026-12-06 (no year on the page): v2.0.7 (Dec 3), v2.0.8 (Dec 4, "Latest"), v2.0.9-preview.0 and .1 (Dec 4), and a runtime pre-release 1.0.122 (Dec 6). So the pin at 2.0.1 (2026-11-18) is seven patch releases behind. READ, VENDOR. [releases](https://github.com/microsoft/copilot-sdk/releases)
- Changes the page showed, which look breaking to the summarizer (not labeled breaking by the vendor): v2.0.9-preview.0 "Python constructor arguments changed order" and removed an experimental Node feature; v2.0.7 removed an experimental method and the built-in task agent; v2.0.8 changed sandbox rules on Linux (needs Linux 5.3 or newer for root callers). READ, VENDOR, via summary. INFERENCE: a rebuild of the image on a newer pin must be tested. The SDK and runtime are paired by the wheel.
- I could not read a changelog for v2.0.2 to v2.0.8 (the file is stale). See the last section.

---

## 2. The license of the runtime (main)

**Takeaway.** My reading: running the unchanged runtime in your own container, in a private registry, in a cloud service, fits the grant ("install and run copies"). Redistribution to others has five conditions. Nothing I read says a Copilot subscription is needed to run the runtime, but the license is silent on hosting and on organizations. Ask a lawyer before the work copy.

Source: "GitHub Copilot CLI License", `LICENSE.md` in `github/copilot-cli`. READ through the summarizing tool, so quotes are short and in pieces. The page has no date or version. [LICENSE.md](https://raw.githubusercontent.com/github/copilot-cli/main/LICENSE.md). Kind: VENDOR.

Sentences that matter:

- Section 1: "GitHub grants you a non-exclusive, non-transferable, royalty-free license ... to install and run copies of the GitHub Copilot CLI (the 'Software')." Also "the right to reproduce and redistribute unmodified copies of the Software".
- Section 2: redistribution "only in accordance with all of the following conditions": "The Software is distributed only in unmodified form"; it is redistributed "solely as part of an application or service that provides material functionality beyond the Software itself"; "not distributed on a standalone basis or as a primary product"; "You include a copy of this License and retain all applicable copyright, trademark, and attribution notices"; "Your application or service is licensed independently of the Software."
- Section 3: no right to "Modify, adapt, translate, or create derivative works", to redistribute outside section 2, to remove notices, or to use GitHub trademarks except to identify the Software.
- Section 7: it "terminates automatically if you fail to comply"; then "you must cease all use and distribution".
- Section 8: "The Software may enable access to or interaction with services provided by GitHub, Microsoft, or other third parties. Access to a service may require a separate account, subscription, license, authorization, or other entitlement." The license "governs only your rights to use the Software." If you use a Microsoft 365 account, Microsoft's terms apply.

My reading (INFERENCE, not legal advice):

| Question | Reading |
|---|---|
| Put the unchanged runtime in a container image? | The image is a copy. Making copies "to install and run" is granted. Do not change the files. Download the official package and unpack it as is. |
| Store the image in a private registry? | Storing your own copy for your own use looks like "install and run". If the registry or the image is reachable by other parties, section 2 conditions may apply. Keep a copy of the license in the image (condition 5). |
| Run it in a cloud service? | The grant says "install and run copies". It does not name a place. Section 2 speaks of redistributing "as part of an application or service". The text I read does not say that running it on someone else's machine (a cloud) is forbidden or needs another license. It does not address this case at all. Not settled. |
| For an organization too? | The grant says "you". The text does not define you, does not name organizations, and does not say whether employees or contractors may use a copy installed by the organization. Only the Microsoft 365 line mentions "your organization". Not settled. |
| Is a Copilot subscription needed with a model key and no GitHub sign-in? | The license text says only that a service "may require" a subscription. The SDK's own docs say BYOK needs none: the auth table says "No GitHub Copilot subscription required", and the README says BYOK needs no GitHub authentication (see `copilot_sdk_basics.md`, both checked then). So the license itself does not make a subscription a condition of running. |
| Does the product count as "licensed independently of the Software"? | The condition names the application. The repository has no license file by the owner's choice (`docs/tasks.md`). INFERENCE: this condition matters only if the product is redistributed. Look again if an organization takes the code over. |
| Is the SDK runtime the "Software" of this license? | The runtime is downloaded from the release packages of the Copilot CLI repository, so the same license probably covers it. The SDK's README says the runtime is "separate from the Copilot CLI" and gives no license for it (see the earlier note). The license page names only "GitHub Copilot CLI". Not settled. |

What I could not find: a page that says in words "you may run it on a cloud". Also telemetry terms.

---

## 3. A model service on Azure with a model key (main)

**Takeaway.** Claude is sold on Azure through Microsoft Foundry at the same token prices as the Anthropic API, with an address of the form `https://<resource>.services.ai.azure.com/anthropic`. A personal free or credit-only account cannot use it. Whether the SDK's `anthropic` provider works against that address is not documented.

### Which Claude models

READ, VENDOR, page `ms.date` 2026-09-21, updated 2026-11-24. [Claude models in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models)

- Two ways of hosting: Version 1 "Hosted on Anthropic infrastructure" (outside Azure). Version 2 "Hosted on Azure" (all GA).
- "Hosted on Azure": `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-sonnet-5`, `claude-opus-5-5`, `claude-opus-5-5-fast`, `claude-opus-5`, `claude-opus-4-8`, `claude-haiku-4-5`. Others (Sonnet 4.6 and older, Opus 4.7 and older, Fable, Mythos) are only "Hosted on Anthropic infrastructure", some in preview or gated.
- The model of the owner's earlier trial (Haiku 5.5) is available as "Hosted on Azure", GA, 1M context, 128K output, adaptive thinking.
- Notes: Foundry has "no built-in content filtering for Claude models at deployment time". The Files API and web fetch need the "Anthropic-hosted" version. Mythos models accept Entra sign-in only.
- Regions: "Global Standard" (all models) and "Data Zone Standard (US)" for some Azure-hosted ones, including Haiku 5.5 and Sonnet 5.5. The exact region list is on another page that I did not open (`models-from-partners#region-availability-by-deployment-type`).

### Address, key and sign-in

READ, VENDOR, `ms.date` 2026-09-21. [Deploy and use Claude models](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-claude)

- Base address: `https://<resource name>.services.ai.azure.com/anthropic`. Full address for the Messages API: `.../anthropic/v1/messages`.
- Key: REST header `x-api-key`, plus `anthropic-version: 2023-06-01`. The Python client is `AnthropicFoundry(api_key=..., base_url=...)`. The `model` field is the deployment name.
- Entra sign-in: token scope `https://ai.azure.com/.default`, header `Authorization: Bearer`. Role needed on the resource: "Cognitive Services User". Deploying needs Contributor or Owner on the resource group.
- Prerequisites: a Foundry project in a supported region, and access to Azure Marketplace, because Claude models are "Foundry Models from partners" and are bought through a Marketplace subscription. Deploy path: portal, model catalog, Deploy, accept Marketplace terms.
- Failure list in that page: 401 (bad key or scope), 403 (roles), 429 (rate limit), "Data retention required" 400 when the subscription has zero data retention, "Subscription eligibility error", "Region not available".

### Access and quota

- Subscriptions not supported: "Azure subscriptions that don't have an active pay-as-you-go billing method (for example, student, free trial, or startup credit-based accounts)"; "Sponsored subscriptions that only use Azure credits" (with a card on file, the card is charged); Cloud Solution Provider subscriptions; Enterprise accounts in South Korea. READ, VENDOR (same page).
- Default quota is per subscription and shared across regions. READ, VENDOR, `ms.date` 2026-09-21. [quotas](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-quotas-limits)

| Subscription type | `claude-haiku-5-5` and `claude-sonnet-5-5` (Global Standard, Hosted on Azure) |
|---|---|
| Free Trial | 0 requests, 0 input tokens, 0 output tokens per minute |
| Pay-as-you-go | 40 requests per minute; 40,000 uncached input tokens per minute; 8,000 output tokens per minute |
| Enterprise and MCA-E | 10,000 requests per minute; 10,000,000 input; 2,000,000 output |

- More quota: a request form; "evaluated individually and aren't guaranteed to be approved".
- INFERENCE: this product resends the whole conversation each turn, and the earlier note found weak prompt caching (#2915). A long conversation of 10,000 uncached tokens uses a quarter of the pay-as-you-go minute limit for one request. A trial with one or two users is fine. Several users at once on pay-as-you-go may get 429. The runtime's own retry behavior is unknown.

### Price against the provider's own API

- Foundry bills in Claude Consumption Units (CCU) through Azure Marketplace, at $0.01 per CCU, hourly metering, invoiced monthly in arrears. "CCU is a change in billing format, not in price." READ, VENDOR. [billing page, `ms.date` 2026-10-22](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-billing) and [Anthropic pricing page](https://platform.claude.com/docs/en/about-claude/pricing), undated.
- Per-million-token prices (Anthropic page, the same rates apply on Foundry): Haiku 5.5 $0.10 input and $0.50 output for prompts up to 100,000 tokens ($0.50 and $2.50 above); Sonnet 5.5 $2 and $10; Opus 5.5 $4 and $20. Cache read: Haiku $0.01, Sonnet 5.5 $0.10. READ, VENDOR, number looks current for this date but prices change.
- The Data Zone Standard (US) deployment type costs 1.1 times. READ, VENDOR (Anthropic page: "Claude in Microsoft Foundry: The multiplier applies to deployments that use the US Data Zone Standard deployment type"). This matches the note in `docs/tasks.md` about the 1.1 factor.
- The Marketplace route means a purchase of a third-party offer. In an organization this may need an approval (see the table at the end).

### How the SDK's settings connect

READ, VENDOR, undated. [byok.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/auth/byok.md)

- Provider types: `openai`, `azure`, `anthropic`, `google` (experimental).
- `anthropic`: "Uses the root host, `https://api.anthropic.com`", always the Messages API. The docs show no other Anthropic address.
- `azure`: base address is the resource host, such as `https://my-resource.openai.azure.com`, with or without a trailing slash; project URLs are accepted (needs a newer runtime). `azure.apiVersion` set means the versioned route; unset means the versionless `v1` route. Issue #2588 "Support full project URLs in ProviderConfig when type is azure" was closed on 2026-09-15. SNIPPET (title and date in an issue list).
- Microsoft Foundry through the OpenAI-compatible route: `type: "openai"`, base address `https://<resource>.openai.azure.com/openai/v1/`, `wire_api` "responses" for GPT-5 series, "completions" (default) for older models.
- Key: `api_key`, `apiKeyCommand`. Entra: `bearerToken` (static, expires, "the SDK doesn't refresh it"), or `bearerTokenProvider`, a callback that "takes precedence over `apiKey`..." and whose errors "never fall back to static credentials".

### Key against Entra or managed identity

- The README says BYOK is key-based only (the earlier note read this). But `docs/setup/azure-managed-identity.md` exists and is no longer hidden: it says the SDK "composes with the Azure Identity SDK"; you give a `bearerTokenProvider` callback that asks for scope `https://ai.azure.com/.default`; with `AZURE_TOKEN_CREDENTIALS=ManagedIdentityCredential` in Azure; `AZURE_CLIENT_ID` picks a user-assigned identity, none picks the system-assigned one. Examples exist in six languages, including Python. READ, VENDOR, undated (summary). [page](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/azure-managed-identity.md)
- The examples use only provider type `openai`, `wire_api` "responses", base address `https://<resource>.openai.azure.com/openai/v1/`, model `gpt-5.5`. The .NET version raises an "experimental" diagnostic (`MCPSDK001`). Same page.
- So the lead of the brief ("README says key only, and the document exists") is correct, and the README is out of date on this point. But the document covers the OpenAI route of Foundry, not Claude. INFERENCE: for Claude with Entra, the callback might work with the `anthropic` type, but nothing says it sends the token as `Authorization: Bearer` for that type, and Foundry's Anthropic route takes `x-api-key` for keys. Needs a trial.

### Is the Claude address compatible with the `anthropic` type?

- Not documented. Foundry's own REST call uses the same path and headers as Anthropic's API (`/v1/messages`, `x-api-key`, `anthropic-version`). INFERENCE: setting the base address to `https://<resource>.services.ai.azure.com/anthropic` may work if the runtime appends `/v1/messages`. Unknown. If it does not, the options are the OpenAI route (not verified for Claude) or an Anthropic-hosted deployment. A search for any report found none. SNIPPET (search returned no matching source).
- Issue #2695 (opened 2026-09-16, open): on an Azure AI Foundry account with provider type `openai`, a non-reasoning model (`gpt-4.1-mini`) got HTTP 400 because the runtime sent `reasoning_effort` and `snippy` that were not asked for. The reporter says `claude-haiku-4-5` and `claude-sonnet-4-6` "on the same account and credentials worked (14/14 calls succeeded)". The summary does not say which provider type those used. READ (summary), ONE PERSON. [issue](https://github.com/microsoft/copilot-sdk/issues/2695). This is the only sign I found that Claude on Foundry works with the SDK.

### Azure OpenAI in short

- Same two routes as above: type `azure` with the resource host, or type `openai` with `/openai/v1/`. READ, VENDOR.
- For reasoning and multi-turn state the docs suggest `wire_api: "responses"`. READ, VENDOR.
- Not checked: Azure OpenAI quota and access rules today, and its price. Not part of the product's current model choice.

### Reports of trouble with Azure-hosted models under BYOK

- #2695 above (unrequested parameters, ONE PERSON).
- Earlier note: #1090, #1229, #1064 (BYOK streaming and reasoning), #955 (Anthropic `max_tokens` fixed at 8192), #2748 (`maxOutputTokens` not sent). Those were not specific to Azure.
- The Foundry page says Claude Opus 5.x and Sonnet 5 reject manual thinking budgets with 400 (`thinking` of type `enabled` with `budget_tokens`). Haiku 5.5 and Sonnet 5.5 accept `adaptive`, `enabled` and `disabled`. READ, VENDOR. INFERENCE: this could bite if the runtime sends a manual budget to a model that rejects it. The product's earlier trial used Haiku 5.5 on the Anthropic API, which accepts all three.

---

## 4. A Copilot subscription for a hosted service with several users

**Takeaway.** There is a supported way, and it is per user: each user signs in with GitHub (OAuth app or GitHub App), has their own Copilot subscription, and the app passes that user's token per session. A single shared token is the thing the vendor warns against.

- `docs/setup/github-oauth.md`: the hosted service makes an OAuth App or a GitHub App, sends users through the authorize flow, exchanges the code for a token on the server, and the SDK client uses it. "GitHub Apps offer finer-grained permissions and are recommended for new projects." Token types: `gho_` (OAuth), `ghu_` (GitHub App user token), `github_pat_` (fine-grained) are supported; `ghp_` classic is not. "Each user needs their own GitHub account and an active Copilot subscription, and usage is billed to that subscription." "Your application owns token storage, refresh, and expiration." Users are under their own rate limits. READ, VENDOR, undated (summary). [page](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/github-oauth.md)
- `backend-services.md`: a server-wide `COPILOT_GITHUB_TOKEN` exists ("All requests use this token"), and "Pass individual user tokens when creating sessions" is the per-user way. READ, VENDOR.
- INFERENCE: for this product a Copilot route would replace the project's own model key and sign-in with a GitHub sign-in for every user. That removes the model bill from the owner but ties the product to GitHub accounts with subscriptions. It is a different product shape. The owner already chose that it is not used to serve other people (see `docs/tasks.md`).
- I found no vendor statement that a service provider may put one subscription behind many users. Terms of the subscription were not read. Not verified.

---

## 5. Serving the built page and passing the calls on (main)

**Takeaway.** Four ways. For a first deployment the simplest is (b), FastAPI serves the files, or (d), the Container Apps path routing. (c) fails on the 45-second limit. (a) works and is common, but needs the stream settings and a `Host` header care on Container Apps.

How the product works today: the page calls `/api/...` on its own address, and the proxy takes `/api` off before the backend sees it (`docs/architecture.md`). The page uses a hash address (`#/conversations/...`), so the server needs no fallback to `index.html` for deep links (INFERENCE from the architecture file). The browser reads the answer with `fetch`, not `EventSource`, via POST.

| Option | What it needs | SSE through it | Cross-origin | Cost |
|---|---|---|---|---|
| (a) Small web server container (nginx or Caddy) serves files and passes `/api` on | A second image and a second app; the proxy config; a way for it to reach the backend (an app name inside one Container Apps environment) | nginx: `proxy_buffering` is on by default; it can be switched off per response by the header `X-Accel-Buffering: no`, or in the config. `proxy_read_timeout` default 60 s counts only between two reads, so the 15-second comment lines keep it alive. Caddy: `flush_interval` default is no periodic flush, but "responses are flushed immediately" when the content type is `text/event-stream`. Caddy `read_timeout` default: none. READ, VENDOR ([nginx](https://nginx.org/en/docs/http/ngx_http_proxy_module.html), [Caddy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy), undated). | Same origin if the browser only calls the proxy. No setting on the backend. Same as today. | One more container (small). Fits scale-to-zero separately. |
| (b) FastAPI serves the built files in one container | A multi-stage image build (Node build, then Python). Mount the build output: FastAPI has `app.frontend("/", directory="dist", fallback="index.html")`. API routes are checked first. READ, VENDOR ([FastAPI docs](https://fastapi.tiangolo.com/tutorial/frontend/), undated; the version that added it is not stated). The older route is `StaticFiles`. | No extra hop: the stream is the same as today. | Same origin. But the product's `/api` prefix: today the proxy takes it off. In one container the backend would need the prefix, for example through a router prefix. INFERENCE. | No extra app. The page and the API share one replica, so the single replica constraint covers both. |
| (c) Azure Static Web Apps with a linked backend | Standard plan (bring your own API is "only available in the Azure Static Web Apps Standard plan"); the route prefix must be `/api`; the backend app is only reachable through it after the link | "The maximum duration of each API request 45 seconds." "Only HTTP requests are supported for APIs. WebSocket, for example, is not supported." "Network isolated backends are not supported." READ, VENDOR, `ms.date` 2024-10-02, updated 2026-03-25. [page](https://learn.microsoft.com/en-us/azure/static-web-apps/apis-overview). INFERENCE: an answer that streams a minute or more breaks the 45 s limit. | Same origin, no CORS rules needed. Backend must expect `/api` (it does not today). | Standard plan price: not found (the price page showed a placeholder). |
| (d) Platform entrance with path rules | Container Apps "rule-based routing": an `httpRouteConfigs` resource in the environment, with a route `/api` to the backend app and `/` to the frontend app, and `prefixRewrite` to take the prefix off. READ, VENDOR, page updated 2026-08-05. [page](https://learn.microsoft.com/en-us/azure/container-apps/rule-based-routing). Rules are ordered, specific first. Creating a route needs the permission `Microsoft.App/managedEnvironments/httpRouteConfigs/write` on the environment. The sample Bicep uses API version `2024-10-02-preview`. The page does not say whether the feature is GA. | Not covered by the page. The ingress "Request time out is 240 seconds" (see below). INFERENCE: no extra proxy of your own. | Same origin, no CORS. `prefixRewrite` can remove `/api`, which keeps the backend unchanged. | No extra charge named. Still two apps. |

Notes that cut across:

- The Container Apps ingress: "Support for HTTP/1.1 and HTTP/2", "Support for WebSocket and gRPC", "Request time out is 240 seconds". Same limit for option (a) and (d). READ, VENDOR, `ms.date` 2026-10-09, updated 2026-12-01. [ingress overview](https://learn.microsoft.com/en-us/azure/container-apps/ingress-overview). The page does not say whether 240 seconds is a total time or an idle time. The brief's lead is thus right about the number, but the meaning is open. A draft community "lab" (SNIPPET, status "awaiting execution", so no data) guesses it is an idle time that comments reset. This is a question for Researcher 1 and for a trial.
- The page also says the ingress does not need CORS when the page and the API share an origin. The product design (the page calls its own address) means no CORS setting is needed in any of (a), (b), (d). If the frontend and backend are two separate apps with separate addresses and no routing, the backend needs a CORS list, or Container Apps CORS settings (`allowedOrigins`, and so on). READ, VENDOR ([CORS page](https://learn.microsoft.com/en-us/azure/container-apps/cors), `updated_at` 2025-04-11).
- Container Apps needs the `Host` header: one person's nginx container got "Error 404 - This Container App is stopped or does not exist" until they set `proxy_set_header Host <target app name>`. READ, ONE PERSON, 2024-11-01, no Microsoft answer. [Q&A](https://learn.microsoft.com/en-us/answers/a/1872836). There is also a Microsoft tutorial for an nginx proxy on Container Apps with the config on a file share (SNIPPET, I did not open it).
- App Service in front of the stream: see section 8.

INFERENCE for the design: (b) or (d) gives one public address with no extra proxy to tune. With (b) there is one image and one app, which fits "first deployment: one replica". With (d) the two apps can scale and restart separately, which matters later.

---

## 6. What others do: reference architectures and samples (main)

**Takeaway.** Four official references read, plus the Microsoft AI-gateway pattern from search results. All use a Microsoft model service and a managed identity. Two of them (the "basic" one and the sample app) say plainly "not for production".

### A. Baseline Microsoft Foundry chat reference architecture (Azure Architecture Center)

READ, VENDOR, `updated_at` 2026-08-18. [page](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/baseline-microsoft-foundry-chat). I read all but the last 5,000 characters of the main text, then the end.

- Services and roles: chat UI on App Service (Web Apps), "App Service remains the preferred option for its simplicity" (Container Apps and AKS named as options); Foundry Agent Service runs the agent; Azure OpenAI models (GPT-5 series); Cosmos DB for NoSQL holds "chat conversations and agent definitions" for the agent service; Azure Storage for uploaded files; AI Search for grounding knowledge; Application Gateway with a Web Application Firewall as the only internet entrance; Key Vault only for the gateway's TLS certificates ("doesn't require stored keys or other secrets"); Virtual Network with Private Link and private DNS; Azure Firewall for outbound rules; Entra ID; Application Insights and Log Analytics; Bastion and jump boxes for developers; DDoS Protection; optional Purview; Defender for Cloud.
- Deploy: infrastructure as code, "Define agents as code", CI/CD from "network-connected build agents", pinned model versions.
- History: in Cosmos DB, owned by the agent service. Option: "The client application manages conversation history."
- Sign-in: "Your application code must authenticate end users through Microsoft Entra ID and scope each conversation ... to the authenticated identity." And: "Foundry Agent Service doesn't enforce per-user authorization on conversations."
- Cost: "The most expensive components in the scenario are Azure Cosmos DB, AI Search, and DDoS Protection." No dollar number in what I read.
- Readiness: "isn't multiregion"; the agent service "lacks capabilities to replicate state, create backups, or perform point-in-time restores"; "build a recovery runbook". The implementation is "a foundation to develop custom solutions as you move toward production". WAF tuning: chat content causes false positives, and "the OWASP anomaly score accumulates across messages until the WAF blocks the request with an HTTP 403 error."
- Caching: not mentioned in what I read.

### B. Basic Microsoft Foundry chat reference architecture

READ, VENDOR, `updated_at` 2026-12-03. [page](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/basic-microsoft-foundry-chat)

- Services: App Service (Basic tier, one instance) runs the chat UI as a container; "Easy Auth" (the App Service built-in sign-in) with Entra ID; Azure Container Registry (Basic) holds the images, pulled "by using a managed identity"; Foundry with hosted agent; Azure OpenAI model (Global Standard); AI Search (Basic) as the knowledge store; Application Insights.
- History: the agent service keeps it, since the agent uses the Responses protocol.
- Deploy: `azd`, the Foundry REST API or the SDK. Reference code: `Azure-Samples/microsoft-foundry-basic`.
- Readiness: "This architecture isn't for production. It's an introductory architecture for learning and proof of concept (POC) purposes." No network security: "Services such as AI Search, Foundry, App Service, and Container Registry are reachable from the internet." No egress limits, no image scanning, no Azure Policy. Cost: "doesn't include controls to guard against cost overruns. ... Set Azure budgets and alerts early."
- Roles it lists: App Service gets "Foundry User" on the Foundry resource and "AcrPull" on the registry.

### C. `Azure-Samples/azure-search-openai-demo`

READ, VENDOR, undated page (7.8k stars, 1,026 commits). [repo](https://github.com/Azure-Samples/azure-search-openai-demo) and [productionizing.md](https://raw.githubusercontent.com/Azure-Samples/azure-search-openai-demo/main/docs/productionizing.md), [deploy_private.md](https://raw.githubusercontent.com/Azure-Samples/azure-search-openai-demo/main/docs/deploy_private.md)

- Backend Python (3.10 to 3.14), Node 20+ for the build.
- Services: Container Apps (default host; App Service as an alternative), Container Registry (Basic), Azure OpenAI, AI Search, Document Intelligence, Blob Storage (ZRS), Cosmos DB (serverless, optional, for history), Application Insights, optional AI Vision.
- Deploy: `azd up`; later `azd deploy`.
- Sign-in: optional Entra login (`docs/login_and_acl.md`). "The app is public by default."
- Cost: "Pricing varies per region and usage"; "The most significant ongoing cost is AI Search". Resources "will incur immediate costs" at `azd up`. Tear down with `azd down`.
- Readiness: "We strongly advise our customers not to make this code part of their production environments without implementing or enabling additional security features." Production advice: Container Apps with more CPU or a Dedicated profile, "keeping at least two replicas running"; 30K tokens per minute default capacity; inside a virtual network; consider API Management; load test with Locust.
- Private option adds: a VPN gateway, private endpoints for each service, private DNS and a DNS resolver, a Premium registry, and a Container Apps environment with workload profiles and at least one replica. It does not work with GitHub Actions or Azure DevOps pipelines (deploy needs the VPN). The page warns of added cost and a multi-step setup.

### D. `Azure-Samples/openai-chat-app-quickstart`

READ, VENDOR, undated. [repo](https://github.com/Azure-Samples/openai-chat-app-quickstart)

- A Quart (Python) app that streams JSON Lines to a plain HTML and JavaScript page. Services: Container Apps (Consumption, 0.5 CPU, 1 GiB), Container Registry (Basic), Azure OpenAI, Log Analytics; roles by Bicep. `azd up`.
- Sign-in: none for end users. The app uses its managed identity to reach Azure OpenAI. History: none.
- Readiness: dev server command is "for local development only"; suggests a firewall and/or virtual network; secret scanning; an IaC scan. Warns to take it down when idle.
- Closest to this product's shape (Python backend streaming, one container app).

### E. The AI gateway pattern (API Management)

SNIPPET only, VENDOR (Microsoft Learn search summaries, undated): API Management sits between apps and the model service, can replace keys with managed identity, accepts the Anthropic Messages API (on v2 tiers), and can do semantic caching with Azure Managed Redis. [genai gateway capabilities](https://learn.microsoft.com/azure/api-management/genai-gateway-capabilities), [semantic caching](https://learn.microsoft.com/en-us/azure/api-management/azure-openai-enable-semantic-caching). Not opened.

Not found: a Microsoft reference with Python on App Service or Container Apps that stores history in Azure SQL Database or PostgreSQL. The history stores seen are Cosmos DB (A, C) and the agent service (A, B). I did not open `microsoft/sample-app-aoai-chatGPT` (a fetch of its page failed with 404).

---

## 7. What appears in nearly all, and what only in the production versions

All INFERENCE from section 6, a count over four sources plus one snippet.

| Service | In nearly all | Only in production or enterprise versions | Where seen |
|---|---|---|---|
| Model service (Azure OpenAI or Foundry) | Yes | | A, B, C, D |
| App host: Container Apps or App Service | Yes | App Service Premium and zone redundancy for production | A (App Service), B (App Service Basic), C and D (Container Apps) |
| Azure Container Registry | In the container versions | Premium tier in the private version of C | B, C, D |
| Managed identity (no model key) | Yes | | A, B, D |
| Application Insights or Log Analytics | Yes | Diagnostics on every service | A, B, C, D |
| Infrastructure as code with `azd` and Bicep | Yes for samples | Pipelines from "network-connected build agents" (A) | B, C, D; A |
| Entra sign-in | Easy Auth in B; optional in C; none in D | Required, with per-user checks in your code (A) | A, B, C |
| AI Search | In the RAG ones | Standard tier, 3 replicas for zones (A) | A, B, C |
| Virtual network, Private Link, private DNS | No | Yes (A; the private option of C) | A, C |
| Application Gateway with WAF, DDoS Protection | No | Yes (A) | A |
| Azure Firewall for outbound | No | Yes (A) | A |
| Key Vault | Little: A uses it only for gateway certificates; no secrets stored | | A |
| Cosmos DB for history | No (B and A get it through the agent service) | Cosmos DB with continuous backup (A); optional in C | A, C |
| API Management | No | Optional model gateway (A, C advice, E) | A, C, E |
| Redis or another response cache | Not in any of A to D | Semantic cache with Azure Managed Redis in the gateway pattern (E, SNIPPET) | E |
| Defender for Cloud, Azure Policy, Purview | No | Yes (A) | A, B |
| Bastion and jump boxes, or a VPN gateway | No | Yes (A uses Bastion, C private uses VPN) | A, C |

- Knowledge sources: Azure AI Search in A, B and C (with Blob Storage for the documents in C, and Document Intelligence for reading them). Not needed for the first deployment.
- Response cache: no reference A to D has one. Only the gateway pattern with Redis (E).
- Where the secret lives: the models are reached by managed identity in A, B and D, so the samples avoid a model key. This product uses a key today (a key in an app secret), and Entra sign-in for the SDK is unproven (section 3).
- Production shape in one line (INFERENCE): the production versions add a network wall (private links, a gateway with a firewall, outbound control), recovery for state, and policy and defense services. That is the "soon after" list in the brief: a private network is where cost and approvals grow.

---

## 8. Independent reports of trouble

**Takeaway.** Few and old. None is about the Copilot runtime. All are ONE PERSON. I found no report about SQLite on a mount or cost that Researchers 1 and 2 do not cover.

| Report | What happened | Label |
|---|---|---|
| FastAPI SSE works locally, not in an Azure Web App (Microsoft Q&A, asked 2024-06-07) | A containerized FastAPI with `sse-starlette`: events sent, the Vue page got none. Headers `X-Accel-Buffering: no` and `Cache-Control: no-cache` did not help. A moderator guessed at a small plan and compute limits. No accepted answer. [page](https://learn.microsoft.com/en-us/answers/questions/1692967/fastapi-sse-working-locally-but-not-in-azure-web-a) | READ, ONE PERSON, unresolved |
| SSE on Linux App Service (Microsoft Q&A, 2023-11-23) | Solved by the poster: the error handler set `Content-Type` after the response had started, which caused internal errors. Application Insights found it. "The SSE works normally without changes." [page](https://learn.microsoft.com/en-us/answers/questions/1435763/enabling-sse-in-linux-azure-app-service) | READ, ONE PERSON. Good news for SSE on App Service |
| Another App Service thread: SSE not reaching the browser until the response ends; author suspected an internal proxy that buffers | [page](https://learn.microsoft.com/es-es/answers/questions/1434500/server-sent-events-not-working-in-app-service-(lin) | SNIPPET, ONE PERSON |
| Application Gateway buffering | Several Q&A threads say the response comes all at once when Application Gateway sits in front, and its default buffering "can't be bypassed" from the app; it must be switched off on the gateway. [thread](https://learn.microsoft.com/en-us/answers/questions/5571468/is-it-possible-to-bypass-application-gateway-defau) | SNIPPET, ONE PERSON. Matters if the "soon after" step adds the gateway of section 7 |
| nginx proxy to FastAPI inside Container Apps (2024-11-01) | 404 "This Container App is stopped or does not exist" until the `Host` header was set to the target's name. No Microsoft answer. | READ, ONE PERSON |
| Cold starts on Container Apps (GitHub issue 997 in `microsoft/azure-container-apps`, undated) | One user: a simple Python app took about 30 s to start the container and answer; another: about 12 s for Node, against 2 to 3 s on a competing service for the same image. Another: 14 to 18 s. [issue](https://github.com/microsoft/azure-container-apps/issues/997) | SNIPPET, ONE PERSON, numbers may be old |
| Microsoft's own cold-start page | "pulling your container image, provisioning resources, and starting your application code". Advises: small images, a registry in the same region, a custom liveness probe for slow starts ("Container Apps could kill the starting application because it fails the liveness probe"), retries on the client, and waking the app with a job. [page](https://learn.microsoft.com/en-us/azure/container-apps/cold-start), updated 2026-03-25 | READ, VENDOR |
| Timeouts with minimum replicas set to 1 on Container Apps (2024-10-18) | A Java gateway on the Consumption plan had intermittent timeouts after idle time even with a minimum of 1. No cause found; the moderator suggested the Dedicated plan, which the poster found too costly. [page](https://learn.microsoft.com/en-us/answers/questions/2106182/timeout-issue-in-azure-container-apps-despite-havi) | READ, ONE PERSON, unresolved |
| App Service request timeout of 230 seconds | A Q&A title says "azure app service timing out in 230 seconds". [thread](https://learn.microsoft.com/en-us/answers/questions/1167766/azure-app-service-timing-out-in-230-seconds) | SNIPPET, ONE PERSON. Researcher 1 covers the limit |
| Copilot SDK in containers | #1958, #1814 in section 1. | READ, ONE PERSON |

INFERENCE: for a cold start, this product has two slow things: a big image (about 196 MB runtime) and a runtime that starts inside the process at start-up (`docs/architecture.md`). A scale-to-zero setup would pay both on the first request. This is for Researcher 1's cost choice and for a trial.

---

## What must be requested

"Rough cost" is for the first deployment at the smallest sizes. A dash means I did not read a price. "Usually needs" is my INFERENCE unless a source is named. The services that hold the containers, the registry, the database, the share and the network are Researcher 1 and 2's items. I list only the ones from my topics, and the ones my topics add.

| Item | What it is in plain words | Why this product needs it | When | Rough cost | Approval or permission it usually needs in an organization | Source |
|---|---|---|---|---|---|---|
| A paid Azure subscription with pay-as-you-go billing | The billing account. Claude in Foundry refuses free-trial, student, credit-only and sponsored-credit subscriptions. | Needed to deploy Claude in Foundry at all. | First deployment | The model usage only | Likely already there. A new subscription may need a cost-centre approval. | READ [Foundry how-to](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-claude) |
| Microsoft Foundry resource and project, in a supported region | The Azure account that holds model deployments. | The place for the Claude deployment, and its key or Entra access. | First deployment | The resource itself: not read. Models are billed by use. | Permission to create the resource; Contributor or Owner on the resource group. A policy on allowed regions may apply. | READ same page |
| Azure Marketplace subscription to the Claude offer | A purchase of Anthropic's offer through Azure. It bills in "Claude Consumption Units". | Claude models in Foundry are bought this way. | First deployment | Tokens at Anthropic's rates (Haiku 5.5: $0.10 input, $0.50 output per million tokens, up to 100,000 tokens per prompt) | Often blocked: needs the right to buy Marketplace offers ("permissions required to subscribe to models from partners"). Many organizations restrict Marketplace purchases. Can be a long wait. | READ [billing](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-billing), [pricing](https://platform.claude.com/docs/en/about-claude/pricing) |
| A model deployment (for example `claude-haiku-5-5`, Global Standard) | A named instance of the model that the app calls. | The app's `model` field is the deployment name. | First deployment | Per use. Data Zone Standard (US): 1.1 times. | Same as Foundry resource. Quota is per subscription. | READ [claude-models](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models) |
| Quota for the model | The allowed requests and tokens per minute. Pay-as-you-go default for Haiku 5.5: 40 requests, 40,000 input and 8,000 output tokens per minute. | A trial with a few users fits. More users or long conversations may not. | First deployment (default); later (increase) | Free. | A quota increase request that "isn't guaranteed" to be approved. Enterprise accounts start at 10,000 requests per minute. | READ [quotas](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-quotas-limits) |
| Model key (or Entra access) for the Foundry resource | The secret the backend sends to the model service. | The product uses a model key today. | First deployment | None | A secret store (Key Vault, Researcher 2) and a rule on who may read the key. Organizations may forbid keys and ask for Entra. Then the role "Cognitive Services User" for the app's identity (a role assignment needs a role-assignment permission). Whether the SDK can do Entra for Claude is unproven. | READ [how-to](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-claude), [managed identity doc](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/azure-managed-identity.md) |
| Data retention setting of the subscription | Anthropic's rule on keeping data for some models. A subscription with zero data retention cannot call "Covered Models" (error 400). | A deployment may fail on a subscription with ZDR. | First deployment | None | The organization's subscription may already be set to zero retention. Only Anthropic can change it. | READ [how-to](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-claude) |
| Outbound access to the model service address | The backend must reach `*.services.ai.azure.com`. | Every message calls it. | First deployment (open); soon after (private) | None | In a locked network: an outbound firewall rule or a private endpoint to Foundry (private DNS zones named in the baseline architecture). | READ [baseline](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/baseline-microsoft-foundry-chat) |
| Outbound access at build time to GitHub release files and package registries | The image build downloads the 196 MB runtime from the Copilot CLI release page and the Python and Node packages. | The image needs the right runtime for its CPU. | First deployment | None | A firewall rule for `github.com` release downloads, or a mirror through `COPILOT_CLI_DOWNLOAD_BASE_URL`. | READ [Python README](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/python/README.md) |
| An image for `linux/amd64`, glibc base | The container image, built for Azure's CPU type. | The owner's Mac builds `arm64` by default. | First deployment | None | Image build tools: see Researcher 1. A cloud build (`az acr build`) avoids local Docker. | INFERENCE |
| Copy of the runtime license in the image, kept unchanged | The license text and notices from the runtime package. | The redistribution conditions ask for it. Needed if the image is shared. | First deployment (good habit); soon after (the work copy) | None | A legal check of the "GitHub Copilot CLI License" for the organization. | READ [LICENSE.md](https://raw.githubusercontent.com/github/copilot-cli/main/LICENSE.md); INFERENCE |
| A way to serve the page and pass on `/api` | One of: the backend serves the built files, a second small web container, or Container Apps path routes. | Nothing serves the built page today. | First deployment | None to small (one more container for the proxy option) | Path routes need the permission `httpRouteConfigs/write` on the environment (Contributor on the environment has it). | READ [rule-based routing](https://learn.microsoft.com/en-us/azure/container-apps/rule-based-routing) |
| A custom domain and a certificate | Your own web address, instead of the default `*.azurecontainerapps.io`. | Not needed for a trial. An organization will want its own name. | Soon after | Domain: yours. Certificate: Container Apps can manage one (Researcher 1). | DNS change by the network team; certificate policy. | READ [ingress](https://learn.microsoft.com/en-us/azure/container-apps/ingress-overview) names custom domains |
| GitHub sign-in (OAuth App or GitHub App), only if a Copilot subscription route is chosen | A registered app at GitHub that users sign in through. | Not needed with a model key. | Later, if at all | Each user pays a Copilot subscription. | A GitHub organization owner may need to approve the app. | READ [github-oauth.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/github-oauth.md) |
| A gateway layer (Application Gateway with WAF, or API Management) | A front door that filters and routes traffic, or a gateway for model calls. | Appears in Microsoft's production references. | Soon after (private network) or later (response cache) | Not read here. The baseline says its most expensive parts are Cosmos DB, AI Search and DDoS Protection. | A network team; virtual network and Azure Policy. The gateway buffers responses unless switched off (SNIPPET reports). | READ [baseline](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/baseline-microsoft-foundry-chat); SNIPPET |
| Budgets and alerts for the model bill | Spending limits that mail you. | Foundry has "no controls to guard against cost overruns" in Microsoft's own basic design. | First deployment | Free | Permission on the subscription's cost management. | READ [basic architecture](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/basic-microsoft-foundry-chat) |

---

## What can only be learned by trying

1. Whether the SDK's `anthropic` provider reaches `https://<resource>.services.ai.azure.com/anthropic` with a key, and whether it adds the right path and headers. And whether the same works with a bearer-token callback and a managed identity.
2. Whether a Claude model on Foundry gives the reasoning pieces, in the same order, as the Anthropic API did in the earlier trial. The product's page depends on this.
3. Whether the stream survives 240 seconds and longer on Container Apps, and what the 240 seconds mean (total or idle). With the 15-second comment lines.
4. Whether the runtime starts in the `amd64` Debian image, as a user that is not root, with `HOME` and the session folder writable, and with no internet at start (`COPILOT_SKIP_CLI_DOWNLOAD=1`).
5. Which folders the runtime writes beyond the session folder (`~/.copilot`, a SQLite session store), and whether any must sit on the share or can stay on the container's disk.
6. How long the first request takes after scale-to-zero, with this image and its runtime start.
7. Whether the default quota (40 requests per minute) is enough for the owner's own use, and what the runtime does on 429.
8. Whether the Marketplace purchase works on the owner's personal subscription (paid, with a card), and what an organization's policy says.
9. Memory in use for an idle runtime and for one long session. No vendor number.
10. Whether an upgrade from SDK 2.0.1 to 2.0.8 changes anything the product uses (the Python constructor order changed in a preview).

## Not found or not verified

- The text of the license in full. I got pieces through a summarizing tool, and no sentence about cloud hosting, a "service provider" or organizations (beyond the Microsoft 365 line). No date or version on the page.
- Whether the SDK's runtime package is covered by the "GitHub Copilot CLI License". The SDK docs do not give a license for it.
- Any vendor statement on non-root users, writable folders, memory, a Docker `HEALTHCHECK`, or an arm64 against amd64 build. Everything on these in section 1 is my inference.
- The CPU type of Azure's default hosts. I did not read a page that says "amd64" for Container Apps or App Service. Researcher 1 should confirm.
- Whether the `anthropic` provider type works against the Foundry Anthropic address, with a key or with Entra. No source found. Issue #2695 hints that Claude on Foundry works, but the type used there is not shown.
- Foundry regions for Claude: the page that lists them was not opened.
- Azure OpenAI quota, access rules and prices today: not looked up.
- Price of Azure Static Web Apps Standard: the page showed a placeholder.
- A changelog for SDK v2.0.2 to v2.0.8: the `CHANGELOG.md` file is stale, and the release notes were seen only through a summary of the releases page. The breaking-change list in section 1 is the summarizer's reading.
- GitHub issue pages and PR #1822 were read through summaries. PR #1822 itself returned 404. The statement about the default of the session store in mode "empty" comes from a search summary of a mirror page (SNIPPET).
- Whether Container Apps rule-based routing is GA (the sample Bicep uses a preview API version). Whether the 240-second limit is total or idle.
- Whether FastAPI's `app.frontend()` is in the FastAPI version that `backend/uv.lock` pins. Not checked.
- The Microsoft tutorial on an nginx proxy on Container Apps, `Azure-Samples/microsoft-foundry-basic`, `microsoft-foundry-baseline` and the "foundry-agent-webapp" repository: named, not opened.
- The AI-gateway and semantic-cache pages: search summaries only.
- Independent post-mortems of the Copilot SDK in production, and of Container Apps running a native-binary Python image: none found. Searches for Docker, Alpine and arm64 reports on the SDK found one CLI issue (#3696, seen on a mirror site) and nothing on the SDK repository itself.
- Independent reports on storage mounts, SQLite and cost for these services: not searched, because Researchers 1 and 2 cover them.
