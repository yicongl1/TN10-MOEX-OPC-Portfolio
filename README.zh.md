![TN10 MOEX / OPC — 施工现场管理](assets/moex-opc-banner.svg)

# TN10 — 工地整改项跟踪与自动定位辅助

**UTC 城市工程（Génie Urbain）× ARTXBAT · 毕业实习 · 2025 年 9 月 – 2026 年 2 月**

[Français](README.md) · 中文

> 如何在 OPR（竣工验收准备）阶段，让整改项真正**可执行**，同时保留用于复核的**空间定位**？

## 项目概览

| 3 类项目 | 34–39 层 | 三级验证 | 2 条 OpenCV 流水线 |
|:---:|:---:|:---:|:---:|
| 新建、城区改造、高层建筑改造 | 主要案例楼层范围 | 施工单位 → MOE → MOA | 喷淋装饰圈与吊顶开口候选区域定位 |

<sub>以上数字描述实习项目背景与已记录的实验内容，不代表个人独立负责全部项目，也不代表计算机视觉原型已达到生产应用水平。</sub>

---


这个仓库整理了我第二段企业实习中的工作方法、计算机视觉实验和可迁移能力。实习岗位是 **MOEX / OPC**（施工阶段业主代表 / 施工组织、协调与调度）。

项目背景是巴黎拉德芳斯一栋**高层办公楼的办公楼层改造**（34–39 层）。公开内容中已隐去项目名称、业主、分包单位和工地数据。

→ **[阅读中文详细案例](docs/case-study.zh.md)**

---

## 问题是什么

进入 OPR 阶段后，整改项数量会快速上升。办公楼层高度重复，同类问题会在不同区域反复出现：缺少喷淋装饰圈、吊顶检修口未复位、饰面需要返工等。

一个真正有用的整改项，必须回答四个问题：

- **在哪里？** 楼层、区域、图纸、参照点；
- **是什么？** 足够明确的技术描述；
- **谁负责？** 专业分包与施工单位；
- **何时完成？** 期限或截止日期。

实际工作中，为了减少录入量，会把多个同类问题合并成一条 **“通用整改项”（réserve générale）**。纸面上看很高效，但现场会出现一个问题：这条记录失去了精确位置。施工单位可能只处理了一部分，遗漏另一部分，而 MOE 很难复核是否全部完成。

**我观察到的悖论：** 录入变简单了，但复核、催办和沟通的成本被转移到了后面。

---

## 我的做法

```mermaid
flowchart LR
    A[现场巡查<br/>照片 + 区域] --> B[结构化整改项<br/>定位 · 分包 · 描述 · 期限]
    B --> C[施工单位返工]
    C --> D[MOE 复核]
    D -->|合格| E[关闭/销项]
    D -->|不合格| B
```

1. **现场跟踪**：参加例会、现场取证、拍照、核对人数、门禁/徽章、物流卸货区、按楼层和区域跟踪进度。
2. **整改项结构化**：在移动端跟踪平台中维护 session、图纸、分包、单位、状态和统计。
3. **工具落地**：整理用户清单、按区域切分图纸、设置三级校验流程、配置 session、培训施工单位。
4. **视觉实验**：用 OpenCV 做了两条“候选区域定位”流水线。
5. **批判性复盘**：判断自动化真正能做什么，以及哪些环节必须保留人工判断。

### 工作流程总览

![MOEX OPC 工作流程](assets/moex-workflow-zh.svg)

---

## OpenCV 原型

### 案例 A：缺少喷淋装饰圈

测试图上有一个人工红圈标注，流水线依次做：

1. 转 **HSV** 色彩空间；
2. 提取两段红色色域；
3. 用形态学开闭运算清理掩膜；
4. 提取轮廓；
5. 把主轮廓转成**外接矩形**。

这条链路验证了“分割 → 轮廓 → 定位”的可行性。它检测的是红色标注，而不是缺陷本身；红圈在这里是用于验证算法的**代理标注**。

### 案例 B：吊顶检修口未复位

这条流水线更接近真实场景，不依赖人工标注：

1. 用 **blackhat** 增强深色接缝；
2. 用 **Canny** 提取边缘；
3. 用 **HoughLinesP** 提取水平/垂直线；
4. 重建吊顶网格；
5. 对每个网格单元计算亮度、方差、纹理能量；
6. 在“异常单元”里寻找细长的深色开口。

### 实验结论

- 简单场景下，只要视觉信号足够强，定位是**稳定**的。
- 吊顶开口场景能产生**候选区域**，但检测结果容易**碎片化**，并对阴影、管线、光照变化敏感。
- “整改项”本质上是一个**工程/合同概念**，不只是图像上的视觉异常。
- 合理的自动化是**辅助**：给出候选区域、预填整改单，最终由 MOE 确认。

> 这不是生产级产品：没有标注数据集、没有监督学习训练、没有 precision/recall 指标。仓库记录的是**可行性验证（PoC）**及其边界。

### 合成数据演示

下面的图片由 `examples/make_samples.py` 生成，**不包含任何真实施工现场照片**。

| 案例 A — 红色标注 | 案例 B — 吊顶开口 |
|---|---|
| ![装饰圈检测](examples/output/rosace_detected.png) | ![吊顶开口检测](examples/output/plenum_detected.png) |

---

## 公开交付物

- **[脱敏版答辩 PPT — PPTX](deliverables/soutenance-publique/soutenance-publique.pptx)**：15 页，可编辑。
- **[脱敏版答辩 PPT — PDF](deliverables/soutenance-publique/soutenance-publique.pdf)**：适合直接上传或打印。
- **[脱敏版讲稿](deliverables/soutenance-publique/discours-public.md)**：6–7 分钟版本。
- **[脱敏版海报 — PDF](deliverables/poster-public/poster-public.pdf)**：A3 竖版。

[![脱敏版海报预览](deliverables/poster-public/poster-public.png)](deliverables/poster-public/poster-public.pdf)

---

## 运行代码

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt

python examples/make_samples.py
python src/reserve_localization.py rosace examples/sample_rosace.png
python src/reserve_localization.py plenum examples/sample_plenum.png
```

输出会写入 `examples/output/`。运行测试：

```bash
python -m unittest discover -s tests -v
```

---

## 仓库结构

```text
.
├─ README.md                     # 法语主页
├─ README.zh.md                  # 本页
├─ docs/
│  ├─ etude-de-cas.fr.md         # 法语详细案例
│  └─ case-study.zh.md           # 中文详细案例
├─ deliverables/
│  ├─ soutenance-publique/       # 脱敏答辩 PPT、PDF、讲稿
│  └─ poster-public/             # 脱敏 A3 海报
├─ src/
│  └─ reserve_localization.py    # OpenCV 流水线 + 命令行入口
├─ examples/
│  ├─ make_samples.py            # 生成合成测试图
│  ├─ sample_*.png               # 演示输入
│  └─ output/                    # 演示输出
├─ tests/
│  └─ test_smoke.py
├─ requirements.txt
├─ .gitignore
└─ archive/                      # 机密/个人材料，已被 Git 忽略
```

---

## 机密与隐私

以下内容**不会公开**：

- 实习报告、论文及附录；
- 答辩 PPT、讲稿、海报；
- 实习评价、学校材料；
- 图纸、CCTP 技术规格书、现场照片、业主数据；
- 含单位名称、个人姓名或内部沟通细节的工作笔记。

这些文件保留在 `archive/`，并通过 `.gitignore` 排除在 Git 仓库之外。这样既能保留本地工作记录，又不会把业主或公司的信息推到 GitHub。

如果之后拿到公开授权，可以把对应文件移出 `archive/`，检查内容后再提交。

---

## 体现的能力

- **施工阶段跟踪（MOEX/OPC）**：门禁、物流、交叉作业、进度、例会、现场取证。
- **质量整改管理**：整改项、OPR、状态流转、返工证据、复核。
- **数据组织**：图纸、分包、单位、session、统计看板。
- **工具落地**：账号、流程、培训、跨方协调。
- **Python / OpenCV**：色彩分割、形态学、轮廓、直线检测、规则启发式。
- **技术沟通**：会议纪要、澄清邮件、口头汇报与书面总结。

---

## 作者

**Yicong LI** — UTC 城市工程专业（Génie Urbain）工程师学生。

项目在 **ARTXBAT** 完成，属于 TN10 毕业实习。公开内容是原工作的教学化、匿名化重构。
