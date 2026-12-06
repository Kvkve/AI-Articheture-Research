# 第一次部署适合用 Azure Container Apps 跑一个后端副本，两张表放进数据库服务，会话文件放进 Azure Files；网络形态一旦建好就改不了，流式超时、文件共享和模型接法只能动手试

调研结论是：把这个产品（FastAPI 后端加 React 前端，后端进程里带着 Copilot SDK 的运行时）放进 Azure 的容器里，可行的路线是 Azure Container Apps【推断，依据【厂商】文档】。后端只跑一个副本，两张表从 SQLite 文件搬进数据库服务，SDK 的会话文件放在挂载进来的 Azure Files 文件共享上，机密放在平台的机密列表或 Key Vault 里。小规格下，托管、镜像仓库、日志和 Key Vault 每月大约 15 到 60 美元，另加数据库（0 到约 12 美元）和文件共享（价格没读到）；这个范围很粗【推断】。最大的风险有三条。第一，Container Apps 的入口写着"请求超时 240 秒"，没说是总时长还是空闲时长；每 15 秒一行的注释能不能让一分钟以上的回答流过去，没人验证过。第二，发布新版本时，新旧两个副本会同时运行一小段时间，平台也不保证"恰好一个副本"；这和内存里的状态、文件锁都有冲突。第三，SQLite 放在网络文件共享上不可靠，sqlite.org 和 Azure 用户的报告都这么说，所以表要搬走。在组织里部署时，最该早申请的是：能买 Azure Marketplace 第三方产品的付费订阅（Foundry 上的 Claude 要靠它）、网络形态（Container Apps 环境和 PostgreSQL 的网络方式建好后都不能改）、分配角色的权限（Contributor 做不了），以及在 Microsoft Entra ID 里注册应用的权限（这和 Azure 资源的角色是两套东西）。

**阅读说明。** 所有来源的访问日期都是 2026-12-06（美国东部时间），来源页面自带日期的另外写出。本报告只用三份研究笔记的内容：[托管与发布](../research_notes/Azure%20部署调研/hosting_and_release.md)（研究员 1）、[数据、机密与访问](../research_notes/Azure%20部署调研/data_secrets_and_access.md)（研究员 2）、[产品特有部分与别人的做法](../research_notes/Azure%20部署调研/product_specifics_and_practice.md)（研究员 3）。写作时没有另外打开任何网页。唯一一条笔记以外的事实来自主代理：主代理在 2026-12-06 查过本仓库已安装的包，`backend/uv.lock` 固定的 FastAPI 0.165.0 有 `app.frontend` 方法。正文用四种标签标明证据强弱，和上一份报告一样：【厂商】指厂商对自己产品的说法，包括 Azure 价格接口里的数字；【实测】指有人测量得到的数据；【经验】指某一个人的报告，例如论坛帖子或 issue；【推断】指研究笔记或本报告自己的推理。只在搜索结果摘要里看到、没有打开原文的，标"仅见摘要"。笔记标为未核实的，标"未核实"。研究员用的抓取工具会先由模型把网页摘要一遍（研究员 2 和 3 的笔记写明了这一点），所以引文可能和原文措辞略有出入。Azure 官方价格页被工具读取时只显示"$-"，所以大部分价格读不到，第 7 节列出了缺哪些。

## 1. 结论摘要

1. **跑容器的服务：建议用 Azure Container Apps。** 它自带 HTTPS 和免费证书，能挂载文件共享，能用托管身份从镜像仓库拉镜像，按秒计费【厂商】。App Service 是备选；Container Instances 没有自带 HTTPS 入口，也没有发布机制；AKS 对这个产品来说太重【推断】。见 5.1 节。
2. **240 秒是真的，含义不清。** 页面原话是 "Request time out is 240 seconds"，没说是不是默认值，也没说按总时长还是空闲时长算【厂商】。能把它放宽的只有"高级入口"（premium ingress），最长空闲 30 分钟，但它要至少两台 D4 以上的专用机器，费用远超这个产品的其他部分【厂商】。这是第一件要动手试的事。见 5.1 节和第 9 节。
3. **发布时会有两个副本同时在跑。** 默认模式下，新版本准备好之后才切流量、停旧版本【厂商】；平台还说副本数是"目标，不是保证"【厂商】。所以令牌签名密钥必须固定（设 `POC_TOKEN_SECRET_KEY`），两张表必须离开 SQLite 文件【推断】。见 5.9 节。
4. **SQLite 放在网络共享上不可靠，表要搬进数据库服务。** sqlite.org 说 WAL 模式"在网络文件系统上不能用"，锁在某些网络文件系统上"运行不正确"【厂商】；Azure 用户报告 "database is locked"【经验】。主代理原先的建议（如果调研确认不可靠就搬表）因此成立。见 5.3 节。
5. **会话文件只能放 Azure Files。** Container Apps 能长期保存文件的挂载只有 Azure Files，不能挂 Blob 存储【厂商】。SDK 的大量小追加写在 Azure Files 上表现如何，没有任何资料，必须试【推断】。见 5.4 节。
6. **镜像必须是 `linux/amd64`。** Container Apps 和 Container Instances 只收这种镜像【厂商】，而 owner 的 Mac 默认构建 arm64。要么在 Mac 上专门为 amd64 构建，要么在云端或 GitHub Actions 里构建。用免费额度的账户，云端构建（ACR Tasks）目前被暂停【厂商】。见 5.8 节。
7. **模型：Foundry 上的 Claude 和官方 API 同价，但免费账户用不了，SDK 能否接上也没人验证。** 免费试用、学生、只用额度的订阅都不支持，免费试用的默认配额是 0【厂商】。SDK 文档只展示了 Foundry 的 OpenAI 接法，没有展示 Claude 的 Anthropic 格式地址【厂商】。见 5.5 节。
8. **网络形态只能选一次。** Container Apps 环境的网络类型、PostgreSQL 的网络方式，创建之后都不能改【厂商】。组织里的副本要先问清网络规则再建。见 5.7 节。
9. **别人的做法。** 微软的参考架构和示例几乎都用：微软的模型服务、一个应用托管服务、镜像仓库、托管身份、日志服务、Bicep 加 `azd` 部署。生产版本再加私有网络、带防火墙的网关、出站防火墙和 Cosmos DB【厂商】。微软自己说入门版本"不用于生产"【厂商】。见第 8 节。
10. **最大的未知：** 240 秒的含义和入口是否缓冲；会话文件在 Azure Files 上是否正常；SDK 的 `anthropic` 类型能否连上 Foundry 的地址；运行时在非 root 用户、amd64 的 Debian 镜像里能否启动；Copilot CLI 许可证在云上和组织里怎样适用（本报告不是法律意见）。见第 9 和 11 节。

## 2. 先说三个时间段

调研按三个时间段整理需求，本报告沿用这三个说法：

- **第一次部署**：产品保持现状，一个副本，通过 HTTPS 访问，数据在重启后还在。
- **不久之后**：单点登录、自动部署、私有网络、第二套测试环境。
- **以后**：知识源、回答缓存、多个副本。

## 3. Azure 的基本概念

下面这些词在申请资源时都会碰到。"类比"一列是本报告为了好懂加的【推断】，不是来源的说法。定义来源：[Azure Resource Manager 概述](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview)（页面日期 2026-08-04）、[Azure 角色与 Entra 角色](https://learn.microsoft.com/en-us/azure/role-based-access-control/rbac-and-directory-admin-roles)（更新于 2026-11-26）、[Container Apps 入口概述](https://learn.microsoft.com/en-us/azure/container-apps/ingress-overview)、[修订](https://learn.microsoft.com/en-us/azure/container-apps/revisions)、[网络](https://learn.microsoft.com/en-us/azure/container-apps/networking)、[托管身份拉镜像](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity-image-pull)，均为【厂商】。

| 术语（英文名） | 用大白话说 | 类比 |
|---|---|---|
| 租户（tenant） | 一个组织在 Microsoft Entra ID 里的账户。Microsoft Entra ID 是微软的登录与身份服务。租户里存着用户、用户组和应用注册。个人账户也有自己的租户。 | 公司的员工名册 |
| 管理组（management group） | 装订阅的文件夹。组织在这一层挂规则（Azure Policy）。 | 一组数据库实例共用的规章 |
| 订阅（subscription） | 计费和权限的单位。每个资源都属于一个订阅。配额按"订阅加区域"计算。 | 一个单独付费的数据库实例 |
| 资源组（resource group） | 装资源的文件夹，里面的东西一起建、一起删。删掉资源组，里面的资源全部删掉。 | 一个 schema，`DROP SCHEMA ... CASCADE` |
| 区域（region） | 资源运行的地点，例如 East US。不是每个服务、每个模型在每个区域都有。 | 机房所在城市 |
| 角色分配（role assignment，Azure RBAC） | "某人或某程序，在某个范围上，有某个角色"。范围可以是管理组、订阅、资源组或单个资源，下级继承上级。常见角色：Owner（全权，能给别人分配角色）、Contributor（能管理资源，但**不能分配角色**）、Reader（只读）、User Access Administrator（只管分配角色）。 | SQL 的 `GRANT 角色 ON 对象 TO 用户` |
| 资源提供程序（resource provider） | Azure 里提供某一类资源的部件，例如 `Microsoft.App`（Container Apps）、`Microsoft.KeyVault`。订阅必须先"注册"某个提供程序，才能建这类资源。注册需要 Contributor 或 Owner 包含的权限。 | 数据库里先启用某个扩展才能用它 |
| 配额（quota） | 按订阅和区域（或按 Container Apps 环境）设的上限，例如能用多少 CPU 核。默认值取决于订阅的类型和年龄，可以向 Azure 支持申请提高。 | 账户的资源上限 |
| Container Apps 环境（Container Apps environment） | 装一个或多个容器应用的边界。同一环境里的应用共用网络和日志去向，可以互相按应用名调用。**网络类型在创建后不能改。** | 一个局域网加一个共用日志库 |
| 容器应用（container app） | 环境里一个运行中的应用，例如"后端"。 | 一个服务 |
| 修订（revision） | 一个应用某个版本的快照，不可修改。改镜像、改环境变量、改副本数规则会生成新修订；改机密值、入口设置不会。 | 一次发布的版本号 |
| 副本（replica） | 一个修订正在运行的一份拷贝。这个产品一个副本就是一个后端进程。 | 一个正在运行的进程 |
| 入口（ingress） | 平台提供的 HTTPS 入口。它负责 HTTPS 加密、把 80 端口转到 443、给应用一个默认域名，还可以设 IP 限制和按路径转发。 | 前台接待 |
| 托管身份（managed identity） | Azure 替资源创建的身份，资源用它去登录其他 Azure 服务，不需要密码。"系统分配"的跟着某个资源，资源删了它也没了；"用户分配"的是一个单独的资源，可以挂到多个资源上。微软建议拉镜像时尽量用用户分配的。 | 数据库里给某个服务建的专用账号，但不用存密码 |
| 虚拟网络（virtual network，VNet）和子网（subnet） | 自己的一段私有网络地址，可以再切成子网。Container Apps 环境要用自定义网络时，需要一个它独占的子网。 | 公司内网的一个网段 |
| 专用终结点（private endpoint） | 让某个服务（数据库、存储、Key Vault 等）在你的虚拟网络里有一个私有地址，从而不走公网。每个都按小时收费，还需要对应的私有 DNS 区域。 | 把外部服务接进内网的一根专线 |
| Key Vault（密钥保管库） | 存放机密（密码、密钥）和证书的服务。应用用托管身份去读。 | 一个专门放密码的保险箱 |
| Log Analytics 工作区（Log Analytics workspace） | 存放和查询日志的地方。Container Apps 默认把日志送到这里。按写入的数据量收费。 | 一张只追加的日志表，可以用查询语言查 |
| Application Insights | 从代码里收集请求、错误和调用链的监控工具，数据也存进 Log Analytics 工作区。 | 应用层面的性能监控 |
| 应用注册（app registration） | 在 Entra ID 里给一个网页应用登记身份，用于单点登录，或让 GitHub Actions 登录 Azure。 | 在名册里给一个程序开户 |

**两套角色，容易混。** Azure 角色管资源（Owner、Contributor 等）；Microsoft Entra 角色管用户、用户组和应用注册（例如 Cloud Application Administrator）。厂商原话："By default, Azure roles and Microsoft Entra roles don't span Azure and Microsoft Entra ID."【厂商】所以，即使是订阅的 Owner，也不能因此就建应用注册或建用户。在组织里，这是两条不同的申请路径。

**个人账户能拿到什么。** 免费账户给 200 美元额度，30 天内用完；另有 20 多项服务 12 个月的免费额度和 65 项以上一直免费的服务。30 天或额度用完后，要转为"按需付费"（pay-as-you-go），否则账户和服务会被停用。注册要电话号码、一张非预付的信用卡或借记卡，以及 Microsoft 或 GitHub 账户。转成按需付费后，只为超出免费额度的部分付费【厂商】（[免费账户页](https://azure.microsoft.com/en-us/pricing/purchase-options/azure-account/)）。自己建的个人订阅，自己就是 Owner，试验阶段不需要向任何人申请【推断】。新订阅最多要等 48 小时才能建预算【厂商】（[预算教程](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets)，更新于 2026-11-18）。

## 4. 第一次部署的样子

```mermaid
flowchart LR
    B["浏览器"]
    subgraph ENV["Container Apps 环境"]
        IN["入口 ingress<br/>HTTPS；请求超时 240 秒"]
        FE["页面<br/>选项 b 时并入后端"]
        BE["后端容器<br/>FastAPI 加 SDK 运行时<br/>恰好一个副本"]
    end
    DB[("数据库服务<br/>users 和 conversations 两张表")]
    FS[("Azure Files 文件共享<br/>SDK 的会话文件")]
    KV["Key Vault 或平台机密<br/>模型密钥、令牌签名密钥、数据库密码"]
    MODEL["模型服务<br/>Anthropic API 或 Microsoft Foundry"]
    ACR["镜像仓库<br/>Azure Container Registry"]
    LOG["Log Analytics<br/>日志"]
    ID["用户分配的托管身份"]
    B -->|"HTTPS"| IN
    IN -->|"页面"| FE
    IN -->|"/api 开头的调用"| BE
    BE -->|"SQL"| DB
    BE -->|"挂载为文件夹"| FS
    BE -->|"带密钥，流式返回"| MODEL
    BE -.->|"以它的身份"| ID
    ID -.->|"启动时拉镜像"| ACR
    ID -.->|"读机密"| KV
    BE -.->|"控制台输出"| LOG
```

**一条消息怎样走。** 浏览器用 HTTPS 向页面自己的地址发 POST `/api/conversations/{id}/messages`。请求先到 Container Apps 的入口，入口在这里解开 HTTPS。接着，`/api` 开头的调用被转到后端，并去掉 `/api`；具体由谁来转，取决于 5.2 节的选择。后端检查令牌，到数据库服务里查这段对话是不是这个用户的（以前查本地 SQLite 文件，现在走网络）。然后 SDK 运行时从文件共享上的会话文件恢复这段对话，带着模型密钥把整段对话发给模型服务。模型密钥在启动时由平台从机密里放进环境变量。回答一段一段地流回来，后端以 Server-Sent Events 的格式经入口送回浏览器；安静时每 15 秒发一行注释。回答结束后，运行时把消息和回答追加写进会话文件。后端的控制台输出被平台收进 Log Analytics。镜像是在副本启动时，用托管身份从镜像仓库拉下来的【推断，依据 `docs/architecture.md` 和三份笔记】。

**哪些地方的数据必须熬过重启。** 两处：数据库服务里的两张表，和文件共享上的会话文件。容器自己的磁盘在容器停止或重启时就没了【厂商】（[存储挂载](https://learn.microsoft.com/en-us/azure/container-apps/storage-mounts)，页面日期 2026-10-13）。还有一个不是数据、但必须固定的东西：令牌签名密钥。不设 `POC_TOKEN_SECRET_KEY` 的话，每次启动都会换一把随机密钥，重启或发布一次，所有用户就都被登出【推断，依据 `docs/architecture.md`】。镜像本身不含数据，也不含机密。

## 5. 设计选择

每个选择都只列选项和代价，建议标为"建议"，由 owner 决定。

### 5.1 用哪个服务跑容器

**问题：** 哪个 Azure 服务来运行前端和后端的容器，并提供 HTTPS 入口？

| 选项 | 是什么 | 一个小副本常开的月费 | 流式回答的超时 | 主要代价 |
|---|---|---|---|---|
| Azure Container Apps | 建在 Kubernetes 之上的托管服务，给它镜像，它给你入口、HTTPS、伸缩和修订 | 0.5 vCPU、1 GiB：全月空闲约 10 美元，全月有流约 33 美元【推断，按【厂商】价格算】 | 240 秒，含义不清；只有高级入口能放宽到最长空闲 30 分钟，代价很高【厂商】 | 发布时新旧副本重叠；只收 amd64 镜像；只能挂 Azure Files |
| Azure App Service（Web App for Containers） | 较老的网页托管服务，每个应用跑一个容器，按"计划"（租的机器）付费 | B1 约 12.40 美元（0.017 美元/小时）；P1v3 约 113 美元【厂商，价格接口】 | 约 240 秒（Linux），没有放宽的设置【厂商】 | 不能缩到零；每个应用只开一个端口；Docker Compose 功能 2027-03-31 退役【厂商】；有人报告 SSE 在这里收不到，原因不明【经验】 |
| Azure Container Instances | "最快最简单"地跑一组容器，不用管虚拟机 | 1 vCPU、2 GB 约 36 美元【推断，按【厂商】价格算】 | 没有托管入口，超时取决于你自己加的前端【推断】 | 没找到自带的 HTTPS 证书；没有滚动发布；平台维护时会重启，IP 可能变【厂商】 |
| Azure Kubernetes Service（AKS） | 完整的 Kubernetes，节点池、升级、入口控制器、证书都自己管 | 节点整月收费；Standard 层每集群每小时 0.10 美元【厂商，仅见摘要，2023 年的博客】 | 自己配 | 对两个容器、一个副本来说，工作量和费用都太大【推断】 |

几点细节：

- **Container Apps 的计费。** 按 vCPU 秒和 GiB 秒计费，再加请求数。每个订阅每月免费 18 万 vCPU 秒、36 万 GiB 秒和 200 万次请求。最少副本数大于零时，没在处理请求的副本按较低的"空闲"价计费。价格（East US）：vCPU 活跃 0.000024 美元/秒，空闲 0.000003 美元/秒；内存 0.000003 美元/GiB 秒；请求 0.40 美元/百万次【厂商，[计费页](https://learn.microsoft.com/en-us/azure/container-apps/billing) 与价格接口】。1 vCPU、2 GiB 的副本，全月有流约 72 美元，全月空闲约 22 美元【推断】。实际花费介于两者之间。
- **HTTPS 和域名。** 自动提供 HTTPS（TLS 1.2 或 1.3），每个应用有一个默认域名。自定义域名可以用免费的托管证书，需要加一条 CNAME 或 A 记录和一条 `asuid` TXT 记录【厂商】（[自定义域名](https://learn.microsoft.com/en-us/azure/container-apps/custom-domains-certificates)）。
- **两个容器互相访问。** "内部"入口让一个应用只对同一环境里的其他应用可见，按应用名调用【厂商】。
- **入口会不会缓冲回答。** 没有找到说会或不会的页面【推断：未找到】。
- **冷启动。** 缩到零以后第一次请求要等。别人测到的数字：一个第三方实验 19 到 26 秒；GitHub issue 997 里，一个 50 MB 的镜像首个响应 15 到 25 秒，另有人说 Python 约 30 秒、Node 约 12 秒、14 到 18 秒【实测或经验，均仅见摘要，数字可能已旧】。这个产品的镜像更大（光运行时就 196 MB），启动时还要启动运行时，没人测过【推断】。最少副本设为 1 就没有冷启动【厂商】。有人在最少副本为 1 时仍遇到空闲后的间歇超时，没有找到原因【经验】。

**建议：** 用 Azure Container Apps，Consumption 计费方式；后端的最少和最多副本都设为 1，不缩到零。理由：HTTPS、证书、文件共享挂载、托管身份拉镜像、按路径转发，它都有；240 秒的问题在 App Service 上也有，而且那边改不了。

**不知道的：** 240 秒算总时长还是空闲时长；入口是否缓冲；这个镜像的冷启动时间；后端加运行时实际用多少内存（决定选 0.5 vCPU/1 GiB 还是 1 vCPU/2 GiB）。

### 5.2 页面怎样送到浏览器，调用怎样到后端

**问题：** 今天是 Vite 开发服务器在送页面、转发 `/api`，部署后由谁来做？

页面用的是 `#/conversations/...` 这种地址，`#` 后面的部分不发给服务器，所以服务器不需要把任意路径都回退到 `index.html`【推断】。页面只调用自己的地址，所以下面的 a、b、d 都不需要跨域设置（CORS，浏览器对"另一个地址"的访问限制）【厂商，[CORS 页](https://learn.microsoft.com/en-us/azure/container-apps/cors)】。

| 选项 | 需要什么 | 流式回答怎样通过 | 代价 |
|---|---|---|---|
| (a) 一个小的网页服务器容器（nginx 或 Caddy），送页面并转发 `/api` | 第二个镜像和第二个应用；写转发配置 | nginx 默认缓冲回答，可用响应头 `X-Accel-Buffering: no` 关掉；它的读超时默认 60 秒，但只算两次读之间，15 秒的注释能让它不断。Caddy 对 `text/event-stream` 会立即转发【厂商】 | 多一个容器（很小）；在 Container Apps 里转发时要设 `Host` 头，否则 404【经验】 |
| (b) FastAPI 自己送页面，一个容器 | 镜像分两步构建（先用 Node 构建页面，再放进 Python 镜像）；FastAPI 有 `app.frontend(...)`，API 路由优先匹配【厂商，[FastAPI 文档](https://fastapi.tiangolo.com/tutorial/frontend/)】。主代理在 2026-12-06 确认，本仓库固定的 FastAPI 0.165.0 有这个方法 | 和今天一样，没有多一跳 | 后端要接受 `/api` 前缀（例如给路由加前缀），这要改代码【推断】；页面和 API 共用一个副本 |
| (c) Azure Static Web Apps 加关联后端 | Standard 计划；路由前缀必须是 `/api` | **每个 API 请求最长 45 秒**【厂商，[页面](https://learn.microsoft.com/en-us/azure/static-web-apps/apis-overview)】，一分钟的回答会被切断 | 不适合；Standard 价格没读到 |
| (d) Container Apps 入口按路径分流 | 在环境上建 `httpRouteConfigs` 资源：`/api` 到后端并用 `prefixRewrite` 去掉前缀，`/` 到前端【厂商，[规则路由](https://learn.microsoft.com/en-us/azure/container-apps/rule-based-routing)，更新于 2026-08-05】 | 页面没说；仍受 240 秒限制【推断】 | 仍是两个应用；示例用的是预览版 API，是否已正式发布不清楚；需要 `httpRouteConfigs/write` 权限 |

**建议：** 第一次部署用 (b)。理由：一个镜像、一个应用，正好对上"一个副本"；流式回答少经过一跳；少一个应用的费用（前端应用每月 0 到 19 美元）。代价是后端要改一处来接受 `/api` 前缀。如果 owner 不想改后端，(d) 是第二选择，后端不用动，但多一个应用，而且这项功能可能还在预览。(c) 不建议。

**不知道的：** (d) 是否已正式发布；`app.frontend` 在这个产品里的具体用法没有试过。

### 5.3 两张表放在哪里

**问题：** users 和 conversations 两张表放进哪个数据库？

| 选项 | 最小规格和价格 | 闲置时 | 改手写 SQL 的工作量 | 网络方式能否以后再改 | 主要代价 |
|---|---|---|---|---|---|
| Azure SQL Database（SQL Server 的云版本，用 T-SQL） | 免费额度：每个数据库每月 10 万 vCore 秒、32 GB 数据、32 GB 备份，"在订阅存续期间"都有；每个订阅最多 10 个【厂商】。付费价格没读到 | 免费数据库空闲 15 分钟后自动暂停，这个时间不能改；下次登录时自动恢复，恢复较慢，厂商说恢复时出错"是可以预期的"，要写重试【厂商】。恢复要多久：没找到 | 较多：没有 `ON CONFLICT`、没有 `LIMIT`、时间类型不同、文本比较默认不分大小写【推断】 | 能，防火墙规则可以改【厂商】 | 第一次请求可能碰上唤醒延迟；SQL 方言差得多 |
| Azure Database for PostgreSQL 灵活服务器（flexible server） | Burstable B1ms（1 vCore、2 GiB）约 12 美元/月，只算计算，存储和备份另算【第三方网站，仅见摘要，2026-07-20 的表，未核实】；新客户免费账户 12 个月内免费 750 小时【厂商，仅见摘要】 | 不会自动暂停；可以手动停机，但停 7 天后会自动启动【厂商】 | 较少：主要是占位符从 `?` 改成 `%s`，`INSERT ... ON CONFLICT` 两边都有【推断】 | **不能**，公网还是私网在创建时就定死【厂商】 | 一直开着要付钱；网络方式只能选一次 |
| 继续用 SQLite，文件放在 Azure Files 上 | 只付文件共享的钱 | 无 | 无 | 不适用 | 不可靠，见下 |

**为什么不建议 SQLite 放在共享上。**

- sqlite.org："如果数据和应用之间隔着网络，你需要的是客户端/服务器数据库"；网络文件系统"可能把写入重排或弄丢"；排他锁"在某些网络文件系统上运行不正确"，导致过损坏【厂商】（[网络使用说明](https://sqlite.org/useovernet.html)）。WAL 模式"在网络文件系统上不能用"，唯一例外是保证只有一个进程访问并用排他锁模式；但页面没有保证这个例外在网络文件系统上成立【厂商】+【推断】（[WAL](https://sqlite.org/wal.html)）。
- 微软支持工程师 2024-05-16 的文章讲的是新修订启动时的锁：旧副本拿着锁，新副本拿不到，起不来；而旧副本要等新副本健康了才会停，形成死循环。文章给的办法有：挂载时加 `nobrl`（关掉文件锁）、生产数据用托管数据库、发布前手动停应用【厂商】（[文章](https://azureossd.github.io/2024/05/16/Preventing-File-Locks-Azure-Container-Apps)）。
- 一位开发者在 Container Apps 上把 SQLite 放在 Azure Files（SMB）上，试了重试、换日志模式、预建数据库，都报 "database is locked"，最后只能放回容器自己的磁盘，重启就丢数据【经验】（[dev.to](https://dev.to/argha_dev/sqlite-on-azure-files-smb-a-debugging-story-with-a-humbling-ending-1p93)）。另有人加了 `nobrl` 也没用，换成 PostgreSQL 后正常【经验，仅见摘要】。
- 唯一可能行得通的配置是：回滚日志模式、`nobrl`、恰好一个副本、发布时先停旧副本再起新副本。这只是推断，没有人说它安全；试验能证明它能跑，但证明不了崩溃后数据完好【推断】。

**换数据库时代码要变的地方**【推断，没有对照产品代码检查】：自增 id 的写法、占位符、"冲突则更新"的写法、时间类型（建议用原生的带时区时间类型）、文本比较的大小写规则（会影响"用户名是否已存在"的判断）、连接池（每个请求开一个文件不再合适）。驱动：PostgreSQL 用 `psycopg[binary]`，自带所需库，不用装系统驱动【厂商】，许可证笔记没读到，记忆中是 LGPL-3.0【推断，未核实】；Azure SQL 用微软的 `mssql-python`，代码是 MIT，附带的二进制文件用微软的许可条款，不需要系统 ODBC 管理器，但 Linux 上要装几个系统包【厂商】。今天后端启动时自动建表；改成数据库服务、以后有多个副本时，两个启动可能同时建表，通常把改表放进发布流程里单独的一步【推断】。改表工具：编号的纯 SQL 文件加一小段自己的脚本，最贴合手写 SQL；`dbmate` 是 MIT、纯 SQL，但没列出 SQL Server；Alembic 是 MIT，但属于 SQLAlchemy 项目【厂商】+【推断】。

**建议：** 用 PostgreSQL 灵活服务器的 Burstable B1ms。理由：手写 SQL 改动最少；没有唤醒延迟；以后要做知识库时，`pgvector` 扩展可以直接装在同一个服务器上。代价：每月约 12 美元（未核实），而且网络方式要在创建时一次选定（见 5.7）。如果试验阶段想零花费，Azure SQL 的免费额度也可以，但要接受唤醒延迟和更多的 SQL 改写；而且试验换一种数据库，到组织里再换回来，等于改两次。组织里实际提供哪种数据库，会影响这个选择，要先问【推断】。

**不知道的：** Azure SQL 唤醒要多久；PostgreSQL 的官方价格；组织里提供哪种数据库。

### 5.4 会话文件放在哪里，挂载用什么身份登录

**问题：** SDK 的会话文件放在哪种存储上，挂载时怎样登录？

厂商给 SDK 的扩展指南说，会话状态"必须放在共享存储上"，它用 Azure Container Instances 加 Azure 文件共享做例子；但那个例子运行的是独立的运行时服务器，而且没提文件锁、SMB 和 NFS 的区别、文件权限【厂商】（[scaling.md](https://raw.githubusercontent.com/github/copilot-sdk/main/docs/setup/scaling.md)）。Container Apps 能长期保存文件的挂载只有 Azure Files；不能挂 Blob 存储，也不能挂 Azure NetApp Files；只支持"经典"文件共享（放在存储账户里的那种）【厂商】（[存储挂载](https://learn.microsoft.com/en-us/azure/container-apps/storage-mounts)）。

| 选项 | 怎样登录 | 要求 | 代价 |
|---|---|---|---|
| SMB 共享，用存储账户密钥 | 存储账户的密钥，作为机密存着 | 默认方式，已正式支持 | 多一个要保管、要轮换的密钥；组织的策略可能禁止用账户密钥【推断】 |
| SMB 共享，用托管身份 | 环境的托管身份（注意是环境的，不是应用的） | **预览功能**；存储账户上要给 "Storage File Data SMB MI Admin" 角色，打开 `SMBOAuth` 设置，允许 Kerberos；分配角色的人要有写角色分配的权限【厂商】 | 预览功能，在所选区域能不能用要试；角色生效要等一会儿 |
| NFS 共享 | 没有用户登录，只靠网络规则 | 环境必须用自定义虚拟网络；子网要开 445 和 2049 端口；**不支持传输加密**，新存储账户默认要求传输加密，必须关掉，否则挂载失败【厂商】 | 必须先有私有网络；不支持 Azure 备份；组织是否接受不加密传输要问 |

两种协议都支持静态加密和快照；SMB 还支持 Azure 备份和软删除【厂商】。在 Linux 上挂 SMB 时，文件属于哪个用户、权限是多少，由挂载参数（`uid`、`gid`、`file_mode`、`dir_mode`）决定，Container Apps 可以传这些参数【厂商】。价格有三种计费模式，新部署推荐"预配置 v2"；具体金额没读到【厂商】。

**建议：** 试验阶段用 SMB 共享，先用存储账户密钥（最简单、已正式支持），并在同一次试验里试一下托管身份方式，因为组织可能禁止账户密钥。NFS 留到有私有网络之后再考虑。

**不知道的：** SDK 大量小追加写在 SMB 上的速度；SDK 自己会不会加文件锁（如果会，`nobrl` 会把锁去掉）；重启时写到一半会不会留下坏掉的最后一行；非 root 用户能不能写。这些资料里都没有，只能试。

### 5.5 用哪个模型服务，试验需要哪种 Azure 订阅

**问题：** 部署后，后端调用哪个模型服务？个人试验需要哪种订阅？

| 选项 | 怎样连 | 代价 |
|---|---|---|
| 继续用 Anthropic 官方 API，带项目自己的密钥 | 和今天一样，SDK 的 `anthropic` 类型，已在本机用真实模型跑通过（见上一份报告） | 后端要能访问外网的 Anthropic 地址；数据离开 Azure。组织可能不接受直接用外部服务【推断】 |
| Microsoft Foundry 上的 Claude（Anthropic 格式地址） | 地址形如 `https://<资源名>.services.ai.azure.com/anthropic`，用 `x-api-key` 头带密钥，或用 Entra 令牌（应用身份需要 "Cognitive Services User" 角色）【厂商】 | **SDK 的 `anthropic` 类型能不能连这个地址，没有文档，也没找到报告**【推断】；要通过 Azure Marketplace 购买；免费账户不支持 |
| Azure OpenAI 或 Foundry 的 OpenAI 接口 | SDK 文档里有现成写法：`openai` 类型，地址以 `/openai/v1/` 结尾；托管身份的例子也是这一种【厂商】 | 换成另一家的模型；推理摘要、流式表现要重新验证；有人报告运行时给不支持推理的模型发了多余参数，返回 400【经验】 |

**Foundry 上的 Claude，读到的事实**【厂商】（[Claude 模型](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models)、[部署与使用](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-claude)、[配额](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-quotas-limits)、[计费](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-billing)）：

- 之前试跑用的 `claude-haiku-5-5` 是"托管在 Azure 上"的版本，已正式发布。
- 价格和 Anthropic 官方相同：Haiku 5.5 每百万 token 输入 0.10 美元、输出 0.50 美元（提示词 10 万 token 以内）。账单以 "Claude 消耗单位" 开出，每单位 0.01 美元，"只是计费格式变了，价格没变"。选"美国数据区"部署类型，价格是 1.1 倍。
- **不支持的订阅：** 没有有效按需付费方式的订阅，例如学生、免费试用、只靠创业额度的账户；只用额度的赞助订阅；云解决方案提供商（CSP）订阅。免费试用的默认配额是每分钟 0 次请求。
- 按需付费订阅的默认配额：Haiku 5.5 每分钟 40 次请求、4 万个未缓存输入 token、8 千个输出 token。企业协议订阅是每分钟 1 万次请求。提高配额要填申请表，"不保证批准"。这个产品每轮都把整段对话重发，一段 1 万 token 的对话一次就用掉每分钟输入额度的四分之一，几个人同时用可能被限流（429）【推断】。
- 如果订阅设置了"零数据保留"，部分模型会返回 400 错误。
- Foundry 上的 Claude 部署时没有内置的内容过滤。

**SDK 和托管身份。** 仓库里的 `azure-managed-identity.md` 现在公开了：SDK 可以接一个回调函数，向 Azure 身份库要令牌，用托管身份登录。但例子只有 OpenAI 接口一种。README 说 BYOK 只支持密钥，已经过时【厂商】（[文档](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/azure-managed-identity.md)）。

**试验用哪种订阅。**

| 选项 | 代价 |
|---|---|
| 免费账户（200 美元额度，30 天） | 云端构建镜像（ACR Tasks）目前被暂停【厂商】；Foundry 上的 Claude 用不了；额度用完或 30 天后不转按需付费，服务就停 |
| 按需付费（可以由免费账户升级） | 超出免费额度的部分要付钱；云端构建和 Foundry 都能用。有人报告升级后 ACR Tasks 的报错消失【经验，仅见摘要】 |

**建议：** 试验分两步。第一步继续用 Anthropic 官方 API，先让产品在 Azure 上跑起来，这样不依赖 Foundry 能不能接上。第二步单独试 Foundry 上的 Claude，因为组织里的副本更可能用 Azure 里的模型服务【推断】。订阅方面，建议一开始就用按需付费（或者先开免费账户，在需要云端构建或 Foundry 时升级），并同时设好预算提醒。

**不知道的：** SDK 的 `anthropic` 类型能不能连 Foundry 地址，用密钥能不能、用托管身份能不能；Foundry 上的 Claude 会不会像官方 API 那样先发推理摘要；Claude 在哪些区域可用（列表那一页没打开）；运行时遇到 429 时怎么处理。

### 5.6 机密放在哪里

**问题：** 模型密钥、令牌签名密钥、数据库密码（以及可能的存储账户密钥）放在哪里？

| 选项 | 应用怎样读 | 怎样更换 | 代价 |
|---|---|---|---|
| Container Apps 自己的机密列表 | 环境变量指向机密，产品不用改代码 | 改值不会生成新修订，也不会自动生效，要重启修订或发布新修订【厂商】 | 有 `listSecrets` 权限的人（例如 Container Apps Contributor）都能读到明文；微软说生产环境不要把机密值直接写在这里【厂商】 |
| Key Vault 加引用 | 应用用托管身份（需要 "Key Vault Secrets User" 角色）读 Key Vault，平台把值放进环境变量，产品同样不用改代码 | 不指定版本时，30 分钟内取到新值并自动重启修订【厂商】 | 多一个资源和两个角色分配；必须用用户分配的身份（系统分配的身份在应用建好前还不存在）【厂商】 |

价格：Key Vault Standard 每 1 万次操作 0.03 美元（East US），几个机密每月不到 1 美元【厂商，价格接口】+【推断】。这个价格研究员 2 在官方价格页上没读到，研究员 1 从 Azure 价格接口读到，本报告采用后者。

托管身份能免掉的密码：拉镜像、读 Key Vault、登录 Azure SQL 或 PostgreSQL（数据库里要为这个身份建用户；PostgreSQL 的令牌只有 5 到 60 分钟有效，连接池要会续期）、SMB 挂载（预览）【厂商】。免不掉的：模型密钥（除非 Foundry 加托管身份能跑通）、产品自己的令牌签名密钥、单点登录时 Entra 应用注册的客户端密钥【推断】。

**建议：** 试验可以先用 Container Apps 自己的机密列表，少一步。组织里的副本用 Key Vault 加用户分配的托管身份，一个身份同时负责拉镜像、读机密和（以后）登录数据库。无论哪种，都要把 `POC_TOKEN_SECRET_KEY` 设成固定值。

**不知道的：** Key Vault 走专用终结点时，Container Apps 的引用能不能用（没打开那一页）。

### 5.7 公网还是私有网络

**问题：** 应用、数据库、存储放在公网上，还是放进自己的虚拟网络？

**先说清楚：这个选择建好以后就改不了。** Container Apps 环境创建后"不能改网络类型"；PostgreSQL 灵活服务器的网络方式"创建后不能改"【厂商】（[网络](https://learn.microsoft.com/en-us/azure/container-apps/networking)，更新于 2026-08-31；[PostgreSQL 快速入门](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/quickstart-create-server)）。想改，只能新建一套再搬过去【推断】。Azure SQL 的防火墙规则以后可以改【厂商】。

| 选项 | 是什么 | 费用 | 代价 |
|---|---|---|---|
| 公网，加 IP 限制 | 默认网络，入口公开；可以只允许某些 IP 地址；数据库开"允许 Azure 服务访问" | 不另加钱 | "允许 Azure 服务访问"连其他客户订阅里的服务也放进来，所以登录要够强【厂商】；手机和会变的 IP 会被挡住 |
| 自定义虚拟网络，入口仍对外 | 环境放进自己的子网（"工作负载配置文件"类型的环境最小 /27）；以后可以关掉公网访问 | 网络本身便宜；专用终结点按小时收费 | 要向网络团队要地址段；NFS 挂载、出站固定 IP（NAT 网关）都需要它 |
| 完全私有：内部入口加专用终结点 | 没有公网地址；数据库、存储、Key Vault（以及镜像仓库、Foundry）都走专用终结点 | 每个专用终结点按小时收费加按流量收费，金额没读到，记忆中约每月 7 美元一个【推断，旧，未核实】；Container Apps 环境本身的专用终结点有单独的计费项，每小时 0.10 美元【厂商，价格接口】；镜像仓库要用 Premium 层（约 50 美元/月）才有专用终结点【厂商，仅见摘要】 | 每个终结点要配私有 DNS 区域；出站要开放模型地址、登录地址等；开发者要通过 VPN 或跳板机进来部署；微软一个示例的私有版本不能直接用 GitHub Actions 部署【厂商】 |

组织通常的要求：微软的云采用框架（Cloud Adoption Framework）把订阅分成 "Corp"（内部工作负载，不直接暴露到互联网）和 "Online"（面向公众）两类，网络中心（hub）里放共享的防火墙和私有 DNS 区域【厂商】。允许的区域、必须打的标签、禁止公网访问，通常是 Azure Policy 的规则【推断，策略列表没读到需要的部分】。组织里的副本很可能落在一个别人管的虚拟网络里，要申请子网、私有 DNS 记录和出站通道【推断】。

**建议：** 个人试验用公网加 IP 限制，整套放在一个资源组里，试完就删。组织里的副本：在建任何东西之前，先问清楚网络规则，然后一次性按目标形态（大概率是自定义虚拟网络）创建环境和数据库。

**不知道的：** 组织里具体的策略名称和要求；专用终结点的实际价格。

### 5.8 镜像怎样构建

**问题：** `linux/amd64` 的镜像在哪里构建？

厂商自己的 Dockerfile 用 `debian:bookworm-slim`；运行时包必须和操作系统、CPU、C 库匹配，不匹配就启动失败【厂商】（[in-process-runtime.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/in-process-runtime.md)、[backend-services.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/backend-services.md)）。所以：用基于 Debian 的 Python slim 镜像，不要用 Alpine；在构建镜像时就把运行时下载进去，运行时就不用联网下载；构建要能访问 GitHub 的发布文件和 PyPI、npm【推断】。镜像大概 0.5 到 1 GB【推断】。

| 选项 | 需要什么 | 代价 |
|---|---|---|
| 在 owner 的 Mac 上为 amd64 构建 | 本机装一个容器工具：Docker Desktop（个人、或员工少于 250 人且年收入低于 1000 万美元的公司免费，更大的组织要付费【厂商】），或 Rancher Desktop、Podman、Colima（许可证仅见摘要） | 在 Apple 芯片上模拟 amd64，构建慢【推断】；组织电脑上要审批软件 |
| 在云端构建（ACR Tasks，Container Apps 的一键部署也会用云端构建） | 不需要本机容器工具，默认就构建 amd64【厂商】 | **免费额度账户上暂停**【厂商】；按 vCPU 秒收费（0.0001 美元）；有一条回答说需要 Standard 或 Premium 层【经验，仅见摘要，未核实】 |
| 在 GitHub Actions 里构建并推送 | GitHub 的 amd64 运行机；一个"联合凭据"（federated credential，让 GitHub 不存密码就能登录 Azure）和相应角色 | 能避开本机工具和免费额度的暂停【推断，没核实】；把"不久之后"的自动部署所需的申请提前了；本仓库是公开的，厂商建议用带审批的环境机密【厂商】 |

镜像仓库：建议 Azure Container Registry Basic 层，约 5 美元/月（每天 0.1666 美元）【厂商，价格接口】；用托管身份加 `AcrPull` 角色拉镜像。也可以用 GitHub Container Registry，但 Container Apps 要存一个令牌；而且在运行时许可证弄清楚之前，**不要把含运行时的镜像放在公开的地方**【推断】。镜像标签用提交号，不用 `latest`【厂商】。

**建议：** 如果 owner 接受主代理之前的建议，先在自己电脑上跑容器，那么本机反正要装容器工具，就在 Mac 上为 amd64 构建。否则用云端构建（订阅须为按需付费）。GitHub Actions 留到"不久之后"做自动部署时再上。

**不知道的：** 云端构建在免费额度账户上能不能用；GitHub Actions 推送到 ACR 需要 `AcrPush` 还是 Contributor 就够。

### 5.9 发布时两个副本同时运行：对产品意味着什么

**问题：** 新版本上线时，新旧副本会重叠一段时间。怎么应对？

读到的事实【厂商】（[伸缩](https://learn.microsoft.com/en-us/azure/container-apps/scale-app)、[修订](https://learn.microsoft.com/en-us/azure/container-apps/revisions)）：

- 默认是"单修订模式"：新修订启动、通过健康检查之后，流量才从旧版本切过去，旧修订随后自动下线。"新修订准备好之前，现有修订不会停。"
- "副本数量是目标值，不是保证。"平台升级或维护时，可能暂时看到比预期更多的副本。
- 关机时容器先收到停止信号，30 秒内不退出就被强制终止【厂商，仅见摘要】。
- 没有找到"先停旧、再起新"的选项；也没有找到"最多副本设为 1"能否阻止发布时的重叠【推断：未找到】。App Service 也一样，新容器能响应前，旧容器继续服务【厂商】。

对这个产品的影响【推断，依据 `docs/architecture.md`】：

- 令牌签名密钥：不固定的话，两个副本各用各的，一个副本发的令牌另一个不认。必须设 `POC_TOKEN_SECRET_KEY`。
- "哪些对话正在回答"记在内存里：两个副本各记各的。流量同一时刻只去一个副本，但旧副本可能还在把一条回答流完。
- 会话文件：两个副本挂的是同一个共享。旧副本还开着某段对话，新副本又从同一批文件恢复它，会怎样不知道。
- SQLite：这就是微软支持文章说的"锁死循环"。换成数据库服务后，这一条就没了。
- 正在流的回答在切换时可能被切断；页面已经能处理"流既没有 end 也没有 error 就结束了"的情况（结尾 3）。

| 选项 | 怎样做 | 代价 |
|---|---|---|
| 接受重叠（默认的单修订模式） | 固定令牌密钥，表放进数据库服务 | 最省事；一个用户、偶尔发布时风险很小；同一段对话在切换瞬间被两个副本同时写，后果不明 |
| 多修订模式，先停旧再启新 | 由人决定何时停用旧修订【厂商】 | 每次发布有一段短暂停机；多一个手动步骤 |
| 发布前手动停掉应用 | 微软支持文章给的办法之一【厂商】 | 停机时间更长 |

**建议：** 第一次部署接受重叠，前提是固定令牌密钥、两张表已经进数据库服务。在试验里看系统日志，确认重叠持续多久、两个副本是否都挂了共享；如果出问题，再换成"先停旧再启新"。

### 5.10 SDK 运行时放在后端进程里，还是单独的运行时服务器；版本固定

这是一个要知道的点，不是第一次部署要做的选择。

- 厂商的"选择部署方式"一页说：多人使用的托管网页应用，"用独立的运行时服务器，不要用进程内托管，因为进程内没有隔离"【厂商】（[choosing-a-setup-path.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/choosing-a-setup-path.md)）。本产品用的是进程内。对一个副本的试验来说，这是风险，不是障碍【推断】。
- 独立服务器没有官方镜像；监听外部地址时要设连接令牌；会话文件夹必须放持久存储【厂商】。
- 关于容器里跑运行时，厂商只给了一个 Dockerfile（Debian slim、root 用户、独立服务器模式），并说"在你部署的每种操作系统和架构上测试"。关于非 root 用户、哪些文件夹要可写、内存、健康检查，厂商什么都没说【厂商】。运行时默认把自己的状态放在 `~/.copilot` 下，所以运行用户的主目录要可写【推断】。产品的 `GET /health` 不碰运行时，运行时死了它也照样回答【推断】。
- 相关报告：.NET SDK 1.0.6 在 Kubernetes 的 Linux 容器里用进程内方式时，创建会话卡住，换成子进程就好了【经验】（[#1958](https://github.com/microsoft/copilot-sdk/issues/1958)）；AKS 上运行时自己的 SQLite 会话库报 "database is locked"，关掉会话库后解决【经验】（[#1814](https://github.com/microsoft/copilot-sdk/issues/1814)）。
- 内存：一个人测到，恢复一个大会话要多占约 3 倍于其 `events.jsonl` 大小的内存【实测，一人】（[#2889](https://github.com/microsoft/copilot-sdk/issues/2889)）。空闲运行时的内存，厂商没有给数字。
- 版本：产品固定在 2.0.1（2026-11-18）。PyPI 上最新是 2.0.8（2026-12-04），已经落后 7 个补丁版本。2.0.9 预览版改了 Python 构造函数的参数顺序，2.0.7 删了一个实验性方法，2.0.8 改了 Linux 沙箱规则【厂商，摘要工具的解读】。CHANGELOG 文件停在 v1.0.14，读不到 2.0.2 到 2.0.8 的变更。换版本重建镜像前必须测试【推断】。

### 5.11 单点登录（不久之后）：两种做法，各要申请什么

**问题：** 用组织的 Microsoft Entra ID 登录，替代现在的用户名加密码，用哪种做法？

| 做法 | 是什么 | 代价 |
|---|---|---|
| 平台自带的认证（"Easy Auth"） | 每个副本旁边多一个辅助容器，挡在应用前面处理登录，再把用户身份放进请求头传给后端；应用不用写登录代码【厂商】 | 默认租户里任何用户都能登录，要另外限制；未登录的 fetch 调用可能收到跳转而不是 401；页面自己的路由可能截走 `/.auth/login/` 路径【厂商】；产品的用户表要改成"第一次见到就建一行"【推断】；和长时间流式 POST 一起用有没有问题，没找到报告 |
| 应用自己检查 Entra 令牌 | React 里用一个登录库拿令牌，FastAPI 校验令牌的签发方、受众和签名，再对到用户表【推断，相关页面没打开】 | 要写代码、引入新库；保留产品自己的用户表和令牌流程 |

两种都要申请：

- 一个**应用注册**：需要 `Application.ReadWrite.All` 权限，页面让至少以 Cloud Application Administrator 身份操作【厂商】（[页面](https://learn.microsoft.com/en-us/entra/identity-platform/howto-create-service-principal-portal)，页面日期 2026-12-05）。普通用户能不能自己注册应用，是租户的设置，组织里常被关掉【推断】。
- 每个环境一个**回调地址**（redirect address）：默认域名、自定义域名、测试环境各一个。Easy Auth 的回调地址以 `/.auth/login/aad/callback` 结尾【厂商】。
- 一个**客户端密钥或证书**，有到期日，要有人跟踪【厂商】。
- **管理员同意**（admin consent）：只做基本登录时通常不需要；要额外权限时需要【推断】。
- 可选：指定哪些用户或用户组可以登录【厂商】。

**建议：** 现在不选。第一次部署之后，用试验结果（长流式 POST 能不能和 Easy Auth 一起工作）再决定。应用注册的申请可以提前提，因为两种做法都需要它。

## 6. 需要什么：两份清单

### 6.1 清单 A：个人订阅里的试验

按顺序列出。费用是小规格下的粗估。

| 顺序 | 要有或要做的事 | 粗估费用 |
|---|---|---|
| 1 | 开一个 Azure 账户（电话、非预付银行卡、Microsoft 或 GitHub 账户）。决定用免费账户还是按需付费；要用云端构建或 Foundry，就要按需付费（5.5） | 账户本身 0 |
| 2 | 设预算和提醒邮件。新订阅最多要等 48 小时才能设 | 0 |
| 3 | 在电脑上装 Azure CLI 和它的 Container Apps 扩展；需要的话再装一个容器工具（5.8） | 0；Docker Desktop 对个人免费 |
| 4 | 选一个区域，建一个资源组，试验用的所有东西都放进去 | 0 |
| 5 | 注册资源提供程序：`Microsoft.App`、`Microsoft.OperationalInsights`、`Microsoft.Insights`、`Microsoft.ContainerRegistry`，以及用到的其他服务各自的提供程序 | 0 |
| 6 | 建镜像仓库：Azure Container Registry Basic | 约 5 美元/月 |
| 7 | 建 Container Apps 环境（默认网络），同时建 Log Analytics 工作区 | 环境 0；日志每月前 5 GB 免费，之后 2.30 美元/GB |
| 8 | 建一个用户分配的托管身份，给它镜像仓库上的 `AcrPull` 角色 | 0 |
| 9 | 建存储账户和一个经典文件共享，放会话文件；先用 SMB 加账户密钥 | 价格没读到 |
| 10 | 建数据库：PostgreSQL B1ms，或 Azure SQL 免费额度；选公网方式，开防火墙给 Azure 服务 | 约 12 美元/月（未核实），或 0 |
| 11 | 准备机密：模型密钥、固定的 `POC_TOKEN_SECRET_KEY`、数据库密码；放进应用的机密列表，或放进 Key Vault | Key Vault 每月不到 1 美元 |
| 12 | 产品要改的地方（属于以后的计划，不在本报告内）：表搬到数据库服务；页面的送法（5.2）；Dockerfile（Debian slim、amd64、构建时下载运行时、附上运行时许可证） | 0 |
| 13 | 构建 `linux/amd64` 镜像，推到仓库，标签用提交号 | 云端构建按秒计费，很少 |
| 14 | 建后端容器应用：最少和最多副本都是 1，0.5 vCPU、1 GiB，挂上文件共享，接上机密；可选加 IP 限制 | 约 10 到 33 美元/月 |
| 15 | 用模型服务发一条消息做冒烟测试（厂商建议"至少开一个会话、完成一轮模型对话"），然后做第 9 节的试验 | 模型按 token 计费；Haiku 5.5 每百万输入 0.10 美元、输出 0.50 美元 |
| 16 | 第一周每天看一次费用分析 | 0 |
| 17 | 试完删除整个资源组 | 删除后停止计费 |

### 6.2 清单 B：在组织里部署通常要申请的东西

三份笔记的申请表合并成这一张，去掉了重复。"审批"一列是组织里通常的做法，大部分是笔记的【推断】；有来源的写在第 12 节的来源里或前面各节。费用是小规格的粗估，"未读到"表示官方价格没能读出。

**第一次部署**

| 项目 | 是什么 | 本产品为什么需要 | 何时 | 粗估费用 | 通常要谁批准、要什么权限 |
|---|---|---|---|---|---|
| 订阅（Azure subscription），带按需付费方式 | 计费和权限的单位 | 所有资源都在里面；Foundry 上的 Claude 要求有效的按需付费方式 | 第一次部署 | 本身 0 | 平台团队发放；可能要成本中心审批 |
| 资源组（resource group） | 装本产品所有资源的文件夹 | 一起管理、一起删除 | 第一次部署 | 0 | 订阅上的 Contributor，或团队专用的资源组 |
| 允许的区域（region） | 资源运行的地点 | 组织常限定区域；Container Apps、数据库、Claude 模型都要在该区域可用 | 第一次部署 | 0 | Azure Policy 的允许区域列表 |
| 组织的策略规则（Azure Policy）：必须打的标签、禁止公网访问等 | 组织对所有资源设的规则 | 建第一个资源时就会生效 | 第一次部署 | 0 | 治理团队；不合规时要豁免 |
| 注册资源提供程序（resource provider） | 在订阅里启用某类资源：`Microsoft.App`、`Microsoft.OperationalInsights`、`Microsoft.Insights`、`Microsoft.ContainerRegistry`，以及数据库、存储、Key Vault 的提供程序 | 没注册就建不了 | 第一次部署 | 0 | 需要注册权限（Contributor、Owner 有）；常由平台团队一次做好 |
| 自己的 Azure 角色 | 资源组上的 Contributor | 建和改资源 | 第一次部署 | 0 | 订阅管理员 |
| 分配角色的权限，或有人代为分配 | Owner、User Access Administrator 或 Role Based Access Control Administrator | `AcrPull`、Key Vault Secrets User 等都是角色分配，**Contributor 做不了** | 第一次部署 | 0 | 订阅或资源组的 Owner |
| CPU 核配额（quota） | 环境里能用多少核 | 新的或受管的订阅默认值可能很低 | 第一次部署 | 0 | 可能要向 Azure 支持申请 |
| Container Apps 环境（Container Apps environment） | 装应用的边界，共用网络和日志 | 放后端（和可能的前端） | 第一次部署 | 不开专用终结点时 0 | Contributor；**网络类型创建后不能改**，策略可能要求虚拟网络 |
| 后端容器应用（container app），最少和最多副本都是 1 | 运行中的后端 | 产品本身 | 第一次部署 | 0.5 vCPU、1 GiB 约 10 到 33 美元/月 | Contributor |
| 前端容器应用（只在 5.2 选 a 或 d 时） | 送页面的应用 | 送构建好的页面 | 第一次部署 | 0 到 19 美元/月 | Contributor；按路径分流要 `httpRouteConfigs/write` |
| 镜像仓库（Azure Container Registry） | 私有的镜像存放处 | 托管服务从这里拉镜像 | 第一次部署 | Basic 约 5 美元/月；策略若要求 Premium 和专用终结点，约 50 美元/月 | Contributor；策略可能禁止"管理员用户"（共享的用户名密码） |
| Log Analytics 工作区（Log Analytics workspace） | 存日志 | 默认日志去向 | 第一次部署 | 每月前 5 GB 免费，之后 2.30 美元/GB | Contributor；组织可能要求用共享的工作区 |
| 用户分配的托管身份（user-assigned managed identity） | 应用的身份，不用密码 | 拉镜像、读机密、以后登录数据库 | 第一次部署 | 0 | 建身份的权限 |
| `AcrPull` 角色分配 | 让身份能拉镜像 | 从私有仓库启动应用 | 第一次部署 | 0 | 有角色分配权限的人；仓库要允许 ARM 受众令牌 |
| 数据库服务：PostgreSQL 灵活服务器（或 Azure SQL Database） | 托管的数据库 | 两张表的新家 | 第一次部署 | PostgreSQL B1ms 约 12 美元/月（未核实）；Azure SQL 有免费额度 | 建数据库的权限；数据库管理员账户；**PostgreSQL 的网络方式创建后不能改** |
| 数据库的网络放行 | 防火墙规则或"允许 Azure 服务访问"（公网方式），或专用终结点（私网方式） | 应用要连得上数据库 | 第一次部署 | 公网方式 0 | 网络或安全团队；微软提醒"允许 Azure 服务访问"范围很宽 |
| 应用用的数据库登录 | 应用连数据库用的账户和密码 | 第一次部署先用密码，免密登录在"不久之后" | 第一次部署 | 0 | 数据库管理员【推断】 |
| 存储账户（storage account）和经典文件共享（Azure Files） | 放会话文件的共享文件夹 | 会话文件必须熬过容器重启 | 第一次部署 | 未读到 | 建存储账户的权限；策略可能限制公网访问、账户密钥、TLS |
| 文件共享的登录方式 | 存储账户密钥，或环境的托管身份（预览） | 挂载共享 | 第一次部署 | 0 | 策略可能禁止账户密钥；托管身份方式要 "Storage File Data SMB MI Admin" 角色和 `SMBOAuth` 设置 |
| Key Vault | 放机密的保险箱 | 模型密钥、令牌签名密钥、数据库密码 | 第一次部署（个人试验可推迟） | 每 1 万次操作 0.03 美元，每月不到 1 美元 | 建资源的权限；策略可能要求关闭公网访问、开清除保护 |
| Key Vault Secrets User 角色分配 | 让身份能读机密 | Key Vault 引用 | 第一次部署 | 0 | 有角色分配权限的人 |
| 机密本身：模型密钥、固定的 `POC_TOKEN_SECRET_KEY`、数据库密码 | 三个要保密的值 | 签名密钥必须固定，否则重启和发布会把所有人登出 | 第一次部署 | 0 | 规定谁能读这些值 |
| 模型服务的选择 | Anthropic 官方 API，或 Microsoft Foundry | 每条消息都要调用 | 第一次部署 | 按 token 计费 | 组织是否允许把对话发给外部服务【推断】 |
| Microsoft Foundry 资源和项目（若用 Foundry） | 存放模型部署的 Azure 账户 | Claude 部署所在处 | 第一次部署 | 资源本身价格未读到 | 资源组上的 Contributor 或 Owner；所选区域要支持 |
| Azure Marketplace 上 Claude 产品的订购（若用 Foundry） | 通过 Azure 购买 Anthropic 的产品 | Foundry 上的 Claude 只能这样买 | 第一次部署 | 与 Anthropic 官方同价 | **常被限制**：需要购买 Marketplace 产品的权限，可能等很久 |
| 模型部署，例如 `claude-haiku-5-5`（若用 Foundry） | 应用调用的一个具名模型实例 | 应用里的模型名就是部署名 | 第一次部署 | 按用量；"美国数据区"类型 1.1 倍 | 同 Foundry 资源 |
| 模型配额（若用 Foundry） | 每分钟允许多少请求和 token | 默认：按需付费订阅每分钟 40 次请求 | 第一次部署 | 0 | 提额要申请，不保证批准；企业协议订阅起点高很多 |
| 订阅的数据保留设置（若用 Foundry） | 是否设了"零数据保留" | 设了的话，部分模型返回 400 | 第一次部署 | 0 | 要先查清；只有 Anthropic 能改 |
| 模型的访问方式（若用 Foundry） | 密钥，或应用身份上的 "Cognitive Services User" 角色 | 后端调用模型 | 第一次部署 | 0 | 组织可能禁止密钥；SDK 用 Entra 连 Claude 未经验证 |
| 运行时的出站访问 | 后端能访问模型服务地址（Anthropic 或 `*.services.ai.azure.com`） | 每条消息都要调用 | 第一次部署 | 0 | 受限网络里要开出站规则或建专用终结点 |
| 构建时的出站访问 | 构建镜像时能访问 GitHub 发布文件、PyPI、npm | 镜像里要放对应 CPU 的运行时和依赖包 | 第一次部署 | 0 | 防火墙放行，或用镜像源（运行时可用 `COPILOT_CLI_DOWNLOAD_BASE_URL` 改下载地址） |
| 开发者电脑上的工具 | Azure CLI 加 Container Apps 扩展；可选一个容器工具 | 部署、看日志、构建镜像 | 第一次部署 | 0；Docker Desktop 在大组织里按人收费 | 软件安装审批；Docker Desktop 许可证；电脑能访问 Azure 管理地址、镜像仓库和 GitHub；`az login` 的登录方式 |
| 构建 `linux/amd64` 镜像的途径 | 本机工具、云端构建（ACR Tasks）或 GitHub Actions | Azure 只收 amd64 镜像 | 第一次部署 | 很少 | 见上一行和"不久之后"的联合凭据 |
| 运行时许可证的法律审查 | 让组织的法务读 "GitHub Copilot CLI License" | 镜像里要放未修改的运行时；在云上和组织里怎样适用，许可证没写 | 第一次部署 | 0 | 法务 |
| IP 限制（可选） | 入口只允许某些地址 | 部署初期限制访问 | 第一次部署 | 0 | 通常不需要审批 |
| 预算和提醒（budget） | 花费超线时发邮件 | 防止意外账单；模型费用尤其要看 | 第一次部署 | 0 | 订阅上的 Owner 或 Contributor；新订阅最多等 48 小时 |

**不久之后**

| 项目 | 是什么 | 本产品为什么需要 | 何时 | 粗估费用 | 通常要谁批准、要什么权限 |
|---|---|---|---|---|---|
| 自定义域名、DNS 记录、免费托管证书 | 组织自己的网址加 HTTPS | 替代默认域名 | 不久之后 | 证书 0 | DNS 管理员；CNAME 或 A 记录加 `asuid` TXT 记录；证书策略 |
| GitHub 到 Azure 的联合凭据（federated credential） | 应用注册或用户分配托管身份上的一条信任，GitHub 不存密码 | 自动部署 | 不久之后 | 0 | 用应用注册要 Entra 角色；用托管身份只要 Azure 权限；资源组上的 Contributor；推送镜像大概要 `AcrPush`（未核实） |
| GitHub 环境和三个 id（客户端、租户、订阅） | 工作流读这几个值登录 Azure | 自动部署；公开仓库要用带审批的环境 | 不久之后 | 0 | 仓库管理员 |
| 第二套环境（测试） | 第二个资源组或第二个订阅 | 先测再上线 | 不久之后 | 应用费用再来一份，可缩到零 | 第二个资源组；组织可能要求单独的订阅 |
| Entra 应用注册（app registration） | 网页应用在租户里的登录身份 | 单点登录 | 不久之后 | 0 | Cloud Application Administrator 或类似角色；普通用户常不能自己注册 |
| 回调地址（redirect address） | 登录后 Entra 把用户送回的地址，每个环境一个 | 单点登录 | 不久之后 | 0 | 同上 |
| 客户端密钥或证书 | 应用向 Entra 证明自己的凭据 | Easy Auth 或服务端登录流程 | 不久之后 | 0 | 同上；要跟踪到期日 |
| 管理员同意（admin consent） | 管理员对额外权限的同意 | 只在需要超出基本登录的权限时 | 不久之后（可能不需要） | 0 | 租户管理员 |
| 限定可登录的用户或组 | 不让租户里所有人都能登录 | 默认所有人都能 | 不久之后 | 0 | 应用注册的管理者 |
| 数据库里为托管身份建用户 | 免密码登录数据库 | 去掉数据库密码 | 不久之后 | 0 | 数据库的 Entra 管理员；Azure SQL 某些做法要 Privileged Role Administrator 授 Graph 权限 |
| 虚拟网络和专用子网 | 一段私有网络；工作负载配置文件环境最小 /27 | 私有网络、NFS、专用终结点 | 不久之后，**但要在第一次部署时就定** | 网络本身便宜 | 网络团队分配地址段，网络常由他们管 |
| 网络安全组规则 | 子网上的防火墙规则，文件共享要 445 和 2049 端口 | 自定义网络里挂载共享 | 不久之后 | 0 | 网络团队 |
| 专用终结点（private endpoint） | 数据库、存储、Key Vault、镜像仓库、Foundry、环境本身各一个私有地址 | "不要公网地址"的规则 | 不久之后 | 每个按小时加按流量，金额未读到；环境的专用终结点每小时 0.10 美元 | 网络团队；DNS 变更 |
| 私有 DNS 区域 | 让服务名解析到私有地址 | 专用终结点必须配 | 不久之后 | 小，未读到 | DNS 管理员 |
| NAT 网关或 Azure Firewall 加路由 | 固定或受控的出站通道 | 出站白名单、给模型服务一个固定出口地址 | 不久之后或以后 | 未读到 | 网络和安全团队 |
| 出站白名单 | 模型服务地址、`login.microsoftonline.com`、镜像仓库、Key Vault 服务标记、`azurecontainerapps.dev`（门户看日志用） | 应用和运维都要用 | 不久之后 | 0 | 防火墙团队 |
| 前置网关：Application Gateway 加 Web 应用防火墙 | 过滤和转发流量的前门 | 微软生产参考架构里有 | 不久之后（私有网络时） | 未读到 | 网络团队；它默认缓冲回答，要在网关上关掉【经验，仅见摘要】；聊天内容会让防火墙误判并返回 403【厂商】 |

**以后**

| 项目 | 是什么 | 本产品为什么需要 | 何时 | 粗估费用 | 通常要谁批准、要什么权限 |
|---|---|---|---|---|---|
| 高级入口加专用工作负载配置文件 | 空闲超时可放宽到最长 30 分钟的入口 | 只在 240 秒确实挡住回答、保活又解决不了时 | 以后，只在需要时 | 至少两台 D4 以上节点，远高于其余部分 | 专用核的配额 |
| 多个副本 | 后端的多份拷贝 | 扩容 | 以后 | 应用费用成倍增加 | 产品要先改：令牌密钥、内存里的状态、存储 |
| Application Insights | 收集请求、错误和调用链 | 更细的监控 | 以后 | 与 Log Analytics 同价（未读到） | Contributor |
| 提高模型配额 | 更多请求和 token | 更多用户 | 以后 | 0 | 申请表，不保证批准 |
| Azure AI Search（现名 Foundry IQ） | 文档搜索服务 | 知识源（可能） | 以后 | 未读到；有免费层，但闲置可能被删 | 建资源权限；私网策略 |
| PostgreSQL 的 `pgvector` 扩展 | 数据库里的向量搜索 | 知识源（可能） | 以后 | 不另收费 | 服务器管理员把它加进允许列表 |
| Blob 存储容器 | 放原始文档 | 知识源的文档 | 以后 | 未读到 | 同存储账户；身份要 Storage Blob Data Reader |
| API Management 加 Azure Managed Redis | 模型调用的网关，可做语义缓存 | 回答缓存（可能） | 以后 | 未读到 | 网络和平台团队【厂商，仅见摘要】 |
| GitHub 登录（OAuth App 或 GitHub App） | 每个用户用自己的 Copilot 订阅 | 只在改走 Copilot 订阅路线时；用模型密钥不需要 | 以后，也可能永远不需要 | 每个用户付 Copilot 订阅 | GitHub 组织所有者可能要批准 |

### 6.3 哪些要最早申请

这些项目要么等得久，要么建了就改不了：

1. **网络形态。** Container Apps 环境的网络类型和 PostgreSQL 的网络方式都只能在创建时选。要先问网络团队：用不用虚拟网络、子网和地址段、出站怎么走、DNS 谁管。
2. **订阅类型和 Marketplace 购买权。** 如果用 Foundry 上的 Claude：订阅要有按需付费方式，要能买 Marketplace 产品，还要查数据保留设置。Marketplace 购买在组织里常被限制，可能等很久。
3. **分配角色的权限。** Contributor 不能分配角色。拉镜像、读机密、挂共享都要角色分配，要么申请到这个权限，要么约好谁来代做。
4. **Entra 里的应用注册。** 这和 Azure 角色是两条申请路径。单点登录要用；用应用注册做 GitHub 自动部署也要用。
5. **允许的区域。** 要确认该区域同时有 Container Apps、所选数据库和 Claude 模型。
6. **模型配额。** 默认每分钟 40 次请求；提额要申请，不保证批准。
7. **运行时许可证的法律审查。** 许可证没写在云上、在组织里怎样适用。
8. **开发者电脑上的软件。** Azure CLI 和容器工具的安装审批，以及 Docker Desktop 的付费许可。
9. **出站放行。** 构建时要访问 GitHub 发布文件和包仓库，运行时要访问模型服务。

## 7. 费用

### 7.1 试验的月费粗估（最小规格，East US）

主要依据研究员 1 第 10 节的表；研究员 1 在另一处写的是 15 到 50 美元，本报告以第 10 节的表（15 到 60 美元）为准。这个范围很粗：一个活跃副本的价钱是空闲副本的三倍，而一个月里有多少时间在流回答，没法预知【推断】。

| 部分 | 粗估 | 证据 |
|---|---|---|
| 后端应用，0.5 vCPU、1 GiB，最少和最多副本都是 1 | 10 到 33 美元 | 【推断】，按【厂商】价格接口算 |
| 前端应用，0.25 vCPU、0.5 GiB，可缩到零（5.2 选 b 时没有这一项） | 0 到 19 美元（空闲底价约 6 美元） | 同上 |
| 镜像仓库 Basic | 约 5 美元 | 【厂商】价格接口 |
| 日志，少量 | 0（每月前 5 GB 免费） | 【厂商】价格接口；"按月"是【推断】 |
| Key Vault | 不到 1 美元 | 【推断】，按【厂商】价格 |
| **托管、仓库、日志、Key Vault 合计** | **约 15 到 60 美元** | 【推断】 |
| 数据库 | PostgreSQL B1ms 约 12 美元（未核实，存储备份另算）；Azure SQL 免费额度 0 | 【第三方，仅见摘要】；【厂商】 |
| 文件共享 | 未读到 | — |
| 模型 | 按 token；Haiku 5.5 每百万输入 0.10 美元、输出 0.50 美元 | 【厂商】 |

免费额度（每月 18 万 vCPU 秒等）按订阅算，前后端两个应用共用【厂商】。

### 7.2 缺了哪些价格

工具读官方价格页时只看到 "$-"，研究员 1 改从 Azure 价格接口取数，研究员 2 和 3 大多没有价格。缺的有：Azure Files、Azure SQL 的付费层、PostgreSQL 的官方价格、专用终结点（Private Link）、私有 DNS 区域、NAT 网关和 Azure Firewall、Application Gateway、AI Search、Static Web Apps Standard、Foundry 资源本身、Blob 存储、Application Insights。试验前应该用 Azure 价格计算器按自己的区域再算一遍【推断】。

### 7.3 陷阱

- **日志量。** 超过每月 5 GB 后每 GB 2.30 美元；如果每段流或每个请求体都写一行日志，就会花真钱【推断】。
- **来历不明的新计费项。** 价格接口里有三个 2026-09-01 起的 Container Apps 计费项："Environment Management Hour"、"Environment Private Endpoint"、"Environment Planned Maintenance Hour"，各 0.10 美元/小时，全月约 73 美元。计费页说专用终结点和计划维护这类功能收"管理费"，不论哪种计划都收【厂商】。研究员 1 推断它们只对用了这些功能的环境收，不是每个环境的底价，但没有核实。试验第一天要看费用明细。
- **专用终结点和高级入口**：都按小时收费，而且不便宜（见上）。
- **云端构建**：按 vCPU 秒收费；免费额度账户上还用不了。
- **一键部署自动建的东西**：一键部署会自动建一个 Log Analytics 工作区，它会一直留着；建在资源组外面的东西，删应用时不会跟着删【推断】。
- **数据库**：Azure SQL 免费库如果有工具一直开着连接，就不会暂停，继续消耗 vCore 秒【厂商】；PostgreSQL 手动停机 7 天后会自己启动【厂商】。
- **预算不会拦住花费。** 预算只发提醒："资源不受影响，消耗不会停止"；数据 8 到 24 小时后才有，每 24 小时评估一次【厂商】。
- **模型费用。** 微软的入门参考架构说它"没有防止超支的控制"，建议早设预算和提醒【厂商】。

### 7.4 怎样避免意外账单

- 试验的所有资源放进**一个资源组**，试完删除整个资源组，这是唯一确定能停止计费的办法【厂商】。
- 一开始就设预算，阈值最多 5 个，接收邮箱最多 5 个；预算也可以触发自动化去停掉资源，但那要另外搭【厂商】。
- 前端和测试副本允许缩到零；后端保持一个副本【推断】。
- 第一周每天看一次费用分析【推断】。
- 免费账户额度用完时会停掉服务，可以当刹车用，但这又和云端构建、Foundry 的需求冲突【厂商】+【推断】。

## 8. 别人怎么做

研究员 3 读了微软的四个参考，另外一个只在搜索摘要里看到。全部是【厂商】。

| 参考 | 应用托管 | 模型 | 聊天记录存在哪里 | 登录 | 部署方式 | 对生产的说法 |
|---|---|---|---|---|---|---|
| A. [基线 Foundry 聊天参考架构](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/baseline-microsoft-foundry-chat)（更新于 2026-08-18） | App Service（"因为简单，仍是首选"） | Foundry 代理服务加 Azure OpenAI | Cosmos DB，由代理服务管理 | Entra ID，应用代码必须按用户限定每段对话 | 基础设施即代码；从连在网内的构建机部署 | 不跨区域；代理服务的状态不能备份或时间点恢复；最贵的是 Cosmos DB、AI Search 和 DDoS 防护 |
| B. [入门 Foundry 聊天参考架构](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/basic-microsoft-foundry-chat)（更新于 2026-12-03） | App Service Basic，一个实例，跑容器 | Foundry 加 Azure OpenAI | 代理服务 | Easy Auth 加 Entra | `azd` | "不用于生产"；所有服务都能从互联网访问；没有防超支的控制 |
| C. [azure-search-openai-demo](https://github.com/Azure-Samples/azure-search-openai-demo) | Container Apps（默认）或 App Service | Azure OpenAI 加 AI Search | Cosmos DB（可选） | Entra（可选），"默认公开" | `azd up` | 强烈建议不要直接用于生产；生产建议至少两个副本、放进虚拟网络；私有版本要 VPN，不能直接用 GitHub Actions 部署 |
| D. [openai-chat-app-quickstart](https://github.com/Azure-Samples/openai-chat-app-quickstart) | Container Apps，0.5 CPU、1 GiB | Azure OpenAI，用托管身份 | 没有 | 没有终端用户登录 | `azd up` | 提醒闲置时删掉；建议加防火墙或虚拟网络 |
| E. AI 网关模式（API Management） | — | 网关可接 Anthropic Messages 格式，可用托管身份替代密钥 | — | — | — | 可用 Azure Managed Redis 做语义缓存【厂商，仅见摘要】 |

D 和这个产品最像：Python 后端、流式输出、一个容器应用。

**几乎都有的**【推断，按 A 到 D 统计】：微软的模型服务；一个应用托管服务（Container Apps 或 App Service）；容器版本都有镜像仓库；托管身份（模型不用密钥）；Application Insights 或 Log Analytics；示例都用 `azd` 加 Bicep 部署。

**只有生产版本才加的**：虚拟网络、Private Link 和私有 DNS；Application Gateway 加 Web 应用防火墙；DDoS 防护；出站的 Azure Firewall；Cosmos DB 连续备份；Defender for Cloud、Azure Policy、Purview；Bastion 跳板机或 VPN 网关；API Management 作为模型网关。知识源用的是 AI Search（C 还加了 Blob 存储和 Document Intelligence）。A 到 D 都没有回答缓存，只有 E 提到 Redis 语义缓存。

**本产品和它们不同的地方**【推断】：

- 模型靠密钥连接，不是托管身份；而 SDK 用 Entra 连 Claude 还没人证明过。
- 对话历史在 SDK 的会话文件里，放在文件共享上；它们用 Cosmos DB 或代理服务。微软的参考里没有找到用 Azure SQL 或 PostgreSQL 存聊天记录的。
- 登录是产品自己的用户名和密码，不是 Entra。
- 代理层是进程内的 SDK 运行时，不是 Foundry 代理服务。
- 没有知识源，所以不需要 AI Search。
- Key Vault 在 A 里只放网关的证书，因为它们不需要存密钥；本产品至少要放模型密钥和令牌签名密钥。

**部署方式。** Bicep 是微软描述 Azure 资源的语言，写成文件，Azure 照着建；Terraform 是 HashiCorp 的同类工具，跨云，要保存状态文件；`azd` 是把建资源、构建、部署串成一条命令的开源工具【厂商】。三份笔记都认为，第一次部署不需要它们，到第二套环境时才值得用【推断】。

**独立报告**（都是【经验】，较少且较旧，2023 到 2024 年）：App Service 上 FastAPI 的 SSE 本地能用、上云收不到，没有结论；另一帖在 App Service 上发现是自己的错误处理代码有问题，修好后 SSE 正常；Application Gateway 默认缓冲回答，只能在网关上关；Container Apps 里 nginx 转发要设 `Host` 头；冷启动 12 到 30 秒。

## 9. 只能动手试才知道的问题

三份笔记的试验清单合并后，按风险从高到低排列。

| 顺序 | 试什么 | 为什么重要 |
|---|---|---|
| 1 | 一个流 6 分钟以上的回答，带和不带 15 秒注释，能不能穿过 Container Apps 的入口；入口是不是一段一段地转发 | 240 秒的含义没人知道；如果连保活也撑不住，要么缩短回答，要么上很贵的高级入口 |
| 2 | 会话文件在 Azure Files（SMB）上：大量小追加的速度；SDK 是否加锁；`nobrl` 的影响；重启时最后一行会不会写坏；指定的用户和组能不能写 | 对话内容只存在这里；资料里完全没有 |
| 3 | 运行时能不能在 amd64、Debian slim、非 root 用户的镜像里启动；主目录和会话文件夹可写；启动时不联网；除会话文件夹外还写哪些文件夹 | 厂商没有给任何容器方面的指导；只在 Linux 容器里出过问题的报告 |
| 4 | 若用 Foundry：SDK 的 `anthropic` 类型能不能用密钥连上 `.../anthropic` 地址；能不能用托管身份；推理摘要是否照常先到 | 没有文档；页面的推理块依赖推理摘要 |
| 5 | 最少和最多副本都设为 1 时发布一次：会不会出现两个副本，持续多久，是否都挂了共享；正在流的回答怎样结束（停止信号加 30 秒） | 内存状态和会话文件都假定只有一个进程 |
| 6 | 后端加运行时实际用多少内存，空闲时和一段长对话时 | 决定选 0.5 还是 1 vCPU；大会话恢复时内存会涨 |
| 7 | 云端构建（ACR Tasks 或一键部署）在免费额度账户上能不能用 | 决定订阅类型和构建方式 |
| 8 | 托管身份挂载 SMB（预览）在所选区域能不能用，角色多久生效 | 组织可能禁止账户密钥 |
| 9 | "Environment Management Hour" 等新计费项会不会出现在普通环境上 | 可能每月多出 73 美元 |
| 10 | 若用 Azure SQL：暂停后唤醒要多久，第一个请求是失败还是等待 | 用户第一条消息可能报错 |
| 11 | 冷启动时间（只在允许缩到零时）：这个镜像的拉取时间加运行时启动时间 | 设计上不打算让后端缩到零，但前端和测试环境会 |
| 12 | 默认配额每分钟 40 次请求够不够自己用；运行时碰到 429 怎么处理 | 几个人同时用可能被限流 |
| 13 | Marketplace 购买在个人付费订阅上能不能完成 | 用 Foundry 的前提 |
| 14 | Easy Auth 和长时间流式 POST 一起用：流到一半 cookie 过期；未登录的 fetch 收到跳转；`/.auth/` 路径和页面路由冲突 | 单点登录的选择取决于它 |
| 15 | Key Vault 里改了机密，多久到达应用 | 换密钥时要知道等多久 |
| 16 | SDK 从 2.0.1 升到 2.0.8，产品用到的部分有没有变 | 重建镜像时会碰到 |
| 17 | 第一次部署实际要花多久，包括注册提供程序和角色生效的等待 | 安排时间 |

## 10. 原先的线索哪里不对

`docs/tasks.md` 里"Before a deployment"一段是 2026-12-01 只看搜索摘要写下的线索。调研之后：

| 原来的线索 | 调研结果 |
|---|---|
| 页面需要一个部件来送构建好的文件并转发调用 | **成立。** 找到四种做法，其中 Static Web Apps 因为 45 秒限制不能用；FastAPI 0.165.0 有 `app.frontend`；Container Apps 能按路径分流（可能还是预览） |
| 数据库文件和会话文件需要熬过容器的存储；可以挂载文件共享 | **成立，并补充：** 能挂的只有 Azure Files 的经典共享，不能挂 Blob；NFS 需要自定义虚拟网络 |
| SQLite 放在共享上有很多 "database is locked" 的报告（列了两个链接） | **结论成立，证据要更正。** 微软支持的文章讲的是发布时新旧副本抢锁，不是一般的锁问题。SQLite 论坛那一帖是 .NET 容器、只读打开、报 "disk I/O error"，帖子里没提 Azure Files。更有力的证据是 sqlite.org 自己的说明和一位开发者的完整记录 |
| 一个后端进程就是一个副本 | **要更正。** 设一个副本也不保证恰好一个：发布时新旧重叠，平台维护时也可能多出来 |
| Container Apps 默认 240 秒后结束一个请求 | **部分要更正。** 页面原话是 "Request time out is 240 seconds"，没有"默认"二字，也没说是总时长还是空闲时长。能放宽它的只有高级入口（最长空闲 30 分钟），代价很高 |
| 用模型密钥时，SDK 把 Microsoft Foundry 列为服务商之一；Foundry 有 Anthropic 格式地址的 Claude | **两半都成立，但连不起来。** SDK 文档只展示了 Foundry 的 OpenAI 接法；`anthropic` 类型连 Foundry 的 Claude 地址没有文档。另外，免费试用订阅用不了 Foundry 上的 Claude |
| 还需要镜像仓库、机密存放处、出站通道，以及看一下运行时的许可证 | **成立，并补充：** 镜像必须是 amd64；分配角色要 Contributor 以上的权限；网络形态只能选一次；要买 Marketplace 产品；许可证没提云和组织 |
| （任务简报的线索）厂商的 SDK 指南建议把会话放在持久卷上，并以 Container Instances 加 Azure 文件共享为例 | **成立。** 但那个例子跑的是独立运行时服务器，不是进程内；而 Container Instances 没有自带 HTTPS 入口，不适合这个产品 |
| （任务简报的线索）README 说 BYOK 只支持密钥，同时存在 `azure-managed-identity.md` | **成立，README 已过时。** 但那份文档只覆盖 OpenAI 接法，不覆盖 Claude |

## 11. 没有找到或没有核实的内容（按重要性排序）

1. Container Apps 的 240 秒是总时长还是空闲时长，入口是否缓冲流式回答；也没有找到任何关于 SSE 在 Container Apps 上持续几分钟的报告，好的坏的都没有。
2. SDK 会话文件在 Azure Files 上的表现：追加写、加锁、写到一半被打断。
3. SDK 的 `anthropic` 类型能否连 Foundry 的 Claude 地址，用密钥或用 Entra；Issue #2695 暗示 Foundry 上的 Claude 能用，但看不出用的是哪种类型。
4. 厂商关于非 root 用户、可写文件夹、内存、健康检查、arm64 与 amd64 构建的任何说法：全部是推断。
5. 运行时许可证：全文只通过摘要工具一段段读到；没有关于云托管、服务商或组织的句子；页面没有日期和版本；SDK 的运行时是否就是这份许可证所说的 "Software" 也不确定。**以上只是研究员的阅读，不是法律意见。** 研究员 3 的读法是：运行未修改的运行时副本符合"安装和运行"的授权；向他人分发有五个条件（不修改、作为有额外功能的产品的一部分、不单独分发、附上许可证和声明、产品单独授权）；用模型密钥运行，许可证没有把 Copilot 订阅列为条件【推断】。
6. 是否有"先停旧再启新"的发布方式；最多副本设为 1 能否阻止重叠。
7. 大部分价格：Azure Files、Azure SQL 付费层、PostgreSQL 官方价、专用终结点、AI Search、Static Web Apps、Foundry 资源、Application Insights。PostgreSQL 的 12 美元只来自第三方网站。
8. 三个新计费项（Environment Management Hour 等）的含义；没有找到公告。
9. Azure SQL 唤醒的时间；备份保留的细节。
10. 组织里的具体策略名称（允许区域、标签、禁止公网）；普通用户默认能否注册应用；基本登录是否需要管理员同意。
11. Container Apps 按路径分流是否已正式发布。
12. Claude 在 Foundry 上的区域列表；Azure OpenAI 当前的配额和价格。
13. 云端构建在免费额度账户上能否用；ACR Tasks 是否要 Standard 层；GitHub Actions 推镜像要什么角色；GitHub Actions 能否绕开免费额度的暂停。
14. SDK 2.0.2 到 2.0.8 的变更记录（CHANGELOG 停在旧版本）。
15. App Service 的存储挂载、部署槽、自定义域名和证书页面；Container Instances 的 HTTPS 做法和 Azure Files 价格。
16. Rancher Desktop、Podman、Colima、OrbStack、Terraform、Azure CLI 的许可证：只见摘要或凭记忆；`psycopg`、`pyodbc`、`yoyo-migrations` 的许可证也没读到。
17. 是否有服务商可以把一个 Copilot 订阅放在多个用户背后：没有找到厂商的说法。厂商支持的多用户做法是每个用户用 GitHub 登录、各自有 Copilot 订阅【厂商】。
18. Easy Auth 能否用联合凭据代替客户端密钥；Key Vault 走专用终结点时 Container Apps 引用能否用。

## 12. 来源

**三份研究笔记**（2026-12-06）：

- [研究员 1：托管与发布](../research_notes/Azure%20部署调研/hosting_and_release.md)：Azure 基本概念、四种容器服务、流式与超时、一个副本、镜像仓库、开发者工具、发布、日志、费用。
- [研究员 2：数据、机密与访问](../research_notes/Azure%20部署调研/data_secrets_and_access.md)：数据库、SQLite 在共享上、SQL 改写、改表工具、会话文件存储、机密与托管身份、单点登录、网络、知识库。
- [研究员 3：产品特有部分与别人的做法](../research_notes/Azure%20部署调研/product_specifics_and_practice.md)：容器里的 SDK 运行时、运行时许可证、Azure 上的模型服务、Copilot 订阅、页面怎样送、参考架构与示例、独立报告。

**主要来源，按主题**（访问日期均为 2026-12-06）：

- Azure 基本概念：[Azure Resource Manager 概述](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview)、[Azure 角色与 Entra 角色](https://learn.microsoft.com/en-us/azure/role-based-access-control/rbac-and-directory-admin-roles)、[资源提供程序](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/resource-providers-and-types)、[免费账户](https://azure.microsoft.com/en-us/pricing/purchase-options/azure-account/)、[管理组（云采用框架）](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-management-groups)。
- Container Apps：[入口概述](https://learn.microsoft.com/en-us/azure/container-apps/ingress-overview)、[入口的环境配置（高级入口）](https://learn.microsoft.com/en-us/azure/container-apps/ingress-environment-configuration)、[计费](https://learn.microsoft.com/en-us/azure/container-apps/billing)、[伸缩](https://learn.microsoft.com/en-us/azure/container-apps/scale-app)、[修订](https://learn.microsoft.com/en-us/azure/container-apps/revisions)、[容器](https://learn.microsoft.com/en-us/azure/container-apps/containers)、[存储挂载](https://learn.microsoft.com/en-us/azure/container-apps/storage-mounts)、[机密](https://learn.microsoft.com/en-us/azure/container-apps/manage-secrets)、[网络](https://learn.microsoft.com/en-us/azure/container-apps/networking)、[IP 限制](https://learn.microsoft.com/en-us/azure/container-apps/ip-restrictions)、[规则路由](https://learn.microsoft.com/en-us/azure/container-apps/rule-based-routing)、[自定义域名](https://learn.microsoft.com/en-us/azure/container-apps/custom-domains-certificates)、[冷启动](https://learn.microsoft.com/en-us/azure/container-apps/cold-start)、[日志选项](https://learn.microsoft.com/en-us/azure/container-apps/log-options)、[配额](https://learn.microsoft.com/en-us/azure/container-apps/quotas)、[认证](https://learn.microsoft.com/en-us/azure/container-apps/authentication)、[托管身份拉镜像](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity-image-pull)、[GitHub Actions](https://learn.microsoft.com/en-us/azure/container-apps/github-actions)。
- 其他托管服务：[App Service 自定义容器](https://learn.microsoft.com/en-us/azure/app-service/configure-custom-container)、[App Service 请求超时](https://learn.microsoft.com/en-us/troubleshoot/azure/app-service/web-request-times-out-app-service)、[Container Instances 概述](https://learn.microsoft.com/en-us/azure/container-instances/container-instances-overview)、[Static Web Apps 的 API](https://learn.microsoft.com/en-us/azure/static-web-apps/apis-overview)。
- 构建与发布：[ACR Tasks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-tasks-overview)、[用 OpenID Connect 从 GitHub 登录 Azure](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect)、[Docker 价格常见问题](https://www.docker.com/pricing/faq/)、[Azure 价格接口](https://prices.azure.com/api/retail/prices)。
- 费用：[预算](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets)。
- 数据：[Azure SQL 免费额度](https://learn.microsoft.com/en-us/azure/azure-sql/database/free-offer?view=azuresql)、[Azure SQL serverless](https://learn.microsoft.com/en-us/azure/azure-sql/database/serverless-tier-overview?view=azuresql)、[Azure SQL 防火墙](https://learn.microsoft.com/en-us/azure/azure-sql/database/firewall-configure?view=azuresql)、[PostgreSQL 快速入门](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/quickstart-create-server)、[PostgreSQL 停机](https://learn.microsoft.com/en-us/azure/postgresql/configure-maintain/how-to-stop-server)、[PostgreSQL 的 Entra 登录](https://learn.microsoft.com/en-us/azure/postgresql/security/security-entra-configure)、[mssql-python](https://github.com/microsoft/mssql-python)、[psycopg 安装](https://www.psycopg.org/psycopg3/docs/basic/install.html)、[dbmate](https://github.com/amacneil/dbmate)、[Alembic](https://pypi.org/project/alembic/)。
- SQLite 与文件共享：[sqlite.org 网络使用说明](https://sqlite.org/useovernet.html)、[sqlite.org WAL](https://sqlite.org/wal.html)、[微软支持文章 2024-05-16](https://azureossd.github.io/2024/05/16/Preventing-File-Locks-Azure-Container-Apps)、[SQLite 论坛帖](https://sqlite.org/forum/forumpost/2e04a610ca?t=c)、[dev.to 的调试记录](https://dev.to/argha_dev/sqlite-on-azure-files-smb-a-debugging-story-with-a-humbling-ending-1p93)、[SMB 协议](https://learn.microsoft.com/en-us/azure/storage/files/files-smb-protocol)、[NFS 协议](https://learn.microsoft.com/en-us/azure/storage/files/files-nfs-protocol)、[Azure Files 计费](https://learn.microsoft.com/en-us/azure/storage/files/understanding-billing)、[SMB 挂载参数](https://learn.microsoft.com/en-us/troubleshoot/azure/azure-kubernetes/storage/mountoptions-settings-azure-files)。
- 单点登录与网络：[Container Apps 的 Entra 认证](https://learn.microsoft.com/en-us/azure/container-apps/authentication-entra)、[注册应用所需权限](https://learn.microsoft.com/en-us/entra/identity-platform/howto-create-service-principal-portal)、[网络拓扑（云采用框架）](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/design-area/network-topology-and-connectivity)。
- 知识库：[AI Search 的层级](https://learn.microsoft.com/en-us/azure/search/search-sku-tier)、[SQL 向量](https://learn.microsoft.com/en-us/sql/sql-server/ai/vectors?view=sql-server-ver17)、[pgvector](https://learn.microsoft.com/en-us/azure/postgresql/extensions/how-to-use-pgvector)。
- SDK 运行时：[setup 目录](https://github.com/microsoft/copilot-sdk/tree/main/docs/setup)、[in-process-runtime.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/in-process-runtime.md)、[choosing-a-setup-path.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/choosing-a-setup-path.md)、[backend-services.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/backend-services.md)、[scaling.md](https://raw.githubusercontent.com/github/copilot-sdk/main/docs/setup/scaling.md)、[azure-managed-identity.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/azure-managed-identity.md)、[github-oauth.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/setup/github-oauth.md)、[byok.md](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/docs/auth/byok.md)、[Python README](https://raw.githubusercontent.com/microsoft/copilot-sdk/main/python/README.md)、[Releases](https://github.com/microsoft/copilot-sdk/releases)、[PyPI](https://pypi.org/project/microsoft-copilot-sdk/)、issue [#1958](https://github.com/microsoft/copilot-sdk/issues/1958)、[#1814](https://github.com/microsoft/copilot-sdk/issues/1814)、[#2695](https://github.com/microsoft/copilot-sdk/issues/2695)、[#2889](https://github.com/microsoft/copilot-sdk/issues/2889)。
- 运行时许可证：[GitHub Copilot CLI License](https://raw.githubusercontent.com/github/copilot-cli/main/LICENSE.md)。
- 模型服务：[Foundry 上的 Claude 模型](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models)、[部署与使用](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-claude)、[配额](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-quotas-limits)、[计费](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-billing)、[Anthropic 价格](https://platform.claude.com/docs/en/about-claude/pricing)。
- 页面与转发：[FastAPI 前端](https://fastapi.tiangolo.com/tutorial/frontend/)、[nginx 代理模块](https://nginx.org/en/docs/http/ngx_http_proxy_module.html)、[Caddy reverse_proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy)、[Container Apps CORS](https://learn.microsoft.com/en-us/azure/container-apps/cors)。
- 别人的做法：[基线 Foundry 聊天](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/baseline-microsoft-foundry-chat)、[入门 Foundry 聊天](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/basic-microsoft-foundry-chat)、[azure-search-openai-demo](https://github.com/Azure-Samples/azure-search-openai-demo)、[openai-chat-app-quickstart](https://github.com/Azure-Samples/openai-chat-app-quickstart)、[AI 网关能力（仅见摘要）](https://learn.microsoft.com/azure/api-management/genai-gateway-capabilities)。
- 独立报告：[App Service 上的 FastAPI SSE](https://learn.microsoft.com/en-us/answers/questions/1692967/fastapi-sse-working-locally-but-not-in-azure-web-a)、[Linux App Service 上的 SSE](https://learn.microsoft.com/en-us/answers/questions/1435763/enabling-sse-in-linux-azure-app-service)、[Container Apps 负载均衡器的 4 分钟空闲](https://learn.microsoft.com/en-us/answers/questions/2156108/azure-container-app-load-balancer-tcp-rst-messages)、[最少 1 个副本仍超时](https://learn.microsoft.com/en-us/answers/questions/2106182/timeout-issue-in-azure-container-apps-despite-havi)、[nginx 转发要设 Host 头](https://learn.microsoft.com/en-us/answers/a/1872836)、[冷启动 issue 997](https://github.com/microsoft/azure-container-apps/issues/997)。
