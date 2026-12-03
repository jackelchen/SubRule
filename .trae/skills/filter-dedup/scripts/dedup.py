#!/usr/bin/env python3
"""
扫描新 list 文件的规则，跟 filter/ 下 0 开头文件比对，报告重复。

用法: python dedup.py <path/to/new.list>
"""
import sys
from pathlib import Path

RULE_TYPES = {
    "DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "DOMAIN-WILDCARD",
    "IP-CIDR", "IP-CIDR6", "IP6-CIDR", "IP-ASN",
    "GEOIP", "GEOSITE", "USER-AGENT", "URL-REGEX",
    "SRC-IP-CIDR", "SRC-IP-CIDR6", "IP-CIDR,",  # 带 no-resolve 的兼容
}


def parse_list(path: Path):
    """yield (lineno, rule_type, value) 三元组。value 取第一个值（忽略策略名和额外参数）。"""
    for lineno, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("- "):
            line = line[2:].strip()
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 2:
            continue
        rtype = parts[0].upper()
        if rtype.startswith("DOMAIN") or rtype.startswith("IP-CIDR") or rtype in (
            "GEOIP", "GEOSITE", "USER-AGENT", "URL-REGEX", "IP-ASN"
        ):
            yield lineno, rtype, parts[1]


def scan_zeros(root: Path):
    """返回 dict[(rtype, value)] = (文件名, 行号)"""
    seen = {}
    for f in sorted(root.glob("0*.list")):
        for lineno, rtype, value in parse_list(f):
            key = (rtype, value)
            if key not in seen:
                seen[key] = (f.name, lineno)
    return seen


def main():
    if len(sys.argv) < 2:
        print("用法: python dedup.py <新文件路径>", file=sys.stderr)
        sys.exit(1)

    new_file = Path(sys.argv[1]).resolve()
    if not new_file.is_file():
        print(f"找不到文件: {new_file}", file=sys.stderr)
        sys.exit(1)

    root = new_file.parent

    zero_map = scan_zeros(root)

    dups = []
    for lineno, rtype, value in parse_list(new_file):
        hit = zero_map.get((rtype, value))
        if hit:
            dups.append((lineno, rtype, value, hit))

    if not dups:
        print(f"✅ {new_file.name} 无重复规则")
        return

    print(f"⚠️  发现 {len(dups)} 条重复规则（已存在于 0 开头文件）:\n")
    for lineno, rtype, value, (zfile, zline) in dups:
        print(f"  [{new_file.name} L{lineno}] {rtype},{value} → 已存在于 [{zfile} L{zline}]")
    print(f"\n建议：从 0 开头文件删除以上行，让 {new_file.name} 成为唯一维护源")


if __name__ == "__main__":
    main()
