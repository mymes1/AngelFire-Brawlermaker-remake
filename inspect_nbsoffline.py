#!/usr/bin/env python3
"""
Inspect NBS Offline APK downloaded from https://dl.natesworks.com/nbsoffline.apk.
Extracts APK metadata, CSV logic files, column schemas, native libraries, and configuration.
"""

import csv
import io
import json
import os
import re
import subprocess
import sys
import zipfile

APK_URL = "https://dl.natesworks.com/nbsoffline.apk"
APK_LOCAL = "nbsoffline.apk"
OUTPUT_DIR = "extracted_nbsoffline"


def download_apk(url: str, dest: str) -> bool:
    print(f"Downloading {url} to {dest} via curl with browser headers...")
    cmd = [
        "curl", "-L",
        "--connect-timeout", "30",
        "--max-time", "600",
        "-H", "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "-H", "Referer: https://brawlmods.natesworks.com/",
        "-o", dest,
        url
    ]
    res = subprocess.run(cmd)
    if res.returncode == 0 and os.path.exists(dest) and os.path.getsize(dest) > 1000000:
        print(f"Download finished: {dest} ({os.path.getsize(dest):,} bytes)")
        return True
    print(f"curl failed with code {res.returncode}")
    if os.path.exists(dest):
        print(f"Downloaded file size: {os.path.getsize(dest)} bytes")
    return False


def parse_manifest_strings(raw_bytes: bytes) -> dict:
    """Best-effort extraction of package name and version from compiled AndroidManifest.xml."""
    result = {"package": None, "version_name": None, "version_code": None}
    
    # Try UTF-8 strings
    utf8_matches = re.findall(rb'[\x20-\x7E]{4,}', raw_bytes)
    all_strings = [m.decode('latin1', errors='ignore') for m in utf8_matches]
    
    for s in all_strings:
        if "brawl" in s.lower() and "." in s and not result["package"]:
            result["package"] = s
        if re.match(r'^\d+\.\d+(\.\d+)?$', s) and not result["version_name"]:
            result["version_name"] = s
            
    return result


def inspect_apk(apk_path: str, out_dir: str) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(os.path.join(out_dir, "csv"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "config"), exist_ok=True)

    info = {
        "file_size": os.path.getsize(apk_path),
        "total_files": 0,
        "package_info": {},
        "architectures": [],
        "libg_info": {},
        "fingerprint": None,
        "csv_files": [],
        "csv_schemas": {},
        "script_files": [],
        "directories": set(),
    }

    with zipfile.ZipFile(apk_path, 'r') as zf:
        namelist = zf.namelist()
        info["total_files"] = len(namelist)

        for name in namelist:
            parts = name.split('/')
            if len(parts) > 1:
                info["directories"].add(parts[0])

            # Architectures and libg
            if name.startswith("lib/") and name.endswith("libg.so"):
                arch = parts[1]
                info["architectures"].append(arch)
                zinfo = zf.getinfo(name)
                info["libg_info"][arch] = {
                    "file_size": zinfo.file_size,
                    "compress_size": zinfo.compress_size
                }

            # Manifest
            if name == "AndroidManifest.xml":
                try:
                    data = zf.read(name)
                    info["package_info"] = parse_manifest_strings(data)
                    with open(os.path.join(out_dir, "AndroidManifest.xml"), "wb") as f:
                        f.write(data)
                except Exception as e:
                    info["package_info"]["error"] = str(e)

            # Fingerprint
            if name in ("assets/fingerprint.json", "fingerprint.json"):
                try:
                    data = zf.read(name).decode('utf-8', errors='ignore')
                    info["fingerprint"] = json.loads(data)
                    with open(os.path.join(out_dir, "config", "fingerprint.json"), "w") as f:
                        f.write(data)
                except Exception as e:
                    info["fingerprint"] = {"error": str(e)}

            # Luna mods and manifests
            if "assets/luna/mods" in name:
                rel = name[len("assets/luna/mods/"):]
                dest = os.path.join(out_dir, "luna_mods", rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                if not name.endswith("/"):
                    with open(dest, "wb") as f:
                        f.write(zf.read(name))

            # Scripts and config
            if (name.startswith("assets/") and (name.endswith(".js") or name.endswith(".json") or "config" in name)) or name.endswith(".js"):
                info["script_files"].append(name)
                try:
                    dest = os.path.join(out_dir, "config", os.path.basename(name))
                    with open(dest, "wb") as f:
                        f.write(zf.read(name))
                except Exception:
                    pass

            # CSV files
            if name.endswith(".csv"):
                info["csv_files"].append(name)
                try:
                    csv_data = zf.read(name)
                    base_name = os.path.basename(name)
                    csv_dest = os.path.join(out_dir, "csv", base_name)
                    with open(csv_dest, "wb") as f:
                        f.write(csv_data)

                    # Parse header lines for schema analysis
                    text = csv_data.decode('utf-8', errors='ignore')
                    reader = list(csv.reader(io.StringIO(text)))
                    if len(reader) >= 2:
                        columns = reader[0]
                        types = reader[1]
                        sample_row = reader[2] if len(reader) > 2 else []
                        info["csv_schemas"][base_name] = {
                            "archive_path": name,
                            "column_count": len(columns),
                            "row_count": len(reader),
                            "columns": columns,
                            "types": types,
                            "sample_first_row": sample_row
                        }
                except Exception as e:
                    info["csv_schemas"][os.path.basename(name)] = {"error": str(e)}

    info["directories"] = sorted(list(info["directories"]))
    info["csv_files"].sort()
    info["script_files"].sort()

    return info


def generate_markdown_report(info: dict) -> str:
    md = []
    md.append("# NBS Offline APK Inspection Report\n")
    md.append(f"- **File Size**: {info['file_size'] / 1024 / 1024:.2f} MB ({info['file_size']:,} bytes)")
    md.append(f"- **Total Files in Archive**: {info['total_files']:,}")
    md.append(f"- **Detected Package**: `{info.get('package_info', {}).get('package', 'N/A')}`")
    md.append(f"- **Detected Version**: `{info.get('package_info', {}).get('version_name', 'N/A')}`")
    md.append(f"- **Supported ABIs**: {', '.join(info['architectures']) if info['architectures'] else 'None'}\n")

    if info.get("fingerprint"):
        fp = info["fingerprint"]
        md.append("## Fingerprint Info")
        md.append(f"- **Version**: `{fp.get('version', 'N/A')}`")
        md.append(f"- **SHA**: `{fp.get('sha', 'N/A')}`\n")

    md.append(f"## CSV Logic & Data Files ({len(info['csv_files'])} total)")
    for name in info['csv_files']:
        base = os.path.basename(name)
        schema = info['csv_schemas'].get(base, {})
        col_count = schema.get("column_count", 0)
        row_count = schema.get("row_count", 0)
        md.append(f"- `{name}`: {row_count:,} rows, {col_count} columns")

    md.append("\n## Key CSV Schemas & Columns")
    for key_csv in ["characters.csv", "skills.csv", "cards.csv", "projectiles.csv", "area_effects.csv", "accessories.csv"]:
        if key_csv in info['csv_schemas']:
            s = info['csv_schemas'][key_csv]
            md.append(f"\n### `{key_csv}` ({s.get('row_count', 0)} rows, {s.get('column_count', 0)} columns)")
            md.append(f"**Path in APK**: `{s.get('archive_path', '')}`")
            cols = s.get('columns', [])
            types = s.get('types', [])
            md.append("| Column Name | Type |")
            md.append("| --- | --- |")
            for c, t in zip(cols[:30], types[:30]):
                md.append(f"| `{c}` | `{t}` |")
            if len(cols) > 30:
                md.append(f"| ... and {len(cols) - 30} more columns | ... |")

    if info.get("script_files"):
        md.append("\n## Scripts and Configuration Files")
        for s in info["script_files"]:
            md.append(f"- `{s}`")

    return "\n".join(md)


def main():
    if not os.path.exists(APK_LOCAL) or os.path.getsize(APK_LOCAL) < 1000000:
        if not download_apk(APK_URL, APK_LOCAL):
            print("Failed to download APK.")
            sys.exit(1)

    print("Inspecting APK structure...")
    info = inspect_apk(APK_LOCAL, OUTPUT_DIR)

    json_path = os.path.join(OUTPUT_DIR, "inspection.json")
    with open(json_path, "w") as f:
        json.dump(info, f, indent=2)

    report_path = os.path.join(OUTPUT_DIR, "report.md")
    report_md = generate_markdown_report(info)
    with open(report_path, "w") as f:
        f.write(report_md)

    print("Inspection complete! Generated:")
    print(f"- {json_path}")
    print(f"- {report_path}")


if __name__ == "__main__":
    main()
