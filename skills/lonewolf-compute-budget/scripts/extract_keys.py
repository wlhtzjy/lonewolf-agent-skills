#!/usr/bin/env python3
"""extract_keys.py — env 键名安全提取（孤狼算力管家 / lonewolf-compute-budget）

用法: python extract_keys.py <file.env> [more.env ...]
输出: stdout 一张「键 | 值或占位」表。不明值默认不回显；仅严格白名单内的普通运行参数显示原值。
机制: 先按键名和值特征屏蔽常见凭证，再对未分类值默认隐藏，避免依赖不完备的秘密特征库。
判定偏保守: 宁可多掩（误掩可人工复核键名），不可漏掩。
退出码: 0 正常；2 参数错误或文件不可读。--help 退出码 0。仅标准库，确定性输出。
"""
import argparse
import re
import sys

KEY_SECRET = re.compile(
    r'(PASSWORD|PASSWD|SECRET|TOKEN|APIKEY|API_KEY|SIGNING|PRIVATE|CREDENTIAL|DSN|ACCESS_KEY|AUTH)',
    re.I)
VAL_SECRET = [
    (re.compile(r'://[^/\s:@]+:[^/\s@]+@'), 'url-embedded-credential'),
    (re.compile(r'://[A-Za-z0-9_\-]{16,}@'), 'url-key-credential'),
    (re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'), 'pem-private-key'),
    (re.compile(r'^(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]{10,})'),
     'known-token-prefix'),
]
KEY_TYPE = [
    ('PASSWORD', 'password'), ('PASSWD', 'password'), ('SECRET', 'api-secret'),
    ('SIGNING', 'signing-key'), ('PRIVATE', 'private-key'), ('DSN', 'dsn-url'),
    ('TOKEN', 'token'), ('APIKEY', 'api-key'), ('API_KEY', 'api-key'),
    ('ACCESS_KEY', 'access-key'), ('CREDENTIAL', 'credential'), ('AUTH', 'auth-credential'),
]
# 常见别名一并纳入白名单（prod/dev/stage/staging），避免把普通运行参数误掩
SAFE_ENUMS = {
    'NODE_ENV': {'development', 'test', 'production', 'prod', 'dev', 'stage', 'staging'},
    'APP_ENV': {'development', 'test', 'staging', 'production', 'prod', 'dev', 'stage'},
    'ENV': {'development', 'test', 'staging', 'production', 'prod', 'dev', 'stage'},
    'ENVIRONMENT': {'development', 'test', 'staging', 'production', 'prod', 'dev', 'stage'},
    'LOG_LEVEL': {'debug', 'info', 'warn', 'warning', 'error', 'fatal', 'trace', 'off'},
    'DEBUG': {'0', '1', 'true', 'false', 'yes', 'no'},
    'CI': {'0', '1', 'true', 'false', 'yes', 'no'},
}
SAFE_INTEGER_KEYS = {'PORT', 'TIMEOUT', 'RETRIES', 'WORKERS'}


def safe_value(key, val):
    k, v = key.upper(), val.lower()
    if k in SAFE_ENUMS:
        return v in SAFE_ENUMS[k]
    if k in SAFE_INTEGER_KEYS and val.isdecimal():
        n = int(val)
        return (1 <= n <= 65535) if k == 'PORT' else 0 <= n <= 999999
    return False


def classify(key, val):
    """返回凭证类型字符串；非凭证返回 None。值属性优先（键名 innocuous 也拦）。"""
    for rx, kind in VAL_SECRET:
        if rx.search(val):
            return kind
    if KEY_SECRET.search(key):
        for pat, kind in KEY_TYPE:
            if pat in key.upper():
                return kind
        return 'credential'
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog='extract_keys.py',
        description='env 键名安全提取：凭证只给键名与占位，白名单运行参数才显示原值。')
    parser.add_argument('paths', nargs='*', help='一个或多个 .env 文件')
    args = parser.parse_args(argv)
    if not args.paths:
        parser.print_usage(sys.stderr)
        return 2
    rc = 0
    for p in args.paths:
        try:
            lines = open(p, encoding='utf-8').read().splitlines()
        except (OSError, UnicodeError):
            print('[unreadable] ' + p, file=sys.stderr)
            rc = 2
            continue
        n_mask = n_plain = 0
        print('# ' + p)
        print('key | value')
        for line in lines:
            m = re.match(r'^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$', line)
            if not m:
                continue
            key = m.group(1)
            val = m.group(2).strip().strip('"').strip("'")
            kind = classify(key, val)
            if kind:
                n_mask += 1
                print(key + ' | 〈凭证:' + kind + '，值不回显，去向=密钥管理系统〉')
            elif safe_value(key, val):
                n_plain += 1
                print(key + ' | ' + val)
            else:
                n_mask += 1
                print(key + ' | 〈未核验值，默认不回显〉')
        print('# keys=' + str(n_mask + n_plain) + ' masked=' + str(n_mask) + ' plain=' + str(n_plain))
    return rc


if __name__ == '__main__':
    sys.exit(main())
