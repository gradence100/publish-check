#!/usr/bin/env python3
"""publish-check - project publishing health checker"""
import os, re, sys, json

PROJECTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'projects')

SECRET_PATTERNS = [r'(?i)api[_-]?key\s*[=:]\s*["\'][^"\'\s]{8,}', r'ghp_[a-zA-Z0-9]{36}']
EXTERNAL_PATTERNS = [r'https?://cdn\.', r'https?://unpkg\.com', r'https?://cdnjs\.cloudflare\.com', r'https?://fonts\.googleapis\.com']
BIN_EXTS = {'.png','.jpg','.jpeg','.gif','.ico','.svg','.woff','.woff2','.ttf','.eot','.pyc','.o','.so','.dll','.exe'}

WORKSPACE_ROOT = os.path.dirname(PROJECTS_DIR)

def resolve_cross_project_ref(ref, proj_path):
    local = os.path.join(proj_path, ref)
    if os.path.isfile(local) or os.path.isdir(local):
        return {'found': True, 'path': os.path.relpath(local, WORKSPACE_ROOT), 'scope': 'local'}
    basename = os.path.basename(ref)
    for dp, dn, fn in os.walk(WORKSPACE_ROOT):
        if basename in fn:
            return {'found': True, 'path': os.path.relpath(os.path.join(dp, basename), WORKSPACE_ROOT), 'scope': 'cross-project'}
        if basename in dn:
            return {'found': True, 'path': os.path.relpath(os.path.join(dp, basename), WORKSPACE_ROOT), 'scope': 'cross-project'}
    return {'found': False}

def scan_file(fp, patterns):
    findings = []
    try:
        with open(fp, 'r', errors='ignore') as f:
            lines = f.readlines()
        for i, line in enumerate(lines, 1):
            for pat in patterns:
                if re.search(pat, line):
                    findings.append({'file': os.path.relpath(fp, PROJECTS_DIR), 'line': i, 'preview': line.strip()[:80]})
                    break
    except:
        pass
    return findings

def check_readme(proj_path):
    issues = []
    rp = os.path.join(proj_path, 'README.md')
    if not os.path.isfile(rp):
        issues.append('README.md not found')
        return issues
    try:
        with open(rp) as f:
            content = f.read()
    except:
        return ['cannot read README.md']
    paras = [p.strip() for p in content.split('\n\n') if p.strip()]
    if len(paras) >= 2 and len(paras[0] + ' ' + paras[1]) < 30:
        issues.append('README first 2 paragraphs too short')
    elif len(paras) == 0:
        issues.append('README is empty')
    ver = re.search(r'(?i)version\s*[:=]\s*([\d.]+)', content)
    if ver and (ver.group(1).startswith('1.0') or ver.group(1).startswith('1.0.0')):
        issues.append('version ' + ver.group(1) + ' may be inflated')
    refs = re.findall(r'`([^`]+\.[a-z]+)`', content)
    for ref in refs:
        if not ref.startswith('/') and not ref.startswith('..'):
            if ref.startswith(('http','https')):
                continue
            resolved = resolve_cross_project_ref(ref, proj_path)
            if not resolved['found']:
                issues.append('README references `' + ref + '` but file not found anywhere in workspace')
            elif resolved['scope'] == 'cross-project':
                issues.append('README references `' + ref + '` -- file exists at ' + resolved['path'] + ' (cross-project ref, works in monorepo but not standalone)')
    return issues

def check_project(proj_path, name):
    res = {'name': name, 'issues': [], 'secrets': [], 'externals': [], 'empty': False, 'files': 0, 'risk': 'green'}
    code_exts = {'.py','.js','.html','.css','.sh','.go','.rs','.ts','.json','.yaml','.yml','.md'}
    for root, dirs, files in os.walk(proj_path):
        for f in files:
            if os.path.splitext(f)[1].lower() in code_exts:
                res['files'] += 1
    if res['files'] == 0:
        res['empty'] = True
        res['risk'] = 'red'
    res['issues'] = check_readme(proj_path)
    for root, dirs, files in os.walk(proj_path):
        for f in files:
            fp = os.path.join(root, f)
            if os.path.splitext(f)[1].lower() not in BIN_EXTS:
                res['secrets'].extend(scan_file(fp, SECRET_PATTERNS))
                res['externals'].extend(scan_file(fp, EXTERNAL_PATTERNS))
    if res['secrets']:
        res['risk'] = 'red'
    elif res['issues'] or res['externals']:
        if res['risk'] != 'red':
            res['risk'] = 'yellow'
    return res

def print_report(results):
    print('=' * 70)
    print('  Publish Risk Check Report')
    print('  Checks: promise consistency / secrets / external deps / empty dir')
    print('=' * 70)
    rc, yc, gc = 0, 0, 0
    for r in results:
        icon = {'red':'[!]','yellow':'[-]','green':'[+]'}.get(r['risk'], '[?]')
        st = {'red':'HAS RISK','yellow':'NEEDS REVIEW','green':'OK'}.get(r['risk'], 'UNKNOWN')
        print(f'{icon} {r["name"]:30s} {st}')
        if r['empty']:
            print('   EMPTY: no code files found')
        for s in r['secrets']:
            print(f'   SECRET: {s["file"]}:{s["line"]} -> {s["preview"]}')
        for i in r['issues']:
            print(f'   ISSUE: {i}')
        for u in r['externals']:
            print(f'   EXTERNAL: {u["file"]}:{u["line"]} -> {u["preview"]}')
        if r['files'] > 0:
            print(f'   Files: {r["files"]}')
        if r['risk'] == 'red':
            rc += 1
        elif r['risk'] == 'yellow':
            yc += 1
        else:
            gc += 1
        print()
    print('-' * 70)
    print(f'Summary: [!] {rc} risky  [-] {yc} review  [+] {gc} ok')
    print('=' * 70)

if __name__ == '__main__':
    td = PROJECTS_DIR
    if '-p' in sys.argv:
        i = sys.argv.index('-p')
        if i + 1 < len(sys.argv):
            td = os.path.abspath(sys.argv[i+1])
    if not os.path.isdir(td):
        print(f'ERROR: directory not found ({td})')
        sys.exit(1)
    results = [check_project(os.path.join(td, item), item) for item in sorted(os.listdir(td)) if os.path.isdir(os.path.join(td, item))]
    if '--json' in sys.argv:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print_report(results)
