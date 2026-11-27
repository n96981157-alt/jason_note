# Devin 與 Factory Router：AI 程式開發代理完整比較

> 查核日期：2026-09-22（Asia/Taipei）  
> 價格幣別：美元（USD），未含稅；網站價格與方案內容可能隨時調整。  
> 方法：以官方定價、產品與文件頁為主。文中的效能與節省比例若無另行註明，均為廠商自行公布，並非本報告的獨立實測。

![Devin AI 軟體工程師平台官方介紹圖](images/devin-vs-factory-router-01.png)

> 圖片來源：[Devin 官方網站](https://devin.ai/)

## 重點摘要

- **想把明確工作丟出去，稍後收 PR：優先看 Devin。** 它的產品心智最接近「遠端軟體工程師」：有獨立雲端工作環境、瀏覽器、IDE、Shell，可從 Slack、Teams、Linear、Jira 等入口啟動工作，適合 待辦工作、錯誤、遷移 和可驗證的中型任務。
- **想在終端／桌面工作、自由選模型並控制成本：Factory 更有吸引力。** Droid 可本機或遠端執行，模型選擇廣，Factory Router 會依任務在不同模型間路由，企業版還有 BYOK、混合部署與 air-gapped 選項。
- **Router 不是另一個獨立 程式開發代理。** 它是 Factory Droid 裡的自動選模功能；真正應比較的是「Devin 平台」對「Factory Droid + Router」。
- **價格沒有單一勝者。** 個人入門兩者都是 US$20/月；Factory 多一個 US$100 Plus 檔，Devin 則有免費試用。團隊方案的固定結構不同，實際成本仍會被使用量、模型倍率及超額用量影響。
- **若你主要在 GitHub、預算優先，先試 GitHub Copilot。** US$10/月的 Pro 已含 雲端代理、程式碼審查、CLI 與多模型選擇，導入成本通常比另建一套 代理平台低。
- **更廣的付費市場可分成四類。** Cursor／Kiro 偏 IDE + agent；Jules／Devin 偏雲端非同步委派；Replit 偏「從需求到部署」的一體化 應用程式建構平台；Qodo 偏 PR審查與治理。它們不應只按月費排成一條名次。

## 快速結論

| 使用情境 | 建議 | 原因 |
| --- | --- | --- |
| 把 ticket／錯誤非同步交出去並收 PR | **Devin** | 雲端工作空間、平行 工作階段、Slack／Teams／Jira／Linear 流程完整 |
| 終端為主，想自行選 Claude、GPT、Gemini 或開源模型 | **Factory** | 模型選擇、BYOK 與本機執行較突出 |
| 不想每次判斷該用哪個模型 | **Factory + Router** | 依品質、延遲與成本自動路由，並可跨 供應商容錯移轉 |
| 高資安、地端或完全隔離環境 | **Factory Enterprise 優先詢價** | 官方明列 hybrid、on-prem 與 fully air-gapped；仍需實際做資安／合約驗證 |
| 團隊已深度使用 GitHub，要求最低導入摩擦 | **GitHub Copilot** | Issue、PR、Actions、程式碼審查與雲端代理原生整合 |
| 個人偏好在本機終端與 agent 深度互動 | **Claude Code 或 Codex** | 直接的 CLI／本機協作體驗，少一層平台工作流 |
| IDE 內即時協作，同時需要 雲端/背景代理 | **Cursor 或 Kiro** | 編輯器、agent、CLI／web 與多模型整合較完整 |
| 非工程師快速建立並部署完整應用 | **Replit Agent** | 工作空間、執行環境、資料庫、主機託管與 agent 放在同一平台 |
| 只想強化 PR審查與治理 | **Qodo** | 核心是 agentic 審查，不必為完整 程式開發代理平台付費 |

## 付費產品總覽

以下是可直接比較的公開入場價。企業方案通常另行詢價，且「月費」不代表無限使用。

| 產品 | 最低主要付費方案 | 高用量／團隊公開方案 | 主要型態 | 最適合 |
| --- | ---: | ---: | --- | --- |
| **GitHub Copilot** | Pro US$10/月 | Pro+ US$39；Max US$100；Business US$19/席位；Enterprise US$39/席位 | IDE、CLI、GitHub 雲端代理、審查 | GitHub 團隊、低導入成本 |
| **Devin** | Pro US$20/月 | Max US$200；Teams US$80 最低消費 | 雲端自主 agent + CLI／Desktop | ticket／錯誤非同步交付 PR |
| **Factory** | Pro US$20/月 | Plus US$100；Max US$200；Teams US$60 + US$40/席位 | 多模型 CLI／桌面應用程式／雲端代理 | 自動選模、平台控制、混合部署 |
| **Claude Code** | Claude Pro US$20/月 | Max US$100／US$200 | 終端機 agent | 個人本機深度協作、偏好 Claude |
| **OpenAI Codex** | ChatGPT Plus 或 Business；Business US$20/席位 年繳 | Business Premium US$100/席位 年繳；Enterprise 詢價 | CLI／IDE／雲端 task | 已採用 ChatGPT／OpenAI 的團隊 |
| **Cursor** | Pro US$20/月 | Pro+ US$60；Ultra US$200；Teams US$40/席位 | AI 編輯器 + 雲端／背景代理 | IDE 內高頻 agent 使用 |
| **Google Jules** | Google AI Pro US$19.99/月 | AI Ultra US$249.99/月（美國公開價） | GitHub 雲端非同步 agent | Gmail 個人帳號、Gemini／Google 生態 |
| **Amazon Kiro** | Pro US$20/user/月 | Pro+ US$40；Pro Max US$100；Power US$200 | spec-driven IDE／CLI／web agent | AWS 團隊、規格導向開發 |
| **Replit Agent** | Core US$20/月 | Pro US$100/月；Enterprise 詢價 | 雲端 應用程式建構平台 + 主機託管 | 快速做產品／原型並直接部署 |
| **Augment Code** | Standard US$20/月（最多 50 個席位共用） | Business US$100/月；Enterprise 詢價 | 上下文引擎 + 程式開發代理／CLI | 多人共享、長期程式碼庫上下文 |
| **Qodo** | Pro Team 約 US$30/月起 | US$0.012/點數；Enterprise 詢價 | PR 審查／程式碼品質 agent | 審查品質、規則與治理 |
| **Windsurf** | 不再獨立列價 | 官方 pricing 轉到 Devin | 已納入 Cognition／Devin 產品線 | 採購時直接比較 Devin 方案 |

> 注意：Google、OpenAI 等方案有地區差異；表中採官方可查得的美國 USD 公開價。Codex 個人方案的使用額度依 ChatGPT 方案而異，不等於固定 token 數。

## Devin vs. Factory Router

| 比較維度 | Devin | Factory Droid + Router |
| --- | --- | --- |
| 核心定位 | 可在雲端工作空間自主寫、跑、測程式並交付 PR 的「AI 軟體工程師」 | 橫跨 CLI、桌面應用程式、web、SDK、本機與雲端的程式開發代理平台；Router 負責自動選模 |
| 個人起價 | Free；Pro **US$20/月**；Max **US$200/月** | Pro **US$20/月**；Plus **US$100/月**；Max **US$200/月** |
| 小團隊 | Teams **US$80/月最低消費**；full 席位 US$40/月，flex 席位 免費但完全吃共享 隨用隨付 點數；上限 200 人 | Teams **US$60/月 + US$40/席位**；最多 10 席，每席含 Pro 速率限制 |
| 企業方案 | 詢價；以 ACU 合約計費，可設定組織與個人限制 | Business／Enterprise 詢價；客製 共享用量、治理、部署及支援條款 |
| 用量機制 | 方案 配額 + 預付 隨用隨付 點數；企業以 ACU 計量 | 個人方案採 rolling 速率限制；模型有不同 Factory Standard Credits 倍率；企業採合約式 共享用量 |
| 執行環境 | 主要是 Devin 管理的工作空間；含 Shell、IDE、Browser；也有 CLI 與 self-hosted Outposts | Droid CLI 本機執行，也有 桌面應用程式、SDK、雲端/背景代理、Droid Computers 及 BYOM |
| 模型策略 | 使用者重點是把工作交給 Devin；公開定價頁不以跨供應商模型目錄作為主賣點 | 可手選多家 frontier／open-weight 模型、BYOK，或交給 Router 自動選模 |
| 自動路由 | 未見與 Factory Router 對等、公開說明的跨供應商自動選模產品 | Router 依任務在品質、延遲、成本間選擇，也提供 供應商容錯移轉 |
| 非同步／平行 | 適合 fire-and-forget；官方用量文件表示沒有 concurrent 工作階段 limits | 支援 本機／雲端背景代理；遠端 delegations 與 persistent Droid Computers，但部分組織級 delegations 仍為 Private Preview |
| SCM | GitHub、GitLab、Bitbucket；Enterprise 支援 Azure DevOps 與 self-hosted SCM | GitHub／GitLab；企業支援 self-managed SCM，CLI 可直接在現有 儲存庫 工作 |
| 工作入口 | Web、CLI、Slack、Microsoft Teams、Linear、Jira、PagerDuty、API、MCP | CLI、桌面應用程式、web、SDK、Slack、Linear、Jira、CI、自訂 connectors／MCP |
| 安全治理 | SOC 2 Type II、傳輸與靜態加密；Enterprise 有 SSO、SCIM、RBAC、IP lists、CMK、security profiles | 本機檔案操作、approval／allowlist／denylist、sandbox、Droid Shield；Business/Enterprise 有 SSO、SCIM、ZDR、audit log、model/network policy |
| 高隔離部署 | Enterprise Outposts／self-hosted workers；具體條款需詢價 | 官方明列 雲端、hybrid、on-prem、fully air-gapped 與 customer-managed model gateways |
| 最大優勢 | 清楚的遠端委派心智、成熟的 ticket/chat → 工作階段 → PR 工作流 | 模型中立、成本路由、本機控制與企業部署彈性 |
| 主要風險 | 配額／點數 並非固定任務數；結果仍需程式碼審查；付費方案預設資料使用需主動 opt out | rolling 速率限制 與模型倍率使可用量不易直接換算成任務數；Router 數據為廠商自評，且官方頁面數字不一致 |

## 定價細節

### Devin

| 方案 | 公開價格 | 重點 |
| --- | ---: | --- |
| Free | US$0 | 有限 Devin 用量，含 Devin Review、DeepWiki |
| Pro | US$20/月 | 單人；每日 + 每週 配額；超量可用 隨用隨付 點數；含 Slack、Linear、MCP |
| Max | US$200/月 | 單人；較大 每週 配額、無 每日 cap |
| Teams | US$80/月最低消費 | 最多 200 人；full 席位 US$40/月、flex 席位 免費；共享 隨用隨付 點數 |
| Enterprise | 詢價 | 依訂單約定 ACU 單價與用量；企業治理與部署能力 |

Teams 的 US$80 是**最低消費**，不是「US$80 再加所有 席位」：

- 0 個 full 席位：US$80 轉為共享 隨用隨付 點數。
- 1 個 full 席位：US$40 席位 + US$40 點數 = US$80。
- 2 個 full 席位：US$80，不另送 點數。
- 3 個以上 full 席位：每席 US$40；flex 席位 本身免費，但所有使用都扣共享 點數。

Devin 沒把 配額 公開換算成固定「任務數」。實際消耗取決於動作數與複雜度、上下文、VM 時間及網路；等待使用者、測試執行、設定／複製 通常不計用量。Windows 工作階段 官方估計比等量 Linux 工作階段 多約 9% 用量。

來源：[Devin 定價](https://devin.ai/pricing)、[Self-serve plans](https://docs.devin.ai/admin/billing/self-serve)、[Usage 計量方式](https://docs.devin.ai/admin/billing/usage)

### Factory

| 方案 | 公開價格 | 重點 |
| --- | ---: | --- |
| Pro | US$20/月 | 個人；桌面應用程式／CLI／SDK、本機與雲端背景代理 |
| Plus | US$100/月 | 約 Pro 的 5 倍使用量；含 Factory-managed Droid Computers |
| Max | US$200/月 | 約 Pro 的 10 倍使用量；新功能 early access |
| Teams | US$60/月 + US$40/席位 | 最多 10 席；每席有 Pro 速率限制；集中帳單；每月共享 10 小時 Droid Computers |
| Business | 詢價 | 最多 150 席、自訂用量、SSO／SCIM、ZDR、audit log、基本 admin controls |
| Enterprise | 詢價 | 無限席、專屬運算資源、完整治理、on-prem、data residency、SLA |

Factory 個人方案以 rolling 速率限制 表示用量，公開定價頁沒有承諾固定 token 或任務數。模型另有不同倍率，例如官方模型目錄中的低成本模型可能低於 1×，高階模型可能數倍；因此「同一方案能做多少工作」高度依賴選模與任務內容。

Factory Router 頁面沒有列出獨立月費，可視為 Droid 的模型選擇器 選項；用量仍依平台的 點數／limits 計算。不要把「Router 節省比例」誤解為帳單必然打折。

來源：[Factory 定價](https://factory.com/pricing)、[Organization plans](https://docs.factory.ai/pricing/organizations)、[Available models 與倍率](https://docs.factory.ai/models)

## Factory Router 到底做什麼？

![Factory Router 自動模型路由官方介紹圖](images/devin-vs-factory-router-02.png)

> 圖片來源：[Factory Router 官方產品頁](https://factory.com/product/router)

Router 會針對 Droid 工作，在不同模型與供應商之間做 工作階段-level／request-level 選擇：例行步驟走較快、較便宜的模型，需要深度推理時升級，供應商服務降級或限流時可切換路徑。使用者在 Factory App 或 Droid CLI 選一次 Router（部分介面稱 Auto Model）即可。

官方數字目前有明顯版本差異：

- [Router 產品頁](https://factory.com/product/router)寫「整體節省 52%」、「中位 工作階段 節省 73.5%」，基準是同工作量按 Opus 價格計算。
- [Router 文件頁](https://docs.factory.ai/model-independence/factory-router)寫「整體節省 43%」、「中位 工作階段 節省 81%」，並聲稱在自家評測維持 frontier-level performance。

合理解讀是資料期間或基準已變動，但頁面沒有提供足夠資訊重建完整實驗。這些數字適合當作「Router 可能降低高階模型濫用」的方向性證據，不適合直接拿來做採購 ROI。

## 功能與工作方式

### Devin 的工作方式

Devin 比較像把任務交給一位遠端工程師。每個 工作階段 具備終端機、IDE 和瀏覽器，可自行讀碼、查文件、修改、執行測試，再建立 PR；人可以觀看過程、補充訊息或直接接管 IDE。官方建議的強項包括：

- 多項 待辦工作／ticket 平行處理。
- 錯誤重現與修正、單元測試、文件維護。
- 遷移、重構、框架 upgrade。
- 從 Slack／Teams 討論或 Jira／Linear ticket 直接啟動工作。
- API 與 automation 建立程式化工作流。

限制是任務仍需可描述、可驗證。Devin 官方自己也提醒可能 hallucinate、引入錯誤或不安全程式碼，應保留 branch protection、CI 與人工審查。

來源：[Introducing Devin](https://docs.devin.ai/get-started/devin-intro)、[Integrations overview](https://docs.devin.ai/integrations/overview)、[Security at Cognition](https://docs.devin.ai/admin/security)

### Factory 的工作方式

Factory 的核心是 Droid harness。它更偏向「工程師控制的多模型 代理執行環境」：

- 可在開發者自己的 電腦／CI 直接讀寫檔案，儲存庫 不必先整包上傳建立靜態索引。
- 可使用 Factory 原生模型目錄、Router，或自帶模型金鑰與 端點。
- 有 CLI、桌面應用程式、SDK、雲端背景代理、persistent Droid Computers 與 BYOM。
- 可透過 Slack、Linear、Jira 遠端委派，但完整 organization remote delegations 目前仍標示 Private Preview。
- Business／Enterprise 可限制模型、autonomy、MCP、network、commands、retention 與 telemetry。

Factory 的強項是控制面與部署彈性；代價是選項與計費維度較多，團隊需要自己制定模型、權限、sandbox、審查與預算政策。

來源：[Factory 平台](https://factory.com/)、[Factory Router 文件](https://docs.factory.ai/model-independence/factory-router)、[Remote delegations](https://docs.factory.ai/remote-delegations/)、[Factory Security](https://docs.factory.ai/enterprise/security)

## 安全與資料處理

### Devin

- 官方表示資料傳輸與靜態資料均加密，並取得 SOC 2 Type II。
- GitHub 可限制 Devin 能存取的儲存庫；Slack 只處理被標記及該 工作階段 thread 提供的資訊。
- **重要：官方文件表示預設可能使用資料改善／訓練服務。付費方案可在 Data Controls opt out；opt out 後同時對模型供應商 啟用 Zero Data Retention。** Teams 只有管理員可切換。
- Enterprise 未經客戶事先書面同意不會用客戶資料訓練，並提供 SSO、SCIM、RBAC、IP restrictions、customer-managed 金鑰 等能力。

來源：[Security at Cognition](https://docs.devin.ai/admin/security)、[Enterprise security](https://docs.devin.ai/enterprise/security-access/security/enterprise-security)

### Factory

- Droid 預設在執行所在機器讀寫檔案，代理迴圈與 file operations 留在當地；被選取的提示詞／上下文仍會送往設定的模型端點。
- 支援 command approvals、allow／deny／block lists、sandbox、Droid Shield secret scanning、network restrictions。
- Business 明列 ZDR、audit logs、SAML／SCIM；Enterprise 增加 專屬運算資源、data residency、on-prem 與完整 controls。
- 高安全部署可讓 LLM gateway、telemetry、code 和 執行環境 都留在客戶網路；fully air-gapped 模式聲稱沒有 Factory 雲端執行環境依賴。
- 最終資料保護仍取決於選用的模型供應商、gateway、BYOK 合約與 部署模式，不能只看 Factory 本身。

來源：[Data Flows & Privacy](https://docs.factory.ai/enterprise/privacy-and-data-flows)、[Factory Security](https://docs.factory.ai/enterprise/security)、[Factory Trust Center](https://trust.factory.ai/)

## 優缺點整理

### Devin

優點：

- 委派心智單純，從需求到 PR 的流程清楚。
- chat、ticket、SCM、API 整合面廣。
- flex 席位 對偶爾使用的跨職能成員有利。
- 工作階段 可平行，適合批次清理待辦工作。

缺點／注意事項：

- 配額／點數 無法直接換算固定任務數，成本預估要靠實際 試行。
- 更像受管理的 代理平台，模型層控制不如 Factory 鮮明。
- 自動完成不等於可直接 merge；官方也要求審查與 branch protection。
- 付費帳號若在意訓練用途，應主動確認 Data Controls／合約設定。

### Factory Droid + Router

優點：

- 跨 Anthropic、OpenAI、Google、xAI 和 open-weight 模型，選擇面廣。
- Router 可降低「所有工作都用最貴模型」的浪費，並增加 供應商容錯移轉。
- 本機執行、BYOK、custom gateway、hybrid／air-gapped 對平台與資安團隊有吸引力。
- US$100 Plus 填補 US$20 到 US$200 的個人用量落差。

缺點／注意事項：

- Router 成本／效能數字來自 Factory 自家評測，且兩個官方頁面的最新數字不一致。
- 多模型倍率、滾動式限制、雲端運算資源使帳單模型較難一眼看懂。
- 完整 Slack／Linear／Jira 組織委派仍有 Private Preview 範圍限制。
- 彈性越高，團隊越需要自己維護模型、權限與資料邊界政策。

## 其他可能更好的選擇

### 1. GitHub Copilot：GitHub 團隊與預算敏感者

公開個人價為 Free、Pro **US$10/月**、Pro+ **US$39/月**、Max **US$100/月**；Business 為 **US$19/席位/月**，Enterprise 為 **US$39/席位/月**。付費個人 Pro 已含 雲端代理、程式碼審查、CLI、代理模式、model selection 與 MCP；非同步 代理任務 會同時消耗 AI Credits 與 GitHub Actions minutes。

可能更好的情況：

- 所有 issue、PR、審查與 CI 都在 GitHub。
- 想先用最低月費導入 agent，不需要獨立的 企業代理平台。
- 希望在同一個 GitHub 介面選 Copilot、Claude Code、Codex 或 custom agent。

較不適合：需要完整 air-gapped 部署、跨 SCM、或希望 代理平台本身管理大量外部工作流。

來源：[GitHub Copilot plans](https://github.com/features/copilot/plans)、[GitHub Docs：plans](https://docs.github.com/en/copilot/get-started/plans)、[Agents on GitHub](https://github.com/features/copilot/agents)

### 2. Claude Code：個人終端深度協作

Claude Pro 為 **US$20/月**，Max 為 **US$100/月（5×）**或 **US$200/月（20×）**；Pro／Max 可直接使用 Claude Code。使用上限與 Claude app 共用，也可以切到 Anthropic API 按 token 計費。企業也能透過 Bedrock／Vertex AI 等既有雲端基礎設施部署。

可能更好的情況：

- 偏好在 終端機 中即時規劃、修改、執行與 審查。
- 主要是單一工程師與 agent 協作，而非大量 ticket 非同步派工。
- 同時需要一般 Claude 工作與 程式開發代理，希望共用訂閱。

較不適合：想要 Devin 式完整的雲端 待辦工作 operation，或 Factory 式跨多家模型自動路由。

來源：[Anthropic pricing](https://www.anthropic.com/pricing)、[Claude Code with Pro or Max](https://support.anthropic.com/en/articles/11145838-using-claude-code-with-your-max-plan)、[Claude Code 設定](https://docs.anthropic.com/en/docs/claude-code/getting-started)

### 3. OpenAI Codex：已使用 ChatGPT／OpenAI 的團隊

Codex 是 OpenAI 的程式開發代理，可在本機工具與雲端環境執行工作。ChatGPT Business 的 Standard 席位為 **US$20/席位/月（年繳）或 US$25 月繳**，Premium 席位為 **US$100/席位/月（年繳）或 US$125 月繳**，含 ChatGPT 與 Codex；Business 至少 2 人。Enterprise 詢價。

可能更好的情況：

- 團隊本來就要購買 ChatGPT Business，Codex 成為同一帳單與治理下的附加價值。
- 想把本機 coding、雲端 task 與 ChatGPT 工作流放在同一供應商。
- 重視 OpenAI 模型與 Codex 生態，而不需要 Factory 的跨供應商 router。

較不適合：要多模型／BYOK 中立性，或只想買 程式開發代理 而不需要整套 ChatGPT Business。OpenAI 曾推出 Business 的 Codex-only PAYG 席位，但官方更新指出 2026-06-24 起不再提供給新的 Business 席位，採購時不要沿用舊文章的方案印象。

來源：[OpenAI Business pricing](https://openai.com/business/pricing/)、[Codex team pricing announcement 與更新](https://openai.com/index/codex-flexible-pricing-for-teams/)、[Codex 文件](https://developers.openai.com/codex/)

### 4. Cursor：AI 編輯器與雲端代理的完整組合

Cursor 的個人方案為 Pro **US$20/月**、Pro+ **US$60/月**、Ultra **US$200/月**；Teams Standard 為 **US$40/user/月**，Teams Premium 為 **US$120/user/月**，Enterprise 詢價。個人方案含 Tab completion、Agent、Bugbot 與 Background Agents；Pro／Pro+／Ultra 分別保證 US$20／US$70／US$400 的 API 代理用量，再加官方可能提供的 bonus usage。超量可按成本購買。

可能更好的情況：

- 工程師大部分時間都在 editor，希望 autocomplete、chat、agent、PR審查與 background task 無縫切換。
- 想自由使用 Claude、OpenAI、Gemini 等模型，但不需要 Factory 的完整部署控制面。
- 需要比 US$20 更多、又不到 US$200 的中間方案；Pro+ 正好填補這一段。

注意事項：Background Agents 依所選模型的 API 價計費，官方也表示 VM運算資源未來可能收費。Cursor Router／Auto 的命名與計費曾調整，採購時應以 儀表板 當期顯示為準。

來源：[Cursor pricing](https://cursor.com/pricing)、[Cursor pricing docs](https://docs.cursor.com/account/pricing)、[Cursor plans FAQ](https://prod.cursor.com/help/account-and-billing/pricing)

### 5. Google Jules：GitHub 非同步代理，綁 Google AI 訂閱

Jules 在獨立 VM 複製 GitHub 儲存庫、安裝 dependencies、修改與測試，適合把任務送出後回來 審查。付費使用綁定 Google AI plans：

- Google AI Pro：美國公開價 **US$19.99/月**；Jules 每滾動 24 小時 100 tasks、最多 15 concurrent tasks。
- Google AI Ultra：美國公開價 **US$249.99/月**；300 每日 tasks、60 concurrent tasks。

可能更好的情況：

- 想要類似 Devin 的雲端非同步模式，但已經訂閱 Gemini／Google AI。
- 只用 GitHub，且重視「每天任務數、平行數」這種較容易理解的公開限制。
- 同一訂閱還會使用 Gemini、AI Studio、Notebook、儲存空間等 Google 服務。

主要限制是目前付費 Jules 方案只提供給個人 Gmail 帳號，企業／Workspace 的正式升級路徑仍在發展；因此它目前不是 Devin／Factory Enterprise 的直接替代品。

來源：[Jules limits and plans](https://jules.google/docs/usage-limits)、[Jules FAQ](https://jules.google/docs/faq/)、[Google AI plans](https://one.google.com/about/plans)、[Google AI Ultra announcement](https://blog.google/products-and-platforms/products/google-one/google-ai-ultra/)

### 6. Amazon Kiro：規格導向與 AWS 企業整合

Kiro 的公開價與 點數 很直觀：

| 方案 | 月費 | 每月 點數 |
| --- | ---: | ---: |
| Pro | US$20/user | 1,000 |
| Pro+ | US$40/user | 2,000 |
| Pro Max | US$100/user | 5,000 |
| Power | US$200/user | 10,000 |

額外點數為 **US$0.04/點數**。簡單提示詞可能小於 1 點數，複雜 spec task 可能大於 1；不同模型也有倍率。Kiro 可用於 IDE、CLI、web、Kiro Crew、ACP-compatible IDE 與 CI/CD automation，並提供 Auto 或手選 Claude、GPT 和 open-weight models。

可能更好的情況：

- 團隊偏好先產生 requirements／design／tasks，再依 spec 實作，而非直接 vibe coding。
- 已在 AWS 採購與治理，希望用 IAM Identity Center、集中帳務與 AWS 企業控制。
- 想要清楚的四階付費級距與可控 超額用量。

注意：未用完的方案 點數 每月歸零；add-on 點數 可保留但購買後 12 個月到期。GovCloud 價格官方表示約高 20%。

來源：[Kiro pricing](https://kiro.dev/pricing/)、[Kiro enterprise billing](https://kiro.dev/docs/enterprise/billing/)

### 7. Replit Agent：從提示詞到部署的一體化平台

Replit Core 為 **US$20/月**（年繳折算 US$18/月），含 US$20 的高階模型用量；Pro 為 **US$100/月**（年繳折算 US$90/月），含 US$100 用量、10 個 parallel agents、最多 15 collaborators 與 premium support。Agent 採 effort-based pricing，複雜工作比簡單修改昂貴。

可能更好的情況：

- 使用者不想自行準備本機環境、雲端、資料庫 與 deployment。
- 目標是快速建立 web app、internal tool、prototype 或小型 SaaS，而非只修改既有大型 儲存庫。
- 產品、設計或非專職工程師也要共同建立與預覽應用。

較不適合：大型既有 monorepo、嚴格企業 SDLC，或需要在自己的 workstation／VPC 內完成全部 代理迴圈。Replit 的價值包含 主機託管與 工作空間，不能只拿 代理點數 與純 coding tool 橫比。

來源：[Replit pricing](https://replit.com/pricing)、[Replit Pro announcement](https://replit.com/blog/pro-plan)、[Effort-based pricing](https://replit.com/blog/effort-based-pricing)

### 8. Augment Code：低固定入場費、多人共享上下文代理

Augment 目前 Standard 是 **US$20/月固定價**，Business 是 **US$100/月固定價**，兩者都可含最多 50 席位，並分別提供 US$20／US$100 的每月共享 usage。用量涵蓋 LLM、Context Engine 與 運算資源；LLM 按 供應商 公開 API 價再加 40% 服務費，超額可 top up。Enterprise 為客製價與用量。

可能更好的情況：

- 有許多偶爾使用者，不想每人都買 US$20–40 席位。
- 大型程式碼庫需要 persistent context engine、CLI、MCP 與並行工作階段。
- 希望付費方案明確承諾不使用客戶資料訓練。

注意：US$20／US$100 比較像「平台最低消費 + 等額 usage」，不是 50 名重度使用者的無限方案；超額後仍按使用量支付。是否划算取決於實際 LLM、上下文與運算資源消耗。

來源：[Augment Code pricing](https://www.augmentcode.com/pricing)、[Augment security](https://www.augmentcode.com/security)

### 9. Qodo：專注程式碼審查，不是 Devin 類全能代理

Qodo Pro Team 支援最多 30 人，點數 為 **US$0.012/點數**；最低顯示的 2,500-點數 pack 約 **US$30/月**，官方估計約 18 次 審查。5,000 點數 約 36 次、20,000 點數 約 144 次 審查；實際消耗依 PR 大小和複雜度而定。Enterprise 增加 SSO／SAML、audit logs、BYOK、single-tenant、on-prem／air-gapped 與治理分析。

可能更好的情況：

- 真正瓶頸是 PR 審查，而不是寫 code 或清理待辦工作。
- 想跨 GitHub、GitLab、Bitbucket、Azure DevOps 統一審查規則。
- 需要 程式碼品質 governance、analytics 與嚴格資料保留政策。

Qodo 不應被當作 Devin／Factory 的一對一替代品；更合理的方式是拿它和 Cursor Bugbot、GitHub Copilot程式碼審查、Devin Review 比較。

來源：[Qodo pricing](https://www.qodo.ai/pricing/)、[Qodo product overview](https://www.qodo.ai/)

### 10. Windsurf：不再作為獨立付費候選

截至查核日，[Windsurf pricing](https://windsurf.com/pricing) 已直接轉址至 Devin pricing，頁尾也顯示 Cognition。實務採購應把 Windsurf／Devin Desktop 視為 Devin 產品線的一部分，避免在比較表重複計成另一家獨立方案。

## 最終建議

如果沒有更具體限制，我會這樣選：

1. **個人先省錢試用：GitHub Copilot Pro（US$10）**。已有 GitHub 工作流程 時，最低摩擦、功能覆蓋廣。
2. **個人以 IDE 為中心：Cursor Pro／Pro+ 或 Kiro Pro／Pro+。** Cursor 偏順暢 editor 體驗；Kiro 偏 spec-driven 工作流程 與較透明的 點數 級距。
3. **個人需要強力終端 agent：Factory Pro／Plus 或 Claude Code。** 想跨模型與自動路由選 Factory；明確偏好 Claude 則選 Claude Code。
4. **小團隊要真正非同步清理待辦工作：先試行 Devin Teams。** 用 10–20 個真實 ticket 記錄成功率、人工修正時間與 點數，再決定是否擴大；純 GitHub 個人也可把 Jules 納入試行。
5. **快速從零建立並上線產品：Replit Agent。** 它的主機託管／資料庫／collaboration 是價值的一部分，與純 coding assistant 的採購目的不同。
6. **多人偶爾使用：評估 Augment Standard／Business。** 固定價可容納最多 50 席位，但必須估算 pooled usage 與 40% LLM 服務費。
7. **只缺 PR 品質閘門：Qodo。** 不必為全能 程式開發代理平台付費；同步比較 GitHub Copilot 審查、Cursor Bugbot 與 Devin Review。
8. **平台團隊要控模型成本與供應商：試行 Factory Router。** 一定要用自己的 任務組合 對照「固定模型」與 Router，不能直接套用官方 43%／52%。
9. **高度監管或地端：優先對 Factory Enterprise 與 Qodo Enterprise 做 technical validation，同時向 Devin 詢問 Outposts。** 比較項目應落到資料流圖、model 供應商 合約、ZDR、日誌、金鑰、egress、更新方式及 incident response，而非只比 SOC 2 標章。

## 建議的實際評選方式

兩週 試行 比看宣傳頁更可靠。挑同一批 20 個任務，至少包含 錯誤、test、重構、文件、跨檔功能與失敗 CI，記錄：

- 完全成功、需小修、需重做的比例。
- 從指派到可審查 PR 的時間。
- 人工提示、接管與修正時間。
- 每個成功任務的實際成本，而不是每月牌價。
- CI 通過率、審查發現的缺陷／資安問題。
- 權限設定、秘密管理與 audit 是否符合團隊政策。

這樣才能回答哪個「對你的 儲存庫 更好」。公開價格只能回答入場費，無法回答每個可合併 PR 的真實成本。

## 資訊缺口與注意事項

- Devin 未公開把 Pro／Max 配額 換算為固定 ACU、token 或任務數；Factory 也未在公開定價頁承諾固定 token 數。
- 不同 agent 面對 儲存庫 規模、測試速度、需求品質與工具權限，成本差異可能很大，牌價不能直接橫向除算。
- Factory Router 的兩個官方頁面存在 52% 與 43% 的節省數字差異，且皆非第三方 基準測試。
- Windsurf 已轉址到 Devin pricing，因此本報告不把它重複計為獨立商業方案。
- Google Jules 付費方案目前以個人 Google Account 為主，不宜直接視為企業採購選項。
- Cursor、Kiro、Replit、Augment、Qodo 都有 usage／點數／運算資源變動成本；最低月費不等於可無限使用。
- 本報告沒有付費帳號實測，因此不對實際程式品質、成功率或速度作無根據排名。
- Enterprise 的真正價格、SLA、資料保留、賠償與部署邊界需以正式 order form、DPA 和資安審查 為準。

## 主要來源

1. [Devin Pricing](https://devin.ai/pricing) — 官方公開價格。
2. [Devin Self-serve plans](https://docs.devin.ai/admin/billing/self-serve) — 席位、最低消費、配額 與 點數。
3. [Devin Usage](https://docs.devin.ai/admin/billing/usage) — 計量、idle 與 工作階段 行為。
4. [Devin Integrations](https://docs.devin.ai/integrations/overview) — SCM、chat、project management、API、MCP。
5. [Security at Cognition](https://docs.devin.ai/admin/security) — 安全、資料訓練與 opt-out 說明。
6. [Factory Pricing](https://factory.com/pricing) — 官方公開價格及方案功能。
7. [Factory Router product page](https://factory.com/product/router) — Router 定位與產品頁統計。
8. [Factory Router docs](https://docs.factory.ai/model-independence/factory-router) — 路由、可靠性、治理與文件頁統計。
9. [Factory Available Models](https://docs.factory.ai/models) — 模型目錄與倍率。
10. [Factory Organization Plans](https://docs.factory.ai/pricing/organizations) — Teams、Business、Enterprise 差異。
11. [Factory Data Flows & Privacy](https://docs.factory.ai/enterprise/privacy-and-data-flows) — 本機、混合與 air-gapped 資料流。
12. [GitHub Copilot Plans](https://github.com/features/copilot/plans) — Copilot 價格與 agent 功能。
13. [Anthropic Pricing](https://www.anthropic.com/pricing) — Claude／Claude Code 方案。
14. [OpenAI Business Pricing](https://openai.com/business/pricing/) — ChatGPT Business／Codex 席位。
15. [Cursor Pricing](https://cursor.com/pricing) — Cursor 個人與團隊方案。
16. [Jules Limits and Plans](https://jules.google/docs/usage-limits) — Jules 每日／concurrent task limits。
17. [Kiro Pricing](https://kiro.dev/pricing/) — Kiro 方案、點數、超額用量 與模型。
18. [Replit Pricing](https://replit.com/pricing) — Core、Pro 與 Enterprise。
19. [Augment Code Pricing](https://www.augmentcode.com/pricing) — 固定月費、共享用量 與 席位。
20. [Qodo Pricing](https://www.qodo.ai/pricing/) —審查點數 與企業部署。
