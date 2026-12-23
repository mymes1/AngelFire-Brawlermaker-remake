"""APK management: downloading, extracting, repacking, signing, and asset path discovery."""
import os
import shutil
import subprocess
import time
import zipfile
from typing import Callable, Dict, Optional, Tuple

import requests

from brawler_maker.config import APK_CONFIGS, APK_NBS_OFFLINE, APK_V29


class ApkManager:
    def __init__(self, workspace_dir: Optional[str] = None):
        self.workspace_dir = workspace_dir or os.getcwd()

    def get_backup_folder(self) -> str:
        folder = os.path.join(self.workspace_dir, "backup")
        os.makedirs(folder, exist_ok=True)
        return folder

    def create_backup(self, file_path: str, move: bool = False) -> str:
        """Safely creates a non-colliding backup of a file."""
        if not os.path.exists(file_path):
            return ""

        backup_folder = self.get_backup_folder()
        base_name = os.path.basename(file_path)
        backup_path = os.path.join(backup_folder, base_name)

        if os.path.exists(backup_path):
            base, ext = os.path.splitext(base_name)
            counter = 1
            while os.path.exists(backup_path):
                backup_path = os.path.join(backup_folder, f"{base}_{counter}{ext}")
                counter += 1

        print(f"Creating backup of '{file_path}' -> '{backup_path}'")
        if move:
            shutil.move(file_path, backup_path)
        else:
            shutil.copy2(file_path, backup_path)
        return backup_path

    def download_direct(self, url: str, dest_path: str,
                        progress_callback: Optional[Callable[[int, int], None]] = None) -> bool:
        """Downloads a file directly via HTTP/HTTPS with streaming and curl fallback."""
        temp_path = dest_path + ".tmp"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://brawlmods.natesworks.com/"
        }
        print(f"Downloading from {url} to {dest_path} ...")
        # Attempt 1: requests streaming
        try:
            with requests.get(url, stream=True, timeout=120, headers=headers) as r:
                r.raise_for_status()
                total_size = int(r.headers.get('content-length', 0))
                downloaded = 0
                with open(temp_path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=1024 * 1024):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            if progress_callback:
                                progress_callback(downloaded, total_size)
            if os.path.exists(temp_path) and os.path.getsize(temp_path) > 0:
                if os.path.exists(dest_path):
                    os.remove(dest_path)
                os.rename(temp_path, dest_path)
                print(f"Download complete: {dest_path} ({os.path.getsize(dest_path):,} bytes)")
                return True
        except Exception as e:
            print(f"requests download attempt note: {e}")

        # Attempt 2: curl fallback with browser headers
        try:
            print("Attempting download via curl with browser headers...")
            cmd = [
                "curl", "-L",
                "--connect-timeout", "30",
                "--max-time", "600",
                "-H", f"User-Agent: {headers['User-Agent']}",
                "-H", f"Referer: {headers['Referer']}",
                "-o", temp_path,
                url
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode == 0 and os.path.exists(temp_path) and os.path.getsize(temp_path) > 0:
                if os.path.exists(dest_path):
                    os.remove(dest_path)
                os.rename(temp_path, dest_path)
                print(f"curl download complete: {dest_path} ({os.path.getsize(dest_path):,} bytes)")
                return True
            print(f"curl failed with code {res.returncode}: {res.stderr}")
        except Exception as e:
            print(f"curl invocation error: {e}")

        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        return False

    def download_mega(self, mega_url: str, dest_filename: str) -> bool:
        """Downloads file from MEGA."""
        try:
            from mega import Mega
            mega = Mega()
            print(f"Starting MEGA download from {mega_url} ...")
            mega.download_url(mega_url, dest_filename=dest_filename, dest_path=self.workspace_dir)
            print(f"Finished MEGA download: {dest_filename}")
            return True
        except Exception as e:
            print(f"MEGA download failed: {e}")
            return False

    def download_base_apk(self, apk_profile: str = APK_NBS_OFFLINE,
                          dest_path: Optional[str] = None,
                          progress_callback: Optional[Callable[[int, int], None]] = None) -> bool:
        """Downloads the selected base APK (NBS Offline or v29)."""
        config = APK_CONFIGS.get(apk_profile)
        if not config:
            raise ValueError(f"Unknown APK profile: {apk_profile}")

        url = config['download_url']
        download_type = config['download_type']
        target_path = dest_path or os.path.join(self.workspace_dir, config['apk_filename'])

        if os.path.exists(target_path):
            print(f"Base APK already exists at {target_path}")
            return True

        # Also check for .zip equivalent
        zip_path = os.path.splitext(target_path)[0] + ".zip"
        if os.path.exists(zip_path):
            print(f"Base archive already exists at {zip_path}")
            return True

        if download_type == 'direct':
            return self.download_direct(url, target_path, progress_callback)
        elif download_type == 'mega':
            return self.download_mega(url, os.path.basename(zip_path))
        return False

    def extract_apk(self, apk_or_zip_path: str, extract_dir: str):
        """Extracts APK/ZIP archive into extract_dir."""
        if not os.path.isfile(apk_or_zip_path):
            raise FileNotFoundError(f"Archive file not found: {apk_or_zip_path}")

        if os.path.exists(extract_dir):
            shutil.rmtree(extract_dir)
            print(f"Removed previous extraction folder: {extract_dir}")

        print(f"Extracting '{apk_or_zip_path}' to '{extract_dir}' ...")
        with zipfile.ZipFile(apk_or_zip_path, 'r') as zf:
            zf.extractall(extract_dir)
        print("Extraction complete.")

    def detect_apk_type(self, extracted_dir: str) -> str:
        """Identifies whether an extracted APK is NBS Offline or classic v29."""
        luna_dir = os.path.join(extracted_dir, "assets", "luna", "mods")
        if os.path.isdir(luna_dir):
            return "nbsoffline"

        manifest_path = os.path.join(extracted_dir, "AndroidManifest.xml")
        if os.path.exists(manifest_path):
            try:
                with open(manifest_path, "rb") as f:
                    content = f.read()
                if b"nbsoffline" in content.lower():
                    return "nbsoffline"
            except Exception:
                pass

        return "classic_v29"

    def find_asset_paths(self, extracted_dir: str) -> Dict[str, str]:
        """Dynamically discovers csv_logic, localization, sc3d, and mod paths,
        supporting both modern NBS Offline (Luna mod architecture) and classic v29 APK layouts.
        """
        found_paths = {
            'csv_logic': '',
            'localization': '',
            'sc3d': '',
            'csv_client': '',
            'luna_mods': '',
            'is_nbsoffline': False
        }

        # Priority 1: Modern NBS Offline layout (assets/luna/mods/laser/assets/...)
        luna_laser_assets = os.path.join(extracted_dir, "assets", "luna", "mods", "laser", "assets")
        if os.path.isdir(luna_laser_assets):
            found_paths['is_nbsoffline'] = True
            found_paths['luna_mods'] = os.path.join(extracted_dir, "assets", "luna", "mods")
            found_paths['csv_logic'] = os.path.join(luna_laser_assets, "csv_logic")
            found_paths['localization'] = os.path.join(luna_laser_assets, "localization")
            found_paths['sc3d'] = os.path.join(luna_laser_assets, "sc3d")
            found_paths['csv_client'] = os.path.join(luna_laser_assets, "csv_client")
            return found_paths

        # Priority 2: Standard classic v29 layout (assets/...)
        standard_csv = os.path.join(extracted_dir, "assets", "csv_logic")
        standard_loc = os.path.join(extracted_dir, "assets", "localization")
        standard_sc3d = os.path.join(extracted_dir, "assets", "sc3d")
        standard_client = os.path.join(extracted_dir, "assets", "csv_client")

        if os.path.isdir(standard_csv):
            found_paths['csv_logic'] = standard_csv
        if os.path.isdir(standard_loc):
            found_paths['localization'] = standard_loc
        if os.path.isdir(standard_sc3d):
            found_paths['sc3d'] = standard_sc3d
        if os.path.isdir(standard_client):
            found_paths['csv_client'] = standard_client

        # Priority 3: Recursive scan fallback if any folder was missing
        if not found_paths['csv_logic'] or not found_paths['localization'] or not found_paths['sc3d']:
            for root, dirs, files in os.walk(extracted_dir):
                base_folder = os.path.basename(root).lower()
                files_lower = [f.lower() for f in files]
                if not found_paths['csv_logic']:
                    if base_folder == 'csv_logic' or 'characters.csv' in files_lower:
                        found_paths['csv_logic'] = root
                        if 'luna' in root:
                            found_paths['is_nbsoffline'] = True
                if not found_paths['localization']:
                    if base_folder == 'localization' or 'texts.csv' in files_lower:
                        found_paths['localization'] = root
                if not found_paths['sc3d']:
                    if base_folder == 'sc3d':
                        found_paths['sc3d'] = root
                if not found_paths['csv_client']:
                    if base_folder == 'csv_client':
                        found_paths['csv_client'] = root

        # Check for Luna mods root if is_nbsoffline detected
        luna_root = os.path.join(extracted_dir, "assets", "luna", "mods")
        if os.path.isdir(luna_root):
            found_paths['luna_mods'] = luna_root
            found_paths['is_nbsoffline'] = True

        # Ensure fallback folders exist
        if not found_paths['csv_logic']:
            found_paths['csv_logic'] = standard_csv
            os.makedirs(standard_csv, exist_ok=True)
        if not found_paths['localization']:
            found_paths['localization'] = standard_loc
            os.makedirs(standard_loc, exist_ok=True)
        if not found_paths['sc3d']:
            found_paths['sc3d'] = standard_sc3d
            os.makedirs(standard_sc3d, exist_ok=True)

        return found_paths

    def repack_apk(self, extracted_dir: str, output_apk_path: str):
        """Repacks directory into a clean APK/ZIP archive."""
        print(f"Repacking '{extracted_dir}' into '{output_apk_path}' ...")
        if os.path.exists(output_apk_path):
            os.remove(output_apk_path)

        # Create temporary zip archive
        temp_zip = output_apk_path + ".tmp.zip"
        if os.path.exists(temp_zip):
            os.remove(temp_zip)

        with zipfile.ZipFile(temp_zip, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
            for root, dirs, files in os.walk(extracted_dir):
                for f in files:
                    full_p = os.path.join(root, f)
                    rel_p = os.path.relpath(full_p, extracted_dir)
                    zf.write(full_p, rel_p)

        os.rename(temp_zip, output_apk_path)
        print("Repack complete.")

    def sign_apk(self, unsigned_apk_path: str,
                 uber_signer_jar: str,
                 final_output_path: str) -> Tuple[bool, str]:
        """Signs the APK using uber-apk-signer.jar if Java is available.
        
        Falls back safely to unsigned APK if Java or signer is unavailable.
        """
        java_cmd = shutil.which("java")
        if not java_cmd:
            print("Java is not found in PATH. Skipping APK alignment and signing.")
            if os.path.exists(final_output_path):
                self.create_backup(final_output_path, move=True)
            shutil.copy2(unsigned_apk_path, final_output_path)
            return False, final_output_path

        if not os.path.isfile(uber_signer_jar):
            print(f"uber-apk-signer.jar not found at '{uber_signer_jar}'. Skipping signing.")
            if os.path.exists(final_output_path):
                self.create_backup(final_output_path, move=True)
            shutil.copy2(unsigned_apk_path, final_output_path)
            return False, final_output_path

        print("Starting APK signing with uber-apk-signer ...")
        cmd = [java_cmd, "-jar", uber_signer_jar, "-a", unsigned_apk_path]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            print("Signer output:", res.stdout[:500])
            if res.returncode != 0:
                print(f"uber-apk-signer failed with code {res.returncode}: {res.stderr}")

            # uber-apk-signer generates `<base>-aligned-debugSigned.apk`
            dir_name = os.path.dirname(unsigned_apk_path)
            base_no_ext, _ = os.path.splitext(os.path.basename(unsigned_apk_path))
            signed_candidate = os.path.join(dir_name, f"{base_no_ext}-aligned-debugSigned.apk")

            if os.path.isfile(signed_candidate):
                if os.path.exists(final_output_path):
                    self.create_backup(final_output_path, move=True)
                os.rename(signed_candidate, final_output_path)
                print(f"Successfully signed APK saved as: {final_output_path}")
                return True, final_output_path
            else:
                print("Signed APK file was not produced, using unsigned APK.")
                if os.path.exists(final_output_path):
                    self.create_backup(final_output_path, move=True)
                shutil.copy2(unsigned_apk_path, final_output_path)
                return False, final_output_path
        except Exception as e:
            print(f"Error while signing APK: {e}")
            if os.path.exists(final_output_path):
                self.create_backup(final_output_path, move=True)
            shutil.copy2(unsigned_apk_path, final_output_path)
            return False, final_output_path
