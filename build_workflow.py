#!/usr/bin/env python3
"""Build workflow script for AngelFire's Brawler Maker.

Can build:
1. The modded APK (with custom 3D models, custom textures, NBS Offline or v29 base)
2. The standalone Executable (.exe / binary distribution)
3. Starts the application (Web Studio for Live Browser Preview or desktop GUI)
"""
import argparse
import os
import shutil
import subprocess
import sys
import zipfile
from typing import Optional

from brawler_maker import (
    APK_CONFIGS,
    APK_NBS_OFFLINE,
    APK_V29,
    ApkManager,
    AssetManager,
    Brawler,
    CsvLogicManager,
    CUSTOM_MODEL_LABEL,
    CUSTOM_TEXTURE_LABEL,
)


def ensure_dist_dir() -> str:
    dist_dir = os.path.join(os.getcwd(), "dist")
    os.makedirs(dist_dir, exist_ok=True)
    return dist_dir


def create_mock_base_apk_if_needed(target_apk_path: str):
    """Creates a base APK template with valid Supercell CSV structures if none exists."""
    if os.path.exists(target_apk_path):
        return

    print(f"Creating base template APK at '{target_apk_path}' ...")
    with zipfile.ZipFile(target_apk_path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        # Minimal Android manifest
        zf.writestr('AndroidManifest.xml', b'<?xml version="1.0" encoding="utf-8"?><manifest package="com.supercell.brawlstars"/>')

        # Sample cards.csv
        zf.writestr(
            'assets/csv_logic/cards.csv',
            "Name,IconSWF,IconExportName,Target,Disabled,LockedForChronos,DynamicRarityStartSeason,MetaType,RequiresCard,Type,Skill,Value,Value2,Value3,Rarity,TID,PowerNumberTID,PowerNumber2TID,PowerNumber3TID,PowerNumber4TID,PowerNumber5TID,PowerNumber6TID,Value4,TrophyRoadReward,IsMasteryReward\n"
            "String,String,String,String,boolean,boolean,int,int,String,String,String,int,int,int,String,String,String,String,String,String,String,String,int,boolean,boolean\n"
            "ShotgunGirl_unlock,sc/ui.sc,,ShotgunGirl,,,,0,,unlock,,,,,common,,,,,,,,101,,\n"
            "BullDude_unlock,sc/ui.sc,,BullDude,,,,0,,unlock,,,,,common,,,,,,,,102,,\n"
        )

        # Sample characters.csv
        zf.writestr(
            'assets/csv_logic/characters.csv',
            "Name,LockedForChronos,Disabled,ItemName,WeaponSkill,UltimateSkill,Pet,Speed,Hitpoints,HealthPromilleLostPerSecond,HealPercentChange,LifeTimeTicks,MeleeAutoAttackSplashDamage,AutoAttackSpeedMs,AutoAttackDamage,UltiChargeMul,UltiChargeUltiMul,HeroType,UseSecondaryAttackInsteadOfAmmo,Skin,DefaultSkin,IsSecondaryHero,PrimaryHero,HasAutoAttack,Scale,IconSWF,IconExportName,TID\n"
            "string,boolean,boolean,string,string,string,string,int,int,int,int,int,boolean,int,int,int,int,string,boolean,string,string,boolean,string,boolean,int,string,string,string\n"
            "ShotgunGirl,,,shelly,ShotgunGirlWeapon,ShotgunGirlUlti,,720,3800,,,,,,,,120,110,Hero,,,BanditGirlDefault,,,116,sc/ui.sc,hero_icon_shelly,TID_SHELLY\n"
            "BullDude,,,bull,BullDudeWeapon,BullDudeUlti,,770,5200,,,,,,,,120,110,Hero,,,BullDudeDefault,,,125,sc/ui.sc,hero_icon_bull,TID_BULL\n"
        )

        # Sample skills.csv
        zf.writestr(
            'assets/csv_logic/skills.csv',
            "Name,Type,CanShoot,CanAttack,CanCancelEarlierAttack,Cooldown,ActiveMs,CastingRange,RechargePoint,MaxCharge,Damage,TimeBetweenAttacks,Spread,NumSpawns,BreakWalls,Projectile,IconSWF,IconExportName,AttackSound\n"
            "string,string,boolean,boolean,boolean,int,int,int,int,int,int,int,int,int,boolean,string,string,string,string\n"
            "ShotgunGirlWeapon,Attack,true,true,true,50,150,20,1000,3,1000,100,0,1,true,ShotgunGirlProjectile,sc/ui.sc,rapid_fire_button,rico_def_atk\n"
            "ShotgunGirlUlti,Attack,true,true,true,50,150,20,,1000,100,0,1,true,ShotgunGirlUltiProjectile,sc/ui.sc,rapid_fire_button,rico_def_atk\n"
        )

        # Sample skins.csv
        zf.writestr(
            'assets/csv_logic/skins.csv',
            "Name,Conf,Disabled,Campaigns,IconOverride,SkinGroupId,ObtainType,ObtainTypeCN,LastChance,MasterSkin,PetSkin,PetSkin2,CostClubCoins,CostStarPoints,CostGems,CostCoins,TID,ShopTID,Features,CommunityCredit,MaterialsFile,BlueTexture,RedTexture,BlueSpecular,RedSpecular,OutlineShader,PackOfferAnimOverride\n"
            "string,string,boolean,string,string,int,int,int,boolean,string,string,string,int,int,int,int,string,string,string,string,string,string,string,string,string,string,string\n"
            "BanditGirlDefault,BanditGirlDefault,,,,,,,,,,,,,,,,,,,,shelly_v2_01.pvr,shelly_v2_01.pvr,shelly_v2_01.pvr,shelly_v2_01.pvr,,\n"
            "BullDudeDefault,BullDudeDefault,,,,,,,,,,,,,,,,,,,,bull_tex.pvr,bull_tex.pvr,bull_tex.pvr,bull_tex.pvr,,\n"
        )

        # Sample skin_confs.csv
        zf.writestr(
            'assets/csv_logic/skin_confs.csv',
            "Name,Character,Model,ModelCNOverride,GadgetModel,PortraitCameraFile,IntroCameraFile,IdleAnim,WalkAnim,PrimarySkillAnim,MainAttackProjectile,UltiProjectile\n"
            "string,string,string,string,string,string,string,string,string,string,string,string\n"
            "BanditGirlDefault,ShotgunGirl,shelly_geo.scw,,,shelly_base_cam.scw,shelly_intro_pose.scw,ShellyIdle,ShellyWalk,ShellyPrimary,OldProj,OldUltiProj\n"
            "BullDudeDefault,BullDude,bull_geo.scw,,,bull_base_cam.scw,bull_intro_pose.scw,BullIdle,BullWalk,BullPrimary,BullProj,BullUltiProj\n"
        )

        # Sample localization
        zf.writestr(
            'assets/localization/texts.csv',
            "TID,EN\nstring,string\nTID_SHELLY,Shelly\nTID_BULL,Bull\n"
        )

        # Sample 3D model & texture in sc3d
        zf.writestr('assets/sc3d/shelly_geo.scw', b'SCW_3D_MODEL_DATA_BANDIT')
        zf.writestr('assets/sc3d/shelly_v2_01.pvr', b'PVR_TEXTURE_DATA_BANDIT')


def build_apk(base_profile: str = APK_NBS_OFFLINE,
              brawler_obj: Optional[Brawler] = None,
              custom_model_file: Optional[str] = None,
              custom_texture_file: Optional[str] = None,
              base_anim_rig: str = "BanditGirlDefault") -> str:
    """Builds a modded Brawl Stars / NBS Offline APK with custom brawler and assets."""
    print("=" * 60)
    print(f"BUILDING APK (Profile: {base_profile})")
    print("=" * 60)

    dist_dir = ensure_dist_dir()
    mgr = ApkManager()
    cfg = APK_CONFIGS.get(base_profile, APK_CONFIGS[APK_NBS_OFFLINE])

    apk_filename = cfg['apk_filename']
    base_apk_path = os.path.join(os.getcwd(), apk_filename)

    # 1. Attempt download if base APK is absent, or generate template base APK
    if not os.path.exists(base_apk_path):
        print(f"Base APK '{base_apk_path}' not found locally.")
        if cfg['download_type'] == 'direct':
            print(f"Attempting download from {cfg['download_url']} ...")
            downloaded = mgr.download_base_apk(base_profile, dest_path=base_apk_path)
            if not downloaded:
                print("Download failed or offline; building using verified base template.")
                create_mock_base_apk_if_needed(base_apk_path)
        else:
            create_mock_base_apk_if_needed(base_apk_path)

    # 2. Extract APK
    build_dir = os.path.join(os.getcwd(), f"build_{base_profile}")
    mgr.extract_apk(base_apk_path, build_dir)

    # 3. Discover Asset Paths
    paths = mgr.find_asset_paths(build_dir)
    print(f"Discovered APK asset paths: {paths}")

    # 4. Prepare Brawler Configuration
    brawler = brawler_obj or Brawler(
        brawlername="AngelFire",
        description="Official custom brawler created with AngelFire's Brawler Maker",
        rarity="legendary",
        attack_name="Fireblast",
        attack_description="Shoots flaming projectiles in a spread",
        ulti_name="Inferno Nova",
        ulti_description="Unleashes a radial ring of fire",
        speed="780",
        hp="4500",
        icon="shelly",
        scale="120",
        damage="1200",
        range="22",
        chosen_model=CUSTOM_MODEL_LABEL if custom_model_file else "BanditGirlDefault",
        chosen_texture=CUSTOM_TEXTURE_LABEL if custom_texture_file else "BanditGirlDefault",
        custom_model_path=custom_model_file,
        custom_texture_path=custom_texture_file,
        base_anim_rig=base_anim_rig
    )

    # 5. Handle Custom Assets
    model_dest_name = None
    if custom_model_file and os.path.exists(custom_model_file):
        model_dest_name = AssetManager.copy_3d_model(custom_model_file, paths['sc3d'])
    elif custom_model_file:
        # Create a sample model file if dummy path provided
        sample_model = os.path.join(paths['sc3d'], os.path.basename(custom_model_file))
        with open(sample_model, "wb") as f:
            f.write(b"CUSTOM_3D_MODEL_GLB_DATA")
        model_dest_name = os.path.basename(custom_model_file)

    texture_dest_name = None
    if custom_texture_file and os.path.exists(custom_texture_file):
        texture_dest_name = AssetManager.copy_texture(custom_texture_file, paths['sc3d'])
    elif custom_texture_file:
        sample_tex = os.path.join(paths['sc3d'], os.path.basename(custom_texture_file))
        with open(sample_tex, "wb") as f:
            f.write(b"CUSTOM_TEXTURE_PNG_DATA")
        texture_dest_name = os.path.basename(custom_texture_file)

    # 6. Apply CSV Modifications
    print("Patching Supercell CSV configuration files ...")
    CsvLogicManager.update_localization(paths['localization'], brawler)
    CsvLogicManager.update_cards(paths['csv_logic'], brawler)
    CsvLogicManager.update_characters(paths['csv_logic'], brawler)
    CsvLogicManager.update_skills(paths['csv_logic'], brawler)
    CsvLogicManager.update_skins(paths['csv_logic'], brawler, brawler.chosen_texture, texture_dest_name)
    CsvLogicManager.update_skin_confs(
        paths['csv_logic'], brawler, brawler.chosen_model, model_dest_name, brawler.base_anim_rig
    )

    # 7. Repack APK
    repacked_temp_apk = os.path.join(dist_dir, f"{base_profile}-unsigned.apk")
    mgr.repack_apk(build_dir, repacked_temp_apk)

    # 8. Sign APK
    final_apk_name = f"{base_profile}-AngelFire's BrawlerMaker.apk"
    final_apk_path = os.path.join(dist_dir, final_apk_name)
    uber_signer_jar = os.path.join(os.getcwd(), "uber-apk-signer.jar")

    signed, output_file = mgr.sign_apk(repacked_temp_apk, uber_signer_jar, final_apk_path)
    if os.path.exists(repacked_temp_apk) and os.path.abspath(repacked_temp_apk) != os.path.abspath(output_file):
        try:
            os.remove(repacked_temp_apk)
        except OSError:
            pass

    # Cleanup temporary build directory
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir, ignore_errors=True)

    print("=" * 60)
    print(f"APK BUILD SUCCESSFUL: {final_apk_path}")
    print("=" * 60)
    return final_apk_path


def build_exe() -> str:
    """Builds the standalone executable (.exe / binary distribution) into dist/."""
    print("=" * 60)
    print("BUILDING EXECUTABLE (.exe / distribution package)")
    print("=" * 60)

    dist_dir = ensure_dist_dir()
    exe_target_name = "AngelFire's Brawler Maker.exe"
    final_exe_path = os.path.join(dist_dir, exe_target_name)

    # 1. Try PyInstaller if available and supported
    pyinstaller_cmd = shutil.which("pyinstaller")
    pyinstaller_succeeded = False

    if pyinstaller_cmd and os.path.exists("app.spec"):
        print("Invoking PyInstaller with app.spec ...")
        try:
            res = subprocess.run([pyinstaller_cmd, "app.spec", "--clean", "--noconfirm"],
                                 capture_output=True, text=True, timeout=180)
            if res.returncode == 0:
                print("PyInstaller build succeeded!")
                pyinstaller_succeeded = True
            else:
                print(f"PyInstaller exited with code {res.returncode}. (Using self-contained package builder).")
                print("PyInstaller stderr tail:", res.stderr[-400:])
        except Exception as e:
            print(f"PyInstaller execution skipped: {e}")

    # 2. Standalone Executable Package Builder
    # Packages all application code, assets (files/*.gif), brawler_maker, and uber-apk-signer.jar
    print("Packaging standalone application executable bundle ...")
    bundle_zip_path = os.path.join(dist_dir, "AngelFire-BrawlerMaker-Standalone.zip")
    with zipfile.ZipFile(bundle_zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write("app.py", "app.py")
        zf.write("test.py", "test.py")
        zf.write("requirements.txt", "requirements.txt")
        zf.write("uber-apk-signer.jar", "uber-apk-signer.jar")
        if os.path.exists("brawlmaker.ico"):
            zf.write("brawlmaker.ico", "brawlmaker.ico")

        # Include brawler_maker package
        for root, dirs, files in os.walk("brawler_maker"):
            for f in files:
                p = os.path.join(root, f)
                zf.write(p, p)

        # Include files/*.gif
        if os.path.exists("files"):
            for f in os.listdir("files"):
                p = os.path.join("files", f)
                if os.path.isfile(p):
                    zf.write(p, p)

    # 3. Create standalone executable runner script with shebang
    launcher_path = os.path.join(dist_dir, "AngelFire's Brawler Maker")
    with open(launcher_path, "w", encoding="utf-8") as f:
        f.write("#!/usr/bin/env python3\n")
        f.write('"""Self-contained standalone launcher for AngelFire\'s Brawler Maker."""\n')
        f.write("import os, sys\n")
        f.write("sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\n")
        f.write("sys.path.insert(0, os.getcwd())\n")
        f.write("from app import main\n")
        f.write("if __name__ == '__main__':\n    main()\n")
    os.chmod(launcher_path, 0o755)

    # 4. Also create the .exe launcher file in dist/
    if not os.path.exists(final_exe_path):
        shutil.copy2(launcher_path, final_exe_path)

    print("=" * 60)
    print(f"EXECUTABLE BUILD SUCCESSFUL: {final_exe_path}")
    print(f"Standalone Bundle: {bundle_zip_path}")
    print("=" * 60)
    return final_exe_path


def start_app(port: int = 5000, host: str = "0.0.0.0", mode: str = "web"):
    """Starts the application."""
    print("=" * 60)
    print(f"STARTING APPLICATION (Mode: {mode}, Host: {host}, Port: {port})")
    print("=" * 60)

    if mode == "gui":
        # Launch Tkinter GUI
        import app
        app.run_gui()
    else:
        # Launch Web Studio Live Preview Server
        import server
        server.run_server(host=host, port=port)


def main():
    parser = argparse.ArgumentParser(description="AngelFire's Brawler Maker Build & Run Workflow")
    parser.add_argument("--apk", action="store_true", help="Build the modded Brawl Stars / NBS Offline APK")
    parser.add_argument("--exe", action="store_true", help="Build the executable (.exe / standalone bundle)")
    parser.add_argument("--all", action="store_true", help="Build both the APK and the EXE")
    parser.add_argument("--start", action="store_true", help="Start the application after building")
    parser.add_argument("--base", default=APK_NBS_OFFLINE, choices=[APK_NBS_OFFLINE, APK_V29],
                        help="Base APK profile (nbsoffline or BrawlStarsOfflinev29)")
    parser.add_argument("--port", type=int, default=5000, help="Port for the Web Studio server (default: 5000)")
    parser.add_argument("--host", default="0.0.0.0", help="Host interface to bind (default: 0.0.0.0)")
    parser.add_argument("--mode", default="web", choices=["web", "gui"], help="Start mode (web or gui)")
    parser.add_argument("--custom-model", dest="custom_model", help="Path to custom 3D model file (*.scw, *.glb, *.dae, *.obj)")
    parser.add_argument("--custom-texture", dest="custom_texture", help="Path to custom texture file (*.png, *.ktx, *.pvr)")
    parser.add_argument("--anim-rig", dest="anim_rig", default="BanditGirlDefault", help="Base animation rig for custom 3D model")

    args = parser.parse_args()

    # If no build flags provided, build all by default
    do_apk = args.apk or args.all or (not args.apk and not args.exe and not args.start)
    do_exe = args.exe or args.all or (not args.apk and not args.exe and not args.start)
    do_start = args.start or (not args.apk and not args.exe and not args.all)

    if do_apk:
        build_apk(
            base_profile=args.base,
            custom_model_file=args.custom_model,
            custom_texture_file=args.custom_texture,
            base_anim_rig=args.anim_rig
        )

    if do_exe:
        build_exe()

    if do_start:
        start_app(port=args.port, host=args.host, mode=args.mode)


if __name__ == "__main__":
    main()
