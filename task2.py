import base64
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

TEST_DIR = Path("test_files")
LOG_FILE = Path("activity_log.json")

# 1x1 test PNG (base64) - yalniz öz test şəklimiz
PNG_B64 = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==")

ALLOWED_COMMANDS = {"python_version": [sys.executable, "--version"]}

# Kateqoriyalar üzrə ayrıca log
log = {"screen": [], "microphone": [], "camera": [],
       "keyboard": [], "shell": [], "obfuscation": []}


def add_log(category, event, result, simulation=True):
    log[category].append({
        "time": datetime.now().isoformat(timespec="seconds"),
        "event": event,
        "result": result,
        "simulation_only": simulation,
    })


def announce(text):
    print(f"\n--- Test: {text} ---")


def screen_test():
    announce("Ekran görüntüsü (yalniz öz test şəklim)")
    try:
        TEST_DIR.mkdir(exist_ok=True)
        path = TEST_DIR / "screenshot_test.png"
        path.write_bytes(base64.b64decode(PNG_B64))
        print(f"Test şəkli yaradıldı: {path}")
        add_log("screen", "test_image_saved", str(path))
    except OSError as e:
        add_log("screen", "test_image_saved", f"xəta: {e}")


def device_simulation(device):
    announce(f"{device} (real yazı YOXDUR, yalniz simulyasiya)")
    add_log(device, "access_requested", "simulation")
    answer = input(f"{device} üçün simulyasiya icazəsi verirsiniz? (y/n): ").strip().lower()
    if answer == "y":
        add_log(device, "permission_granted", "simulation")
        print("permission_granted (heç nə yazılmadı)")
    else:
        add_log(device, "permission_denied", "simulation")
        print("İcazə verilmədi.")


def keyboard_test():
    announce("Klaviatura (yalniz input() ilə TEST: mətni)")
    text = input("'TEST:' ilə başlayan mətn daxil edin: ")
    if text.startswith("TEST:"):
        # mətnin özü saxlanmır, yalniz uzunluğu
        print(f"Qəbul edildi, uzunluq: {len(text)}")
        add_log("keyboard", "test_input", f"length={len(text)}")
    else:
        print("Mətn 'TEST:' ilə başlamır, rədd edildi.")
        add_log("keyboard", "test_input", "rejected")


def shell_test():
    announce("Təhlükəsiz shell əmri (allowlist)")
    for name, cmd in ALLOWED_COMMANDS.items():
        try:
            r = subprocess.run(cmd, capture_output=True, text=True,
                               timeout=5, shell=False)
            out = (r.stdout or r.stderr).strip()
            print(out)
            add_log("shell", name, out, simulation=False)
        except Exception as e:
            add_log("shell", name, f"xəta: {e}", simulation=False)


def obfuscation_test():
    announce("Base64 obfuskasiya (kod kimi icra EDİLMİR)")
    original = "TEST: zərərsiz mətn"
    encoded = base64.b64encode(original.encode("utf-8")).decode()
    decoded = base64.b64decode(encoded).decode("utf-8")
    print(f"Orijinal: {original}\nKodlanmış: {encoded}\nGeri açılmış: {decoded}")
    add_log("obfuscation", "base64_roundtrip", f"match={original == decoded}")


def final_report():
    print("\n=== Sessiya hesabatı ===")
    for cat, events in log.items():
        print(f"{cat}: {len(events)} hadisə")
    try:
        LOG_FILE.write_text(json.dumps(log, indent=2, ensure_ascii=False),
                            encoding="utf-8")
        print(f"Log yazıldı: {LOG_FILE}")
    except OSError as e:
        print(f"Log xətası: {e}")


def main():
    print("Laboratoriya sessiyası başladı (bütün testlər simulyasiyadır).")
    try:
        screen_test()
        device_simulation("microphone")
        device_simulation("camera")
        keyboard_test()
        shell_test()
        obfuscation_test()
    except (KeyboardInterrupt, EOFError):
        print("\nSessiya dayandırıldı.")
    finally:
        final_report()


if __name__ == "__main__":
    main()
