# Identity and access across teams: notes of Researcher 11, round 3

Date of notes and access date of every source: 2026-12-07. Notes are in English. The names "the report on the deployment" and "the first report on knowledge" mean `docs/research/reports/Azure 部署调研.md` and `docs/research/reports/知识库调研.md`.

## Method note

- READ means I opened the page with my fetch tool. SNIPPET means I saw only a search result summary. INFERENCE means my own reasoning. Evidence kinds: VENDOR CLAIM (the vendor's own documentation), MEASURED, ONE ACCOUNT.
- My fetch tool passes each page through a small model first. Names, numbers and quotes can be slightly off. I copied names of Microsoft Entra roles, settings and permissions from the text that came back. Where the page was cut off or I could not read a name there, I wrote "not verified".
- Two long Learn pages were cut off by the tool: the list of Entra built-in roles (first 100,000 of 406,000 characters) and the Microsoft Graph permissions reference (the part with `GroupMember.Read.All` was not reached). I say so where it matters.
- I read in full (READ) the Learn pages on: group claims and app roles in tokens; adding app roles; the on-behalf-of flow; assigning users and groups to an application; Entra data retention; access reviews; lifecycle workflows; conditional access; default user permissions; the Graph call for a user's group memberships; the SCIM tutorial (read through search of the saved page, so not every line); Azure Container Apps sign-in with Entra; document-level access in Azure AI Search; multitenancy and Azure SQL Database; Log Analytics retention; Azure SQL auditing; API Management and MCP servers; MSAL.NET on-behalf-of. I also read the MCP authorization specification (versions 2025-11-25 and 2026-07-28) and pages of Open WebUI, LibreChat, Onyx and Dify.
- SNIPPET only: Entra price list; restore of deleted users; Open WebUI, LibreChat and Onyx security advisories except one; Microsoft guidance on oversharing in Microsoft 365 Copilot; Microsoft blog posts on MCP servers with Entra.
- Could not open: the Learn page "Restore or remove a recently deleted user" at the address I guessed (404); I used a search summary instead.
- Earlier notes that I read and build on: the second-round notes on Azure for knowledge, data and the cache (section 3.3, on the user's identity passed to Azure SQL Database), the second-round notes on agents and databases, the first-round notes on the SDK for several users, the notes on the pinned SDK source, the notes on features of chat products, the notes on agent definitions, and the first-round notes on experience of projects. Lines in them that begin "Added by the main agent" are treated as part of those notes, with their label (SNIPPET).
- Not tried: I ran no code and made no sign-in. Everything about the SDK is "not tried".
- Words used below. OAuth and OpenID Connect: the two standards that Entra uses for sign-in and for tokens. SAML: an older standard for sign-in. MSAL: the Microsoft Authentication Library, the library of Microsoft for getting tokens. Microsoft Graph: the web interface of Microsoft for reading users and groups. MCP: the Model Context Protocol, a standard way to connect tools to an agent. RFC: a numbered Internet standard. CVE: a public number for a known security fault. P1 and P2: the two paid tiers of Microsoft Entra ID. SaaS: software that a vendor runs for many customer organizations. Easy Auth: the built-in sign-in of Azure Container Apps.
- Checked by the main agent on 2026-12-07:
  - Which Microsoft Graph permissions need an administrator's consent. The main agent read the public permission data of Microsoft Graph (https://raw.githubusercontent.com/microsoftgraph/microsoft-graph-devx-content/master/permissions/permissions-descriptions.json , the file behind the tool Graph Explorer). Delegated `User.Read`: no administrator's consent is needed. Delegated `GroupMember.Read.All`, `Group.Read.All` and `Directory.Read.All`: an administrator's consent is needed. The application permissions of these three names need it too. Two rules can still bring an administrator in for `User.Read`: an organization can switch off consent by users for all applications, and an application that requires assignment must have its permissions consented to by an administrator (both on https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/configure-user-consent , 2026-08-04, opened by the main agent). The same page says that "by default, all users are allowed to consent to applications for permissions that don't require administrator consent", and that changing the setting needs the role Privileged Role Administrator.
  - The page on assigning users and groups to an application (2026-10-06): opened. It holds the need for Entra ID P1 or P2 for group-based assignment, the sentence "Nested group memberships aren't currently supported", the four roles that may assign, and the rule on administrator consent for an application that requires assignment.
  - The page on group claims (2026-02-19): opened. The limits 200, 150 and 6 hold, and so do the two hints (`hasgroups`, `_claim_names`). The page says of the option "Groups assigned to the application": "Group assignment requires at least a P1 level license. A free tenant can't assign groups to an application."
  - The page on app roles (2026-12-05): opened. The limit of 700 definitions holds, and so does the quoted advice. The page adds a separate limit of 1,200 entries for the whole application manifest.
  - The page on default user permissions (2026-06-23): opened. Member users can "Register (create) new applications" and "Create security groups". With the settings off, the role Application Developer may register, and "Those users assigned at least the User Administrator role can still create security groups". The page does not name the role Groups Administrator in that place, so the main agent took it out of one cell of the request table.
  - The price page of Microsoft Entra: opened twice. It shows, per user per month, paid yearly: Entra ID P1 $7.00, Entra ID P2 $10.00, Entra ID Governance $7.00, Entra Suite $12.00. It says that P1 is included with Microsoft 365 E3 and Business Premium and P2 with Microsoft 365 E5, and that "Prices may vary based on your Microsoft agreement". The notes had "about $6" and "about $9" from a search summary. The main agent corrected both places.
  - The two security records, through the public interface of the National Vulnerability Database of the United States (https://services.nvd.nist.gov/rest/json/cves/2.0). CVE-2026-45398 (Open WebUI): published 2026-05-15, score 7.5 (high), "Prior to 0.9.5"; the text says that the write paths let an attacker "inject content into or overwrite another user's knowledge base". CVE-2026-44653 (LibreChat): published 2026-06-02, score 6.5 (medium), versions up to and including 0.8.3, fixed in 0.8.4; users with only view access to an MCP server could fetch the decrypted secrets that an administrator had set (`apiKey.key`, `oauth.client_secret`). So the LibreChat case is now read, not only a search summary.
  - The MCP authorization specification, version 2026-07-28: opened. The quoted rules hold: dynamic client registration "is deprecated and retained for backwards compatibility"; servers "MUST validate that access tokens were issued specifically for them as the intended audience"; servers "MUST NOT accept or transit any other tokens"; the client must check `iss`.
  - The page on document-level access in Azure AI Search (page date 2026-11-23, updated 2026-11-26): opened. The header name, the list of what is generally available with the interface version `2026-10-01`, the sentence on document keys and the sentence on revocation all hold. Section 3.3 has one point that the main agent added.

## Takeaways

1. Microsoft's own advice is to use app roles for a few stable categories, not for each team, and to keep finer rights "in your application's authorization data" (READ, VENDOR CLAIM, page of 2026-12-05). So the likely shape for this product is: Entra says who may sign in and who is a platform administrator; the product's own tables say who is in which team and what role they have there. This is INFERENCE from that advice.
2. A group claim in a token is not safe to rely on. With "all groups" a token holds at most 200 groups for OAuth and OpenID Connect, 150 for SAML, and 6 for the implicit flow. Above that, the groups are left out and the app must call Microsoft Graph (READ, VENDOR CLAIM, 2026-02-19). Groups in the token are only as fresh as the token.
3. Assigning a group to an application (not only a single user) needs a paid tier, Microsoft Entra ID P1 or P2, and it does not reach members of nested groups (READ, VENDOR CLAIM, 2026-10-06). The report on the deployment does not mention this licence. It is a new request.
4. Passing the user's identity on (the on-behalf-of flow) only works for a signed-in user. It cannot serve a background task with no user. When a conditional access rule asks for more proof (for example a second factor) the call fails and the browser must be sent back to Entra. In a long streamed chat that is awkward (READ for the failure; INFERENCE for the chat consequence). For a long job, Microsoft documents a special path with a persisted token cache, but only for MSAL.NET. I found nothing for Python.
5. The MCP standard forbids passing the user's token through an MCP server to other services. A server must check that a token was issued for itself, and use a separate token for anything it calls (READ, the specification of 2025-11-25 and of 2026-07-28). The 2026-07-28 version also deprecates dynamic client registration. The SDK at 2.0.1 has a hook to give a token for a session's user (seen in the source, earlier notes, not tried).
6. Every open-source chat platform I checked has had access-control faults in the retrieval or file layer, not in the screen. One READ example: Open WebUI before 0.9.5 skipped the access check for knowledge-base collections, so a user who knew the id could read or overwrite them (CVE-2026-45398, published 2026-05-15). The lesson is one function that all paths call, and a test with a second user.
7. Row-level security in Azure SQL Database works with a shared identity only if the app sets the tenant context on every connection it takes from the pool. Microsoft's own page says to "establish and validate this context whenever you reuse a pooled connection" (READ, 2026-10-23).
8. An administrator who can see all conversations is a policy choice, not a given. Open WebUI has a setting that hides user chats from admins in the screen, but its own page says this does not stop an admin who can run code, or an operator with database access (READ, no date). Onyx has a separate permission "View Query History" (READ, no date).
9. Entra's own logs are kept 7 days (free) or 30 days (P1, P2) unless exported (READ, 2026-03-25). Log Analytics keeps 30 days by default, up to 2 years in the fast tier, and up to 12 years in total (READ, 2026-09-29). An audit trail that must last longer needs a decision and a place to store it.
10. The new requests that the report on the deployment does not list: a licence tier for group assignment, security groups for teams and their owners, app role definitions, a group-claim setting, an exposed API scope for the backend, conditional access, access reviews, export of Entra logs, SQL auditing, and a persisted token cache if tokens are passed on. The table "What must be requested" has each one.

## Section 1. From single sign-on to "who is in which team"

What exists today: sign-in with user name and password. The report on the deployment (section 5.11) names two ways to sign in: the platform's built-in sign-in (Easy Auth) or checking the Entra token in the backend. It lists the app registration, redirect address, client secret, admin consent and "limit who may sign in". This section goes further: how the app learns teams.

Terms, in plain words:

- Security group: a list of users kept in Entra. It has an owner and members.
- App role: a named right (for example "Reviewer") that the app itself declares in its app registration. An admin assigns it to users or groups. It arrives in the token as the claim `roles` (READ, 2026-12-05).
- Claim: one fact inside a token, such as the user's id (`oid`) or the list of groups (`groups`).
- Group overage: the case where there are too many groups to fit in the token, so Entra leaves them out and leaves a hint (`hasgroups`, or `_claim_names` with `groups`) (READ, 2026-02-19).

### 1.1 The five ways, side by side

| Way | What the app gets | What must be set up | Who must act | Limit or failure | Cost |
|---|---|---|---|---|---|
| Group claim, "All groups" | A `groups` list of group object ids in the token | In the app registration, "Token configuration", "Edit groups claim" | App owner sets the claim. Someone creates the groups | 200 groups in an OAuth or OpenID Connect token, 150 in SAML, 6 in the implicit flow. Over the limit: no list, only a hint. The app must then call Graph (READ, 2026-02-19). A group id differs in each tenant | No licence stated for this |
| Group claim, "Groups assigned to the application" | Only groups that are assigned to the enterprise application and that the user is a direct member of | As the row above, and each team group assigned to the application | Application Administrator or Cloud Application Administrator (or User Administrator, or owner of the service principal) assigns groups (READ, 2026-10-06) | Direct members only, no nested groups. Needs Entra ID P1 or P2. A free tenant cannot assign groups (READ, 2026-02-19) | Entra ID P1 $7.00 per user per month, P2 $10.00, paid yearly (corrected by the main agent from the price page, see the Method note) |
| App roles, groups assigned to roles | A `roles` list in the token | Declare roles in the app registration (the member type "Users/Groups"), then assign users or groups to roles in "Enterprise apps", "Users and groups" | At least Cloud Application Administrator (READ, 2026-12-05) | 700 permission definitions per application, shared with API scopes, and disabled roles still count (READ, 2026-12-05). Microsoft says: roles for "stable authorization categories", not "for every resource, customer, or individual action" | Group assignment needs P1 or P2 |
| Ask Microsoft Graph | The full list, direct and nested, from `GET /me/transitiveMemberOf` | The app needs a Graph token for the user. For the signed-in user's own memberships the least privileged delegated permission is `User.Read` (READ, page of 2025-07-23) | The app owner adds the permission. `User.Read` needs no administrator's consent by default (checked by the main agent, see the Method note) | One more network call. Page size is 100 by default, 999 at most (READ). Real time: Microsoft says use Graph when "real time group membership" is needed | No licence stated |
| The product's own tables | Whatever the product stores | A table of teams, members and roles | Team administrators in the product | The product must keep it correct. It will not know a user left the organization unless the sign-in rule stops them | Work of the owner |

Notes on the table:

- Groups and app roles differ in one way. A group id is a fact about the tenant. An app role moves with the application. Microsoft says "an app using groups for authorization will break in the next tenant as both the group ID and name could be different", and that SaaS apps often assign groups to app roles for this reason (READ, 2026-12-05). For an internal product in one tenant this matters less.
- The groups claim is "current only when you receive the token" (READ). The chat stream can last minutes. A removed user keeps the right until the next token. The check at the start of each request, with a short token life, is the usual answer. The default lifetime of a token was not read (not verified).
- Application Administrator "can consent to delegated and application permissions, except application permissions for Azure AD Graph and Microsoft Graph". Granting those Graph application permissions needs a more privileged role such as Privileged Role Administrator (READ, role list of 2026-11-12, the text was cut off, so the same rule for Cloud Application Administrator is not verified).
- Default user rights: members can register applications and create security groups, and the creator becomes owner. An administrator can switch both off. Then the role Application Developer gives back the right to register apps, and User Administrator can still create groups (READ, 2026-06-23). So the report on the deployment's INFERENCE that registration is "often switched off" is the organization's choice, not Microsoft's default.

### 1.2 What the evidence favors

INFERENCE from the sources above, not a decision:

- Option one, smallest. Entra only answers "may this person sign in" (enterprise application with "assignment required", one app role "platform administrator" if wanted). Teams and team roles live in the product's database. Cost: someone in each team keeps the member list, and a leaver stays in a team table until removed. The sign-in rule at the organization level still stops a leaver from signing in.
- Option two. One Entra security group per team. The group claim (groups assigned to the application, or all groups), with the Graph call as the fallback. A table in the product maps group id to team. Roles inside the team (editor, administrator) stay in the product. Cost: each new team needs a group, an owner and an assignment to the enterprise application, and Entra ID P1 when groups are assigned to the application.
- Option three. One app role per team. Microsoft's page advises against it, and every new team means a change to the app registration. Not favored.

What must not change in any option: the user's key in the product's table should be the Entra object id (`oid`), not the e-mail address or name (INFERENCE, because names change; the sample token on the Learn page shows `oid` and `tid`).

### 1.3 Where the check must sit

- The check must sit in code that the model cannot change. The first report on knowledge (section 5.6) says the same: "the tools should receive the current user from the first day".
- The pinned SDK gives each permission handler a `session_id`, and custom tools run in the backend process (seen in the source of 2.0.1, earlier notes on the SDK source, not tried). So the backend can keep a server-side table "session id to user and team" and a tool can look up the user from it. The team and user must never be an argument that the model fills in (INFERENCE).
- The second-round notes on agents and databases make the same point for databases: the guard is in the tool or the database, not in the prompt.

## Section 2. The model of rights inside the product

### 2.1 What open-source chat platforms do

| Platform | Roles | How a resource is shared | What an admin can see | What went wrong | Licence (from the earlier notes on chat products) | Evidence |
|---|---|---|---|---|---|---|
| Open WebUI | Three fixed roles: Admin, User, Pending. Extra rights come from groups; rights add up (union of role and groups) | Models and knowledge are shared by access lists to users or groups. Groups can be nested. Docs advise "Permission Groups" separate from "Sharing Groups" | A setting can hide user chats from admins in the screen. The docs say admins can still reach chats through a tool that runs code, through internal chats read by id, and through database, host and backup access | CVE-2026-45398: no check for knowledge-base collections in the retrieval path, fixed in 0.9.5 (READ, osv.dev, modified 2026-11-13). Also in search results (SNIPPET): a tool returning file metadata without a read check (fixed 0.9.6), read-only users adding files to a knowledge base (fixed 0.10.0), files attached to a knowledge base without a check on the file | Own licence with a branding condition | VENDOR CLAIM (docs, no date). Advisories: SNIPPET and READ as marked |
| LibreChat | Agents shared as Viewer, Editor or Owner, to users, groups or roles. Admin Panel sets for each role whether it may use, create, share or publicly share agents | "Share with everyone" needs the public sharing permission. A separate switch controls who may call an agent by API | The author and admins keep full control. The docs warn that a Viewer cannot open the instructions but "the model may repeat them if asked" | CVE-2026-44653: users with only view access to an MCP server could fetch its secrets, versions up to 0.8.3 (SNIPPET by the researcher; read by the main agent in the public record, see the Method note; published 2026-06-02). An agent-permission read bug in 2025 (SNIPPET) | MIT | VENDOR CLAIM (docs, no date); advisories SNIPPET |
| Onyx | Two default groups, Basic and Admin. Custom groups with rights such as "Manage Connectors & Document Sets", "Create Agents", "View Agent Analytics", "View Query History". Rights add up | Document access is set for each connector: private, organization, or synced from the source (Google Drive, Confluence, Jira, Slack) with a schedule | A separate right, "View Query History". Whether an admin sees chats: the page does not say | Custom groups and group-based document access need a Business or Enterprise plan. The old Curator role was removed (SNIPPET) | MIT, except `ee` folders | VENDOR CLAIM (docs, no date) |
| Dify | Four roles: Owner (one), Admin, Editor, Normal | For each knowledge base, who may use it is set in its own settings. Custom roles and fine access are in the paid Enterprise edition | Owner, Admin and Editor reach all apps in the workspace (SNIPPET) | The first report on knowledge cites a role-based migration that opened apps and datasets to all members (2026-12-05, from the first-round notes on experience of projects). I searched and could not confirm it. The licence needs written permission for a multi-tenant service | Own licence, not allowed without asking the owner | VENDOR CLAIM (docs, no date) |

Patterns that repeat (INFERENCE from the table):

- Four things are separate: who may do things (role), what a team shares (resource access list), who may see it (visibility), and who may administer. The better platforms keep "role" and "sharing" apart.
- Rights add up. None of the four uses a "deny" rule.
- Every fault I found is in a path that is not the main screen: retrieval by id, file upload, tool search, MCP settings, migration. This fits the first report on knowledge (section 3.2, item 5: Kotaemon cross-user reads, 2026-07-03).
- Several platforms put the roles that matter for a team (editor of knowledge, administrator of a team) behind a paid tier. That tells where the work is.

### 2.2 A model for this product (INFERENCE, a proposal to discuss)

| Action | Member | Knowledge editor | Team administrator | Platform administrator |
|---|---|---|---|---|
| Use the team's agent | yes | yes | yes | yes, if allowed |
| Read the team's knowledge through the agent | yes | yes | yes | decided by policy |
| Change knowledge | no | yes | yes | no, unless made a member |
| Change the agent definition | no | no | yes (or by pull request) | no |
| Add or remove team members | no | no | yes | yes |
| Read other users' conversation text | no | no | no by default | no by default; only with a recorded reason |
| See statistics (counts, tokens, cost) | own | own | team | all, without text |
| Create a team, change platform settings | no | no | no | yes |

The rows "read other users' conversation text" are the most sensitive. Section 5 gives the options.

The agent-definition notes say the same about separate duties: who edits a definition, who approves it, and who may use it are three different rights, and Git hosting gives all three for free through pull requests (earlier notes on agent definitions, INFERENCE there).

### 2.3 Where the check must sit so the model cannot go around it

1. In a single backend function that returns "what this user may see" (the teams and roles). Every tool, every database query and every file read calls it. One function is easier to test than many (INFERENCE; the Open WebUI case is a path that did not call the check).
2. In the database where the database can do it: row-level security (section 4).
3. Not in the system prompt. The LibreChat docs warn that text given to the model may be repeated if asked (READ, no date).
4. Test with a second user and a second team for each new tool, as the first report on knowledge advised for a document that holds an injected instruction (INFERENCE).

## Section 3. Passing the user's identity on

When the agent calls another service for a user (a database, Microsoft Graph, a search service, an MCP server), there are two choices. The second-round notes on Azure (section 3.3) already hold what Azure SQL needs for the second choice: the permission `user_impersonation` on Azure SQL Database, tenant-wide consent, and a database user or group for each person. I do not repeat that.

Term: the on-behalf-of flow is the Entra method in which the backend hands in the token that the user's browser gave it, and gets back a new token for another service, still for the same user (READ, 2026-12-05).

### 3.1 The two choices

| | The application's own identity, with the application's own checks | The user's identity passed through |
|---|---|---|
| How | Managed identity or secret. The product checks "may this user see this" itself and passes the user id for logs, or as the row-filter value | The on-behalf-of flow. The other service sees the user and applies its own rules |
| Needs registered | A role for the managed identity on the other service (for Azure AI Search: Search Index Data Reader, from the first report on knowledge, section 6.3) | An app registration for the backend, a client secret or certificate, a delegated permission for each downstream API, and consent (admin, or user where allowed) |
| Fits | Background work, shared caches, services without user-level rules | Services with rules per user: Azure SQL Database with row-level security, Azure AI Search with document permissions, Microsoft Graph for files |
| Weak point | A mistake in the product's check opens everything. The service's log shows only the application | More moving parts, tokens expire, and a second factor can interrupt |

### 3.2 What breaks (READ unless marked)

- Only a user can be exchanged. A token that the app got for itself cannot be exchanged. A single-page app must pass an access token to a middle-tier backend that does the exchange (READ, 2026-12-05).
- Consent has to be given before the first call, because the backend has no screen. The page lists three ways: "known client applications" with the `.default` scope for combined consent, "preauthorized applications", and admin consent. Do not combine `.default` with other delegated scopes in one request (the error is AADSTS70011) (READ).
- Applications with custom signing keys, including enterprise applications set up for single sign-on, cannot be the middle tier (READ). This may matter if the sign-in method is changed later (INFERENCE).
- A second factor or other conditional-access rule on the downstream service makes the exchange fail with `interaction_required`. The backend must answer the browser with 401 and a `WWW-Authenticate` header that carries the claims challenge. The browser must sign in again and retry. The page also says clients should not retry with a cached token (READ). For a streamed chat, where the model calls a tool in the middle of an answer, I found no published design that handles this (not found). INFERENCE: the stream would end with an error event that asks the page to sign in again.
- Tokens end. The access token lasts roughly an hour in the example on the page (`expires_in` 3269 seconds, READ). A refresh token needs the scope `offline_access`. Microsoft documents a long-running path for MSAL.NET: start with the user's token, keep the refresh token in a distributed, persisted cache, and when Entra asks for a new sign-in, return 401 to the client (READ, 2026-11-02). I found no equivalent for the Python library (not found).
- A background task with no user cannot use the flow. It must use the application's own identity, and then the product's own checks decide, with the user id of whoever started the task (INFERENCE).
- Do not forward the token that the backend got to another place. The page warns about relaying middle-tier tokens (READ).
- Guests: use the user's own tenant id (`tid`), not `/common` (READ, MSAL.NET page).

### 3.3 Azure AI Search and the user's token

READ (2026-11-26): Azure AI Search ("Foundry IQ (Azure AI Search)") accepts the user's Entra token in the header `x-ms-query-source-authorization` and then returns only documents the user may read. The application itself calls with its own token (`Authorization`), with a role such as Search Index Data Reader. "Groups are permission metadata, not token-bearing identities."

- Generally available with the data-plane API `2026-10-01`: push of permission data, Azure Data Lake Storage Gen2 access lists and container roles, standard Blob container roles, SharePoint access lists. Preview: Microsoft Purview sensitivity labels and OneLake.
- Security filters are still available: a string field that holds group or user ids, and a filter the application builds. This is "simple string matching" and depends on the application's own check.
- Freshness: permissions are a copy. Access-list changes are picked up by a roughly daily refresh, and "Permission refresh doesn't provide immediate revocation". Same point as in the first report on knowledge (section 5.6, snapshot refreshed about daily).
- A warning in the page: "A document key isn't an authorization boundary." Whoever can write to the index with a key can overwrite another record (READ).
- Parsing modes `text`, `markdown`, `json`, `csv` are not supported with document permissions. Only `default`. This matters for a folder of Markdown knowledge files (READ).
- Added by the main agent on 2026-12-07, from the same page. The limit is about the mode, not about the kind of file: "a plain-text file processed with `default` parsing doesn't use the specialized `text` mode". So a Markdown file can be indexed with its permissions in the `default` mode. What cannot be used is the Markdown mode that cuts one file into several records at its headings. The page also warns: "GA REST availability doesn't establish SDK package readiness". So the Python package must be checked before this is relied on.

### 3.4 MCP servers: how sign-in works today

READ, MCP specification versions 2025-11-25 and 2026-07-28 (the pages show a version, not a date).

- Authorization is optional. A tool server that the application starts itself and talks to over standard input and output is outside this specification: such a server should take its credentials from the environment (added by the main agent from the page of version 2026-07-28). When used over HTTP, a protected MCP server is an OAuth 2.1 resource server. It must publish Protected Resource Metadata (RFC 9728), and answer 401 with a pointer to it. The client discovers the authorization server from that.
- The client sends a `resource` parameter naming the server (RFC 8707). The server "MUST validate that access tokens were issued specifically for them". It "MUST NOT accept or transit any other tokens". If it calls another service, it uses a separate token from that service.
- Client registration: three ways. Client ID Metadata Documents (a client uses an HTTPS address as its id) come first. Pre-registration works when client and server know each other. Dynamic client registration "is deprecated" in 2026-07-28 and kept for compatibility (it was "MAY" in 2025-11-25).
- New in 2026-07-28: the client must check the `iss` value in the authorization response (RFC 9207) against the issuer it recorded, to stop mix-up attacks. Servers "SHOULD" send it, and a later version is expected to make it "MUST".
- An extension for "enterprise-managed authorization" (the organization's identity provider decides which MCP servers a user may use) is described in search results. Sources disagree on its date: June 2026 (one blog) against 2026-10-23 (a Microsoft guide) (SNIPPET). Not verified.
- With Entra: Entra can be the authorization server. API Management can check Entra tokens in front of an MCP server with the policy `validate-azure-ad-token`, and its "credential manager" can add an OAuth token for the backend call. The page lists tiers Developer, Basic, Basic v2, Standard, Standard v2, Premium, Premium v2 (READ, 2026-09-11). The words "experimental" for some samples come from a search summary (SNIPPET).
- For a server that must call Microsoft Graph as the user, Microsoft's blog describes the on-behalf-of flow in a Python MCP server library (SNIPPET, blog of February 2026; I did not open it).

What the pinned SDK offers (from the earlier notes on the SDK source, seen in the source of 2.0.1, not tried): a remote MCP server can take fixed headers; the runtime asks the application for a token through `on_auth_request`, and the context holds the session id. So the application can answer with the token of that session's user. In the mode "empty" the token store is in memory. A handler for refreshing headers was not found in the source.

### 3.5 What published designs choose

| Who | Choice | Source |
|---|---|---|
| Microsoft, sample for Data API builder | The user's identity through the on-behalf-of flow, one connection pool per user, no result cache | Earlier notes (section 3.3), VENDOR CLAIM |
| Azure AI Search | The user's token goes in a header and the service trims results | READ, VENDOR CLAIM |
| Microsoft 365 Copilot | Shows only data the user has at least view permission for. Microsoft's advice is to fix oversharing first (deployment blueprint) | SNIPPET, VENDOR CLAIM |
| Onyx | Its own copy of source permissions, synced on a schedule, for four sources | READ, VENDOR CLAIM |
| Open WebUI, LibreChat | Own lists in the product. Tools use the application's keys | READ (docs) |

Pattern (INFERENCE): services that Microsoft owns pass the user through. Open-source platforms copy permissions into their own tables.

## Section 4. Keeping teams apart in the data

### 4.1 The options

| Place | Option | How it works | What it costs | What is known to fail |
|---|---|---|---|---|
| Azure SQL tables | Shared tables with a `team_id` column and row-level security | A policy hides rows by a value. With a shared application identity, the app sets the value with `sp_set_session_context` and the policy reads `SESSION_CONTEXT` (READ, page of 2026-07-20 in earlier notes; and the tenancy page of 2026-10-23) | Lowest cost. One predicate function and one policy for each table | A pooled connection with a stale value. Microsoft: set and validate the context "whenever you reuse a pooled connection". A new table without a policy. "Noisy neighbor": one team's heavy query slows the others |
| | Same, without row-level security: a `WHERE team_id IN (...)` in code | The first report on knowledge, section 5.6 | No database feature to learn | One query that forgets the clause. Nothing in the database stops it |
| | A schema for each team | Not on Microsoft's tenancy page. No source found (not found). INFERENCE: it gives grants per schema but a copy of the table set for each team, and the code must choose the schema | Medium. Migrations run once for each team | Not known |
| | A database for each team, in an elastic pool | Microsoft: when tenants "require stronger data and performance isolation, independent backup and restore", with a mapping from team to database | Highest. Price not read | The app must keep the mapping right. Cross-team reports need extra work. Microsoft says the tenancy model is sometimes costly to switch later (SNIPPET) |
| Knowledge files | A folder or share for each team, read-only to the container | Earlier notes: the first report on knowledge, section 6.1, a second file share. For a share per team: a separate mount, so a change to the environment for each team | A mount for each team, or one share with folders and the tool choosing the folder | A tool that builds a path from a model's text (path escape). The SDK's shared working directory (earlier notes on the SDK for several users, INFERENCE) |
| Session files | The SDK writes sessions to one share | Today all sessions are in one folder tree. The product's ownership table decides who may resume a session | None now | No report of one user reading another's session (earlier notes, page 1 of 8 of issues only). Delete for one user needs a map from user to session ids |
| Search index | One index for each team | Simple to reason about. Each index costs part of the service's limits (not read) | Higher at scale | Index count limits per tier (not read) |
| | One shared index with a filter | Security filters (string match) or native permission filters (READ, 2026-11-26) | Lower | The application forgets the filter. Stale permission copy, about a day. In the Microsoft sample, "safety filter not applied for some users" (2025-09, from the first report on knowledge) |

### 4.2 Evidence that defends each option (INFERENCE where marked)

- For a first multi-team product with a few teams: shared tables, `team_id`, and row-level security in addition to the code check. Microsoft's multitenancy page names exactly this for "tenant density and cost efficiency" (READ, 2026-10-23, VENDOR CLAIM).
- Database per team is for teams with a legal or contractual reason to be apart ("customer-managed keys" need separate databases, says the same page).
- The most common failure in the platforms of section 2 is not a wrong design. It is a path that skipped the check. Row-level security protects the tables from such a path. It does not protect the files or the index.
- With a shared application identity, row-level security protects only if the application sets the context. A bug there is the same as no check. With the user's identity passed through, the database knows the user and `USER_NAME()` can be used (earlier notes, section 3.3).

## Section 5. Audit

What must be recorded to answer "who asked what, which knowledge and tool, who changed what" (INFERENCE, the list is mine):

| Event | Fields | Contains text? |
|---|---|---|
| Sign-in | Entra object id, time, result | no |
| A message sent | user, team, agent, conversation id, time, model, token counts | no (text stays in the conversation store) |
| A tool call | conversation id, tool name, kind of arguments (not values), row count, time, allowed or refused | no or hashed |
| A knowledge read | file id or document id, team | no |
| Knowledge or agent change | who, what object, old and new version id, time | the version in storage |
| Team change | who added or removed whom, role | no |
| An administrator reads a conversation | who, which conversation, stated reason, time | no |
| A refused permission | request kind, user | no |

Where the records go (READ unless marked):

- The product's own table in Azure SQL Database, written by the backend. Simplest. Access must be limited. It is under the same database administrators, so it is weak for "an administrator did something" (INFERENCE).
- Azure SQL auditing writes events to a storage account, a Log Analytics workspace or Event Hubs. It records who ran what statement, but with a shared application identity it records the application, not the user. It "might allow transactions to proceed without recording all of the events" under heavy load. The statement field is cut at 4,000 characters. Failed Entra sign-ins do not appear there, only in Entra's logs. The permission `VIEW DATABASE SECURITY AUDIT` is needed to read. An immutable store is possible with Blob storage (READ, 2026-10-08). With the user's identity passed through, the log shows the user (earlier notes, section 3.4).
- Log Analytics: 30 days by default, up to 2 years in the fast tier, up to 12 years in total (4,383 days); shortening waits 30 days before deleting; the tables `AzureActivity`, `Usage` and the Application Insights tables keep 90 days free (READ, 2026-09-29). Price per gigabyte was not read for this note; the report on the deployment lists the ingestion price of Log Analytics (section 6.2).
- Entra's own audit and sign-in logs: 7 days on the free edition, 30 days on P1 and P2. Not retroactive after an upgrade. To keep them longer, send them to a storage account or Log Analytics. Microsoft 365's Unified Audit Log is separate (READ, 2026-03-25).

What an administrator may read (conversation text is sensitive):

| Product | What is said | Evidence |
|---|---|---|
| Open WebUI | A setting hides user chats from admins in the screen. The docs say: "treat every admin as able to read every chat". For a stronger boundary, run a separate instance | READ, no date |
| Onyx | The right "View Query History" is separate from "View Agent Analytics" | READ, no date |
| Claude Enterprise, ChatGPT Enterprise, Microsoft Copilot, Gemini | Owners export or archive through a compliance interface, with logs that hold ids and events, not always content. Detail in the earlier notes on features of chat products | Earlier notes, mostly SNIPPET |

Options for this product (the owner chooses):

1. Administrators never read text. They see counts, tokens and cost. Cost: no help for a user who asks a team administrator to look at a bad answer, except the user shares it.
2. A user can share one conversation with a team administrator ("report this answer"). The share is a record. Cost: a button and a table.
3. A named role can read text of a conversation after a recorded reason, and the read is in the audit table and visible to the user later. Cost: more code and a policy approved by someone for privacy. Needs the organization's approval (INFERENCE).

The earlier notes on the cache, feedback and learning cover rules on keeping conversations and how feedback is collected. This section does not repeat them.

## Section 6. Joining and leaving

Term: SCIM (System for Cross-domain Identity Management) is a standard in which the directory creates, updates and removes users and groups in an application over a web interface.

| Way | How it works | What it needs | Failure |
|---|---|---|---|
| By hand | A team administrator adds a person to a team table | Nothing in Entra | Forgotten leavers. Slow |
| At first sign-in (just-in-time) | The product creates a row when it first sees a user | Sign-in via Entra | Nothing removes the row later. The earlier notes say this of Claude's just-in-time mode ("JIT never removes members", READ there) |
| By Entra group | Membership is read from groups (section 1) | Groups per team | Group changes show only at the next token |
| By SCIM | The Entra provisioning service calls the product's `/Users` and `/Groups` endpoints | The enterprise application type "non-gallery", a SCIM 2.0 endpoint in the product that accepts a bearer token, and a shared secret in Entra | See below |
| By lifecycle workflows | Entra runs joiner, mover and leaver tasks | Microsoft Entra ID Governance or Entra Suite licence (READ, 2026-11-17) | Limit of 100 workflows |

SCIM details (READ, tutorial of 2026-09-16, read in part):

- The Entra provisioning service synchronizes about every 40 minutes after a first, longer cycle. The product must return a user "whether or not the user is active"; a user who leaves is set `active=false` (soft delete). The endpoint accepts "a single bearer token".
- The tutorial calls the endpoint one that "is accessed by the Microsoft Entra provisioning service". Whether the container app must be reachable from the public internet, and whether a private network blocks it, I did not verify. INFERENCE: ingress that Entra can reach is needed.
- Licence for provisioning is not stated on the pages I read (not verified).
- For a first build, SCIM is a lot of code for a product that already has Entra sign-in and teams in its own tables. The sign-in gate ("assignment required" on the enterprise application) already stops a leaver from signing in the next time (INFERENCE).

What happens to a leaver's conversations (options, owner decides):

- Keep, and mark the owner as "left". Cost: text stays that nobody can claim.
- Delete after a fixed time. Needs a delete job that also removes session files on the Azure Files share, found through the ownership table (earlier notes on the SDK for several users).
- Transfer to a team administrator. Needs the role from section 5.
- Entra keeps a deleted user for 30 days, and during this time the user can be restored (SNIPPET, Learn search summary). So the product should not delete data on the first signal. INFERENCE.

A person who changes team: the product's team table must let a user hold several teams, and keep conversations tagged with the team under which they were made (INFERENCE).

## What others do

| Who | What they built | What they chose | What went wrong or changed | Kind of evidence | Link and date |
|---|---|---|---|---|---|
| Microsoft, Entra documentation | Guidance for apps | Roles for a few stable categories, rights in app data. Groups assigned to the app to avoid overage | The group list can be missing from the token | VENDOR CLAIM, READ | https://learn.microsoft.com/en-us/security/zero-trust/develop/configure-tokens-group-claims-app-roles , 2026-02-19 |
| Microsoft, app roles page | Roles in tokens | 700 definition limit, "Design within the limit" | Roles per customer not advised | VENDOR CLAIM, READ | https://learn.microsoft.com/en-us/entra/identity-platform/howto-add-app-roles-in-apps , 2026-12-05 |
| Microsoft, on-behalf-of flow | Pass the user through | Consent in advance, claims challenge back to the client | Second-factor rules break the exchange | VENDOR CLAIM, READ | https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-on-behalf-of-flow , 2026-12-05 |
| Microsoft, Azure AI Search | Document permissions | User token in a header, or string filters | Permissions are a copy, refreshed about daily | VENDOR CLAIM, READ | https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview , 2026-11-26 |
| Microsoft, multitenancy on Azure SQL | Tenancy models | Shared database with row-level security, or a database per tenant | Noisy neighbor, stale pooled context | VENDOR CLAIM, READ | https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/service/sql-database , 2026-10-23 |
| Open WebUI | Roles Admin, User, Pending; groups; access lists | Rights add up. A setting hides chats from admins | CVE-2026-45398 and others; admin still reaches chats by other paths | VENDOR CLAIM (docs) and READ (osv.dev advisory) | https://docs.openwebui.com/security/chat-data-privacy-and-encryption (no date); https://osv.dev/vulnerability/CVE-2026-45398 (published 2026-05-15, modified 2026-11-13) |
| LibreChat | Viewer, Editor, Owner on agents; switches per role | Share with users, groups or roles | CVE-2026-44653 secrets visible to view-only users (SNIPPET; read by the main agent, see the Method note) | VENDOR CLAIM (docs), SNIPPET (advisory) | https://www.librechat.ai/docs/features/agents (no date) |
| Onyx | Groups and per-connector visibility, synced source permissions | Custom groups in paid plans | The Curator role was removed. Permission sync only for four sources | VENDOR CLAIM, READ | https://docs.onyx.app/admins/permissions/understanding_permissions (no date) |
| Dify | Four workspace roles; knowledge visibility in settings | Fine access in Enterprise | A reported migration exposure not confirmed by me | VENDOR CLAIM (docs, SNIPPET) | https://docs.dify.ai/en/self-host/use-dify/workspace/team-members-management (no date) |
| Kotaemon | Multi-user document questions | Not stated | A cross-user conversation read report, 2026-07-03 | ONE ACCOUNT, in earlier notes | https://github.com/Cinnamon/kotaemon (as read in the first-round notes on experience of projects) |
| Microsoft, MCP and API Management | Token check in front of MCP servers; outbound credentials | Entra tokens validated by policy | Some samples are marked experimental (SNIPPET) | VENDOR CLAIM, READ | https://learn.microsoft.com/en-us/azure/api-management/secure-mcp-servers , 2026-09-11 |
| MCP specification | Authorization for tool servers | Resource indicators, audience check, no token passthrough, client ID metadata documents | Dynamic registration deprecated, 2026-07-28 | VENDOR CLAIM (standard body), READ | https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization (version 2026-07-28) |
| Microsoft 365 Copilot | Search over a company's files | Uses the user's permissions, so oversharing shows up | Microsoft publishes a "deployment blueprint" to reduce oversharing first | VENDOR CLAIM, SNIPPET | https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-365-copilot-blueprint-oversharing (no date seen) |

## What must be requested

In the last column, "the report on the deployment" means the list of what to request in its section 6.2 (`Azure 部署调研.md`), "the first report on knowledge" means its section 6, and "the second-round Azure notes" means the second-round notes on Azure for knowledge, data and the cache. "Who usually approves" is INFERENCE in every row unless I say that a page states it. Costs are rough. "Not read" means I could not read a price.

The column "Needs it" names the approach that needs the item. "Sign-in only" is the smallest option: Entra for sign-in only, teams in the product's own tables. "Groups for teams" is an Entra group for each team. "Identity passed on" is the user's identity passed to another service. "MCP server sign-in" is sign-in in front of a tool server that the product runs. "Audit and leaving" is the audit trail and the handling of people who leave. The researcher used one letter for each. The main agent wrote the names out.

| Item | What it is, in plain words | Needs it | When | Rough cost | Who usually approves (INFERENCE unless stated) | Cannot be changed after creation | Already listed? |
|---|---|---|---|---|---|---|---|
| App registration in Entra | The product's identity at Entra, so users can sign in | sign-in only, groups for teams, identity passed on, MCP server sign-in | With single sign-on | 0 | A page states: at least Cloud Application Administrator to manage apps. Members may register by default; an administrator can switch that off, and the role Application Developer gives it back (READ, 2026-06-23) | The application (client) id is fixed (not verified). Sign-in audience type: not verified | Listed in the report on the deployment ("Entra application registration"); the default-right fact is new |
| Redirect address for each environment | The address Entra sends the user back to | sign-in only, groups for teams, identity passed on | With single sign-on | 0 | Same as above | Not verified | Listed in the report on the deployment |
| Client secret or certificate | The backend's proof to Entra; has an end date | identity passed on (always); sign-in only and groups for teams if the backend signs in | With single sign-on | 0 | Same as above | The value of a secret is shown once (READ, the Container Apps page on sign-in with Entra); the end date must be watched | Listed in the report on the deployment |
| Application ID URI and one exposed scope for the backend (for example `user_impersonation`) | Lets a browser app ask for a token for the backend itself | sign-in only, groups for teams and identity passed on, when the page calls the backend with a token | With single sign-on if the page and backend are separate apps | 0 | App owner | The URI form for a multi-tenant app must be custom (READ, the Container Apps page on sign-in with Entra) | New. The report on the deployment does not name it |
| Enterprise application with "assignment required" | The tenant's copy of the app; with the switch on, only assigned users or groups may sign in | sign-in only, groups for teams, identity passed on | With single sign-on | 0 for users; groups need P1 | Cloud Application Administrator, Application Administrator, User Administrator or the owner of the service principal (READ, 2026-10-06) | Not verified | Partly. The report on the deployment lists "limit who may sign in" and gives the approver as the app registration manager; the roles and the P1 need are new |
| Rule: an app that requires assignment needs administrator consent | Users cannot consent alone to such an app | sign-in only, groups for teams, identity passed on | With single sign-on | 0 | Tenant administrator (READ, 2026-10-06 and earlier notes, 2026-08-04) | | Partly. The report on the deployment lists admin consent as "maybe not needed". It is needed once assignment is required |
| Microsoft Entra ID P1 or P2 licence for the users | The paid tier needed to assign a group to an application, and for conditional access | groups for teams; also sign-in only if groups are used for assignment | Before groups are assigned | $7.00 per user per month (P1), $10.00 (P2), paid yearly (corrected by the main agent from the price page on 2026-12-07). The page says that P1 comes with Microsoft 365 E3 and Business Premium and P2 with Microsoft 365 E5. So the licence is often already in the organization's agreement (INFERENCE) | Licence owner, procurement | Not applicable | New |
| Security group for each team, with owners | The list of team members, kept in Entra | groups for teams | When the first team joins, and for each new team | 0 | Members may create security groups by default; an administrator can switch it off, and User Administrator can still create (READ, 2026-06-23). The group owner manages members (READ) | Group id is fixed. Group type: not verified | New |
| "Groups assigned to the application" claim setting, or "All groups" | Which groups go into the token | groups for teams | When groups are used | 0 | App owner | Not applicable | New |
| App role definitions (for example `platform-admin`, `user`) | Named rights the app declares | sign-in only (one role for the platform administrator), groups for teams | With single sign-on | 0 | At least Cloud Application Administrator (READ, 2026-12-05) | A role must be disabled before it can be deleted. A disabled role still counts to the 700 limit. A disabled role still shows in tokens until assignments are removed (READ) | New |
| Role assignment to users or groups | Who has which app role | sign-in only, groups for teams | At launch, then ongoing | 0 (group assignment needs P1) | Same roles as the enterprise application row | | New |
| Microsoft Graph delegated permission `User.Read` (own memberships) | Lets the app read the signed-in user's own groups | groups for teams (the Graph call) | When the Graph fallback is built | 0 | `User.Read` is the least privileged for the signed-in user's own memberships (READ, 2025-07-23). No administrator's consent is needed for it by default. It is needed when the organization has switched off consent by users, or when the application requires assignment (checked by the main agent, see the Method note) | | Partly. The report on the deployment lists admin consent in general; this permission is new |
| Microsoft Graph delegated permission `GroupMember.Read.All` or `Directory.Read.All` | Lets the app read other people's or all group memberships | Only if the product must list members of a group | Later, if needed | 0 | An administrator must consent to both (checked by the main agent in the public permission data of Microsoft Graph, see the Method note) | | New |
| Application permission for Graph, for a background job with no user | The app acts as itself on Graph | A background job | Later | 0 | Application Administrator cannot grant Graph application permissions; a more privileged role such as Privileged Role Administrator does (READ, role list of 2026-11-12, partly cut off) | | New |
| Delegated permission on a downstream API, with consent (for example Azure SQL `user_impersonation`) | Lets the backend act as the user on that API | identity passed on | Before the first test of passing identity on | 0 | Tenant administrator, see the second-round Azure notes (section 3.3) | | Listed in the second-round Azure notes (section 6 there); new relative to the report on the deployment |
| "Known client applications" or preauthorized client, when the page and backend are two registrations | Combined consent so the browser's sign-in also consents to the backend's downstream permissions | identity passed on, with two registrations | With the identity passed on | 0 | App owner and administrator | | New |
| Persisted token cache (Redis or database) for refresh tokens | A store for long-lived user tokens, so a long job can continue | identity passed on, for long tasks | Only if a task outlives the access token | Not read. A cache of refresh tokens is a sensitive store (INFERENCE) | Security review (INFERENCE) | | New |
| Conditional access policy for the app | A rule such as "require a second factor" | Organization policy; it affects the identity passed on | Set by the organization, maybe at launch | Needs Entra ID P1 (READ, 2026-04-28) | Conditional Access Administrator or Security administrators (role named in the role list, READ) | | New |
| Access review for team groups and the app's assignments | A regular check by owners that members still need access | groups for teams, audit and leaving | After the first teams run | Needs Entra ID Governance ($7.00 per user per month, paid yearly; read by the main agent on the price page) or Entra Suite ($12.00); some features may work with P2 (READ, 2026-04-09) | Identity governance team | | New |
| Lifecycle workflows for leavers | Automatic steps when someone leaves or moves | audit and leaving, optional | Later | Entra ID Governance or Entra Suite (READ, 2026-11-17) | Identity governance team | | New |
| Provisioning (SCIM) setup: non-gallery enterprise application, endpoint address, secret token | Entra pushes users and groups into the product | audit and leaving, optional | Later | Licence not verified | Identity team; the product's ingress must be reachable by the provisioning service (INFERENCE) | | New |
| Export of Entra sign-in and audit logs to a workspace or storage account | Keeps Entra logs longer than 7 or 30 days | audit and leaving | At launch if a rule asks | Storage or ingestion price, not read | Security or identity team. Role to set diagnostic settings: not verified | Not retroactive (READ, 2026-03-25) | New |
| Log Analytics workspace and its retention setting | Where the product's logs and audit go | audit and leaving | First deployment, retention set at launch | First 5 GB each month free, then $2.30 per GB (report on the deployment); long retention cost not read | Contributor on the workspace; permission `workspaces/tables/write` or the role Log Analytics Contributor to set retention (READ, 2026-09-29) | Shortening retention waits 30 days before deleting (READ). Can be changed later | Partly. The workspace is in the report on the deployment; the retention length and the role are new |
| Azure SQL auditing, with a storage account or workspace as destination | Records database events | audit and leaving | At launch if a rule asks | Not read | Database owner. `VIEW DATABASE SECURITY AUDIT` to read (READ, 2026-10-08) | Names with `?` not supported | New |
| Row-level security policy on the shared tables | A database rule that hides rows of other teams | Shared tables | With the first team tables | 0 | Database owner. The exact permission to create a policy: not verified here | | New. The second-round Azure notes list the idea; the report on the deployment does not |
| A file share or container for each team, with a role assignment | A place for each team's knowledge files | Folder or share per team | With each team | Storage price, small (the first report on knowledge gives $0.06 per GB each month for Azure Files) | Owner or User Access Administrator assigns roles (the report on the deployment) | Not verified | Partly. The first report on knowledge (section 6.1) lists the second share. A share per team is new |
| A database for each team, in an elastic pool | Strong isolation | Only if a team needs it | Later | Not read | Cloud administrators; cost centre | Microsoft says the tenancy model is sometimes costly to change (SNIPPET) | New |
| Azure AI Search roles and, if used, permission filters with user tokens | Search with per-user document rules | identity passed on, with a search index | When the index is built | Basic tier $73.73 a month (the first report on knowledge, section 6.3). Permission features: no extra price stated | Role assignment rights | Tier and region (the first report on knowledge, section 6.3) | Partly. The roles are in the first report on knowledge (section 6.3). The user-token header and the general availability with the interface version 2026-10-01 are new |
| API Management in front of an MCP server | Checks Entra tokens before the MCP server | MCP server sign-in, only if the product runs its own MCP server | Later | Tier and price not read | Platform and network team | | New. The report on the deployment lists API Management only as a cache gateway |
| App registration for a self-run MCP server | Gives the MCP server its own audience | MCP server sign-in | When the first MCP server is run | 0 | Same as the app registration row | | New |
| Approval: may administrators read conversation text | A privacy or legal decision | audit and leaving | Before launch | 0 | Privacy, legal or works council (INFERENCE) | Not applicable | New |
| Approval: how long to keep conversations and audit records | A retention rule | audit and leaving | Before launch | 0 | Compliance or legal (INFERENCE). The earlier notes on the cache, feedback and learning have the rules on keeping conversations | | New |
| Approval to run a leaver delete job | Permission to delete or move a user's data | audit and leaving | Before launch | 0 | Same as above | | New |

Rows that take longest or need an administrator rather than a developer: the enterprise application with assignment required, admin consent, the licence for groups, security groups for teams and their owners, and conditional access. Ask for these with the app registration (INFERENCE, in line with the report on the deployment's advice to ask early).

## What this means for this product

Options. The owner chooses.

1. Option one: Entra for sign-in only, teams in the product's own tables.
   - Cost: a hand-kept member list. A leaver stays in the table until removed, but cannot sign in once the organization removes them from the app.
   - Requests: app registration, enterprise application with assignment required, perhaps one app role. No P1 needed if single users are assigned.
2. Option two: an Entra group for each team, mapped in a table, with team roles in the product.
   - Cost: a group, owners and an assignment for each new team; P1 for group assignment; a Graph fallback for groups.
   - Requests: all of option one, plus the security groups, the licence, the group-claim setting.
3. Option three: pass the user's identity to each downstream service.
   - Cost: the most registration and consent work, a token cache, and a design for the browser being sent back to sign in. Gain: the services apply their own rules and logs show the real user.
   - Can come later, service by service, starting with the one that needs it (the database, per the second-round Azure notes).

What would change in the product (INFERENCE):

- Backend: after sign-in, one function builds a principal (user id from `oid`, teams, roles). Every tool and query receives it. The check does not trust any value from the model. The SDK handler for permission requests gets a `session_id`, which the backend maps to the principal.
- Database: the users table keys on the Entra object id. New tables: teams, memberships with a role, a place for the team's knowledge references, a record of agent versions, and an audit table. Conversations get a `team_id`. Possibly row-level security. Passwords leave the users table.
- API contract: requests carry the team, and the server checks it. Server-Sent Events do not change. A new error event may ask the page to sign in again if a token step-up is needed.
- Frontend: a team switcher; pages for team members and for knowledge; an admin area. These need role checks on the server too, not only hidden buttons.
- Deployment: Easy Auth or token checking, as the report on the deployment (section 5.11) describes. Easy Auth does not validate the roles for you ("The Container Apps authentication layer doesn't perform the validation steps", READ, 2026-02-20, about app roles for daemon clients). The backend must still check.

What the evidence favors: option one first, with option two when more than a few teams exist, and option three only for a service that cannot do without the user. The evidence for this is Microsoft's own advice on roles and groups and the pattern of faults in the platforms; it is not a measurement of this product.

## What can only be learned by trying

- Whether groups assigned to the application work as the page says for direct members, and how many teams a user in the organization really has (to see if overage happens).
- The real size of a token in the organization's tenant, and token life.
- Whether the organization lets members create groups or register apps, and whether users may consent alone.
- Whether Easy Auth and a long streamed POST work together (the report on the deployment already asks this).
- How a streamed answer behaves when a tool call needs a new sign-in. No published design found.
- Whether the SDK's token hook (`on_auth_request`) is called as the source suggests, and what it does when the user's token ends in the middle of a turn.
- Whether row-level security with the application's context works with the pooled connection settings of the Python driver used.
- Whether a SCIM endpoint behind Container Apps can be reached by the Entra provisioning service.
- Time for each request in a tenant: for "approve", "consent", "group creation".

## Not found or not verified

1. Which Microsoft Graph permissions need administrator consent. Settled by the main agent on 2026-12-07, see the Method note: `User.Read` does not need it by default; `GroupMember.Read.All` and `Directory.Read.All` need it.
2. Whether the licence for Entra provisioning (SCIM) is included in P1. Not stated on the pages I read.
3. Whether the Entra provisioning service needs a public endpoint. Not verified.
4. A way to run the on-behalf-of flow for a long job in Python. Only MSAL.NET was found.
5. The default token lifetime. Not read.
6. What the Entra roles Cloud Application Administrator and Groups Administrator can do in full. The role list was cut off for these.
7. Whether the application (client) id, the sign-in audience type and a group's type can be changed after creation. Not verified.
8. The Dify migration exposure case named in the first report on knowledge. I could not confirm it. Dify's own pages describe per-knowledge-base visibility only.
9. The default of the Open WebUI setting that hides chats from admins. The official pages I read do not give it (a third-party page does; not used).
10. Advisories of Open WebUI and LibreChat other than CVE-2026-45398 are from search summaries of third-party databases. Version ranges differ between them. Check the vendor's advisory pages. The main agent read CVE-2026-44653 in the public record on 2026-12-07 (see the Method note). The others stay from search summaries.
11. Prices: API Management tiers, Entra log export, SQL auditing storage, long retention in Log Analytics, a database per team. Not read. The main agent read the prices of Entra ID P1, P2, Governance and Suite on the price page on 2026-12-07 (see the Method note).
12. A schema per team on Azure SQL: no source found.
13. The date of the MCP "enterprise-managed authorization" extension (June 2026 or 2026-10-23). Sources disagree.
14. How Microsoft Entra restores a deleted user: only a search summary (30 days).
15. Whether Easy Auth can pass group claims or roles to the backend in a header, and how. I read the page on setting it up, which does not say.
16. Who approves each item in the organization. Every approver in the table is INFERENCE. I know nothing about the owner's workplace.

## Sources

Every row: page, address, date shown by the page, how I used it.

| Page | Address | Date | Use |
|---|---|---|---|
| Configure group claims and app roles in tokens | https://learn.microsoft.com/en-us/security/zero-trust/develop/configure-tokens-group-claims-app-roles | 2026-02-19 | READ |
| Add app roles and get them from a token | https://learn.microsoft.com/en-us/entra/identity-platform/howto-add-app-roles-in-apps | 2026-12-05 | READ |
| OAuth 2.0 on-behalf-of flow | https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-on-behalf-of-flow | 2026-12-05 | READ |
| On-behalf-of flows with MSAL.NET | https://learn.microsoft.com/en-us/entra/msal/dotnet/acquiring-tokens/web-apps-apis/on-behalf-of-flow | 2026-11-02 | READ |
| Manage users and groups assignment to an application | https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/assign-user-or-group-access-portal | 2026-10-06 | READ |
| Microsoft Entra built-in roles | https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/permissions-reference | 2026-11-12 | READ in part (first 100,000 of 406,000 characters) |
| Default user permissions | https://learn.microsoft.com/en-us/entra/fundamentals/users-default-permissions | 2026-06-23 | READ |
| List a user's memberships (direct and transitive) | https://learn.microsoft.com/en-us/graph/api/user-list-transitivememberof | 2025-07-23 | READ |
| Microsoft Graph permissions reference | https://learn.microsoft.com/en-us/graph/permissions-reference | 2026-12-03 | READ in part, the needed names not reached; not verified |
| Microsoft Entra data retention | https://learn.microsoft.com/en-us/entra/identity/monitoring-health/reference-reports-data-retention | 2026-03-25 | READ |
| What are access reviews | https://learn.microsoft.com/en-us/entra/id-governance/access-reviews-overview | 2026-04-09 | READ |
| What are lifecycle workflows | https://learn.microsoft.com/en-us/entra/id-governance/what-are-lifecycle-workflows | 2026-11-17 | READ |
| Conditional Access overview | https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview | 2026-04-28 | READ |
| Develop a SCIM endpoint (tutorial) | https://learn.microsoft.com/en-us/entra/identity/app-provisioning/use-scim-to-provision-users-and-groups | 2026-09-16 | READ in part, through search of the saved page |
| Enable authentication in Container Apps with Entra ID | https://learn.microsoft.com/en-us/azure/container-apps/authentication-entra | 2026-02-20 | READ |
| Document-level access control, Azure AI Search | https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview | 2026-11-26 | READ |
| Multitenancy and Azure SQL Database | https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/service/sql-database | 2026-10-23 | READ |
| Manage data retention in a Log Analytics workspace | https://learn.microsoft.com/en-us/azure/azure-monitor/logs/data-retention-configure | 2026-09-29 | READ |
| Auditing, Azure SQL Database | https://learn.microsoft.com/en-us/azure/azure-sql/database/auditing-overview | 2026-10-08 | READ |
| Secure access to MCP servers in API Management | https://learn.microsoft.com/en-us/azure/api-management/secure-mcp-servers | 2026-09-11 | READ |
| MCP authorization specification, version 2025-11-25 | https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization | no date, version 2025-11-25 | READ |
| MCP authorization specification, version 2026-07-28 | https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization | no date, version 2026-07-28 | READ |
| Open WebUI, role-based access control | https://docs.openwebui.com/features/authentication-access/rbac | no date | READ |
| Open WebUI, chat data privacy and encryption | https://docs.openwebui.com/security/chat-data-privacy-and-encryption | no date | READ |
| CVE-2026-45398 (Open WebUI) | https://osv.dev/vulnerability/CVE-2026-45398 | published 2026-05-15, modified 2026-11-13 | READ |
| LibreChat, agents | https://www.librechat.ai/docs/features/agents | no date | READ |
| Onyx, understanding permissions | https://docs.onyx.app/admins/permissions/understanding_permissions | no date | READ |
| Dify, team members management | https://docs.dify.ai/en/self-host/use-dify/workspace/team-members-management | no date | READ |
| Open WebUI knowledge advisories (several) | https://advisories.gitlab.com/pypi/open-webui/CVE-2026-45398/ and others in the search results | 2026 | SNIPPET |
| LibreChat advisories CVE-2026-44653 and CVE-2026-44654 | https://www.tenable.com/cve/CVE-2026-44653 | published 2026-06-02 (per summary) | SNIPPET |
| Onyx permissions, Curator removal, plans | https://docs.onyx.app/admins/permissions/whats_changing | no date | SNIPPET |
| Dify enterprise permission reference | https://enterprise-docs.dify.ai/en/3.11.x/use/workspace/permission-reference | no date | SNIPPET |
| Restore or remove a recently deleted user | https://learn.microsoft.com/en-us/entra/fundamentals/users-restore | no date seen | SNIPPET |
| Microsoft Entra pricing | https://www.microsoft.com/en-us/security/business/microsoft-entra-pricing | no date | SNIPPET by the researcher; opened by the main agent on 2026-12-07 |
| Configure how users consent to applications | https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/configure-user-consent | 2026-08-04 | Opened by the main agent on 2026-12-07 |
| Permission data of Microsoft Graph, the file behind the tool Graph Explorer | https://raw.githubusercontent.com/microsoftgraph/microsoft-graph-devx-content/master/permissions/permissions-descriptions.json | no date | Read by the main agent on 2026-12-07 |
| National Vulnerability Database, the records CVE-2026-45398 and CVE-2026-44653 | https://services.nvd.nist.gov/rest/json/cves/2.0 | published 2026-05-15 and 2026-06-02 | Read by the main agent on 2026-12-07 |
| Prevent oversharing in Microsoft 365 Copilot: deployment blueprint | https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-365-copilot-blueprint-oversharing | no date seen | SNIPPET |
| Using on-behalf-of flow for Entra-based MCP servers (blog) | https://techcommunity.microsoft.com/blog/azuredevcommunityblog/using-on-behalf-of-flow-for-entra-based-mcp-servers/4486760 | 2026-02 (per summary) | SNIPPET |
| MCP 2026-07-28 revision and enterprise-managed authorization | https://microsoft.github.io/mcp-azure-security-guide/whats-new/ | 2026-11-26 (per summary) | SNIPPET |
| Row-level security (as read in the second-round Azure notes) | https://learn.microsoft.com/en-us/sql/relational-databases/security/row-level-security?view=azuresqldb-current | 2026-07-20 | From the earlier notes, not opened by me |
| The report on the deployment, sections 5.11 and 6 | `docs/research/reports/Azure 部署调研.md` | 2026-12-06 or later (file in repository) | READ |
| The first report on knowledge, sections 3.2, 5.6, 6 | `docs/research/reports/知识库调研.md` | 2026-12-06 | READ |
| Second-round notes on Azure for knowledge, data and the cache | `docs/research/research_notes/知识库第二轮调研/azure_for_knowledge_data_and_cache.md` | 2026-12-07 | READ in part |
| Second-round notes on agents and databases | `docs/research/research_notes/知识库第二轮调研/agents_and_databases.md` | 2026-12-07 | READ in part |
| Notes on the pinned SDK source | `docs/research/research_notes/知识库第二轮调研/sdk_2_0_1_from_its_source.md` | 2026-12-07 | READ in part |
| First-round notes on the SDK for several users | `docs/research/research_notes/第一版 PoC 技术调研/copilot_sdk_multi_user.md` | no date | READ in part |
| Notes on features of chat products; on agent definitions | `docs/research/research_notes/平台功能调研/features_of_chat_products.md`, `agent_definitions.md` | 2026-12-07 | READ in part |
| First-round notes on experience of projects | `docs/research/research_notes/知识库调研/experience_of_projects.md` | 2026-12-06 | READ in part |
