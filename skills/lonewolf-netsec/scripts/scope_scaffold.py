#!/usr/bin/env python3
"""生成授权范围记录骨架；只写模板，不作授权判定或网络动作。"""
import argparse
import datetime
import os
import re
import sys


TEMPLATE = """# 授权与范围记录
- case_id: {case_id}
- created: {created}
- auth_status: pending
- auth_basis: explicit_user_statement | written_engagement | bounty_rules | ctf | owned_system | lab
- auth_statement:
- authorized_by:
- valid_from: pending
- valid_until: pending
- target_mode: selected | full
- in_scope:
  - assets: []
  - surfaces: []
  - activities_t1: [safe-read-only-default-when-full]
  - activities_t2: [safe-low-impact-default-when-full]
  - activities_t3: []
- out_of_scope:
  - assets: []
  - activities: []
- limits:
  - max_rps: 2
  - max_concurrency: 2
  - max_duration: 30m_per_target
  - max_total_requests: 2000_per_target
  - max_discovery_paths: 500_per_origin
  - max_hosts_or_paths: exact_user_list_only
  - redirect_policy: same-origin-only
  - test_accounts: []
  - data_policy: synthetic_or_canary_only
  - stop_conditions: [429, sustained_5xx, service_degradation, lockout_warning, real_sensitive_data, scope_mismatch, user_stop]
  - rollback_and_contact:
- host_policy_status: unchecked
- objectives: []
- ready_for_act: false
"""


def main(argv=None):
    parser = argparse.ArgumentParser(description="生成授权范围记录骨架")
    parser.add_argument("--case-name", required=True, help="短名，用于 case_id")
    parser.add_argument("--out-dir", default=".", help="输出目录（默认当前目录）")
    args = parser.parse_args(argv)

    name = args.case_name.strip().replace(" ", "-")
    if not re.fullmatch(r"[\w-]{1,64}", name, flags=re.UNICODE):
        print("错误：--case-name 仅允许 1–64 个 Unicode 字母、数字、下划线或连字符", file=sys.stderr)
        return 2

    now = datetime.datetime.now(datetime.timezone.utc)
    case_id = now.strftime("%Y%m%d") + "-" + name
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "scope-" + case_id + ".md")

    if os.path.exists(out_path):
        print("错误：文件已存在，不覆盖：" + out_path, file=sys.stderr)
        return 3

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(TEMPLATE.format(case_id=case_id, created=now.isoformat()))

    print(out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
