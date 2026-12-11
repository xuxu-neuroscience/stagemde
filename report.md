# Resource 可行性三门：公共数据 × IF 5–20（MS / OL 方向）

- 日期：2026-12-10
- 范围：以公共数据库分析为主要内容，做一篇 resource 型文章，目标 IF 5–20
- 判定对象：门1 期刊 scope、门2 prior-art 占用、门3 公共数据存量
- 证据目录：`F:\工作区\Others\resource_recon_20261210\`
- 状态：三门已跑完；结论为"通道内可行"，不是"5–20 普遍可行"

---

## 0. 结论

1. **可行，但只剩一条窄通道**：单纯再做一份 MS 病灶单细胞图谱已经不可行——2024–2026 年已被至少 7 篇高分文章系统性占位（见 §3）。这类稿子今天的天花板是 5–8 分。
2. **仍然空着的位置**是"**跨队列的分期可迁移性**"：没有人做过 MS 病灶分期在单细胞层面到底能不能跨队列、跨平台、跨脑库迁移，以及迁移的天花板在哪。PubMed 227 条占用检索里 `cross-study` = 0、`multi-cohort` = 0、`donor effect` = 0；本地文献库 `cross-study comparison multiple sclerosis` = 0、`cross-cohort` = 1。
3. **惊艳的写法**不是"我整合了 N 个数据集"，而是把**一个负数当头条**：修复成败（RL vs CIL）在细胞状态层面不可区分（用户自己的结果 + Macnair 2025 独立复现），那么差异必然在**组织接线**而非细胞状态。这条断言可被公共空间数据检验、可被证伪、不需要湿实验。
4. **分数带**（经验估计，非 JCR 核实）：框架 + 审计 = 8–12；框架 + "接线优先于状态"的正结果 = 12–15；只做汇总图谱 = 5–8；机制级头条按 12+ 规划风险过高。
5. **投稿通道**：Cell Reports / Genome Biology / Genome Medicine（8–12）为主；Nat Commun（12–15）需一稿两用且有干净的头条数字；NAR 仅在交付物以数据库+API 为主时考虑。

---

## 1. 方法与产出

| 门 | 脚本 | 数据 | 规模 |
|---|---|---|---|
| 门1 期刊 scope | `scripts/gate1_journal_scope.py` | `data/gate1_journal_samples.tsv` | 13 刊 × 20 篇 = 217 条（2024–2026） |
| 门2 PubMed 占用 | `scripts/gate2_pubmed.py` | `data/gate2_pubmed_hits.tsv` | 7 组查询 = 227 条 |
| 门2 本地库占用 | `scripts/gate2_lit_summary.py` | `data/gate2_lit_hits.tsv` | 9 组查询 = 112 条 |
| 门3 GEO 普查 | `scripts/gate3_geo_census.py` / `gate3_summary.py` | `data/gate3_geo_ms_singlecell.tsv`、`data/gate3_human_cns.tsv` | 1,126 GSE → 233 条单细胞/空间 → 54 条人类 CNS |

**方法学限定（必须随结论一起读）**

- 门1 是"相关性排序取前 20"，不是随机抽样：可用于判断"该刊是否发这类文章"，**不能**用于估计"占比"。
- 门1 的纯公共数据判定是摘要正则启发式（`public_data` 且无 `new_data`），会同时漏判和误判；所有比例只能当**量级示意**。
- 门3 的"分期术语"是标题/摘要关键词匹配，不等于该数据集**逐样本**带分期标签。
- 所有期刊 IF 与 article type 政策**未逐刊核 JCR/官网**，本文只给层级，投稿前必须逐刊核对。

---

## 2. 门1：期刊 scope（217 篇抽样）

纯公共数据再分析（摘要无新数据表述）占比，按高到低：

| 期刊 | 抽样 n | 纯公共数据 | 占比（示意） | 方法/工具类 |
|---|---|---|---|---|
| Nucleic Acids Research | 20 | 13 | 65% | 11 |
| GigaScience | 20 | 12 | 60% | 14 |
| Briefings in Bioinformatics | 20 | 12 | 60% | 17 |
| Genome Biology | 20 | 10 | 50% | 12 |
| Nature Communications | 20 | 9 | 45% | 5 |
| Cell Reports | 20 | 8 | 40% | 2 |
| Scientific Data | 20 | 7 | 35% | 6 |
| Genome Medicine | 20 | 7 | 35% | 10 |
| Cell Genomics | 20 | 6 | 30% | 9 |
| Neuron | 20 | 4 | 20% | 6 |
| Molecular Neurodegeneration | 6 | 1 | 17% | 2 |
| Brain | 9 | 1 | 11% | 3 |
| Acta Neuropathologica | 2 | 0 | 0% | 1 |

**逐篇核对过的先例（PMID 已 efetch 验证标题）**

| PMID | 年 | 刊 | 标题 | 为什么算先例 |
|---|---|---|---|---|
| 39368085 | 2024 | Cell Rep | NBAtlas: a harmonized single-cell transcriptomic reference atlas of human neuroblastoma | 纯整合 7 个公开数据集、362,991 细胞 / 61 病人，"harmonized reference atlas" |
| 40931012 | 2025 | Nat Commun | Integrated single-cell atlas of human atherosclerotic plaques | 汇编公开数据，动机即"现有数据集缺乏一致注释" |
| 38844475 | 2024 | Nat Commun | ssREAD: single-cell and spatial RNA-seq database for Alzheimer's disease | 277 数据集 / 733 万细胞的数据库形态 |
| 43020050 | 2026 | Neuron | A consensus spinal cord cell-type atlas across mouse, macaque, and human | >100 万核的**共识**图谱，说明 Neuron 收"共识/参考"型资源 |
| 38641842 | 2024 | Genome Biol | Single Cell Atlas: a single-cell multi-omics human cell encyclopedia | 125 组织 + 网站 |
| 41086809 | 2025 | Cell Genom | A cell and transcriptome atlas of human arterial vasculature | 汇编公开数据的血管图谱 |

**门1 结论**

- 纯公共数据 resource 在 **NAR / GigaScience / Brief Bioinform / Genome Biology / Nat Commun / Cell Rep** 都有稳定先例，不是禁区。
- **Neuron / Brain / Acta Neuropathol / Mol Neurodegener 是神经病理正刊通道**，纯再分析样本极少（Neuron 4/20、Brain 1/9、Acta 0/2）。走这条通道必须有一个神经生物学上真正站得住的断言，不能只交付资源。
- **Scientific Data 的纯再分析 Data Descriptor 仍是未决项**：35% 的"纯公共"里没有一篇能确认是"零新数据 + 纯再分析"。这条不能当主通道，只能当退路。

---

## 3. 门2：占用情况（227 条 PubMed + 112 条本地库）

### 3.1 已被占位的七件事

| PMID | 年 | 刊 | 占了什么 | 对本项目的含义 |
|---|---|---|---|---|
| 39708806 | 2025 | Neuron | 632k 核 / 156 样本 / 80 供体；**病灶亚型之间表达谱惊人相似**；大部分变异由 patient effects 解释，并据此给病人分层 | 最大的单一资源已存在；"病人效应主导"这一结论已被拿走 |
| 42151131 | 2026 | Nat Commun | CPZ/LPC 小鼠 vs 人 MS，直接用 Macnair 321,566 核；结论"两个模型都没抓住 MS 的 OPC/小胶质异质性" | **跨物种模型效度**这条路已被占 |
| 38564686 | 2024 | Neurol Neuroimmunol Neuroinflamm | 3 active / 3 CAL / 3 remyelinating / 3 control，snRNA+snATAC+spatial，73 个 bulk 病灶验证 | **分期多组学图谱**已被占（样本小，但先发） |
| 39501036 | 2024 | Nat Neurosci | 皮层下 CAL vs CIL，配对 snRNA + 空间，rim niche | 分期空间 niche 已被占 |
| 41167189 | 2025 | Immunity | chronic active lesion 炎症 niche（MERFISH） | 炎症 niche 细分已被占 |
| 40301560 | 2025 | Nat Med | broad rim lesions，186 供体 + 空间，预测快速进展 | 影像-病理-空间三联已被占 |
| 39718981 | 2025 | Brain | 239 供体 bulk RNA，ERD/PRD 分层，AL non-foamy 与修复正相关 | **efficient vs poor remyelination** 已被占 |
| 42706308 | 2026 | Nat Genet | 日本人群 GWAS + 多组学 + 空间细胞特征 | 遗传 × 空间已被部分占 |

### 3.2 正在逼近的（时间压力）

| PMID | 状态 | 内容 | 风险 |
|---|---|---|---|
| 41040165 | 2025 bioRxiv | 泛神经退行性病的**胶质状态统计框架**：7 种星形胶质、14 种小胶质、5 种少突亚态，把变异归因到 region/disease/batch，hnDAM 签名在 11 个独立系列验证 | 已占"可泛化胶质状态注释框架"。**MS 特异的病灶分期轴尚未覆盖**，但它一旦发正刊，路线 A 的门槛会被抬高 |
| 37941147 | 2024 NAR | ZEBRA：鼠/人脑分层整合表达图谱 | 数据库形态的邻近占位 |

### 3.3 仍然空着的（按检索证据）

| 缺口 | 检索证据 |
|---|---|
| 跨研究/跨队列 MS 单细胞比较 | PubMed `cross-study` 0 / `multi-cohort` 0；`cross-cohort` 2 条均不相关；本地库 0–1 条 |
| 供体效应定量（MS 单细胞） | PubMed `donor effect` 0 条 |
| 分期标签的跨队列可迁移性 | PubMed `lesion + classifier/transfer + single-cell` 6 条，无一条做跨队列迁移 |
| 分期标准的统一本体 | 本地库 `standardized lesion classification` 14 条，全是病理分类学，无跨队列单细胞标准 |

**门2 结论**：资源层（图谱）已饱和；**测量层（分期能不能迁移、迁移上限多少）空着**。这是唯一还站得住的 resource 位置，而且它天然带一个"可被证伪的数字"当头条。

---

## 4. 门3：公共数据存量（GEO 普查）

### 4.1 总量与趋势

- MS 相关 GSE 1,126 条；其中单细胞/空间 **233 条**。
- 模态：scRNA 117、snRNA 24、snATAC 19、spatial 17、scRNA+snATAC 13、multiome 12、其余组合。
- 年度：2020 15 → 2021 19 → 2022 29 → 2023 36 → 2024 37 → 2025 43 → 2026 39（截至 12-10）。
- **人类 CNS 子集：54 条 GSE，合计 2,047 个样本；37/54 带分期术语。**

### 4.2 可用于分期轴的人类 CNS 数据集（`data/gate3_human_cns.tsv`）

| GSE | 年 | 样本 | 模态 | 备注 |
|---|---|---|---|---|
| GSE118257 | 2019 | 20 | snRNA | 人类 WM OL 异质性原始文献（PMID 30747918, Nature） |
| GSE180759 | 2021 | 20 | snRNA | chronic active 边缘，MRI 引导（PMID 34497421, Nature） |
| GSE231584/5/6 | 2024 | 9/15/8 | snATAC / snRNA / spatial | 进展型 MS 分期多组学（PMID 38564686） |
| GSE279180/1 | 2024 | 16/18 | snRNA / spatial | 皮层下 CAL vs CIL（PMID 39501036） |
| GSE284005 | 2025 | 17 | scRNA + spatial | MERSCOPE 500 基因 panel（14 例 chronic active） |
| GSE208747 | 2024 | 218 | spatial | WM/GM 病灶轨迹（PMID 39501035） |
| GSE149326 | 2022 | 43 | spatial | 白质/灰质脱髓鞘 vs 正常外观 |
| GSE174647 | 2022 | 210 | spatial | 进展型 MS 早期神经退行通路 |
| GSE281805 / GSE264094 | 2025 | 232 / 64 | spatial | broad rim lesions（PMID 40301560） |
| GSE277430 / 277435 | 2025 | 23 / 12 | snRNA / spatial | 衰老样胶质（PMID 41006208） |
| GSE283715 | 2026 | 18 | snRNA + multiome | 室管膜反应性 / 脑室周梯度 |

### 4.3 本项目已有资产（已核）

| 资产 | 数值 | 说明 |
|---|---|---|
| `F:\工作区\MS\analysis\wm_all_cells_meta.csv` | 335,694 核 / 47 供体 / 3 脑库 | 仅 WM；Amsterdam 261,081、UK MS TB 64,286、Edinburgh 10,327 |
| 分期分布（细胞数） | WM 54,721；NAWM 60,059；AL 76,268；CAL 60,958；CIL 39,822；RL 43,866 | — |
| **分期分布（供体数）** | WM 13；NAWM 17；AL 14；CAL 13；CIL 8；RL 8 | **这是真正的功效瓶颈** |
| `H:\测序\sequence\20260708\Macnair2024_Neuron_human\col_data.txt.gz` | 632,375 核 / 156 样本 / 80 供体 | WM 47 供体；诊断 SPMS 311,594、PPMS 187,381、CTR 125,781、RRMS 7,619 |

**门3 结论**：数据量足够支撑一篇 resource（人类 CNS 单细胞/空间 54 个 GSE、2,047 样本、37 个带分期），但**逐样本分期标签的覆盖率才是瓶颈**，不是数据量。而且任何单一队列的分期供体数只有 8–17，**做不到"每期一个稳健签名"**——所以题目必须写成"**分期轴的可迁移性/测量学**"，不能写成"每期的生物学"。

---

## 5. 综合判断

### 5.1 可行性

| 题目形态 | 可行性 | 现实分数带 |
|---|---|---|
| 再做一份 MS 病灶单细胞图谱 | 不可行 | 5–8（且会被要求引用上面 7 篇） |
| 分期轴迁移框架 + 方差审计 + 门户 | **可行** | 8–12 |
| 上述 + "接线优先于状态"的正结果 | 可行但依赖 pilot | 12–15 |
| 泛胶质状态注释框架（MS 特异） | 可行但正面竞争 41040165 | 8–12，时间敏感 |
| 机制级 master regulator 头条 | 不建议（零湿实验） | 审稿人要求补实验的概率高 |

### 5.2 为什么"分期迁移"是唯一干净的位置

- 它交付的是**别人会拿去用的东西**（分期本体 + 映射表 + 带弃权的迁移器 + 方差归因），符合 resource 的定义。
- 它自带一个**可量化的头条**："分期在单细胞层面能跨队列迁移到什么程度"，答案无论是高是低都能发——高是可用工具，低是领域警示。
- 它**不需要**湿实验真值：真值是"同一队列内的留一供体/留一脑库"，这是设计出来的，不是买来的。
- 它避开了与 Macnair / Aboelnour / 2024 NNI 的正面碰撞：那三篇都在**增加**图谱，这一篇在**测量图谱的可迁移性**。

### 5.3 必须提前承认的三个弱点

1. **分期标签是组织学给的，不能从数据反推验证**。因此不能声称"别人的分期是错的"，只能声称"在给定标签下，跨队列迁移的天花板是 X"。
2. **分期与脑库/病程/年龄高度共线**。47 个供体、每期 8–17 人，任何"期特有效应"都可能是脑库效应。方差归因必须把 bank 作为随机效应显式建模，并报告共线性诊断。
3. **平台混杂**（10x 3' vs 5' vs Smart-seq2 vs MERFISH panel）。跨平台迁移必须分层报告，不能给一个总准确率。

---

## 6. 三个候选 idea

### Idea 1（底座，8–12）：msStageFrame —— 分期迁移参考框架 + 方差审计

**一句话**："以前每个 MS 单细胞研究自带一套分期说法，无法互相校验；现在可以把任意新样本投影到一条公共分期轴上，并知道这个投影有多可信。"

**交付物**
1. 分期本体 + 跨队列映射表（≥6 个人类 CNS 队列，覆盖 WM/NAWM/AL/CAL/CIL/RL）。
2. 方差归因：stage / donor / bank / platform / assay 的方差分解（mixed model，donor 与 bank 随机效应）。
3. **带弃权**的分期迁移器：输出后验 + 弃权阈值 + 校准曲线（不是硬分类）。
4. 门户：按"基因 × 分期 × 细胞类型"查询，附每个数字的样本量与供体数。
5. 负结果台账：哪些期在哪些队列不可区分（用户自己的 RL≈CIL 就是第一条）。

**头条数字**：分期在扣除供体效应后解释的表达方差比例；跨队列迁移准确率从队列内 A 掉到队列间 B。

**风险**：如果 A 本身就接近 0，稿子变成纯负结果——仍可发，但要落在 8 分档，且必须把"负结果也是资源"写进框架。

### Idea 2（惊艳版，12–15）：修复的成败写在组织接线里，不写在细胞状态里

**前提（已有独立复现）**
- 用户自己的结果：人 MS **RL vs CIL 在 OL / 星形胶质 / 小胶质三层转录组不可区分**，供体效应方差 −48%。
- Macnair 2025 Neuron 独立结论：**病灶亚型之间表达谱惊人相似**，变异主要由病人解释。

**断言**：如果细胞状态解释不了修复成败，差异必须在**空间接线**——谁挨着谁、rim 在哪、OPC 能不能接触到裸轴突。这是"领域默认 A（状态决定命运），证据显示 ¬A"的形式。

**检验设计（全部公共数据）**
1. 选 ≥3 个带分期的空间数据集（GSE279181、GSE284005、GSE208747、GSE281805、GSE149326），限制在 Visium + 一个 MERFISH，用**面板交集基因**做 rank-based 打分，规避平台差异。
2. 预设 4 个 niche 指标并**预注册**：髓系 rim 指数、OPC 与脱髓鞘区的空间邻近度、星形胶质边界锐度、配体-受体接线密度。
3. 零模型：**保持细胞类型组成不变**的置换（打乱空间标签但保留组成），用来区分"组成差异"与"接线差异"。这是全文最容易被攻击的点，必须做在最前面。
4. 判定：组成匹配的分期对之间，接线指标是否仍显著分离。**如果分离消失，就报"接线也是组成的影子"，这仍是可发表的负结果**（且能解释为什么领域一直找不到修复开关）。

**为什么惊艳**：它把一个所有人都在做的"再多测一点"变成"我们一直测错了层"。而且它能把用户已有的负结果从"没做出来"变成"发现了一件真事"。

**风险**：空间 panel 异质性；组成与接线的解耦在统计上很难做干净；CIL/RL 的组织学边界本身有争议。**pilot 必须先做第 3 步的零模型，做不干净就不要投这一版。**

### Idea 3（备选，8–12，时间敏感）：MS 特异的胶质状态注释框架

带平台感知 marker + 弃权 + 病灶分期轴的注释器。问题是 41040165（bioRxiv 2025）已经把"泛 NDD 胶质状态统计框架"做完了，只差 MS 分期这一块；ZEBRA（NAR 2024）占了数据库形态。**只有在 Idea 1 的分期映射跑不通时才转这条**。

### 排序与判据

| 顺序 | idea | 什么时候选它 |
|---|---|---|
| 1 | **Idea 1 + Idea 2 一稿两用** | 空间 pilot 的零模型能跑干净 → 直接冲 12–15 |
| 2 | Idea 1 单独 | 空间数据不可比 → 稳落 8–12 |
| 3 | Idea 3 | 分期元数据映射失败（<6 个队列可用） → 退到注释层 |

**"一稿两用"的结构**：Idea 1 是 resource 主体（框架 + 门户 + 审计），Idea 2 是 use case 兼头条（用这个框架回答一个此前回答不了的问题）。这正是 12–15 分 resource 的标准形状：资源不是终点，是让某个问题第一次可答。

---

## 7. 风险与合规

| 项 | 说明 |
|---|---|
| 受控数据再分发 | EGA / dbGaP 数据通常**禁止**再分发个体级数据。只能发聚合/派生（pseudobulk、统计量、坐标、标签）+ 查询接口 + 复现脚本，原始数据让用户自行申请。逐数据集核 consent 范围。 |
| GEO 许可 | 部分 GSE 无明确再分发许可，需逐个核；商业再分发另论。 |
| 时间压力 | 41040165 一旦正刊，Idea 3 关闭；Macnair 团队的后续（分层、跨队列）随时可能覆盖 Idea 1。**建议 6 个月内投出。** |
| 分数期望 | 本文所有 IF 均为层级示意，未核 JCR。投稿前按当年 JCR + 该刊近 2 年 article type 逐刊核对。 |
| 审稿人攻击点 | ①分期标签不可验证；②分期与脑库共线；③平台混杂；④"迁移失败"是否只是方法不够好。对应防御：弃权机制、bank 随机效应、分层报告、以及一个**上界估计**（用同队列内留一供体作为可达上界）。 |

---

## 8. 两周 pilot 的 Go/No-Go 标准

| # | 任务 | Go 条件 |
|---|---|---|
| P1 | 54 个人类 CNS GSE 的**逐样本**分期元数据普查（不是摘要关键词） | ≥6 个队列有可用分期标签且能拿到矩阵 |
| P2 | 在 335,694 核上做 stage/donor/bank 方差分解（mixed model） | 扣除 donor 后 stage 方差 > 0，**或** 0 本身可写成审计结论 |
| P3 | 跨队列迁移：Macnair → GSE180759，带弃权与校准 | 优于随机且差距值得报告（无论正负） |
| P4 | 空间可比性清点：带 ≥2 个分期的 Visium/MERFISH 数据集 | ≥3 个 → Idea 2 可做；<3 → 只做 Idea 1 |
| P5 | 零模型可行性：组成保持置换能否把"接线"与"组成"分开 | 能分开 → 冲 12–15；不能 → 只报 Idea 1 |

**任一项 No-Go 的退路**：P1 失败 → Idea 3；P4/P5 失败 → Idea 1 单独；P2/P3 全负 → 改写成"MS 单细胞分期不可迁移"的警示型 benchmark，投 Genome Biology / GigaScience。

---

## 9. 证据台账

**脚本**：`scripts/eutils.py`、`gate1_journal_scope.py`、`gate2_pubmed.py`、`gate2_lit_summary.py`、`gate3_geo_census.py`、`gate3_summary.py`

**中间表**：`data/gate1_journal_samples.tsv`（217）、`data/gate2_pubmed_hits.tsv`（227）、`data/gate2_lit_hits.tsv`（112）、`data/gate3_geo_ms_singlecell.tsv`（233）、`data/gate3_human_cns.tsv`（54）

**日志**：`logs/gate1.log`、`logs/gate2_pubmed.log`、`logs/gate2_lit.log`、`logs/gate3.log`、`logs/gate3_human.log`

**关键全文（已读页）**
- `D:/研究生/taolab/文献/2026.10/PMID42151131_NatCommun_2026_Aboelnour.pdf` — p1/p3/p4/p10/p11：人数据仅 Macnair；OPC 反应 stage-dependent；CIL 与 RL 的 DEG 重叠最高（38 up / 16 down）。
- `D:/研究生/taolab/文献/2026.10/PMID39718981_Brain_2025_Chen.pdf` — p1：239 供体 bulk，ERD/PRD，AL non-foamy 与修复正相关、AL foamy 不相关。

**已知坑（下次直接用）**
- PubMed `efetch` 必须 `rettype=medline`；`rettype=abstract` 会让现有 parser 返回 0 条。
- 本目录的 `.tsv` 实际是**逗号分隔**，读的时候用 `sep=','` + `encoding='utf-8-sig'`。
- `Macnair col_data.txt.gz` 也是逗号分隔；`sep='\t'` 会读成 1 列。
- `wm_all_cells_meta.csv` 111 MB，只读需要的列（`lesion_type`、`individual_id_anon`、`sample_source`、`matter`、`type_broad`）。

---

## 10. 未核实事项（不要当结论用）

1. 所有期刊 IF 与 article type 政策未逐刊核 JCR / 官网。
2. Scientific Data 是否接受"零新数据 + 纯再分析"的 Data Descriptor——抽样中未找到确证案例。
3. 门1 占比为摘要正则启发式，非人工判定。
4. 54 个人类 CNS GSE 中，真正**逐样本**带分期标签的数量未知（P1 要做的就是这个）。
5. 各 GSE 的实际可用矩阵（raw counts vs 仅 processed）未逐个核。
6. Idea 2 的零模型尚未跑过，可行性未验证。
