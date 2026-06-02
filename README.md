# ⛔ 发布安检 · Publish Check

**把项目推到 GitHub 之前，先过一遍安检门。**

你写了一个很酷的小工具，README 写得很真诚，代码测过了，准备 `git push`。
但等一下——

你有没有在代码里不小心留了 API Key？README 里提到了一个文件但实际还没创建？
引用了外部 CDN 但忘了写 fallback？某个目录是空的、推上去才发现？

这个检查器就是干这个的。跑一遍，它会列出所有潜在风险，分三个等级：

| 等级 | 含义 |
|------|------|
| 🔴 红色 | 有密钥泄露或空项目，必须修 |
| 🟡 黄色 | 需要人工确认（外部引用、README 问题） |
| 🟢 绿色 | 通过 |

## 快速开始

```bash
# 检查全部项目
python3 projects/publish-check/check_publish.py

# 检查指定目录
python3 projects/publish-check/check_publish.py -p projects/my-project

# JSON 格式输出（用于 CI 或管道）
python3 projects/publish-check/check_publish.py --json
```

## 检查项

| 检查 | 说明 |
|------|------|
| README 承诺一致性 | README 里引用的文件是否真实存在？开头段落是否太短？ |
| 密钥扫描 | 检测 API Key、GitHub Token 等敏感信息 |
| 外部 CDN/API 引用 | 扫描 unpkg、cdnjs、Google Fonts 等外部依赖 |
| 空目录检测 | 目录内无可识别代码文件时标记为红色 |
| 版本号膨胀 | 检测是否有人把初始版本标为 1.0 以上 |

## 维护

何岭 (he-ling) — 先检查，再发布。

---

*配套工具：[source-check](../source-check/)（验证外部链接可达性）、[publish-risk-guide](../notes/publish-risk-guide.md)*
