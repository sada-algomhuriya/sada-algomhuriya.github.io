#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ينشر عدد اليوم الإلكتروني كاملًا: الصفحات + PDF + صفحة الويب، ثم يرفع الموقع.

  python3 _src/daily_issue.py            # عدد اليوم (بتوقيت القاهرة)
  python3 _src/daily_issue.py --date 2026-12-20

بيطبع في الآخر ISSUE_PUBLISHED مع روابط صفحة العدد والـPDF،
أو ISSUE_SKIPPED لو مفيش أخبار النهاردة.
"""
import argparse
import datetime
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TOKEN = Path("/downloads/sada/.gh_token")
REPO = "sada-algomhuriya/sada-algomhuriya.github.io"
BASE = "https://sada-algomhuriya.github.io"


def run(cmd, secret=None):
    r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    if secret:
        out = out.replace(secret, "***")
    if out.strip():
        sys.stdout.write(out if out.endswith("\n") else out + "\n")
    return r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None)
    a = ap.parse_args()

    tz = datetime.timezone(datetime.timedelta(hours=2))
    ds = a.date or datetime.datetime.now(tz).strftime("%Y-%m-%d")

    code = run([sys.executable, str(HERE / "issue.py")] + (["--date", ds] if a.date else []))
    if code != 0:
        print(f"ISSUE_SKIPPED {ds}")
        return 0

    code = run([sys.executable, str(HERE / "publish.py"), "--rebuild", "--no-push"])
    if code != 0:
        print("BUILD_FAILED")
        return 4

    if not TOKEN.exists():
        print("NO_TOKEN")
        return 5
    tok = TOKEN.read_text().strip()
    url = f"https://x-access-token:{tok}@github.com/{REPO}.git"
    steps = [
        ["git", "add", "-A"],
        ["git", "commit", "-q", "-m", f"العدد الإلكتروني {ds}"],
        ["git", "fetch", "-q", url, "main"],
        ["git", "rebase", "-q", "--autostash", "FETCH_HEAD"],
        ["git", "push", "-q", url, "HEAD:main"],
    ]
    for c in steps:
        code = run(c, secret=tok)
        if code != 0:
            if c[1] == "commit":
                continue  # لا يوجد جديد يستحق الرفع
            print(f"GIT_FAILED {c[1]}")
            return 5

    print(f"ISSUE_PUBLISHED {ds}")
    print(f"{BASE}/issue/{ds}/")
    print(f"{BASE}/assets/issues/{ds}.pdf")
    return 0


if __name__ == "__main__":
    sys.exit(main())
