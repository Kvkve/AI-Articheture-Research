# Hosting and release on Azure: Researcher 1

Access date for every source: 2026-12-06. Prices are in US dollars, region East US, from the Azure Retail Prices API unless said otherwise. Prices change.

Labels used in this file:

- READ = I opened the page and read the text.
- SNIPPET = I saw only a search result summary.
- INFERENCE = my own reasoning from other facts.
- Kind of evidence: vendor claim (Microsoft or another vendor), measured data (a number someone measured), one person's experience (a forum post or blog).

## Method note

- I opened about 38 pages or API results. Four of them gave nothing useful: two pricing pages whose prices did not load (they show "$-"), and two price API calls (one was refused with HTTP 429, one returned no rows).
- I ran 17 web searches.
- I ran nothing on a computer, installed nothing, created no account. I tested nothing on Azure. All "works" and "does not work" statements come from pages and reports.
- The pricing pages of `azure.microsoft.com` show "$-" instead of numbers when read by a tool. So I took numbers from the public Azure Retail Prices API (`prices.azure.com`). That is vendor data, READ, East US, USD. The API also showed items that I could not explain (see section 10).
- Researchers 2 and 3 cover the database, the file share, Key Vault and the page server. My cost table has only what I could price.

## Takeaways

1. Azure Container Apps is the best fit for the first deployment. It has built-in HTTPS, a free certificate for a custom domain, a file share mount, a pull from the registry by managed identity, and billing by the second. (READ, vendor)
2. The 240-second limit is real: "Request time out is 240 seconds" (READ, vendor). The page does not say if it is a total limit or an idle limit. A 15-second comment line probably keeps the stream alive (INFERENCE). Only a trial can show it. The limit can be raised only with "premium ingress", which needs a dedicated D4 or larger machine pool with at least two nodes (READ, vendor). That is far too costly for this product.
3. A deployment runs two copies for a while. In the default mode, the new version is started and made ready before traffic moves, and the old one is stopped after (READ, vendor). Both copies could mount the same file share. The platform also says replica counts are "a target amount, not a guarantee" (READ, vendor). This is the biggest risk for the state in memory and for SQLite.
4. `az acr build` (build in the cloud, no local Docker) may not work on a free-credit account. Microsoft says ACR task runs are "temporarily paused from Azure free credits" (READ, vendor). Reports of the error `TasksOperationsNotAllowed` say that moving to pay-as-you-go fixes it (SNIPPET, one person's experience).
5. Container Apps and Container Instances accept only linux/amd64 images (READ, vendor). The owner's Mac is arm64. An image built on it must be built for amd64 on purpose, or built in the cloud.
6. Container Instances (ACI) has no built-in HTTPS for the application and gives no rolling release. It is the wrong tool (INFERENCE from READ pages). App Service (Web App for Containers) works but has one container per app, a 240-second limit that cannot be changed, and a retiring Docker Compose feature.
7. A rough monthly bill for the first deployment is about $15 to $50 for the two apps and the registry, before the database and the file share (INFERENCE from READ prices, section 10). The always-on single replica costs most.
8. Docker Desktop is free for a person and for a company with fewer than 250 employees and less than $10 million revenue; above that it needs a paid plan (READ, vendor). Alternatives exist (Rancher Desktop, Podman, Colima). Their licenses I saw only in search snippets.
9. For release: by hand with `az containerapp update` first. Later GitHub Actions with a federated credential (no secret stored). Bicep, Terraform and `azd` are not needed for the first deployment.
10. The cost traps are Log Analytics ingestion above 5 GB a month, a private endpoint on the Container Apps environment (extra hourly charge), and a new meter "Environment Management Hour" at $0.10 an hour that I could not explain (section 10).

## 1. Basic terms of Azure (main)

Takeaway: a newcomer needs eight words, and for a personal trial the owner is automatically the Owner of everything. In an organization the owner will probably get less than that, and each missing permission is a request to someone else.

Terms in plain words. Sources for the definitions: [Azure Resource Manager overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview) (page date 2026-08-04, READ, vendor), [Azure roles, Entra roles and classic roles](https://learn.microsoft.com/en-us/azure/role-based-access-control/rbac-and-directory-admin-roles) (updated 2026-11-26, READ, vendor).

| Term | Plain meaning | Note |
|---|---|---|
| Tenant | The organization's account in Microsoft Entra ID, the sign-in service. It holds the users and the app registrations. | In the Learn text: "Each subscription is associated with a Microsoft Entra directory." A personal Microsoft account gets its own tenant. A company has one tenant for all its people. |
| Management group | A folder that holds subscriptions. Organizations use it to attach rules (Azure Policy). | The Cloud Adoption Framework says: do not give workload teams roles at management group level, and do not make management groups for production and test; use separate subscriptions (READ, vendor, [page](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-management-groups), updated 2026-12-03). |
| Subscription | The unit of billing and of access. Every resource lives in one. Quotas are per subscription and region. | "Azure subscriptions help you organize access to Azure resources. They also help you control how resource usage is reported, billed, and paid for." |
| Resource group | A folder that holds the resources of one solution that live and die together. | "When you delete a resource group, all resources in the resource group are also deleted." (READ, vendor). This is the "delete everything" button. |
| Region | A place such as East US where a resource runs. A resource group has a region too, for its metadata. | Not every service exists in every region. Some subscriptions cannot use some regions (READ, [resource providers page](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/resource-providers-and-types), updated 2026-02-27). |
| Resource provider | The part of Azure that supplies one kind of resource. Examples: `Microsoft.App` for Container Apps, `Microsoft.KeyVault`. A subscription must be "registered" for a provider before it can create that kind of resource. | "You must have permission to do the `/register/action` operation... included in the Contributor and Owner roles." The portal usually registers it for you. A deployment script may not (READ, vendor). The Container Apps guide tells the user to register `Microsoft.App`, `Microsoft.OperationalInsights` and, for log settings, `Microsoft.Insights` ([containerapp up](https://learn.microsoft.com/en-us/azure/container-apps/containerapp-up) and [log options](https://learn.microsoft.com/en-us/azure/container-apps/log-options), READ, vendor). |
| Role assignment (Azure RBAC) | "This person or program has this role on this scope." A scope is a management group, subscription, resource group or one resource. Lower scopes inherit. | Owner: full access and can assign roles. Contributor: full access to manage resources but "Can't assign roles in Azure RBAC". Reader: view only. User Access Administrator: assign roles (READ, vendor). |
| Quota | A limit per subscription and region, or per Container Apps environment. | "Your default quotas depend on factors that include the age and type of your subscription." Requests can go to Azure Support ([quotas page](https://learn.microsoft.com/en-us/azure/container-apps/quotas), updated 2026-10-16, READ, vendor). |

Two kinds of role exist and a newcomer mixes them up (READ, vendor): Azure roles control resources; Microsoft Entra roles control users, groups and app registrations. "By default, Azure roles and Microsoft Entra roles don't span Azure and Microsoft Entra ID." So Owner of a subscription does not let a person create an app registration or a user. (Researcher 2 covers single sign-on.)

What a personal account gets today (READ, vendor, [Azure free account page](https://azure.microsoft.com/en-us/pricing/purchase-options/azure-account/)):

- A "$200 credit" to use "within 30 days".
- Free monthly amounts of "20+ popular services for 12 months" and "65+ always-free services".
- To go on after 30 days or after the credit is used, "Move to pay-as-you-go pricing"; otherwise "your account and services will be disabled".
- A phone number, a non-prepaid credit or debit card, and a Microsoft or GitHub account.
- Under pay-as-you-go the owner pays only for usage above the free amounts.

INFERENCE: a person who creates a personal subscription is its Owner, so the trial needs no request. The owner can register providers, assign roles and create budgets. In an organization the same work needs these roles (INFERENCE from the RBAC and provider pages): Contributor on a resource group for most resources; Owner or User Access Administrator (or Role Based Access Control Administrator) on the resource group to give the app's managed identity the `AcrPull` role; permission to register providers on the subscription (often done once by a platform team); and an Entra role to create an app registration for GitHub OIDC or single sign-on.

Evidence that new subscriptions have limits: the budgets page says "If you have a new subscription, you can't immediately create a budget or use other Cost Management features. It might take up to 48 hours" (READ, vendor, [budgets tutorial](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets), updated 2026-11-18).

## 2. The services that run containers (main)

Takeaway: use Azure Container Apps. App Service is the fallback. Container Instances is the wrong shape. AKS is too much.

### Azure Container Apps (ACA)

What it is: a managed service on top of Kubernetes. You give it images; it gives you ingress (the entrance), HTTPS, scaling and revisions. An "environment" is a boundary that holds one or more container apps; apps in it share a network and a log destination (READ, vendor, [ingress overview](https://learn.microsoft.com/en-us/azure/container-apps/ingress-overview), page date 2026-10-09, updated 2026-12-01). A "revision" is an unchangeable snapshot of one version of an app ([revisions](https://learn.microsoft.com/en-us/azure/container-apps/revisions), updated 2026-02-26, READ).

Billing, Consumption plan (READ, vendor, [billing](https://learn.microsoft.com/en-us/azure/container-apps/billing), updated 2026-03-25):

- Two meters: vCPU-seconds and GiB-seconds, plus HTTP requests.
- Free every month per subscription: the first 180,000 vCPU-seconds, 360,000 GiB-seconds and 2 million requests.
- Scaled to zero: no resource charge.
- At the minimum replica count above zero, a replica is billed at the lower "idle" rate when it handles no request, uses less than 0.01 vCPU and receives less than 1,000 bytes per second. Otherwise the active rate applies.
- Prices from the Retail Prices API, East US (READ, vendor): vCPU active $0.000024 per second; vCPU idle $0.000003 per second; memory active and idle $0.000003 per GiB-second; requests $0.40 per million. Start date 2022-06-01 for these meters.
- Sizes on the Consumption plan are fixed pairs, from 0.25 vCPU with 0.5 GiB up to 4 vCPU with 8 GiB; in a "Consumption only" environment the limit is 2 cores and 4 GiB ([containers page](https://learn.microsoft.com/en-us/azure/container-apps/containers), READ, vendor).

Estimates for one replica, always on (30 days = 2,592,000 seconds; my arithmetic from the prices above, INFERENCE; the free grants subtracted at the same rate as the meter they cover):

| Size | Always active (a stream open all month) | Always idle (no traffic) |
|---|---|---|
| 0.5 vCPU, 1 GiB | about $33 | about $10 |
| 1 vCPU, 2 GiB | about $72 | about $22 |

A real product sits between the two: an idle replica is billed at the idle rate and only the minutes with a stream are billed active. I do not know how much memory the Copilot SDK runtime needs (it is a 196 MB binary plus Python); Researcher 3 may know. Scaled to zero: $0 for compute, and a cold start on the first request (section 3).

HTTPS and domains (READ, vendor): HTTP ingress terminates TLS, "HTTPS endpoints that always use TLS 1.2 or 1.3", port 80 redirects to 443, and every app gets a default FQDN. A custom domain needs a certificate: bring your own or use a "free managed certificate" ([custom domains](https://learn.microsoft.com/en-us/azure/container-apps/custom-domains-certificates), updated 2026-02-27). DNS records needed: a CNAME or A record and a TXT record `asuid` for ownership.

Two containers reaching each other (READ, vendor): "Internal" ingress makes an app reachable only from other apps in the same environment; apps in one environment can call each other by app name. Mind that "internal" ingress on an internal environment hides the app from the rest of the virtual network too. Ingress also supports IP restrictions, built-in authentication, traffic splitting and session affinity. Rule-based routing by path to different apps exists at the environment level ([ingress environment configuration](https://learn.microsoft.com/en-us/azure/container-apps/ingress-environment-configuration), updated 2026-03-25, READ). That is for Researcher 3, question 5(d): yes, ACA can route by path.

File share (READ, vendor, [storage mounts](https://learn.microsoft.com/en-us/azure/container-apps/storage-mounts), page date 2026-10-13):

- The container's own disk is lost when the container stops or restarts. Size: 1 GiB at 0.25 vCPU or less, 2 GiB up to 0.5, 4 GiB up to 1, 8 GiB above.
- Azure Files can be mounted as SMB or NFS. "Multiple containers can mount the same file share, including ones that are in another replica, revision, or container app."
- NFS needs a custom virtual network. NFS has no encryption in transit; a storage account that requires secure transfer fails with `mount.nfs: access denied by server`.
- A new SMB mount can use managed identity (preview) instead of the storage account key. It needs the role "Storage File Data SMB MI Admin" on the storage account and the right to write role assignments. Existing key mounts stay supported.
- Only classic file shares are supported, not the newer `Microsoft.FileShares` type. Blob storage and Azure NetApp Files cannot be mounted.

Secrets: each app has a secrets list; an environment variable can point to a secret. "Revisions must be restarted before a container recognizes new secret values" (READ, vendor, revisions page). Key Vault references are Researcher 2's topic.

Logs: see section 9. Limits: Linux amd64 images only; privileged containers not allowed; an image up to 8 GB on the Consumption profile (READ, vendor, containers page).

### Azure App Service (Web App for Containers)

What it is: the older web hosting service, which can run one custom container per app on a plan (a plan is a rented machine that holds apps). You pay for the plan whether or not it is busy. (READ, vendor, [custom container page](https://learn.microsoft.com/en-us/azure/app-service/configure-custom-container), page date 2026-10-08, updated 2026-11-25.)

- Price, Linux, East US (READ, vendor, Retail Prices API): Basic B1 $0.017 per hour (about $12.40 a month at 730 hours; 1 vCPU, 1.75 GB from the pricing page, which I saw without prices), B2 $0.034 per hour, Premium v3 P1v3 $0.155 per hour (about $113 a month). A P0v3 row was not returned. Plans do not scale to zero in the way ACA does (INFERENCE; the Free F1 plan exists with 60 CPU minutes a day, from the pricing page, READ).
- HTTPS: "App Service terminates TLS at the front ends." (READ.) Custom domains and certificates: not read.
- One port only: "App Service currently allows your container to expose only one port for HTTP requests." Set `WEBSITES_PORT` (READ).
- Two containers: the Docker Compose feature "will be retired on March 31, 2027"; sidecar containers replace it (READ). A frontend container and a backend container in one app would be a sidecar set; two separate apps on one plan is the simpler shape (INFERENCE).
- Storage: `/home` can persist if `WEBSITES_ENABLE_APP_SERVICE_STORAGE=true`; it is off by default on Linux custom containers. You can also mount Azure Storage paths (READ; details on the separate page I did not open).
- Registry pull by managed identity: works, but the registry must allow ARM audience tokens (`az acr config authentication-as-arm update ... --status enabled`) or the pull fails with `UNAUTHORIZED` (READ).
- "If you change your Docker container settings to point to a new container... App Service continues to serve requests from the old container" until the new one answers (READ). So here too two copies can overlap.
- "In rare cases, the app instances might change without a scale operation." (READ.) The platform can move the app.

### Azure Container Instances (ACI)

What it is: "the fastest and simplest way" to run a container group with no VM management (READ, vendor, [overview](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-overview), updated 2026-11-20).

- Billing by the second. Retail Prices API, East US (READ): vCPU $0.0405 per hour, memory $0.00445 per GB-hour. One vCPU and 2 GB always on: 730 x (0.0405 + 2 x 0.00445) = about $36 a month (INFERENCE). It has no scale to zero for a service; a stopped group can be started again (INFERENCE).
- Public access: an IP address and an FQDN `label.region.azurecontainer.io`. I found no built-in custom TLS certificate for the application (not found; INFERENCE that you must add a sidecar proxy or Application Gateway). The page says that if a group restarts, its IP may change; for a fixed IP use Application Gateway.
- "Your container groups may restart due to platform maintenance events." (READ.) Only x64 images; Azure Files mounts are supported for Linux; multi-container groups are supported for Linux.
- No rolling release or revisions (INFERENCE; NGroups offers rolling upgrades but that is a different feature).
- Why this matters: the vendor guide for the SDK names ACI with an Azure Files share (the brief's lead). ACI is simple but lacks the HTTPS front, the release model and the path routing that this product needs.

### Azure Kubernetes Service (AKS), one paragraph

AKS gives the full Kubernetes control: you manage node pools, upgrades, ingress controllers, certificates and storage classes. It has a Free tier (no SLA, "pay only for underlying resources") and a Standard tier at $0.10 per cluster hour (SNIPPET, vendor blog from 2023; price page not readable). The nodes cost money all month. For two containers and one replica it is too much work and too much cost. ACA itself runs on Kubernetes and hides it (READ). Consider AKS only if an organization insists on it (INFERENCE).

### Comparison for this product (INFERENCE from the READ facts above)

| | Container Apps | App Service | Container Instances |
|---|---|---|---|
| Fit for first deployment | best | works | poor |
| Built-in HTTPS and free certificate | yes | yes (domain certificate not read) | no (not found) |
| Scale to zero | yes | no | no |
| Two apps talking | internal ingress, by app name | two apps; network rules | one group, local network |
| Mount Azure Files | yes, SMB and NFS | yes (storage mount page not read) | yes |
| Release without overlap | no by default (section 4) | slot or restart; overlap likely | replace the group |
| Timeout of a long response | 240 s, premium ingress to 30 min idle | about 240 s, not changeable | no managed front |
| Cost of one small always-on replica | about $10 to $33 (0.5 vCPU, 1 GiB) | about $12 (B1) to $113 (P1v3) | about $36 (1 vCPU, 2 GB) |

## 3. Streaming through the services (main)

Takeaway: nothing I found proves that Server-Sent Events work for more than 4 minutes on Container Apps. A comment line every 15 seconds probably keeps an idle timer from firing. Only a trial can say. Cold starts of 15 to 25 seconds were reported for small images.

### Azure Container Apps

- READ, vendor: ingress overview lists "Request time out is 240 seconds" under HTTP ingress. It does not say "default", and it does not say if the clock counts total time or idle time. Also it lists support for HTTP/1.1, HTTP/2 and WebSocket.
- READ, vendor: premium ingress mode has "Idle request timeout... Minimum 4, Maximum 30, Default 4" minutes, and a "Termination grace period" default 500 and up to 3,600 seconds ([ingress environment configuration](https://learn.microsoft.com/en-us/azure/container-apps/ingress-environment-configuration)). Premium ingress needs a workload profile of type D4 to D32 that is not the Consumption profile, not shared with apps, "The minimum number of node instances is two", and it is billed at the profile's rate. INFERENCE: this suggests the 240 seconds is an idle timeout (default 4 minutes, shown as 4 in the table), not a total limit. That is unverified.
- SNIPPET, one person's experience, [Microsoft Q&A, asked 2025-02-10](https://learn.microsoft.com/en-us/answers/questions/2156108/azure-container-app-load-balancer-tcp-rst-messages) (I read it): the load balancer that is created with the app has a 4-minute idle timeout and "does not send the TCP RST packets"; the asker's workaround was application-level keepalive data after 4:20 of silence. A Microsoft moderator said Container Apps do not permit kernel parameter changes in the container, and advised application-layer keepalives. No accepted answer.
- READ, one person's experience, [Microsoft Q&A, asked 2024-04-11](https://learn.microsoft.com/en-us/answers/questions/1654967/http-504-error-on-container-apps-after-10-min-of-i): a user got a 504 after about 4 minutes with a front-end that hung. No answer, cause unknown.
- SNIPPET: a third-party "lab" page claims Container Apps ends idle HTTP requests at about 240 seconds and that bytes every 30 seconds reset the timer. Its own status says the experiment is not yet run. Treat it as a hypothesis only. I could not open it (it redirected to another host).
- Buffering by the entrance: I found no page that says the Container Apps ingress buffers a response, and none that says it does not (not found). The ingress is an Envoy-based proxy (SNIPPET from a search summary; not READ). INFERENCE: the 15-second comment lines in the backend help whatever the buffering is, because they keep bytes flowing.
- Session affinity exists (READ). The product does not need it with one replica.

### App Service

- READ, vendor, [troubleshooting page](https://learn.microsoft.com/en-us/troubleshoot/azure/app-service/web-request-times-out-app-service) (updated 2026-08-26): "Azure Load Balancer has a default idle timeout setting of four minutes... App Service returns a timeout to the client if your application doesn't return a response within approximately 240 seconds (230 seconds on a Windows app, 240 seconds on a Linux app)." The page offers WebJobs for long work and gives no setting to raise the limit.
- SNIPPET: a Microsoft Q&A answer says the limit "can't be changed" (not opened).
- READ, one person's experience, [asked 2024-06-07](https://learn.microsoft.com/en-us/answers/questions/1692967/fastapi-sse-working-locally-but-not-in-azure-web-a): FastAPI SSE worked locally and not on App Service; headers like `X-Accel-Buffering: no` did not help; no confirmed cause or fix in the thread. Other SSE-on-App-Service threads exist (SNIPPET, titles only: "Server Sent Events not working in App Service (Linux, containers)", "Python Flask app running on Azure App Service suspending server sent events").

### Container Instances

No managed front-end, so no platform timeout from Azure on the path. The timeouts then come from whatever front you add (INFERENCE).

### Application Gateway, API Management, Front Door

If an organization puts one of these in front, each adds its own timeouts and buffering. Application Gateway docs say to send a comment line so that SSE connections are not closed (SNIPPET, vendor, Application Gateway for Containers SSE page). API Management guidance says to keep a connection alive if it may be idle for 4 minutes or more (SNIPPET). I did not read their full pages.

### Cold start after scale to zero

- READ-adjacent, SNIPPET, vendor: Microsoft has a cold-start page: the steps are pulling the image, provisioning resources and starting the code; it advises small images and a registry close to the environment, and gives no numbers ([cold start](https://learn.microsoft.com/azure/container-apps/cold-start), search result only).
- SNIPPET, measured data from a third-party lab (April 2026, Consumption, Korea Central, five cold starts): image pull 2.2 to 3.9 seconds, total 19 to 26 seconds. Another report, [GitHub issue 997](https://github.com/microsoft/azure-container-apps/issues/997): a 50 MB image pulled in 1 to 2 seconds, but the first response took 15 to 25 seconds (one person's experience). A vendor blog claims about 20 seconds for Consumption cold start against 1.5 seconds for a new tier called Express (SNIPPET, vendor claim).
- A Microsoft answer says there is no promised time to scale up from zero (SNIPPET).
- INFERENCE for the product: an image with Python and a 196 MB binary is bigger than those tests. Pull time probably grows by seconds, not minutes, but nobody measured it for this image. Also the backend starts the SDK runtime at startup, which adds time. With one always-on replica (minimum replicas = 1) there is no cold start (READ, scale doc), so the design should not scale the backend to zero.

## 4. Keeping one replica (main)

Takeaway: set min and max replicas to 1. During a release two copies still run for a while, and the platform does not promise exactly one. The product must either survive an overlap, or the release must stop the old copy first.

READ, vendor, [scale doc](https://learn.microsoft.com/en-us/azure/container-apps/scale-app) (page date 2026-05-19):

- Defaults: minimum replicas 0, maximum 10. The maximum can be set to 1 (minimum value 1). "If you want to ensure that an instance of your revision is always running, set the minimum number of replicas to 1 or higher."
- "Replica quantities are a target amount, not a guarantee."
- "During platform upgrades or maintenance, you might temporarily see more replicas than expected. Container Apps ensures your production workload isn't affected by pre-warming new replicas before shifting traffic."
- If ingress is on and you set no rule, the default HTTP rule applies (0 to 10). You turn this off by setting minimum and maximum to 1 (INFERENCE; the page gives the limits but not this exact recipe).

READ, vendor, [revisions](https://learn.microsoft.com/en-us/azure/container-apps/revisions) (page date 2025-10-27, updated 2026-02-26):

- Single revision mode is the default. "Once all the replicas are running as defined by the scale rule, then traffic is diverted from the old version to the new one... Old revisions are automatically deprovisioned." "The existing active revision isn't deactivated until the new revision is ready."
- A new revision is ready when it has provisioned, scaled up to match the previous revision's replica count, and passed its startup and readiness probes.
- INFERENCE: yes, two copies run for a moment during every release. A change of any setting in the "template" section (image, scale rules, environment variables) makes a new revision. A change in the "configuration" section (secret values, ingress, registry credentials) does not make a new revision, and a secret needs a restart to take effect.
- Multiple revision mode lets a person decide when to deactivate the old revision (READ). So the owner could deactivate the old revision first and accept a short outage (INFERENCE). I found no "recreate" option that stops the old copy before it starts the new one (not found).
- SNIPPET, vendor: on shutdown, the container gets SIGTERM and, "If your application doesn't respond within 30 seconds to the SIGTERM message, then SIGKILL terminates your container" (from the application lifecycle page; I saw only a search summary).
- I found no page that says whether `maxReplicas: 1` stops the overlap in a release (not found; the search for it returned nothing on this).

What an overlap means here (INFERENCE from `docs/architecture.md`, which I read):

- The marks of "which conversation is answering" are in memory per process. Two copies each have their own marks, so one conversation could get a message in both. In practice the traffic goes only to one copy at a time, but the old copy may still be finishing a stream.
- The token key is random at each start unless the variable is set. Two copies without the variable sign tokens with different keys. Set `POC_TOKEN_SECRET_KEY` for any deployment (READ in the architecture file).
- Both copies mount the same Azure Files share for session files and, if the database stays SQLite, for the database. The old copy has an open SDK session and the new copy resumes sessions from the same files. This is where file-lock reports (Researcher 2) matter.
- An unplanned restart or a platform move gives the same overlap or a gap. An answer streaming at that moment is cut; the browser sees a stream that closes with neither "end" nor "error", which the page already handles (architecture file, ending 3).

For App Service: a change of container setting keeps the old container serving until the new one answers (READ). So overlap is likely there too. A slot swap warms up the new version first (my knowledge; not read; unverified).

## 5. The registry for images

Takeaway: use Azure Container Registry Basic, about $5 a month. The hosting service pulls with a managed identity and the `AcrPull` role. The GitHub Container Registry works too but needs a stored token in Container Apps.

Azure Container Registry (ACR) tiers. Prices from the Retail Prices API, East US (READ, vendor): Basic $0.1666 per day (about $5.00 a month), Standard $0.6666 per day (about $20), Premium $1.6666 per day (about $50); extra storage $0.10 per GB a month. Included storage: Basic 10 GiB, Standard 100 GiB, Premium 500 GiB (SNIPPET, vendor pricing page). Private endpoints are Premium only (SNIPPET, vendor docs on SKUs). Task runs cost $0.0001 per vCPU-second (READ, API; one row of 0.0 appears per tier, which I read as a free amount; INFERENCE).

How the hosting service pulls an image:

- Container Apps: "You can use an Azure managed identity to authenticate with Azure Container Registry instead of using a username and password... the identity must be enabled in the app and it must be assigned `acrPull` role in the registry." (READ, vendor, [containers page](https://learn.microsoft.com/en-us/azure/container-apps/containers).) Or username and password stored as a secret. Setting the role needs the right to write role assignments on the registry.
- The ACR "admin user" is a shared username and password switched on in the registry. It is easy and weaker. Fine for a trial; an organization will often forbid it (INFERENCE).
- App Service: same idea with `acrUseManagedIdentityCreds` and the ARM audience setting (READ).
- Docker Hub: avoid. "Docker Hub limits the number of Docker image downloads. When the limit is reached, containers in your app fail to start." (READ, vendor.)
- GitHub Container Registry (GHCR): works with Container Apps. "When using a non-ACR registry such as GHCR, you must configure your container app to authenticate with the registry even if the image is public." A private image needs a personal access token with `read:packages` stored as a secret (READ, vendor, [GitHub Actions page](https://learn.microsoft.com/en-us/azure/container-apps/github-actions), updated 2026-05-08). INFERENCE: GHCR costs nothing extra for a public repository and avoids the registry bill, but a stored token that someone has to rotate replaces the managed identity. Also the license of the SDK runtime decides if the image may be public at all (Researcher 3, question 2). Do not put the runtime in a public image before that is settled.
- Unique tags: use the commit hash, not `latest` (READ, vendor, in both the Container Apps pages). A static tag causes cache problems and no new revision.

## 6. Tools on a developer's computer (main)

Takeaway: for the first deployment the owner needs the Azure CLI and a way to build an amd64 image. Docker Desktop is free for the owner as a person. A cloud build removes the need for local Docker, but may not work on a free-credit account.

What to install (INFERENCE from the READ pages): the Azure CLI (`az`), plus its Container Apps extension (`az extension add --name containerapp --upgrade`, READ in several Learn pages). Optionally a container tool for local builds. The Azure CLI license I did not check (my belief: open source under MIT; unverified).

Docker Desktop terms (READ, vendor, [Docker FAQ](https://www.docker.com/pricing/faq/)): free use in "a commercial undertaking with fewer than 250 employees and less than US $10,000,000... in annual revenue", or for a non-commercial open-source project; "Government Entities shall not use Docker Desktop... without purchasing a Subscription". Paid plans: Pro from $5 to $11 per user a month depending on billing, Team $15 to $16 per user a month (as the page states; the page is a price-change note; Business price not shown). INFERENCE: a person in a large organization needs a paid seat or a different tool, and the organization's software approval list decides. The owner's personal trial is inside the free terms if the owner is a person with a personal project; I give no legal advice.

Other tools. I saw only search snippets (SNIPPET, vendor and blog claims, not checked in the repositories):

- Rancher Desktop: Apache 2.0, GUI, Mac, Windows, Linux.
- Podman and Podman Desktop: Apache 2.0, Mac, Windows, Linux; a different design that is not a drop-in copy of Docker.
- Colima: MIT, command line, macOS and Linux (not Windows), built on Lima.
- OrbStack: Mac and Linux. Its license I did not check.
- Not found: whether an organization's approved list includes any of them.

Building without local Docker:

- `az acr build`: sends the folder to the registry and builds there. "Without needing a local Docker Engine installation." (READ, vendor, [ACR Tasks overview](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-tasks-overview), updated 2026-11-23.) By default "Azure Container Registry tasks build images for the Linux OS and the AMD64 architecture", so the arm64 problem goes away.
- The big warning in the same page: "Azure Container Registry task runs are temporarily paused from Azure free credits." (READ, vendor.) Reports of `TasksOperationsNotAllowed` on free or student subscriptions, fixed by moving to pay-as-you-go (SNIPPET of Microsoft Q&A threads, one person's experience, several). One answer says tasks need Standard or Premium SKU; I could not confirm that against official pages (SNIPPET, unverified).
- `az containerapp up --source .`: "builds the container image (by using the Dockerfile if it exists)", pushes it to a registry it creates, and deploys. It creates a resource group, an environment with a Log Analytics workspace, and a registry unless you give existing ones (READ, vendor, [containerapp up](https://learn.microsoft.com/en-us/azure/container-apps/containerapp-up), updated 2026-07-13). It also mentions waiting for a "Cloud Build agent". Whether this path uses ACR Tasks and so hits the free-credit pause I could not tell (not found).
- Local build on Apple silicon: Container Apps and ACI "require Linux-based (`linux/amd64`) container images" (READ, vendor, [containers page](https://learn.microsoft.com/en-us/azure/container-apps/containers) and the ACI overview). INFERENCE: build with `--platform linux/amd64` (runs slowly under emulation), or build in the cloud, or build in GitHub Actions on an amd64 runner. A cheap path that avoids both Docker on the Mac and the ACR Tasks pause: let GitHub Actions build and push the image (section 7).

What an organization usually has to approve (INFERENCE; no source): installing the Azure CLI and a container tool on a managed computer; a license for Docker Desktop above the size limit; access to `management.azure.com`, the registry and GitHub from the network; and the sign-in method of `az login`.

## 7. From a git repository to the running application

Takeaway: by hand first, GitHub Actions later with a federated credential (no password stored). A small project does not need Bicep, Terraform or `azd` on day one.

By hand (READ, vendor): build and push the image, then `az containerapp update --image <registry>/<name>:<unique tag>` makes a new revision. `az containerapp up` does it in one command and the first time creates the resources for you. Rerunning `up` from a GitHub repo creates another workflow each time, so use `update` or a push afterward (READ, containerapp up page).

GitHub Actions (READ, vendor, [Container Apps and GitHub Actions](https://learn.microsoft.com/en-us/azure/container-apps/github-actions), updated 2026-05-08): the action `azure/container-apps-deploy-action` builds from a Dockerfile or deploys an existing image. Two ways to sign in to Azure:

| | Service principal with a secret | Federated credential (OpenID Connect) |
|---|---|---|
| What is stored in GitHub | A JSON secret `AZURE_CREDENTIALS` with a password | Only three ids: client id, tenant id, subscription id; no password |
| How it works | `az ad sp create-for-rbac --role contributor --scopes <resource group> --json-auth` | An app registration or a user-assigned managed identity gets a "federated credential" that trusts tokens from your GitHub repository; the workflow needs `permissions: id-token: write` and `azure/login@v2` |
| Risk | The secret can leak and expires | Nothing to leak; trust is limited to the repository (and branch or environment you name) |
| Source | the Container Apps page above | [OIDC page](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect), updated 2026-12-04, READ |

Note that the Container Apps page still shows the older secret method in its example, while the OIDC page is the Microsoft page for the newer one (READ). The OIDC page says to use environment secrets in public repositories so that a reviewer can approve a job first. This repository is public (the brief says so), so this matters (INFERENCE).

Permissions the pipeline identity needs (READ + INFERENCE): Contributor on the resource group of the app and the registry (READ, in the page above). To push images it needs `AcrPush` on the registry, unless Contributor already covers the build call (not found; my belief only). The identity that runs the app needs `AcrPull`. Creating the app registration or managed identity, the federated credential, and the role assignments are each a request in an organization. A user-assigned managed identity with a federated credential only needs Azure permissions, not an Entra role to create app registrations (INFERENCE from the two options listed on the OIDC page; worth asking the organization).

Bicep, Terraform, `azd`, one paragraph each:

- Bicep: Microsoft's own language to describe Azure resources as a file; Azure applies it and makes the resources match ("declarative", READ, ARM overview). It replaces clicking and long CLI scripts. A small project can skip it at first. It pays off at the second environment.
- Terraform: the same idea with a language from HashiCorp that works across clouds. An organization often already uses it (INFERENCE). Needs state storage. (License of recent versions is not open source in the old sense; I did not check. Unverified.)
- Azure Developer CLI (`azd`): an open-source tool that, with an `azure.yaml` and an `infra` folder of Bicep or Terraform, runs `azd up` to create resources, build and deploy (SNIPPET, vendor, [azd up workflow](https://learn.microsoft.com/azure/developer/azure-developer-cli/azd-up-workflow)). Good for a template; adds one more thing to learn. Not needed for the first deployment (INFERENCE).

## 8. Test and production apart

Takeaway: at this size, a second resource group (or a second environment) is enough. Organizations tend to want separate subscriptions.

- READ, vendor, Cloud Adoption Framework: "Don't create management groups for production, testing, and development environments. If necessary, separate these groups into different subscriptions in the same management group." Do not give workload teams roles at management group level. Use tags for navigation.
- INFERENCE for a personal trial: one subscription, two resource groups with the same Bicep or script, a different name suffix. The most costly part is that every item in the cost table repeats, except that a test copy can scale to zero or be deleted with its resource group.
- Container Apps also offers revision labels and traffic splitting to try a new version at its own URL inside one app (READ, revisions page). That is not a separate test environment, because both versions would share the data on the file share (INFERENCE).
- Not found: a case where a small team kept both in one Container Apps environment. A second environment adds the same Log Analytics and registry questions.

## 9. Logs and monitoring

Takeaway: logs go to Log Analytics by default, and that is where a surprise bill can start. Turn on log streaming for the trial and keep volume low.

- READ, vendor, [log options](https://learn.microsoft.com/en-us/azure/container-apps/log-options) (updated 2026-08-21): destinations are Log Analytics (the default), Azure Monitor (which then routes to a workspace, a storage account, an event hub or a partner), or "Don't save logs". With "Don't save", "you can still view real-time container logs via the Logs stream feature". Records take several minutes to appear in Log Analytics. Console output (stdout and stderr) and system logs are the two categories. Sending logs straight to a workspace over Private Link is not supported; send through Azure Monitor.
- Prices, Log Analytics, East US, Retail Prices API (READ, vendor): ingestion has a row at $0 and a row at $2.30 per GB above a 5 GB tier minimum; the free row suggests the first 5 GB are free (INFERENCE; I could not confirm the period, probably per month). Retention $0.10 per GB a month. "Analytics Logs Data Analyzed" $2.30 per GB. 
- Application Insights is the Azure Monitor tool that collects traces, requests and errors from code. It stores into a Log Analytics workspace, so it uses the same price (my knowledge; not read). Not needed for the first deployment: the backend already logs errors to its console, which the platform collects (INFERENCE from the architecture file).
- Cost traps (INFERENCE from READ facts): (a) the backend writes a log line per stream piece or per request body; at 2.3 dollars a GB a chatty log costs real money; (b) a workspace is created by default with `az containerapp up` and keeps running; (c) a private endpoint on a Container Apps environment has its own hourly meter (section 10); (d) the Docker image pulls and the log settings are separate resources that remain after the app is deleted if they were made outside the resource group.
- Container Apps system logs show start and stop of replicas and revisions. They are what shows a cold start or an overlap during a release (INFERENCE).

## 10. Cost (main)

Takeaway: about $15 to $50 a month for hosting and registry with the smallest sizes, before a database and a file share. A budget alert does not stop spending. Deleting the resource group does.

Prices I could read, East US, Retail Prices API (READ, vendor, data fetched 2026-12-06):

| Item | Price | Unit |
|---|---|---|
| Container Apps vCPU active | $0.000024 | second |
| Container Apps vCPU idle | $0.000003 | second |
| Container Apps memory | $0.000003 | GiB-second (active and idle) |
| Container Apps free grant | 180,000 vCPU-s, 360,000 GiB-s, 2M requests | month, subscription (billing page) |
| ACR Basic | $0.1666 | day (about $5.00 a month) |
| App Service Linux B1 | $0.017 | hour (about $12.40 a month) |
| Log Analytics | first 5 GB at $0, then $2.30 | GB |
| Key Vault Standard operations | $0.03 | 10,000 operations |
| Azure Files | not found (my query returned no rows) | see Researcher 2 |
| Database | not in my scope | Researcher 2 |

Rough month for the first deployment (INFERENCE, my arithmetic):

| Part | Estimate |
|---|---|
| Backend app, 0.5 vCPU, 1 GiB, min and max 1 | $10 to $33 |
| Frontend app, 0.25 vCPU, 0.5 GiB, scale to zero allowed | $0 to $19 (idle floor about $6) |
| Registry, Basic | $5 |
| Logs, small volume | $0 (inside the free 5 GB; INFERENCE) |
| Key Vault | under $1 for a few secrets (INFERENCE from the operations price) |
| File share, database | Researcher 2 |
| Total hosting, registry, logs, vault | about $15 to $60 |

The free grant is per subscription and covers both apps together (READ). The first-deployment range is wide because one active replica costs three times what an idle one costs, and I cannot say how much of a month a stream is open. If the backend serves the built page itself (Researcher 3's option b), the frontend app disappears from the table.

Surprises I found:

- READ, API data: the Container Apps price list has new meters with start date 2026-09-01: "Environment Management Hour" $0.10 an hour, "Environment Private Endpoint" $0.10 an hour and "Environment Planned Maintenance Hour" $0.10 an hour. At 730 hours, $0.10 an hour is $73 a month. The billing page (updated 2026-03-25) says features such as "private endpoints and planned maintenance are subject to a Dedicated Plan Management charge regardless of whether you use the Consumption or Dedicated plans". A search found no sign of a fee on every Consumption environment, and a secondary source says "Consumption-only environments: billing covers only individual container apps" (SNIPPET). INFERENCE: the new meters are the renamed charge for the optional features, not a base fee. That is unverified and worth one line in a trial: look at the first day's cost lines.
- READ: a "Dedicated Plan Management" meter at $0.10 an hour exists from 2023-08-01; it applies when a dedicated workload profile is used (billing page).
- A private endpoint or planned maintenance on the environment adds that hourly charge (READ billing page).
- ACR tasks cost vCPU-seconds, and builds in the cloud on a free-credit account may be paused (section 6).

How to avoid a surprise:

- READ, vendor, [budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets) (updated 2026-11-18): budgets send alerts; "Resources aren't affected, and your consumption isn't stopped." Data is available "within 8-24 hours" and budgets are evaluated every 24 hours, with email "normally... within an hour" after. Up to five thresholds and five email addresses. Actual-cost and forecast alerts exist. A budget can call an action group that runs automation (a function or webhook), which could stop or delete things (the page mentions this; building it is extra work). Owner can create budgets; Contributor can create their own. A new subscription can wait up to 48 hours before Cost Management works.
- Deleting the resource group deletes everything in it (READ, ARM overview). That is the sure stop. Put all trial resources in one resource group for this reason.
- The free account stops services when the credit runs out unless upgraded (READ, free account page). That is a safety brake, but it conflicts with the ACR build need.
- Scale to zero for the frontend and for test copies. Keep the backend at 1 replica.
- Look at the cost analysis page each day in the first week (INFERENCE).

## What must be requested

"First deployment" = first, "soon after" = soon, "later" = later. Roles are what an organization usually asks for; they are my INFERENCE from the READ role pages unless a source says more.

| Item | What it is in plain words | Why this product needs it | When | Rough cost | Approval or permission in an organization | Source |
|---|---|---|---|---|---|---|
| Azure subscription | The billed account unit | Everything lives in one | first | $0 itself | A subscription is usually vended by a platform team; the owner asks | [RBAC page](https://learn.microsoft.com/en-us/azure/role-based-access-control/rbac-and-directory-admin-roles) |
| Resource group | A folder for the resources | Delete all with one action | first | $0 | Contributor on the subscription or a group made for the team | [ARM overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview) |
| Allowed region | Where the apps run | Region policies in organizations; needs the services in that region | first | the same | Approved regions list by Azure Policy | [Cloud Adoption Framework](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-management-groups) (policies; only the idea READ) |
| Register providers `Microsoft.App`, `Microsoft.OperationalInsights`, `Microsoft.Insights`, `Microsoft.ContainerRegistry` | Switch on a kind of resource for the subscription | Container Apps, logs, registry | first | $0 | Right to register providers (in Contributor and Owner) | [resource providers](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/resource-providers-and-types) |
| Container Apps environment | The shared boundary of apps | Holds the two apps and their logs | first | $0 with no private endpoint (see section 10 question) | Contributor; a policy may demand a virtual network | [ingress environment](https://learn.microsoft.com/en-us/azure/container-apps/ingress-environment-configuration) |
| Container app, backend (min 1, max 1) | The running backend | The product | first | about $10 to $33 | Contributor | [scale](https://learn.microsoft.com/en-us/azure/container-apps/scale-app), [billing](https://learn.microsoft.com/en-us/azure/container-apps/billing) |
| Container app, frontend | The running page server (or the backend serves the page) | Serves the built files | first | $0 to $19 | Contributor | [containers](https://learn.microsoft.com/en-us/azure/container-apps/containers) |
| Quota for cores | The limit on cores in the environment | The default may be low on a new or managed subscription | first | $0 | Possibly a support request | [quotas](https://learn.microsoft.com/en-us/azure/container-apps/quotas) |
| Azure Container Registry (Basic) | A private store for images | The hosting service pulls from it | first | about $5 a month | Contributor; policy may require Premium and a private endpoint (about $50 a month, INFERENCE from tier list) | [ACR tiers via price data](https://prices.azure.com/api/retail/prices) and [ACR Tasks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-tasks-overview) |
| `AcrPull` role assignment to the app's managed identity | Lets the app pull images without a password | Image pull | first | $0 | Owner or User Access Administrator on the registry; Contributor cannot do it | [containers](https://learn.microsoft.com/en-us/azure/container-apps/containers), [RBAC](https://learn.microsoft.com/en-us/azure/role-based-access-control/rbac-and-directory-admin-roles) |
| Log Analytics workspace | Store for logs | The default log target | first | free up to 5 GB then $2.30 a GB | Contributor; an organization may have a shared workspace to reuse | [log options](https://learn.microsoft.com/en-us/azure/container-apps/log-options) |
| Storage account and file share (classic) | The place for session files | State outside the container | first | Researcher 2 | Contributor; maybe private endpoint | [storage mounts](https://learn.microsoft.com/en-us/azure/container-apps/storage-mounts) |
| Role for the file share mount by managed identity (SMB, preview) | Lets the environment mount the share without the account key | Avoids a stored key | first or soon | $0 | `Storage File Data SMB MI Admin` at storage account scope; needs `roleAssignments/write` | [storage mounts](https://learn.microsoft.com/en-us/azure/container-apps/storage-mounts) |
| Azure CLI and the `containerapp` extension on the computer | The command line tool | Deploy and look at logs | first | $0 | Approval to install; sign in with `az login` | [containerapp up](https://learn.microsoft.com/en-us/azure/container-apps/containerapp-up) |
| A way to build an amd64 image | Local Docker or other tool, or a cloud build | The image must be linux/amd64 | first | Docker Desktop free for a person; paid per user above 250 employees or $10M | Software approval; Docker license | [Docker FAQ](https://www.docker.com/pricing/faq/), [containers](https://learn.microsoft.com/en-us/azure/container-apps/containers) |
| Upgrade from free credit to pay-as-you-go (trial only) | Moves the trial account to pay as you go | ACR cloud builds are paused on free credits | first (trial) | pay for usage above the free amounts | The owner's own decision | [ACR Tasks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-tasks-overview) |
| Budget and alert | An email when spending is high | Surprise bills | first | $0 | Owner or Contributor on the scope; new subscription can wait 48 hours | [budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets) |
| Secret key variable for tokens (set `POC_TOKEN_SECRET_KEY`) | A fixed signing key | Needed so tokens survive restarts and overlaps | first | $0 | A place for the secret (Researcher 2) | architecture file, READ |
| Custom domain, DNS records, free managed certificate | A name like app.example.org with HTTPS | A friendly address | soon (the default FQDN works at first) | $0 for the managed certificate | DNS edit rights; `asuid` TXT record | [custom domains](https://learn.microsoft.com/en-us/azure/container-apps/custom-domains-certificates) |
| App registration or user-assigned identity with a federated credential for GitHub | The GitHub-to-Azure trust, no stored password | Automatic deployment | soon | $0 | An Entra role to create an app registration, or Azure rights to create a user-assigned identity; role assignments on the resource group | [OIDC](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect) |
| GitHub environment and secrets (client id, tenant id, subscription id) | Where the workflow reads the ids | OIDC login in a public repository | soon | $0 | GitHub repository admin | [OIDC](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect) |
| Second environment (test) | A second resource group or environment | Test before production | soon | repeats the app costs, can scale to zero | A second resource group; maybe a second subscription | [Cloud Adoption Framework](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-management-groups) |
| Custom virtual network for the environment | A private network | NFS mounts, internal ingress, private endpoints | soon | network resources; private endpoint meter $0.10 an hour on the environment | Network team; address range; subnet; ports 445 and 2049 open for the file share | [ingress overview](https://learn.microsoft.com/en-us/azure/container-apps/ingress-overview), [storage mounts](https://learn.microsoft.com/en-us/azure/container-apps/storage-mounts) |
| Premium ingress with a dedicated workload profile | A bigger entrance with longer idle timeout (up to 30 minutes) | Only if the 240-second limit blocks streams that a keepalive cannot fix | later, only if needed | at least two nodes of D4 or larger; far above the base cost | Quota for dedicated cores | [ingress environment](https://learn.microsoft.com/en-us/azure/container-apps/ingress-environment-configuration) |
| More than one replica | Several copies of the backend | Scale | later | multiplies the app cost | Needs the product changes (token key, state, storage) | [scale](https://learn.microsoft.com/en-us/azure/container-apps/scale-app) |
| Application Insights | Collects traces | Monitoring | later | shares Log Analytics price | Contributor | not READ (INFERENCE) |

## What can only be learned by trying

1. Does a 6-minute or longer Server-Sent Events answer survive Container Apps, with the 15-second comment line? And without it? Is the 240 seconds an idle limit or a total limit? (No source answered. A trial with a stand-in that sends a piece every 15 seconds for 10 minutes would show it.)
2. Does the ingress buffer a response? Check with `curl -N` that pieces arrive one by one.
3. Cold start time of this image: the pull of an image with Python and a 196 MB binary, and the start of the SDK runtime. Measure with minimum replicas 0 and 1.
4. What happens in a release with minimum and maximum set to 1: do two replicas run? For how long? Do both mount the share? Watch the system logs.
5. What happens to a stream that is open when a new revision goes live: the old copy's SIGTERM and 30-second window, versus a stream that lasts a minute.
6. Does `az containerapp up --source` work on a free-credit account, or does it hit the ACR Tasks pause?
7. How much memory the backend with the SDK runtime really uses (decides 0.5 or 1 vCPU, 1 or 2 GiB).
8. Whether the "Environment Management Hour" meter shows on a plain Consumption environment (look at the cost lines after a day).
9. Whether a managed identity mount of Azure Files (preview) works, or the storage account key is needed (Researcher 2 also looks at this).
10. How long the first deployment really takes, including registering providers and role assignment delays ("Allow time for role assignments to propagate", READ in the storage page).

## Not found or not verified

- The exact meaning of the 240-second limit on Container Apps (idle or total) and whether the ingress buffers a streamed response. Not found on `learn.microsoft.com`; the GitHub issues search returned nothing on it. A third-party lab page has a hypothesis only, and I could not open it.
- Any report of Server-Sent Events running for several minutes on Container Apps, good or bad. Not found.
- Whether `maxReplicas: 1` prevents the overlap during a release. Not found. A "recreate" strategy (stop old before starting new) for Container Apps: not found.
- Exact cold-start time for a large image. Only small-image numbers from blogs and one issue (SNIPPET).
- A reading of the App Service Azure Storage mount page, App Service deployment slots, App Service custom domain and certificate pages, and the App Service SSE threads in full. Not opened.
- The Container Instances HTTPS options (sidecar proxy, Application Gateway) beyond one line; the ACI price for Azure Files. Not read.
- ACR price page and tier features (private endpoints Premium only; included storage 10/100/500 GiB): SNIPPET. The ACR "Standard or Premium only for Tasks" claim: SNIPPET, one person's answer, unverified.
- The prices of Azure Files (my query returned no rows), the database, and Key Vault beyond operations. The Azure free-account page lists the credit; I did not check which services in the 12-month list matter.
- Licenses of Rancher Desktop, Podman, Colima, OrbStack, Terraform and the Azure CLI: only snippets or my own belief; not checked in the repositories.
- Application Insights price and behavior: not read; my statements are from general knowledge.
- The meaning of the new meters "Environment Management Hour", "Environment Private Endpoint" and "Environment Planned Maintenance Hour" starting 2026-09-01: price data only; no announcement found.
- Whether a GitHub-hosted runner or Microsoft's `azure/container-apps-deploy-action` can build an amd64 image and push it to ACR on a free-credit account without ACR Tasks. Not checked.
- Which Microsoft Entra role is needed in an organization to create an app registration; left to Researcher 2.
- Exact role the GitHub identity needs to push to ACR (`AcrPush` or Contributor): not found in what I read.
