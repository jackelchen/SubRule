---
name: filter-dedup
description: 新增分流规则 list 文件时，扫描 filter 目录下 0 开头文件里的重复规则并报告或清理。使用于用户新增 .list 文件、加分流规则、问规则有没有重复、或说去重时。不要用于修改 Clash 模板或 Quantumult 策略映射。
---

# Filter 规则去重

本仓库 `filter/` 目录下有两类 list 文件：
- **0 开头**（手动维护）：0proxy.list、0ProxyGFWlist.list、0ban.list、0direct.list 等
- **非 0 开头**（自动生成 Clash/QX ruleset）：Tmdb.list、Twitter.list、YouTube.list 等

新增非 0 开头 list 时，域名/规则可能已经在 0 开头文件里手动声明过。需要扫一遍避免重复。

## 步骤

### 1. 触发条件

- 用户说"新加了一个 .list 文件"、"帮我看看规则有没有重复"、"去重"
- 或者主动发现 filter/ 下多了一个非 0 开头 list

### 2. 运行去重脚本

```powershell
python .trae/skills/filter-dedup/scripts/dedup.py <新文件路径>
```

脚本会：
- 提取新文件中所有可识别的规则（DOMAIN、DOMAIN-SUFFIX、DOMAIN-KEYWORD、DOMAIN-WILDCARD、IP-CIDR、IP-CIDR6、GEOIP、USER-AGENT）
- 跟所有 0 开头文件逐条比对（匹配条件：rule type 相同 + value 相同）
- 输出重复清单：`[新文件 Lx] TYPE,value → 已存在于 [0开头文件 Ly]`

### 3. 报告给用户

把清单贴出来，等用户确认。常见情况：
- 只有 **1 处重复** → 直接确认后从 0 开头文件删除
- **多处重复**（比如 Tmdb 那次在 0ProxyGFWlist 和 0proxy 都有）→ 一次性删干净
- **新文件是从外部抄的**（比如 yfamilys.com）→ 大概率有大量重复，重点扫 0ProxyGFWlist

### 4. 清理动作

- 从 0 开头文件中删除重复行（用 Edit 工具逐行删，不要批量 replace_all）
- 不改新文件（新文件是唯一维护源）
- 跑 `python scripts/quanx/gen_quanx.py` 验证去重计数变化

### 5. 不要做的事

- 不改 gen_quanx.py / gen_clash.py 的全局去重逻辑
- 不改 policy_map.json
- 不动 output/ 目录
- 不等用户说"提交"就 commit

## 示例输出

```
[filter/Tmdb.list L5] DOMAIN-SUFFIX,themoviedb.org → 已存在于 filter/0proxy.list L9
[filter/Tmdb.list L6] DOMAIN-SUFFIX,tmdb.org      → 已存在于 filter/0ProxyGFWlist.list L5658
共 2 条重复，建议从 0 开头文件删除以 Tmdb.list 为唯一维护源
```
