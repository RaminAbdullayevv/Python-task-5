import argparse
import json
import os
import platform
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

# Yalniz evvelcedən icazə verilmiş əmrlər (allowlist)
ALLOWED_COMMANDS = {
    "python_version": [sys.executable, "--version"],
    "pip_version": [sys.executable, "-m", "pip", "--version"],
    "hello": [sys.executable, "-c", "print('salam, lab 4')"],
}

TEST_URLS = [
    "https://www.google.com/search?q=python",
    "https://www.google.com/search?q=security",
    "https://github.com/python/cpython",
    "https://github.com/pallets/flask",
    "https://github.com/psf/requests",
    "https://stackoverflow.com/questions/1",
    "https://stackoverflow.com/questions/2",
    "https://docs.python.org/3/library/os.html",
    "https://www.wikipedia.org/",
    "https://www.youtube.com/watch?v=test",
    "https://www.google.com/maps",
]


def collect_system_info():
    """OS, platforma, Python versiyası, iş qovluğu, fayl/qovluq sayı."""
    cwd = Path(os.getcwd())
    items = list(cwd.iterdir())
    files = sum(1 for i in items if i.is_file())
    folders = sum(1 for i in items if i.is_dir())
    return [
        f"OS: {platform.system()} {platform.release()}",
        f"Platforma: {platform.platform()}",
        f"Python: {sys.version.split()[0]}",
        f"Is qovluğu: {cwd}",
        f"Fayl sayı: {files}",
        f"Alt qovluq sayı: {folders}",
    ]


def create_test_history(path):
    """Sintetik tarixçə faylı yaradır (fayl yoxdursa)."""
    p = Path(path)
    if p.exists():
        return
    data = [{"url": u, "title": f"Test {i + 1}"} for i, u in enumerate(TEST_URLS)]
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")


def analyze_history(path, only_domains=None):
    """JSON-u oxuyur, domenləri sayır, ən çox 3 domeni qaytarır."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [f"XƏTA: tarixçə faylı tapılmadı: {path}"]
    except json.JSONDecodeError:
        return [f"XƏTA: JSON formatı səhvdir: {path}"]

    domains = [urlparse(item["url"]).netloc for item in data if "url" in item]
    if only_domains:
        domains = [d for d in domains if d in only_domains]
    top3 = Counter(domains).most_common(3)
    lines = ["Ən çox təkrarlanan domenlər:"]
    lines += [f"  {d} - {c} dəfə" for d, c in top3]
    return lines


def run_safe_commands():
    """Yalniz allowlist-dəki əmrlər, shell=False, timeout ilə."""
    lines = []
    for name, cmd in ALLOWED_COMMANDS.items():
        try:
            r = subprocess.run(cmd, capture_output=True, text=True,
                               timeout=5, shell=False)
            out = (r.stdout or r.stderr).strip()
            lines.append(f"[{name}] -> {out}")
        except subprocess.TimeoutExpired:
            lines.append(f"[{name}] -> XƏTA: timeout")
        except Exception as e:
            lines.append(f"[{name}] -> XƏTA: {e}")
    return lines


def write_report(path, lines):
    """Hesabatı yazır; eyni məlumat artıq varsa təkrar yazmır."""
    body = "\n".join(lines)
    p = Path(path)
    try:
        if p.exists() and body in p.read_text(encoding="utf-8"):
            print("Eyni məlumat artıq hesabatdadır, təkrar yazılmadı.")
            return
        with p.open("a", encoding="utf-8") as f:
            f.write(f"=== {datetime.now():%Y-%m-%d %H:%M:%S} ===\n{body}\n\n")
        print(f"Hesabat yazıldı: {path}")
    except OSError as e:
        print(f"Fayl xətası: {e}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--history", default="browser_history_test.json")
    ap.add_argument("--output", default="system_report.txt")
    ap.add_argument("--domain", nargs="*", help="yalniz bu domenlər göstərilsin")
    args = ap.parse_args()

    create_test_history(args.history)
    lines = collect_system_info()
    lines += analyze_history(args.history, args.domain)
    lines += run_safe_commands()
    print("\n".join(lines))
    write_report(args.output, lines)


if __name__ == "__main__":
    main()
