from pathlib import Path
import argparse, re, urllib.request
ROOT = Path(__file__).resolve().parents[1]
SOURCES = ['https://raw.githubusercontent.com/viewer12/OverseasAI.list/main/rule/QuantumultX/OverseasAI/OverseasAI.list', 'https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/QuantumultX/OpenAI/OpenAI.list', 'https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/QuantumultX/Claude/Claude.list']
POLICIES = {'direct', 'AI-Claude', 'AI-Muse', 'AI-ChatGPT', 'AI-Gemini', 'AI-Antigravity', 'AI-全球最优', 'AI-自动选择'}

def parse(line, upstream=False):
    p = [x.strip() for x in line.split(',')]
    if len(p) < (2 if upstream else 3) or p[0].lower() not in ('host', 'host-suffix', 'domain', 'domain-suffix'):
        return None
    kind = {'domain': 'host', 'domain-suffix': 'host-suffix'}.get(p[0].lower(), p[0].lower())
    d = p[1].lower().rstrip('.')
    if not re.fullmatch('[a-z0-9-]+(?:\\.[a-z0-9-]+)+', d):
        return None
    return (kind, d, p[2] if len(p) > 2 else '')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--offline', action='store_true')
    args = ap.parse_args()
    rules = {}
    for f in sorted((ROOT / 'custom').glob('*.list')):
        for line in f.read_text().splitlines():
            if not line.strip() or line.startswith('#'):
                continue
            row = parse(line)
            if not row or row[2] not in POLICIES:
                raise ValueError(f'{f}: {line}')
            k, d, p = row
            if (k, d) in rules and rules[k, d] != p:
                raise ValueError(f'Conflict: {d}')
            rules[k, d] = p
    for (k, d), p in rules.items():
        for (k2, d2), p2 in rules.items():
            if k2 == 'host-suffix' and (d == d2 or d.endswith('.' + d2)) and (p != p2):
                raise ValueError(f'Overlapping policies: {d} / {d2}')
    if not args.offline:
        candidates = set()
        excluded = set((ROOT / 'custom/review-exclusions.txt').read_text().splitlines())
        for url in SOURCES:
            with urllib.request.urlopen(url, timeout=30) as res:
                raw = res.read(4000000).decode('utf-8-sig')
            parsed = [parse(x, upstream=True) for x in raw.splitlines()]
            parsed = [x for x in parsed if x]
            if not parsed:
                raise ValueError(f'Empty or unsupported source: {url}')
            for k, d, _ in parsed:
                if d not in excluded and (not any((d == e and (t == k or t == 'host-suffix') or (t == 'host-suffix' and d.endswith('.' + e)) for t, e in rules))):
                    candidates.add((k, d, url))
        (ROOT / 'REVIEW.tsv').write_text('type\tdomain\tsource\n' + ''.join(('\t'.join(x) + '\n' for x in sorted(candidates))))
    output = '# Personal AI rules V2 | Quantumult X\n# Generated from reviewed custom rules.\n' + ''.join((f'{k}, {d}, {p}\n' for (k, d), p in sorted(rules.items(), key=lambda x: (x[0][0] != 'host', -len(x[0][1]), x[0][1]))))
    (ROOT / 'AI-GitHub.list').write_text(output)
    print(f'{len(rules)} rules validated')
if __name__ == '__main__':
    main()
