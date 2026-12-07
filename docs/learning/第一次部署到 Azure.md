# 第一次把产品放到 Azure 上：每一步做了什么、为什么、在组织里要申请什么

日期：2026-12-06（美东时间）。这是 owner 的学习笔记，记录当天的理解，不是规则。

读法：第 1 节是整体的样子，第 2 节是基本的词，第 3 节按步骤讲，第 4 节是初步方案，第 5 节是申请清单。只想要清单的话，直接看第 5 节。

事实的出处：

- 当天亲手做的试验，逐条记在 `docs/tasks.md` 的 "First deployment on Azure" 一节。
- 调研报告 `docs/research/reports/Azure 部署调研.md`（下面简称"报告"），它的来源和访问日期在报告第 12 节。
- 当天另外核对的三个网页，列在最后的"来源"一节。
- 没有亲手验证、也没有打开网页核对的地方，标了"未核实"。

## 1. 整体的样子

现在 Azure 上跑着的东西，以及一个请求怎么走：

```mermaid
flowchart LR
    U["浏览器<br/>Browser"] -->|HTTPS| IN["入口 Ingress<br/>只放行指定的 IP"]
    subgraph ENV["Container Apps 环境 (Container Apps environment)"]
        IN --> APP["容器应用 Container App<br/>1 个副本：后端 + 页面 + SDK 运行时"]
    end
    APP -->|"模型密钥"| M["模型服务<br/>Anthropic API"]
    APP -->|"托管身份登录，没有密码"| SQL[("Azure SQL Database<br/>users、conversations 两张表")]
    APP -->|"挂载 (SMB)"| FS[("Azure Files 文件共享<br/>SDK 的会话文件")]
    ACR["镜像仓库<br/>Container Registry"] -.->|"托管身份拉镜像"| APP
    APP -.->|"日志"| LOG["Log Analytics workspace"]
    DEV["开发者电脑<br/>Docker + Azure CLI"] -.->|"推送镜像"| ACR
```

用一句话说：**把电脑上的产品打成一个镜像（image），推到云上的仓库，云上的服务从仓库拉镜像、跑成一个容器（container），再给它接上入口、数据库、文件共享和机密。**

数据放在三个地方，容器本身不存任何要留下的东西：

| 数据 | 放在哪 | 为什么不放在容器里 |
|---|---|---|
| 用户和对话列表（两张表） | Azure SQL Database（第 5 步；之前在容器自己的磁盘上） | 容器一换，自己磁盘上的东西就没了 |
| 对话正文（SDK 的会话文件） | Azure Files 文件共享 | 同上；SDK 靠这些文件接着聊 |
| 两个机密：模型密钥、签令牌的密钥 | 容器应用的机密（secrets） | 不能写进镜像，也不能写进仓库 |

## 2. 基本的词

| 中文 | English | 是什么 | SQL Server 里可以怎么类比 |
|---|---|---|---|
| 订阅 | Subscription | 计费和权限的单位，所有资源都在某个订阅里 | 一台服务器的"账单户头" |
| 资源组 | Resource group | 装一个项目所有资源的文件夹，可以一起删 | 一个数据库里的 schema：把相关对象归在一起 |
| 区域 | Region | 资源运行的地点，例如 Central US | 机房所在地 |
| 资源提供程序 | Resource provider | 订阅里某一类资源的开关，例如 `Microsoft.Sql`。没注册就建不了那类资源 | 没启用的功能要先启用 |
| 角色 | Role | 一组权限，例如 Owner、Contributor | 固定数据库角色，如 `db_owner`、`db_datareader` |
| 角色分配 | Role assignment | 把某个角色在某个范围内给某个身份 | `ALTER ROLE ... ADD MEMBER ...` |
| 托管身份 | Managed identity | Azure 给一个应用发的身份，没有密码，Azure 自己管凭据 | 一个不需要密码的服务账户 |
| 镜像 | Image | 打包好的产品：代码、依赖、运行时，不可变 | 一份数据库备份文件：拿到哪都能还原出同样的东西 |
| 容器 | Container | 一个正在运行的镜像 | 从备份还原出来、正在运行的实例 |
| 镜像仓库 | Container Registry | 存放镜像的私有仓库 | 放备份文件的共享目录 |
| 入口 | Ingress | 把外面的 HTTPS 请求转给容器的门 | 监听端口加防火墙规则 |
| 副本 | Replica | 同一个容器同时跑几份。这个产品只能跑 1 份 | 无 |
| 修订 | Revision | 容器应用的一个版本。改镜像或设置会生成新的修订 | 无 |

Contributor 和 Owner 的区别要记住：**Contributor 能建和改资源，但不能做角色分配。** 这次试验里 owner 在自己的订阅上是 Owner，所以没碰到这个限制。在组织里通常只拿到 Contributor，角色分配要另外申请，或请别人代做（报告 6.3 第 3 条）。

## 3. 每一步

### 第 1 步：在自己电脑上把产品跑成一个容器

**做了什么**

- 写了一个 `Dockerfile`。它分两段：先用 Node 把页面构建出来，再做一个带 Python 的镜像，里面放后端代码、构建好的页面、SDK 的运行时。
- 后端多了一个小模块，让同一个进程既送页面（`/`）又答 API（`/api`）。所以只需要一个容器。
- 在 Docker Desktop 里构建并运行。分别为两种 CPU 构建：`linux/arm64`（这台 Mac）和 `linux/amd64`（Azure 只收这种）。

**为什么**

- 先在本机跑通，问题就只可能出在"打包"上，不会和 Azure 的问题混在一起。这一步不花钱。
- 镜像里不放任何密钥和数据。密钥在启动容器时从环境变量给，数据放在 `/data`，由外面的卷（volume）保存。

**碰到的事**

- 审查发现一个只有真跑才会暴露的错：SDK 把运行时解压到一个只有解压者能进的目录，而容器用另一个用户运行，会启动失败。在 `Dockerfile` 里放开读权限后解决。
- 密钥在一个终端标签里输入，容器在另一个标签里启动，结果容器没拿到密钥。每个标签是一个独立的 shell。**要点：输入密钥和使用密钥的命令要写在同一行里。**

**在组织里要申请什么**

- 一个能构建和运行容器的工具，例如 Docker Desktop。个人使用、教育、非商业的开源项目、小公司（少于 250 名员工并且年收入低于 1000 万美元）可以免费用；更大的组织和政府机构做职业用途要付费订阅（来源 1）。也有别的工具，命令相同。
- 构建镜像时电脑要能访问这些地方：Docker Hub（Node 和 Python 的基础镜像）、`ghcr.io`（构建时借用的 uv 工具）、npm 和 PyPI（依赖包）、GitHub 的发布文件（SDK 运行时）、Debian 的软件源（第 5 步加的三个系统库）。受限的网络里要申请放行，或改用组织内部的镜像源。
- SDK 运行时的许可证（GitHub Copilot CLI License）不是开源许可证，组织里通常要法务看一下（报告 6.3 第 7 条）。

### 第 2 步：Azure 账户和工具

**做了什么**

- owner 开了账户（免费试用，Free Trial）。它带"消费上限"（spending limit）：赠送额度用完后，资源被停掉，不会扣钱。
- 装了 Azure 命令行工具（Azure CLI）和它的 Container Apps 扩展，用 `az login` 登录。
- 选了区域 Central US。
- 注册了七个资源提供程序：`Microsoft.App`、`Microsoft.OperationalInsights`、`Microsoft.Insights`、`Microsoft.ContainerRegistry`、`Microsoft.ManagedIdentity`、`Microsoft.Storage`、`Microsoft.Sql`。
- 设了预算（budget）：每月 20 美元，到 50%、80%、100% 时发邮件。预算只发邮件，不会停任何东西。

**为什么选 Central US**

免费试用订阅在大多数美国区域建不了 Azure SQL 的服务器。当天逐个问了 Azure：East US、East US 2、North Central US、South Central US、West US、West US 2、West Central US、Canada Central 都受限；Central US、West US 3、Canada East 可以。**区域建好后不能改，换区域等于全部重建，所以要在建第一个资源之前确认每个要用的服务在该区域都能建。**

**在组织里要申请什么**

- 订阅的访问权，以及一个资源组上的 Contributor 角色。
- 做角色分配的权限（Owner、User Access Administrator 或 Role Based Access Control Administrator），或约好谁代做。
- 允许使用的区域，并确认要用的服务在该区域都可用。
- 资源提供程序的注册。常由平台团队一次做好。
- Azure CLI 的安装许可。电脑要能访问 Azure 的管理地址和登录地址。
- 预算提醒。

### 第 3 步：第一次在 Azure 上运行

**做了什么，按顺序**

1. 资源组 `agent-platform-trial`。不花钱。
2. 镜像仓库（Azure Container Registry），Basic 规格，约每月 5 美元。关掉了"管理员用户"（一组共享的用户名密码）。
3. 把 `linux/amd64` 镜像推上去，标签用 git 的提交号，这样每个镜像都对得上一份确定的代码。
4. 一个用户分配的托管身份（user-assigned managed identity），并给它仓库上的 `AcrPull` 角色。它只能拉镜像。
5. Container Apps 环境，用默认网络（公网）和按用量计费的方案。Azure 同时建了一个日志工作区（Log Analytics workspace）。
6. 容器应用：用托管身份拉镜像；入口对外，转到容器的 8000 端口；最少和最多副本都是 1；0.5 个 CPU、1 GB 内存；两个机密作为环境变量给容器。
7. 入口加了一条规则：只放行 owner 自己网络的公网地址。

**为什么**

- **用托管身份拉镜像**：哪里都不用存仓库的密码。用户分配的身份先于应用存在，所以应用第一次启动就能拉到镜像；应用删了重建，身份还在。
- **恰好 1 个副本**：产品把一些状态放在内存里，两份同时跑会出错。
- **机密由 owner 自己输入**：模型密钥在一个不回显的提示里输入，直接成为应用的机密，不写进任何文件，也不留在命令历史里。
- **限制 IP**：登录页后面是真的模型密钥。只放行自己的网络，陌生人连登录页都到不了。代价是换网络时要改规则。

**看到的结果**

- 环境建了 152 秒。副本从创建到产品启动 26 秒，其中包括拉镜像。
- 页面通过 HTTPS 打开，登录成功，回答先显示思考过程，再一点一点出来。**所以流式回答能穿过 Container Apps 的入口。** 这是报告里列为"只能动手试"的问题之一。

**碰到的事**

- 自动生成的 API 文档页 `/api/docs` 不需要登录就能打开。公网地址存在了约半小时才加上 IP 限制。**要点：给产品公网地址之前，先决定哪些页面可以不登录就看。**
- 第一个用户登录一直被拒，原因没找到；第二个用户正常。产品没有改密码的功能。
- `az containerapp exec` 跑一个马上结束的命令会失败，要先开一个 `sh` 再输入命令。

**在组织里要申请什么**

- 镜像仓库。推镜像的人或流水线要 `AcrPush`，运行的身份要 `AcrPull`。策略可能要求更高的规格和专用终结点（报告 6.2）。
- 托管身份，以及它的角色分配。
- Container Apps 环境和容器应用。**环境的网络类型创建后不能改。** 组织里多半要求放进虚拟网络（virtual network），那就要在创建时就定，并且要网络团队给子网和地址段。
- 日志工作区。组织可能要求用共享的那个。
- 运行时的出站访问：容器要能访问模型服务的地址。
- 模型服务本身：组织是否允许把对话内容发给外部的模型服务，用哪一家，密钥谁来管。

### 第 4 步：会话文件放到文件共享上

**做了什么**

- 存储账户（storage account）和里面的一个文件共享（Azure Files file share），上限 1 GB。
- 把共享登记到环境里，再挂载到容器的 `/data/sessions`。命令行工具没有挂载的选项，是把改过的应用模板发给 Azure 的接口完成的。

**为什么**

- 对话正文只在 SDK 的会话文件里。容器一换，自己磁盘上的文件就没了，对话也接不上了。放到共享上，换容器也还在。

**看到的结果**

- 新对话的会话文件出现在共享上，同一个对话的第二条消息得到回答。说明 SDK 能从共享上接着聊，它用到的文件锁在共享上也能用。
- 时间对比，各跑一次，小的差别不说明问题：

| | 文件在容器自己的磁盘上 | 文件在共享上 |
|---|---|---|
| 开始一个对话 | 0.08 秒 | 0.45 秒 |
| 第一条消息，到回答结束 | 0.80 秒 | 1.05 秒 |
| 第二条消息，到回答结束 | 0.65 秒 | 0.77 秒 |
| 读历史 | 0.11 秒 | 0.10 秒 |

开始对话要新建会话文件，在共享上慢约 0.4 秒。其余差别很小。没有测长对话和多人同时用。

**在组织里要申请什么**

- 存储账户和文件共享。
- 挂载用什么身份登录。试验用的是存储账户密钥（account key）。**组织的策略常常禁止用账户密钥**，那就要改用托管身份的方式，需要另外的角色和设置（报告 5.4）。
- 如果环境在虚拟网络里，文件共享要用的端口（SMB 是 445）要在网络规则里放行。

### 第 5 步：两张表放进 Azure SQL Database

**做了什么：先试，后改代码，再部署**

先做了一个不改产品代码的小试验：

- 一个逻辑服务器（logical server）。它只接受 Microsoft Entra 登录：没有 `sa`，没有任何用户名密码。owner 是它的管理员。
- 一个数据库，用免费额度（free offer）：无服务器（serverless）规格，一段时间没人用就自动暂停，每月有一定的免费用量，用完就暂停到下个月，不扣钱。
- 防火墙两条规则：owner 自己的网络；"Allow Azure services and resources to access this server"。
- 在数据库里给应用的托管身份建了一个用户，只给读写数据的两个角色（`db_datareader`、`db_datawriter`）。
- 试了驱动 `mssql-python`：从 owner 的电脑、从本机的容器、从 Azure 上的容器，都连上了。

然后改了产品，并部署：

- 代码里每条 SQL 写成一对：一份 SQLite，一份 T-SQL。一个设置（`POC_DATABASE_SERVER`）决定用哪个数据库：不设就是 SQLite 文件，设了就是 SQL Server。
- 建表脚本 `backend/sql/azure_sql_tables.sql`，由管理员在数据库上跑一次。应用启动时只检查两张表在不在，不在就报错并指出这个脚本。
- 镜像里加了驱动和三个系统库。
- GitHub 上多了一个检查任务（job）：在每个 pull request 上起一个 SQL Server 容器，把同一批存储测试在它上面再跑一遍。
- 这个任务在 pull request #26 上第一次运行就通过了：53 个存储测试在 SQL Server 容器上 8 秒跑完，整个任务 48 秒。
- 一个独立的审查者（reviewer）审了这次改动：没有发现错误，提了四处可以加强的地方，都改了。
- 新镜像推到仓库，容器应用换成新的修订（revision），多了四个设置：服务器、数据库名、登录方式 `managed_identity`、托管身份的客户端 ID（client id）。没有任何密码。

**看到的结果**

- 新副本从创建到产品启动 19 秒（含拉镜像）。产品自己的启动用了 0.8 秒，其中包括拿托管身份的令牌（token）、连数据库、检查两张表。
- 页面和 `/api/health` 正常。用八个编出来的用户名登录，每次都得到 400（用户名或密码错），用时约 0.7 秒。这说明查询真的在 Azure SQL 上跑了，并且没有出服务器错误。
- **数据库看到的登录者确实是托管身份。** 产品的日志里没有这一行，所以证据取自数据库：登录请求进行时，以管理员身份查数据库当前的会话（session），看到用户 `agent-platform-identity`，类型是 `EXTERNAL_USER`，程序是 `MSSQL-Python`。
- **应用空闲时不留任何会话。** 请求结束几秒后，数据库里只剩 Azure 自己的三个服务会话。所以应用不会让数据库一直醒着。
- 碰到过一次真正暂停的数据库（测试库）：前两次连接失败，约 40 秒后连上。代码里的等待上限是 90 秒，够用。
- 旧修订里的 SQLite 文件随旧副本消失了，所以之前建的用户和对话列表没有了。这在计划之内：要在新修订里重新建用户。

**两种数据库不一样的地方，都是测试和审查里找出来的**

| 不一样的地方 | 怎么处理的 |
|---|---|
| 默认排序规则（collation）不分大小写 | 用户名和对话 id 两列用二进制排序规则 `Latin1_General_100_BIN2` |
| `=` 比较时忽略结尾的空格，二进制排序规则也一样 | 按 id 查找时同时比较字节长度（`DATALENGTH`） |
| 没有 `rowid` | 加一列 `insertion_number`（`IDENTITY`）记录插入顺序 |
| 一条语句里两次取当前时间，不保证相等 | 新对话的两个时间从同一个值写入 |
| 驱动默认开着连接池（connection pool） | 代码把它关掉，否则连接会多开几分钟，数据库睡不着 |

这张表就是"两套 SQL 会不会悄悄不一样"的答案：会，而且第二条是在第一轮代码交回之后才被一个小脚本试出来的。所以两边都跑同一批测试是必要的。

**产品多了一条规则**：用户名最长 100 个字符（按 UTF-16 编码单元算），两种数据库一样。以前没有上限。

**审查者提醒、目前没有改的两点**（设计层面值得知道）：

- 流式回答进行时，这个请求的数据库连接一直开着，直到回答结束。
- 数据库暂停时，后端启动最多会等 90 秒。还没有在 Azure 上碰到这种情况。

**还差和 owner 一起做的**

- 在新修订里建一个用户，登录，发一条消息（要用真的模型，需要 owner 同意）。
- 换一个新副本，确认用户、对话列表、历史都还在，旧对话能接着聊。这是第 4 步留下的问题。
- 把第 4 步的时间再测一遍，看数据库换了之后有没有变化。

**为什么**

- **为什么是 Azure SQL**：owner 最熟 SQL Server。代价是手写的 SQL 要多改一些（报告推荐的是 PostgreSQL，理由正是改得少）。
- **为什么不用密码**：应用用托管身份登录数据库，哪里都没有连接密码可以泄露。数据库里看到的登录者就是 `agent-platform-identity`。
- **为什么应用不能建表**：建表由管理员跑一个 T-SQL 脚本完成，应用的身份只能读写数据。这和很多组织里"DBA 管结构，应用只管数据"的分工一致。
- **为什么开"Allow Azure services"**：容器对外有 161 个可能的出口地址，没法逐个加防火墙。这条规则让 Azure 内的任何地址（包括别的客户的）都能到达登录入口，但仍要通过 Entra 登录。组织里更常见的做法是私有网络（专用终结点，private endpoint）。
- **为什么保留 SQLite**：开发和自动检查继续用 SQLite 文件，因为它不需要服务器。于是有两套手写 SQL，一套 SQLite，一套 T-SQL。
- **为什么每个请求开一个连接**：免费的数据库空闲 60 分钟会自动暂停，开着的连接会让它一直醒着。每个请求用完就关，应用空闲时数据库就能睡。

**关于"两套 SQL"的讨论**

owner 的直觉是两套不太好。这个直觉是对的，业界叫"开发与生产一致"（dev/prod parity）：测试用的数据库和上线用的不一样，测试过了不代表上线没问题。试验里就碰到一处：SQL Server 默认的排序规则（collation）不分大小写，"Owner" 和 "owner" 是同一个用户；SQLite 里是两个。

两套的毛病是两个：两边悄悄变得不一样（漂移），以及每条语句要写两遍（重复）。现在的做法解决第一个：同一批存储测试在两种数据库上都跑，其中 SQL Server 那一遍由 GitHub 在每个 pull request 上自动跑。第二个留着，量是十条左右。

只用 T-SQL 也成立，代价是开发和每次检查都要连得上一台 SQL Server。这个选择以后改起来便宜：两套 SQL 在同一组函数后面，将来删掉 SQLite 那套是小改动。

**和 SQL Server 上的习惯不一样的地方**

| SQL Server 上的习惯 | 这里的做法 | 原因 |
|---|---|---|
| 应用用 SQL 登录名加密码 | 托管身份，`CREATE USER [...] FROM EXTERNAL PROVIDER` | 没有密码可泄露 |
| 数据库一直开着 | 无服务器规格会自动暂停，第一次连接要等它醒 | 省钱；代码要会"等一下再试" |
| 应用里留着连接池 | 每个请求开一个连接，用完就关 | 开着的连接会让数据库一直醒着，把免费用量耗光 |
| 防火墙放行应用服务器的固定 IP | 放行所有 Azure 服务，或用私有网络 | 容器的出口地址不固定，有 161 个 |

**在组织里要申请什么**

- Azure SQL 的逻辑服务器和数据库，以及规格。免费额度每个订阅有限，正式用要选付费规格。
- 服务器的 Entra 管理员。给托管身份建数据库用户，要由 Entra 管理员来做。
- 数据库的网络放行方式：防火墙规则，还是专用终结点。后者要网络团队。
- 驱动的许可证。`mssql-python` 自己是 MIT 许可证，但它带着微软的 ODBC Driver 18，那是微软自己的许可证，不收费，不是开源。许可证第 1 条写的是可以安装和使用任意份数 "to develop and test your applications"，第 2 条列出可以随应用一起分发的文件（来源 4）。镜像里包含它。**它是否覆盖生产用途，这里没有判断，要由组织里管许可证的人来看。**
- 如果在 GitHub 上用 SQL Server 容器做测试：容器启动时必须设 `ACCEPT_EULA`，表示接受 SQL Server 的最终用户许可协议（来源 2）。Developer 版只许用于开发和测试，不许当生产服务器用（来源 3）。

## 4. 初步方案

左边是这次试验的做法，右边是在组织里多半会变成的样子。右边一列大部分来自报告，是推断，要以组织自己的规定为准。

| 部分 | 试验里的做法 | 在组织里多半要变成 | 什么时候必须定 |
|---|---|---|---|
| 跑容器 | Azure Container Apps，1 个副本，0.5 CPU、1 GB | 相同 | 第一次部署 |
| 网络 | 默认网络（公网），入口限制 IP | 虚拟网络，入口只对内部开放 | **创建环境时，之后不能改** |
| 镜像仓库 | Basic 规格，托管身份拉取 | 可能要更高规格和专用终结点 | 第一次部署 |
| 两张表 | Azure SQL Database 免费额度，只允许 Entra 登录，托管身份 | 付费规格，专用终结点 | 第一次部署 |
| 会话文件 | Azure Files，用账户密钥挂载 | 改用托管身份挂载 | 第一次部署 |
| 机密 | 容器应用自己的机密 | Key Vault | 第一次部署 |
| 模型 | Anthropic API，用模型密钥 | 组织批准的模型服务 | 第一次部署，可能要等很久 |
| 登录 | 产品自己的用户名和密码 | 单点登录（Entra） | 不久之后 |
| 发布 | 手工：构建、推送、改应用 | GitHub Actions 自动做 | 不久之后 |
| 知识库 | 还没选。调研报告建议先用"文件加索引" | 取决于选择 | 以后 |

还没定的事：

- 知识库用哪种做法（`docs/research/reports/知识库调研.md` 建议从"文件加索引"开始）。
- 数据库用免费额度还是付费规格。
- 对话正文要不要在数据库里再存一份（已定为第 5 步的第二个任务）。
- `/api/docs` 这个页面要不要保留。

## 5. 申请清单

这是当天试验用到的、加上报告里列出的东西合成的一张表。每项的费用和通常由谁批准，见报告 6.2。"试验里"一列说明这次是怎么得到的。

### 5.1 账户和权限

| 要申请的东西 | English | 用来做什么 | 试验里 |
|---|---|---|---|
| 订阅的访问权 | Azure subscription | 一切资源的前提 | 自己开的免费试用 |
| 资源组，以及上面的 Contributor 角色 | Resource group, Contributor role | 建和改资源 | 自己是 Owner |
| 做角色分配的权限，或代做的人 | Owner / User Access Administrator / Role Based Access Control Administrator | 给托管身份 `AcrPull` 等角色 | 自己是 Owner |
| 允许的区域 | Allowed region | 所有资源建在哪 | Central US |
| 资源提供程序的注册 | Resource provider registration | 启用七类资源 | 自己注册 |
| 配额 | Quota | 能用多少 CPU 核 | 默认值够用 |
| 预算和提醒 | Budget | 防止意外账单 | 每月 20 美元 |

### 5.2 Azure 资源

| 要申请的东西 | English | 用来做什么 | 试验里的费用 |
|---|---|---|---|
| 镜像仓库 | Azure Container Registry | 存镜像 | Basic，约每月 5 美元 |
| 托管身份 | User-assigned managed identity | 应用的身份：拉镜像、登录数据库 | 0 |
| 角色分配：`AcrPull`（运行），`AcrPush`（推镜像） | Role assignment | 拉和推镜像 | 0 |
| Container Apps 环境 | Container Apps environment | 装应用的边界，定网络 | 0 |
| 容器应用 | Container App | 运行产品 | 粗估每月 10 到 33 美元 |
| 日志工作区 | Log Analytics workspace | 存日志 | 每月前 5 GB 免费 |
| 存储账户和文件共享 | Storage account, Azure Files share | 会话文件 | 很少 |
| Azure SQL 逻辑服务器和数据库 | Azure SQL logical server, database | 两张表 | 免费额度 |
| 服务器的 Entra 管理员 | Microsoft Entra admin | 给托管身份建数据库用户 | owner 自己 |
| 保险箱 | Key Vault | 放机密 | 试验没用 |

### 5.3 网络和安全

| 要申请的东西 | English | 用来做什么 | 试验里 |
|---|---|---|---|
| 网络形态的决定 | Virtual network, subnet | 环境建在公网还是虚拟网络里 | 公网 |
| 入口的限制 | Ingress IP restriction / internal ingress | 谁能打开产品 | 只放行一个 IP |
| 数据库的网络放行 | SQL firewall rule / Private endpoint | 应用连得上数据库 | "Allow Azure services" |
| 文件共享的登录方式 | Storage account key / managed identity | 挂载共享 | 账户密钥 |
| 运行时的出站访问 | Outbound access | 容器访问模型服务 | 不受限 |
| 模型服务的使用许可 | Model service approval | 对话内容发给谁 | Anthropic API，自己的密钥 |

### 5.4 电脑上的软件和它要访问的地方

| 要申请的东西 | English | 用来做什么 |
|---|---|---|
| 容器工具 | Docker Desktop，或同类工具 | 构建和运行镜像。员工 250 人以上或年收入 1000 万美元以上的组织，Docker Desktop 要付费订阅（来源 1） |
| Azure 命令行工具和 Container Apps 扩展 | Azure CLI, containerapp extension | 建资源、部署、看日志 |
| 能访问 Azure 的管理和登录地址 | Azure management and sign-in endpoints | `az login` 和所有 `az` 命令 |
| 能访问镜像仓库 | `*.azurecr.io` | 推镜像 |
| 构建时能访问的地方 | Docker Hub、`ghcr.io`、npm、PyPI、GitHub 发布文件、Debian 软件源 | 构建镜像时下载基础镜像和依赖 |
| 能访问数据库的 1433 端口 | Azure SQL, port 1433 | 管理员从自己电脑跑建表脚本 |

### 5.5 许可证

| 东西 | 许可证 | 要注意什么 |
|---|---|---|
| SDK 的运行时 | GitHub Copilot CLI License，不是开源 | 镜像里包含它。可以安装、运行、原样分发，不能修改 |
| 微软 ODBC Driver 18（随 `mssql-python` 带来） | 微软自己的许可证，不收费，不是开源 | 镜像里包含它。条文写的是用于开发和测试应用，并列出可随应用分发的文件；是否覆盖生产用途要请组织里管许可证的人判断（来源 4） |
| SQL Server 容器镜像（只在 GitHub 上测试用） | SQL Server 的最终用户许可协议 | 启动时要设 `ACCEPT_EULA` 表示接受；Developer 版只能用于开发和测试（来源 2、3） |
| Docker Desktop | Docker 的订阅条款 | 个人和小公司免费，大组织和政府机构要付费订阅（来源 1） |

### 5.6 取决于后面的选择

| 如果要做 | 就还要申请 |
|---|---|
| 知识库用"文件加索引" | 一个只读的文件共享，或把文件放进镜像；不需要新服务 |
| 知识库用"按意思搜索" | 嵌入模型（embedding model）的配额；Azure AI Search，或数据库的向量功能 |
| 单点登录 | Entra 里的应用注册（app registration），这和 Azure 角色是两条申请路径 |
| 自动发布 | GitHub 到 Azure 的联合凭据（federated credential） |
| 模型改用 Azure 上的 | Microsoft Foundry 资源、Marketplace 购买权、模型配额 |

### 5.7 最早要申请的五件事

这几件要么等得久，要么定了就改不了：

1. **网络形态。** 环境建在公网还是虚拟网络里，创建后不能改。
2. **区域。** 换区域等于重建。先确认每个服务在该区域都能建。
3. **做角色分配的权限。** Contributor 做不了。
4. **模型服务。** 用哪一家、谁批准、密钥谁管，可能等得最久。
5. **电脑上的软件。** 容器工具和 Azure CLI 的安装，以及构建时的出站访问。

## 6. 还没做、还没验证的

- 在别的网络上打开产品被挡住：没有人试过，只验证了自己的网络能打开。
- 长对话、多人同时用时文件共享的速度：没有测。
- 数据库从暂停中醒来要多久：只在 owner 的电脑上对测试库碰到过一次，约 40 秒。Azure 上的应用还没有碰到过暂停的数据库。
- 数据库空闲 60 分钟后是否真的暂停：没有等着看，只确认了应用空闲时不留会话。
- 第 5 步里要和 owner 一起做的三件事：见第 3 节第 5 步的末尾。
- 私有网络下的整套做法：试验没有做，表里右边一列来自报告。

## 来源

访问日期均为 2026-12-06。

1. Docker Desktop 的许可说明：https://docs.docker.com/subscription/desktop-license/ 。页面没有写更新日期。
2. SQL Server 在 Linux 和容器里的环境变量：https://learn.microsoft.com/en-us/sql/linux/sql-server-linux-configure-environment-variables 。页面没有写不设 `MSSQL_PID` 时跑哪个版本，所以要明确写上 `Developer`。
3. SQL Server 2022 的各个版本：https://learn.microsoft.com/en-us/sql/sql-server/editions-and-components-of-sql-server-2022 。
4. 驱动的许可证：读自安装包里的许可证文件，`mssql-python` 1.19.0 和 `mssql-python-odbc` 18.6.2.2。记录在 `docs/sources.md`。
5. 其余来自当天的试验记录 `docs/tasks.md` 和调研报告 `docs/research/reports/Azure 部署调研.md`，后者的来源在它的第 12 节。
