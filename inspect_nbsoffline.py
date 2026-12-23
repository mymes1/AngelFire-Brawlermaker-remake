#!/usr/bin/env python3
"""Download and inspect NBS Offline APK (https://dl.natesworks.com/nbsoffline.apk)."""
import hashlib
import json
import os
import subprocess
import sys
import zipfile
import requests

APK_URL = "https://dl.natesworks.com/nbsoffline.apk"
APK_LOCAL = "nbsoffline_downloaded.apk"


def download_apk(url: str, dest: str) -> bool:
    print(f"Downloading {url} to {dest} ...")
    # Method 1: requests (with and without verify)
    for verify in [True, False]:
        try:
            print(f"Attempting requests (verify={verify}) ...")
            resp = requests.get(url, stream=True, timeout=120, verify=verify, headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
            total = int(resp.headers.get('content-length', 0))
            downloaded = 0
            with open(dest, 'wb') as f:
                for chunk in resp.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total > 0:
                            pct = (downloaded / total) * 100
                            print(f"Downloaded {downloaded / 1024 / 1024:.1f} MB / {total / 1024 / 1024:.1f} MB ({pct:.1f}%)", end='\r')
            print(f"\nDownload finished via requests: {dest} ({downloaded} bytes)")
            if downloaded > 100000:
                return True
        except Exception as e:
            print(f"\nrequests (verify={verify}) failed: {e}")

    # Method 2: curl
    try:
        print("Attempting curl ...")
        cmd = ["curl", "-k", "-L", "--connect-timeout", "30", "--max-time", "180", "-o", dest, url]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and os.path.exists(dest) and os.path.getsize(dest) > 100000:
            print(f"Download finished via curl: {dest} ({os.path.getsize(dest)} bytes)")
            return True
        else:
            print(f"curl failed with code {res.returncode}: {res.stderr}")
    except Exception as e:
        print(f"curl invocation error: {e}")

    return False


def inspect_apk(apk_path: str) -> dict:
    info = {
        "file_size": os.path.getsize(apk_path),
        "sha256": "",
        "namelist_count": 0,
        "directories": set(),
        "architectures": [],
        "fingerprint": None,
        "csv_logic_files": [],
        "localization_files": [],
        "sc3d_extensions": {},
        "csv_samples": {},
    }

    # Hash
    h = hashlib.sha256()
    with open(apk_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    info["sha256"] = h.hexdigest()

    with zipfile.ZipFile(apk_path, "r") as zf:
        namelist = zf.namelist()
        info["namelist_count"] = len(namelist)

        for name in namelist:
            parts = name.split("/")
            if len(parts) > 1:
                info["directories"].add(parts[0])

            # ABIs
            if name.startswith("lib/"):
                abi = parts[1] if len(parts) > 1 else ""
                if abi and abi not in info["architectures"]:
                    info["architectures"].append(abi)

            # Fingerprint
            if "fingerprint.json" in name.lower():
                try:
                    info["fingerprint"] = json.loads(zf.read(name).decode("utf-8", errors="ignore"))
                except Exception:
                    pass

            # CSV Logic files
            if "csv_logic/" in name and name.endswith(".csv"):
                info["csv_logic_files"].append(os.path.basename(name))

            # Localization files
            if "localization/" in name and name.endswith(".csv"):
                info["localization_files"].append(os.path.basename(name))

            # sc3d
            if "sc3d/" in name and not name.endswith("/"):
                ext = os.path.splitext(name)[1].lower()
                info["sc3d_extensions"][ext] = info["sc3d_extensions"].get(ext, 0) + 1

        info["directories"] = sorted(list(info["directories"]))

        # Inspect key CSVs
        for csv_name in ["characters.csv", "cards.csv", "skills.csv", "skins.csv", "skin_confs.csv", "projectiles.csv"]:
            target_entry = None
            for name in namelist:
                if name.endswith(f"csv_logic/{csv_name}"):
                    target_entry = name
                    break
            if target_entry:
                try:
                    raw = zf.read(target_entry).decode("utf-8", errors="ignore")
                    lines = [line.strip() for line in raw.split("\n") if line.strip()]
                    info["csv_samples"][csv_name] = {
                        "entry_path": target_entry,
                        "header_row": lines[0] if len(lines) > 0 else "",
                        "type_row": lines[1] if len(lines) > 1 else "",
                        "sample_row_1": lines[2] if len(lines) > 2 else "",
                        "sample_row_2": lines[3] if len(lines) > 3 else "",
                        "total_rows": len(lines),
                    }
                except Exception as e:
                    info["csv_samples"][csv_name] = {"error": str(e)}

        # Localization texts.csv
        for name in namelist:
            if name.endswith("localization/texts.csv"):
                try:
                    raw = zf.read(name).decode("utf-8", errors="ignore")
                    lines = [line.strip() for line in raw.split("\n") if line.strip()]
                    info["csv_samples"]["texts.csv"] = {
                        "entry_path": name,
                        "header_row": lines[0] if len(lines) > 0 else "",
                        "type_row": lines[1] if len(lines) > 1 else "",
                        "sample_row_1": lines[2] if len(lines) > 2 else "",
                        "total_rows": len(lines),
                    }
                except Exception as e:
                    info["csv_samples"]["texts.csv"] = {"error": str(e)}
                break

    return info


def main():
    dest = APK_LOCAL
    if not os.path.exists(dest) or os.path.getsize(dest) < 100000:
        if not download_apk(APK_URL, dest):
            print("Failed to download APK. Exiting.")
            sys.exit(1)

    print("Analyzing APK ...")
    report = inspect_apk(dest)
    print("\n" + "=" * 60)
    print("NBS OFFLINE APK INSPECTION REPORT")
    print("=" * 60)
    print(f"Size: {report['file_size'] / 1024 / 1024:.2f} MB")
    print(f"SHA256: {report['sha256']}")
    print(f"Total files in archive: {report['namelist_count']}")
    print(f"Architectures (lib/): {report['architectures']}")
    print(f"Top-level directories: {report['directories']}")
    if report.get("fingerprint"):
        print(f"Fingerprint: {report['fingerprint'].get('version', 'unknown')}")

    print(f"\nCSV Logic files ({len(report['csv_logic_files'])}): {report['csv_logic_files']}")
    print(f"Localization files ({len(report['localization_files'])}): {report['localization_files']}")
    print(f"sc3d extension breakdown: {report['sc3d_extensions']}")

    print("\n" + "-" * 40)
    print("CSV STRUCTURES & HEADERS:")
    print("-" * 40)
    for name, sample in report["csv_samples"].items():
        print(f"\n[{name}] (Total lines: {sample.get('total_rows', 0)})")
        print(f"  Header: {sample.get('header_row', '')}")
        print(f"  Types:  {sample.get('type_row', '')}")
        if sample.get('sample_row_1'):
            print(f"  Row 1:  {sample.get('sample_row_1', '')[:120]}...")

    report_json = json.dumps(report, indent=2)
    with open("nbsoffline_inspection.json", "w") as f:
        f.write(report_json)

    # Post to GitHub commit comment if in CI
    gh_sha = os.environ.get("GITHUB_SHA")
    gh_repo = os.environ.get("GITHUB_REPOSITORY")
    gh_token = os.environ.get("GITHUB_TOKEN")
    if gh_sha and gh_repo and gh_token:
        print(f"\nPosting inspection report to commit {gh_sha} on {gh_repo} ...")
        comment_body = f"### NBS Offline APK Inspection Report (`https://dl.natesworks.com/nbsoffline.apk`)\n```json\n{report_json[:60000]}\n```"
        try:
            url = f"https://api.github.com/repos/{gh_repo}/commits/{gh_sha}/comments"
            res = requests.post(
                url,
                headers={"Authorization": f"token {gh_token}", "Accept": "application/vnd.github.v3+json"},
                json={"body": comment_body},
                timeout=15
            )
            print(f"Commit comment status: {res.status_code}")
        except Exception as e:
            print(f"Failed to post commit comment: {e}")


if __name__ == "__main__":
    main()
