# -*- coding: utf-8 -*-
"""Keep exactly one copy of the abstract, and point the skeleton at it.

The skeleton used to carry a ~190-word draft whose numbers (>=43% without decimals, 92
samples) diverged from the final text; two copies of an abstract are two things to drift
apart.  This script rebuilds skeleton section 2 from paper_front_matter.md, so it is safe to
re-run after any abstract edit.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fmt import word_count

sk = ROOT / "paper_skeleton.md"
t = sk.read_text(encoding="utf-8")
fm = (ROOT / "paper_front_matter.md").read_text(encoding="utf-8")
abs_txt = fm.split("## Abstract", 1)[1].split("**Keywords:**", 1)[0].strip()
n_words = word_count(abs_txt.replace("### Background", "").replace("### Results", "")
                     .replace("### Conclusions", ""))

new = """## 2. 摘要（权威文本：paper_front_matter.md，**%d 词**）

> 摘要只有一个副本，住在 [paper_front_matter.md](<F:/工作区/Others/resource_recon_20261210/paper_front_matter.md>)。本文件只保留一份带引用的副本用于校对数字，改摘要请改 front matter 后重跑 `scripts/p48_skeleton_abstract_pointer.py`。字数由 `fmt.word_count` 统一统计（空白分词与字符游程两种口径取较大者），p44 与 p45 打印同一个数。

**必须出现的四件事**：29%% 与 6%% 的对比、观测值 0.5%%、正对照、「标签附着单位」这一模型陈述。缺任何一个都会被拒在 "so what"。

**结构约束（GB）**：Background / Results / Conclusions 三段，≤250 词，不引文献；现 %d 词，余量 %d 词。

""" % (n_words, n_words, 250 - n_words)

block = "\n".join("> " + l if l.strip() else ">" for l in abs_txt.splitlines())

start = t.find("## 2. 摘要")
end = t.find("\n---\n", start)
if start == -1 or end == -1:
    raise SystemExit("skeleton section 2 not found")
t = t[:start] + new + block + "\n" + t[end:]
sk.write_text(t, encoding="utf-8")
print("rebuilt skeleton section 2; abstract words:", n_words)
