import os
import secrets
import subprocess
from pathlib import Path

TARGET_FOLDER = Path.home() / "Desktop" / "Sanitize"
EXTENTIONS = {".jpg", ".jpeg", ".png", ".mp4", ".mov", ".mkv", ".pdf"}


def sanitize_files():
    if not TARGET_FOLDER.exists():
        print(f"{TARGET_FOLDER} not found")
        print(f"[*] Creating {TARGET_FOLDER} for you...")
        TARGET_FOLDER.mkdir(parents=True, exist_ok=True)
        return

    print(f"🐞 Scanning for media in: {TARGET_FOLDER}")

    files_cleaned = 0

    for file_path in TARGET_FOLDER.iterdir():
        if file_path.suffix.lower() in EXTENTIONS:
            print(f"[+] Cleaning: {file_path.name}")

            try:
                subprocess.run(
                    ["exiftool", "-all=", "-overwrite_original", str(file_path)],
                    check=True,
                    capture_output=True,
                )
                subprocess.run(["xattr", "-c", str(file_path)], check=True)
                subprocess.run(
                    ["touch", "-mt", "202001010101", str(file_path)],
                    capture_output=True,
                )

                files_cleaned += 1
            except subprocess.CalledProcessError as e:
                print(f"[!] Error stripping {file_path.name}: {e.stderr.decode()}")

            except FileNotFoundError:
                print(f"[!] Critical: 'exiftool' not found. Please install it")
                return

        if files_cleaned > 0:
            print(f"[#] {files_cleaned} files sanitized! Privacy levels +1")

        print("[#] Desktop sanitized! Privacy levels +1")


def sanitize_folders(dir_path):
    # if not found check
    if not os.path.isdir(dir_path):
        print(f"[-] Error: {dir_path} not valid directory")
        return

    confirm = input(
        f"[!] WARNING: This will permanently wipe ALL files in '{dir_path}'. Continue? (y/n): "
    )
    if confirm.lower() != "y":
        print("[*] Aborting wipe")
        return

    for root, dirs, files in os.walk(dir_path):
        for filename in files:
            file_path = os.path.join(root, filename)
            try:
                wipe_file_logic(file_path)
            except Exception as e:
                print(f"[-] Could not wipe {filename}: {e}")

    print(f"\n[+] Directory '{dir_path}' has been sanitized.")


def wipe_file_logic(file_path):
    file_size = os.path.getsize(file_path)
    print(f"[*] Wiping: {os.path.basename(file_path)}")

    with open(file_path, "ba+", buffering=0) as f:
        for _ in range(3):
            f.seek(0)
            f.write(secrets.token_bytes(file_size))
            f.flush()
            os.fsync(f.fileno())

    temp_name = os.path.join(os.path.dirname(file_path), secrets.token_hex(8))
    os.rename(file_path, temp_name)
    os.remove(temp_name)


if __name__ == "__main__":
    main()
