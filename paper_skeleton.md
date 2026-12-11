# 论文骨架：MS 病灶标签的测量学审计

- 日期：2026-12-11（**v2.8**；v2.7 补参考文献/Fig3B/ATAC 映射、v2.6 写 Introduction/Methods/Discussion、v2.5 写 Methods/Discussion/cover letter、v2.4 写 Results 1/2/3/5、v2.3 同轮、v2.2 六图、v2 同日、v1 2026-12-10）
- 状态：**Genome Biology 投稿稿已组装，差 6 项人工元数据**（[manuscript_genome_biology.md](<F:/工作区/Others/resource_recon_20261210/manuscript_genome_biology.md>)）：六图 + Background + Results 六节 + Discussion + Conclusions + Methods + Declarations + 图注 + Table 1 + 20 条参考文献；摘要 **237 词**（三段式，上限 250，余量 13 词）；核对 **168 条主张 168 OK**；逐节数字审计 **517 个 token、0 未溯源**（含 Conclusions）；门户 15 项全过；pytest 12 项全过；百分比十进制四舍五入（**28.8 / 16.3 / 5.9**）；**`reproduce.ps1` 8 步全绿（18 秒）**
- 正文总量（去掉引文编号后）：Background 717 + Results 4,639 + Discussion 1,288 + Conclusions 263 + Methods 2,256 = **9,163 词**
- 新交付：参考文献 [references.tsv](<F:/工作区/Others/resource_recon_20261210/data/references.tsv>)（20 条，PubMed/arXiv/Crossref 逐条核对）、引文映射 [citation_map.tsv](<F:/工作区/Others/resource_recon_20261210/data/citation_map.tsv>)、Fig 3B marker 热图（[p42](<F:/工作区/Others/resource_recon_20261210/scripts/p42_marker_heatmap.py>)）、ATAC 映射核验（[p43](<F:/工作区/Others/resource_recon_20261210/scripts/p43_atac_map_check.py>)）、投稿检查 [p45](<F:/工作区/Others/resource_recon_20261210/scripts/p45_manuscript_check.py>)
- v2.8 新增：元数据流水线（[p49](<F:/工作区/Others/resource_recon_20261210/scripts/p49_apply_metadata.py>) + 三张表 + 假作者往返自测）、字数唯一性检查（[p50](<F:/工作区/Others/resource_recon_20261210/scripts/p50_count_probe.py>)）、可发布仓库（`git init`、`.gitignore`、`LICENSE`、`README.md`、`reproduce.ps1`）。本轮修了三个真 bug：**溯源脚注整段泄入正文**（约 170 词、10 处）、**“## Background” 子串匹配到摘要里的 “### Background”**（正文计数虚高 255 词）、**p47 边界正则不容忍换行**（同步静默失败）
- C5 前提已核，并从「供体内」升级为「切片内」：从 DCC 文件名与 `<Scan_Attributes>`（plate + well）解出 **5 张切片**；**23/23 MS 供体**的病灶与 NAWM ROI 有同切片配对，**106/118 病灶 ROI（89.8%）** 落在与该供体 NAWM 共享的切片上（**20/23** 供体全部如此）；全库 232 ROI / 26 供体，3 个对照仅 NAWM。仍无 X/Y 坐标，所以**相邻性未记录**；且一张切片承载 5–7 个供体，切片本身是必须建模的批次
- 依据：[report.md](<F:/工作区/Others/resource_recon_20261210/report.md>)、[pilot_report.md](<F:/工作区/Others/resource_recon_20261210/pilot_report.md>)、[pilot_round2.md](<F:/工作区/Others/resource_recon_20261210/pilot_round2.md>)、[pilot_round3.md](<F:/工作区/Others/resource_recon_20261210/pilot_round3.md>)、[pilot_round4.md](<F:/工作区/Others/resource_recon_20261210/pilot_round4.md>)、[pilot_round5.md](<F:/工作区/Others/resource_recon_20261210/pilot_round5.md>)
- 图：[Fig1_material_basis.png](<F:/工作区/Others/resource_recon_20261210/figures/Fig1_material_basis.png>)、[Fig2_variance.png](<F:/工作区/Others/resource_recon_20261210/figures/Fig2_variance.png>)、[Fig3_substates.png](<F:/工作区/Others/resource_recon_20261210/figures/Fig3_substates.png>)、[Fig4_detection_floor.png](<F:/工作区/Others/resource_recon_20261210/figures/Fig4_detection_floor.png>)、[Fig5_modalities.png](<F:/工作区/Others/resource_recon_20261210/figures/Fig5_modalities.png>)、[Fig6_transfer.png](<F:/工作区/Others/resource_recon_20261210/figures/Fig6_transfer.png>)
- 表：[table1_staged_resources.tsv](<F:/工作区/Others/resource_recon_20261210/data/table1_staged_resources.tsv>)
- 形态：**测量学审计（measurement audit）**，resource 通道
- 一句话：MS 领域用一条六期病灶轴组织结论，但这条轴在供体残差上只解释 0.5% 的 OL 转录组，而**最好的公共设计也要 28.8% 的真实效应才能被 80% 功效检出**；同一批组织换成「病灶区带」标签，地板降到 **5.9%**——**地板是标签贴在哪里决定的，不是组织或平台决定的**。
- 第二个交付物（v2.1 新增，v2.2 扩展）：`stagemde transfer`——带弃权的共形迁移器。**粗轴能迁移（诊断 0.946、脑库 0.739），病灶内部的四个分期迁移不了（0.290 vs 0.339，p=0.25）**；跨研究更彻底——用 Macnair 训练、GSE118257 测试，六分类 **0.188 vs 0.312**（p=0.51，15/16 答 NAWM），反向 **0.210 vs 0.339**（62 个样本全答 CIL）。同一批特征的**队列身份可解码到 0.991**，所以失败在标签而不在管道。

---

## 0. 结构性决定：这不是「阴性结果论文」，也不是「又一个图谱」

v1 的落点是「分期测不到」。v2 必须往前一步，否则会被读成"没找到东西"：

**同一个领域、同一类组织、更少的供体，换一种标签就能把可检出下限从 28.8% 压到 5.9%。** 这说明限制来自**标签的附着单位**（整块组织 → 与供体、脑库、手术批次纠缠）而不是样本量或平台。这一条可证伪、可推广，而且直接告诉别人该怎么设计下一个研究。

三件事因此被固定：

1. 头条是**两个数字的对比**（28.8% vs 5.9%），不是 p 值；
2. 必须交付**可复用的东西**（MDE 工具 + 10 个资源的台账 + 设计表），否则只是评论；
3. 必须有一个**正对照**证明方法不瞎（GSE277430 的 OLIGO 27.1 个百分点、p=0.0006）。

---

## 1. 标题

| # | 标题 | 判断 |
|---|---|---|
| **1** | **Where a lesion label sits sets what a study can see: a 29% detection floor for MS lesion-stage studies, 6% for lesion-zone studies** | 两个数字进标题，把机制写进去；略长，可压副标题 |
| 2 | The multiple sclerosis lesion-stage axis has a 29% detection floor | 短、好记，但只讲了否定的一半 |
| 3 | Donor identity, not lesion stage, dominates the transcriptome of MS white matter | 更抓人，但 donor 主导是别人已说过的 |
| 4 | stagemde: a minimum-detectable-effect audit of donor-blocked designs | 只有工具 → 投 Briefings in Bioinformatics |

**推荐 #1 的压缩版**：主标题 `Where a lesion label sits sets what a study can see`，副标题 `a 29% detection floor for MS lesion-stage studies and 6% for lesion-zone studies`。running title：`Label placement sets the detection floor`。

标题用两位有效数字（29% / 6%），正文用一位小数（28.8% / 5.9%）；两者是同一批数的不同精度，不是冲突。审稿人若要求全文一致，把标题改为 28.8% / 5.9% 即可，不需重算。

理由：审稿人记得住「29% vs 6%」这一对数字，而这对数字本身就是结论、是方法、也是别人的设计要对的标尺。

---

## 2. 摘要（权威文本：paper_front_matter.md，**237 词**）

> 摘要只有一个副本，住在 [paper_front_matter.md](<F:/工作区/Others/resource_recon_20261210/paper_front_matter.md>)。本文件只保留一份带引用的副本用于校对数字，改摘要请改 front matter 后重跑 `scripts/p48_skeleton_abstract_pointer.py`。字数由 `fmt.word_count` 统一统计（空白分词与字符游程两种口径取较大者），p44 与 p45 打印同一个数。

**必须出现的四件事**：29% 与 6% 的对比、观测值 0.5%、正对照、「标签附着单位」这一模型陈述。缺任何一个都会被拒在 "so what"。

**结构约束（GB）**：Background / Results / Conclusions 三段，≤250 词，不引文献；现 237 词，余量 13 词。

> ### Background
>
> Multiple sclerosis single-cell studies organise their conclusions along a six-stage lesion
> axis, from active to chronic inactive. Whether that axis can carry those claims has never been
> calibrated. We audited every public resource with per-sample lesion labels.
>
> ### Results
>
> Of 54 public human CNS datasets, 9 annotate a lesion stage per sample, but only 3 do so at
> single-cell resolution on the activity axis, with 4, 4 and no MS donors. In the largest
> resource (335,694 nuclei, 47 donors), stage explains 0.5% of oligodendrocyte variance after
> donor (p = 0.80) while donor explains 64.8% (p < 0.002); the null holds in all seven
> oligodendrocyte substates and in composition. The best activity-axis design detects a 28.8%
> stage effect with 80% power (16.3% for a pre-specified contrast), whereas a lesion-zone
> resource in the same tissue, with 21 fewer donors, reaches 5.9%. A cortical demyelination
> control detects a 27.1-point compositional shift (p = 0.0006). A donor-blocked classifier
> recovers diagnosis (0.946) and brain bank (0.739) but not the stage order inside lesions
> (0.290 versus 0.339), and across cohorts predicts a constant while cohort identity remains
> decodable (0.991).
>
> ### Conclusions
>
> The detection floor is set by where the label is attached, not by sample size or platform:
> whole-lesion labels encode donor, bank and batch, whereas within-section zone labels do not.
> Studies should report that floor, and lesion biology should be designed around within-donor
> contrasts. We release the tool, design tables and crosswalk that make this
> checkable before data collection.

---

## 3. 主张阶梯（每条 = 一个统计量 + 一个反事实）

| # | 主张 | 证据 | 反事实（这条不成立时文章怎么变） |
|---|---|---|---|
| **C1** | 支撑这条轴的材料本身就薄 | 54 → 9 有逐样本标注 → **3** 个在活动度轴 + 单细胞（供体 4 / 4 / 未暴露）；**10/54 无 series matrix**；活动度轴上只有 4 个资源报告供体数，中位 **5.5** | 若材料充足，则"没人检验过"变成"检验过且成立"，全文作废 |
| **C2** | 在供体残差上，分期不携带可检测的细胞状态信息 | 唯一 stage **0.005**，p=**0.804**（置换 500 次）；donor **0.648**，p<0.002；7 个 MOL 亚簇 **0/7**，中位 −0.019 | 若亚簇层有信号，C2 降级为"细胞类型颗粒度的问题" |
| **C3** | 这不是功效不足，是设计的可检出下限太高 | 最佳活动度设计 MDE₈₀ **28.8%**（1 df **16.3%**）；公共 GEO 活动度设计 **≥43.1%**（1 df ≥35.6%），且最有利的两个不暴露供体 ID（MDE 为乐观值）；3 个设计不可达（峰值功效 0.60–0.69） | 若多数设计 MDE₈₀ <10%，C2 只能读成"效应确实极小"，批评对象消失 |
| **C4** | 阴性不是方法失灵 | 正对照：脱髓鞘 vs 髓鞘化皮层 OLIGO **0.079 vs 0.350**（Δ−0.271），**p=0.0006**；两点预测：MDE₈₀ **0.243** vs 观测 0.271 → 命中；MDE₈₀ **0.038** vs 观测 0.018（OPC，p=0.70）→ 未达，不显著 | 无正对照，C2 可被一句"你的组成检验本来就看不见"推翻 |
| **C5** | **地板由标签的附着单位决定** | 同一疾病、同类组织：区带标签 **5.9%**（232 区域 / 26 供体；23/23 MS 供体各贡献两侧）vs 活动度标签 **28.8%**（92 样本 / 47 供体）；区带设计供体更少却低 5 倍 | 若区带资源换成活动度标签后地板不变，则 C5 被推翻——这正是它可证伪的地方 |
| **C6** | 一个标签不携带排序，就迁移不了；而迁移器能说出来 | 供体阻断 + 共形弃权：诊断 **0.946**、脑库 **0.739** 可迁移；病灶内 4 期 **0.290 vs 0.339**（p=0.25）；跨研究 Macnair→GSE118257 **0.188 vs 0.312**（p=0.51，15/16 答 NAWM）、反向 **0.210 vs 0.339**（62/62 答 CIL）；α=0.1 时 stage 预测集 = 5.96/6（弃权率 1.00）；CIL **0/13** 被召回（仅 3 次被预测成 CIL）；留一脑库 UK **0.095 vs 0.381**；**队列身份本身 0.991**（机会 0.852）→ 失败在标签不在管道 | 若病灶内分期能迁移，则 C2/C5 的机制解释错，必须改回「分期确实携带信号但被供体掩盖」 |

**推论**（讨论，不是主张）：既然标签贴在哪里决定能看见什么，**分期相关的问题应改问「哪个区带」而不是「哪一期」**；细胞状态的问题必须用供体阻断设计并报 MDE。

---

## 4. 图（已出图，几何自检 0 重叠 / 0 越界）

### Fig 1｜材料基础 —— [PNG](<F:/工作区/Others/resource_recon_20261210/figures/Fig1_material_basis.png>)

| 面板 | 内容 | 数据 |
|---|---|---|
| A | 漏斗 **54 → 9 → 3**，右侧标「10 of 54 无 series matrix」 | `p1_class_summary.json`、`table1_staged_resources.tsv` |
| B | 每个资源的 MS 供体数，按标签轴分色；空心三角 = 未暴露 | `table1_staged_resources.tsv` |
| C | 分期 × 脑库马赛克（CAL 17/17 Amsterdam、AL 20/21；V=0.55） | `fig1c_stage_bank.tsv` |
| D | 10 个无 series matrix 的数据形态：4 单一矩阵 / 5 per-sample RAW / 1 仪器输出 | `p1c_404_audit.tsv` |

> **结论句**：*Nine public datasets annotate lesions per sample, but only three do so at single-cell resolution on the activity axis, and the two with donor identifiers have four MS donors each.*

### Fig 2｜最大的资源里，谁在解释转录组 —— [PNG](<F:/工作区/Others/resource_recon_20261210/figures/Fig2_variance.png>)

| 面板 | 内容 | 数据 |
|---|---|---|
| A | 7 个细胞类型的方差分解堆叠条（唯一 stage / 唯一 donor / shared / 未解释），按唯一 donor 排序 | `p2_variance_summary.json` |
| B | OL 的唯一 stage 500 次置换零分布，观测 0.5% 低于零均值 0.9%（p=0.80）；框内标注 donor 64.8%、零均值 8.5% | `p25_null.json` |
| C | OL 前 20 PC 的调整 R²：donor 在每个成分上占优，stage 接近零 | `p2_variance_OL.tsv` |
| D | 7 个细胞类型在同一平面：唯一 stage（≤2.4%）vs 唯一 donor（62–76%） | `p2_variance_summary.json` |

> **结论句**：*After donor is removed, lesion stage explains 0.5% of oligodendrocyte variance — below the permutation null mean (p = 0.80) — while donor explains 64.8% (p < 0.002).*

### Fig 3｜不是 pseudobulk 把信号平均掉了 —— [PNG](<F:/工作区/Others/resource_recon_20261210/figures/Fig3_substates.png>)

| 面板 | 内容 |
|---|---|
| A | 7 个 MOL 亚簇的唯一 stage（0/7，中位 −0.019）vs donor R²（六个 0.51–0.64；Oligo_F 13 样本/5 供体、0.25，单独标注） |
| B | 六态映射得分热图（Oligo_A–G 全为 MOL，领先 0.75–1.71） |
| C | 组成：细胞加权（AL 4.3% → RL 3.1%）vs 供体加权（4.8% → 3.0%）；供体内间隔 3.1 点，Amsterdam KW p=0.78 | `p2d_composition.json`、`p26_opc_weighting.tsv` |
| D | 供体 × 分期 OPC 占比散点（73 组） |

> **结论句**：*The null survives both checks: none of seven MOL substates carries stage information, and the OPC share declines by 1.8 points from active to remyelinating lesions — less than one between-donor SD (3.1 points) and not distinguishable from zero (KW p = 0.78).*

### Fig 4｜地板 —— [PNG](<F:/工作区/Others/resource_recon_20261210/figures/Fig4_detection_floor.png>)

| 面板 | 内容 | 数据 |
|---|---|---|
| A | **主图**：10 个资源按 MDE₈₀ 排序，按标签轴分色，30% 参考线；不可达用斜线柱标出 | `table1_staged_resources.tsv` |
| B | 每个资源的 MDE₅₀ → MDE₈₀ 哑铃（两个总体尺度边界） | 同上 |
| C | Macnair 功效曲线：观测 0.5%、MDE₈₀ 28.8%、区带地板 5.9% 参考线 | `p8_macnair_curve.json` |

> **结论句**：*Only one staged resource resolves effects below 30%, and a zone-labelled resource in the same tissue resolves 6% — with fewer donors.*

### Fig 5｜跨模态与正对照 —— [PNG](<F:/工作区/Others/resource_recon_20261210/figures/Fig5_modalities.png>)

| 面板 | 内容 |
|---|---|
| A | snATAC：LSI2–12 的 lesion vs NAWM R²=0.126，零分布 p95=0.470 → 只能排除 >47% |
| B | Visium 组织级：8 病灶 : 4 对照，R²=0.225，p=0.089（3 个对照含皮层、df=4） |
| C | 皮层正对照：OLIGO 0.079 vs 0.350，精确置换 p=0.0006 |
| D | MDE 预测 vs 实测两点 |

> **结论句**：*At the chromatin level the axis is untestable with current data; where a large compositional effect genuinely exists, the same tests detect it.*

### Fig 6｜迁移与弃权 —— [PNG](<F:/工作区/Others/resource_recon_20261210/figures/Fig6_transfer.png>)

| 面板 | 内容 | 数据 |
|---|---|---|
| A | 选择性预测曲线：应答比例 vs 应答者准确率（stage 曲线全程贴住基线，诊断全程近顶） | `p19_selective_curve.tsv` |
| B | stage 混淆矩阵：**CIL 召回 0/13**（仅 3 次被预测成 CIL），WM 11/13 被认出 | `p19_confusion_stage6.tsv` |
| C | 共形集合大小 vs α：α=0.1 时 stage 集合 = 全部 6 类 | `p20_alpha_sweep.tsv` |
| D | 留一脑库：stage 迁移落在随机线之下 | `p20_lobo.tsv` |
| E | 跨研究迁移：六分类 **0.188 vs 0.312**、病灶内四期 **0.375 vs 0.375**、反向 **0.210 vs 0.339**，而队列身份 **0.991 vs 0.852**（空心 = 目标集多数类基线） | `p25_crosscohort.json` |

> **结论句**：*A donor-blocked classifier recovers the coarse axes — diagnosis 0.946, brain bank 0.739 — but not the stage ordering inside lesions (0.290 vs 0.339), and across studies it answers a constant (0.188 vs 0.312) while cohort identity remains decodable at 0.991.*

---

## 5. 表

| 表 | 内容 | 状态 |
|---|---|---|
| **Table 1** | 10 个分期资源的台账：资源 / 样本 / MS 供体 / 标签轴 / 标签数 / 模态 / 设计 / df / MDE₅₀ / MDE₈₀ / 1-df MDE₈₀ / 最小可显著样本 R² / 备注 | **已生成** [TSV](<F:/工作区/Others/resource_recon_20261210/data/table1_staged_resources.tsv>) + [MD](<F:/工作区/Others/resource_recon_20261210/data/table1_staged_resources.md>) |
| Table 2 | 方差分解：细胞类型 × stage / donor / bank / 唯一 stage / 唯一 donor / p | **不单独出表**；数据在 Fig 2 与 `p2_variance_summary.tsv` |
| Table 3 | 六态映射得分（Oligo_A–G + OPC_1/2） | **不单独出表**；数据在 Fig 3B、`p2c_ol_sixstate.tsv` 与 `p42_fig3b_marker_heatmap.tsv` |

---

## 6. 章节结构与字数（9,163 词正文 + 6 图）

| 节 | 字数 | 主题句 |
|---|---|---|
| Background | **717（已写）** | 一条六期轴支撑了三层结论；它从未被当成仪器校准过。三个问题：材料够不够、信号在不在、功效够不够。 |
| Results 1（Fig 1, Table 1） | **568（已写）** | 54 → 9 → 3；两个有供体 ID 的单细胞活动度资源各只有 4 个 MS 供体；10/54 连 matrix 都没有。 |
| Results 2（Fig 2） | **795（已写）** | 在最大资源里，扣掉供体后分期解释 0.5%，低于随机（p=0.80），供体解释 65%。 |
| Results 3（Fig 3） | **680（已写）** | 亚簇层 0/7；组成层从活动期到修复期降 1.8 点，不到一个供体 SD，检不出。 |
| Results 4（Fig 4, Table 1） | **1,137（已写）** | 十个设计放到同一把尺子上：活动度轴 28.8% 起，公共 GEO 全部 ≥43%（1 df ≥36%）或不可达；区带轴 5.9%。 |
| Results 5（Fig 5） | **593（已写）** | 表观层测不了；正对照显示方法看得见 27 个百分点的组成差。 |
| Results 6（Fig 6） | **866（已写）** | 换一种问法——能不能预测？——结论一致：粗轴（诊断/脑库）能被预测，病灶内的分期不能，跨研究更失败，而弃权率本身就是答案。 |
| Discussion | **1,288（已写）** | 标签贴在整块组织上，就把供体、脑库、手术批次一起编码进了「分期」；三条建议见下。 |
| Conclusions | **263（已写）** | 轴从未校准；出路是设计而非更多数据；工具已交付。 |
| Methods | **2,256（已写）** | 普查两路发现、DCC 切片几何、pseudobulk/方差、MDE 两尺度、组成、迁移、跨队列、软件与审计。 |

**Discussion 的三条建议**：

1. **报 MDE**：任何分期结论附 `MDE₅₀`/`MDE₈₀`（一行命令）；引样本 R² 时同时报 `r2_threshold_sample` 并说明是另一个尺度。
2. **换附着单位**：把标签贴到同一供体内可对比的结构（区带/边界），而不是整块组织——这是 28.8% → 5.9% 的来源。
3. **每供体 ≥2 样本**：1 样本/供体时供体与分期完全混杂（GSE277430），供体方差不可剥离。

**一句关于预测的话**：如果一个新资源声称分期特异，让它先跑 `stagemde transfer`——如果同一条管道对诊断与脑库能到 0.9/0.7，而对分期只在弃权率 100% 时保持 90% 覆盖，那它测到的很可能是「病灶 vs 对照」而不是分期排序。

---

## 7. 目标期刊：Genome Biology（已选定，Research article）

已从期刊官网核实（2026-12-11，`logs/gb_guidelines.txt`、`gb_research.txt`、`gb_home.txt`）：

- **JIF 9.2（2025）；5-year JIF 13.7（2025）**。早前「10–13 分」是经验估计，已作废。
- 文章类型 **Research**；摘要 **≤250 词**，必须分 **Background / Results / Conclusions** 三段，不引文献；关键词 3–10。
- 正文顺序 **Background → Results → Discussion → Conclusions → Methods**；Methods 在 Conclusions 之后。
- 图题 **≤15 词**、图注 **≤300 词**；参考文献 BMC 风格；Declarations 七项必填。
- APC £3790 / $5690 / €4690；许可 CC BY 或 CC BY-NC-ND；first decision 中位 13 天。

**备选与换刊条件**：Genome Medicine（补临床分层落点）；Cell Reports（走 Resource 通道，接受度更稳）；Nature Communications 只在补出可复现的正结果后才考虑；Briefings in Bioinformatics / GigaScience 退到「只要工具」。

---

## 8. Methods 骨架

1. **数据获取与普查**：GEO series matrix 头部逐字段解析；**两种发现方式并用**（键名匹配 + 值匹配，后者抓到 GSE279180 的 `genotype` 与 GSE281805 的 `location`）；54 个数据集的纳入/排除；供体字段优先级（`case id` > 题名前缀 > 不猜）。
2. **方差分解**：pseudobulk（每样本每细胞类型；主分析不设核数下限，亚簇分析要求 ≥20 核/样本）→ log2(CPM+1) → ≥50% 样本表达 → PCA20 → 逐 PC 调整 R² → 按特征值加权 → **唯一 R² = Σⱼ wⱼ[R²_adj(stage+donor) − R²_adj(donor)]**（与 MDE 的总体 ρ 同尺度）；置换 500 次。
3. **MDE**：在供体残差空间模拟总体效应量 ρ（单潜变量方向，取可检验子空间主方向）→ 真实置换流程 → 50%/80% 功效对应 MDE₅₀/MDE₈₀；`between` 模式用于 1 样本/供体的设计；闭式非中心 F 仅作校核。**两个尺度分开报**：MDE 是总体 ρ；`r2_threshold = df₁F_crit/(df₁F_crit+df₂)` 是最小可显著**样本** R²（Macnair 20.2%），零期望 df₁/m≈8.9%，不可与 ρ 并列。
4. **组成**：供体 × 分期聚合（≥100 核/组）；小样本用穷举精确置换而非 Mann-Whitney。
5. **可复现**：`stagemde` v1.3（`pyproject.toml` 可安装：`pip install .` → `stagemde` console script；`stagemde selftest` 重算 12 张内置设计表，确定性部分逐位相等、MDE80 容差 0.08；12 项 pytest）+ 12 张设计表 + 全部中间表；一行命令复现 Table 1。
6. **迁移（transfer）**：pseudobulk 每样本×细胞类型；特征取训练折内方差前 `--n-hvg` 基因并用训练统计量 z-score；多项逻辑回归；**GroupKFold 按供体阻断**；弃权用 split-conformal（APS），校准供体单独切分，τ 取 `(n+1)(1-α)/n` 分位数，多类集合即弃权；置换零分布打乱标签但保留供体块（60 次）；留一脑库时**校准单元仍为供体**（否则校准集会退化成被留出的同质批次）。
7. **跨研究迁移**：Macnair OL pseudobulk（92×16,622）与 GSE118257（16 samples × 21,581 genes，Oligo 核 ≥30/样本）取基因交集 **12,510**；标签一一映射（WM↔Ctrl、NAWM↔NAWM、AL↔A、CAL↔CA、CIL↔CI、RL↔RM）；在源队列内切 1/3 供体作校准（64 训练 / 28 校准），目标队列不参与任何拟合；**反向**（GSE118257 8 个病灶样本 → Macnair 62 个）与**队列身份对照**（合并 108 样本，GroupKFold 按供体）作为可解码性上界；置换零分布 200 次打乱**训练**标签。

---

## 9. 审稿人最可能打的五处

| 质疑 | 预备回答 | 补数据？ |
|---|---|---|
| "pseudobulk 把状态平均掉了" | 7 个 MOL 亚簇 0/7，中位 −0.019，donor 0.51–0.64。**层次写明**：亚簇检验是支持性证据（统计量是 15 PC 加权平均，零分布窄 ≠ 能检出小效应）；定量地板只由 pseudobulk 单向量检验给出 | 不需要 |
| "分类器明明能从表达预测分期（0.370 > 0.228，p=0.016）" | 这 0.370 全部来自「对照 vs 病灶」：WM 11/13 被认出，**CIL 召回 0/13**（仅 3 次被预测成 CIL）；把对照类拿掉、只在病灶内做 4 分类，准确率回到 0.290 vs 0.339（p=0.25）。因此 6 分类准确率不是分期排序可迁移的证据，而恰是 C6 的证据 | 不需要 |
| "阴性是因为没功效" | 这正是贡献：MDE₈₀ 28.8%、MDE₅₀ 18.2%，工具让人自查 | 不需要 |
| "你的组成检验本来就看不见" | 正对照 Δ=0.271、p=0.0006；两点预测：MDE₈₀ 0.243 < 0.271 命中，MDE₈₀ 0.038 > 0.018 不显著（p=0.70）——同一框架既看得出大效应也看得出小效应不够 | 不需要 |
| "只有白质、只有 10x 3′" | 承认；补 snATAC（47% 地板）与 Visium（0.225, p=0.089）两个正交模态 | 不需要（已做） |
| "跨研究迁移失败是不是基因交集太小 / 没做批次校正？" | 同一套特征在**队列身份**上能到 **0.991**（机会 0.852，覆盖率 0.99，弃权 0）——降维和分类器都不弱，弱的是标签；12,510 个共享基因对 2,000 个 HVG 足够。而且反向迁移（GSE118257→Macnair，全答 CIL）失败方向对称，不能归因于某一个队列的 QC | 不需要 |
| "区带 5.9% 与活动度 28.8% 不可比" | 二者用同一统计量、同一工具、只吃标签；差异来自设计（**同切片/同供体内** vs 供体间对比），不是平台——这正是 C5。**限制要写满三句**：区带资源是 GeoMx AOI，与 snRNA 不同平台；DCC 无 X/Y 坐标，相邻性仍未测量；共享切片承载 5–7 个供体，切片即批次。可写的是：DCC 几何解出 5 张切片，**23/23** 供体有同切片配对、**106/118（89.8%）** 病灶 ROI 落在共享切片上 | 不需要，但必须写限制 |
| "GEO 的 43% 是不是被低估/高估" | GSE279181 与 GSE279180 都**不暴露供体 ID**，between 模式假设 1 样本/供体；若真实供体更少，MDE 只会更大。所以 43% 是**乐观下界**，方向对结论有利 | 不需要，但必须写 |

---

## 10. 投稿前 gap 清单

| # | 缺什么 | 工作量 | 影响 |
|---|---|---|---|
| ~~1~~ | ~~带弃权的分期迁移器~~ **已完成（v2.1）**：`stagemde transfer`，训练/验证于 Macnair，参数与结果见 Fig 6 | — | — |
| ~~3~~ | ~~工具打包~~ **已完成**：`pyproject.toml` + console script + `selftest`（12/12）+ 12 项 pytest；wheel 含 13 张设计表 | — | — |
| ~~2~~ | ~~Fig 2 / Fig 3 / Fig 5 出图~~ **已完成（v2.2）**：六图全部 PNG+PDF、几何自检 0/0 | — | — |
| ~~4~~ | ~~Fig 2C 逐 PC 分解图~~ **已完成**：Fig 2C | — | — |
| ~~5~~ | ~~六态 marker 热图（Fig 3B 原始矩阵）~~ **已完成（v2.7）**：Fig 3B 改为 20 基因 × 10 簇热图；7 个 Oligo 簇 MBP/PLP1/MOG 全高，OPC 基因在 Oligo 簇最高 z = −0.48；argmax 判簇有图可查 | — | — |
| ~~6~~ | ~~ATAC barcode→样本映射验证~~ **已核（v2.7，可验证部分）**：9 个 suffix 与 series matrix 样本顺序一致；每 suffix 细胞数与 SRA spots 相关 ρ=0.70（p=0.036）；峰谱上同供体样本平均 r=0.45 vs 异供体 0.27。**无 genotype demultiplexing，仍不能证明 aggr 顺序**——Methods 已把这一层写成显式假设 | — | — |
| ~~11~~ | ~~作者、单位、通讯作者、邮箱、Funding、贡献声明~~ **已建流程（v2.8）**：三张表 `data/submission_info.tsv` / `submission_authors.tsv` / `submission_affiliations.tsv` 是唯一来源；`p49_apply_metadata.py` 校验后渲染标题页、Declarations、cover letter 签名、`CITATION.cff` 与 `submission_title_page.txt`；`p49_selftest.py` 用假作者跑通全链路并逐字节还原；空字段时 p49 拒绝写入、`p45 --submission-ready` 报 6 处占位符。**仍需真人填 6 项** | 填表 10 分钟 | 投稿前唯一剩余阻塞 |
| ~~12~~ | ~~代码仓库 URL / DOI 与门户托管地址~~ **仓库已建（v2.8）**：`git init` + 两次提交，`.gitignore` 排除 315 MB 原始下载（`data/gse*/`、`*.h5`、`*.npz`、`*.tar`、`*.gz`），提交体积 13.2 MB / 335 文件；`README.md`、`LICENSE`（MIT + CC BY）、`.gitattributes`、`reproduce.ps1` 已就位。**存档包已可一键生成（v2.9）**：`p52_zenodo_package.py` → `dist/stagemde_v1.3.0_zenodo.zip`（334 文件 / 3.7 MB，固定时间戳 + 排序文件表 → 两次运行同字节，内含逐文件 SHA256 的 MANIFEST）；`.zenodo.json` 由 p49 从同一份元数据生成。**仍缺远端 URL 与 DOI** | 推远端 + Zenodo 即得 | Availability 里的 URL 由 p49 填入 |
| ~~13~~ | ~~图注中的内部文件名~~ **已解决**：图注改为 “source data provided”；并由 p45 新增硬门禁——正文出现 `*Numbers:`、`Word count:` 或反引号包裹的 `.tsv/.json/.npz/.rds` 即失败。该门禁上线时抓到**溯源脚注整段泄漏进正文**（10 处、约 170 词），`p44` 已改为整段剥离 | — | — |
| ~~7~~ | ~~GSE281805 的 AOI 是否来自同一组织块~~ **已查（v2.2）**：表头无 block/slide/坐标字段；但 **23/23 MS 供体各有 ≥4 NAWM + ≥4 病灶 ROI**，同供体配对成立。**C5 措辞改为「供体内对比」，不再写「同一块内」** | — | — |
| ~~8~~ | ~~真实跨队列迁移（Macnair → GSE118257）~~ **已完成（v2.2）**：0.188 vs 0.312（p=0.51）；反向 0.210 vs 0.339；队列身份 0.991 | — | — |
| ~~9~~ | ~~临床/病理可实现性~~ **已写（v2.5）**：Discussion 明确「约束是取材不是技术」——同一张切片可同时携带病灶与 NAWM（23/23 供体），但组织块必须同时含两者且需在切片消耗前选定；活检或跨块取材无法回溯补救 | — | — |
| ~~10~~ | ~~Introduction 未写~~ **已写（v2.6）**：683 词，三问结构 +「地板由标签位置决定」的预告 | — | — |

---

## 11. 写作顺序

1. **先写 Results 4（Fig 4）**——28.8% vs 5.9% 是全文中枢；写不通说明故事不成立。
2. 再写 Results 1（Fig 1），它是"为什么需要校准"的动机。
3. 然后 Results 2/3（Fig 2/3），照 Table 2 填空。
4. Results 5 与 Results 6 最后写：前者负责"方法不瞎"，后者负责"换一种问法结论不变"。
5. Discussion 只写三条建议 + 一个测量模型陈述。

**判断标准**：如果写 Results 4 时说不出"这个数字让读者改变什么设计"，就不要投稿，先回去做迁移器。

---

## 12. 一句话版本（cover letter）

> We calibrated the lesion-stage axis that most MS single-cell papers are organised around: the best public design cannot resolve effects below 29% of within-donor variance, while a lesion-zone resource in the same tissue resolves 6% with fewer donors — the detection floor is a property of where the label is attached. We release `stagemde`, an installable tool that computes a design's floor from two columns of labels, and a donor-blocked transfer harness that recovers diagnosis and brain bank but refuses to assign a stage: at 90% coverage its prediction set is the entire label space. Both halves are one command, and both ship with the design table they reproduce.
