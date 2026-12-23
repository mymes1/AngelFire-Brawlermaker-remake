"""Automated test suite for AngelFire Brawler Maker."""
import os
import shutil
import tempfile
import unittest
import zipfile
from unittest.mock import MagicMock, patch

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


class TestBrawlerModel(unittest.TestCase):
    def test_default_values(self):
        b = Brawler()
        self.assertEqual(b.brawlername, "AngelFire")
        self.assertEqual(b.capbrawlername, "ANGELFIRE")
        self.assertEqual(b.clean_speed(), "720")
        self.assertEqual(b.clean_hp(), "4000")
        self.assertEqual(b.clean_scale(), "116")
        self.assertEqual(b.clean_ammonumber(), "3")
        self.assertEqual(b.clean_damage(), "1000")

    def test_bounds_clamping(self):
        b = Brawler(speed="99999", hp="-50", scale="9999", ammonumber="10",
                    damage="50000", reloadtime="0", spread="400", numberofprojectiles="100")
        self.assertEqual(b.clean_speed(), "10000")
        self.assertEqual(b.clean_hp(), "1")
        self.assertEqual(b.clean_scale(), "580")
        self.assertEqual(b.clean_ammonumber(), "4")
        self.assertEqual(b.clean_damage(), "10000")
        self.assertEqual(b.clean_reloadtime(), "1")
        self.assertEqual(b.clean_spread(), "359")
        self.assertEqual(b.clean_numberofprojectiles(), "20")

    def test_invalid_string_values_fallback(self):
        b = Brawler(speed="invalid", hp="abc", ammonumber="xyz")
        self.assertEqual(b.clean_speed(), "720")
        self.assertEqual(b.clean_hp(), "4000")
        self.assertEqual(b.clean_ammonumber(), "3")


class TestAssetManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.sc3d_dir = os.path.join(self.test_dir, "sc3d")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_valid_extensions(self):
        self.assertTrue(AssetManager.is_supported_3d_extension("hero.scw"))
        self.assertTrue(AssetManager.is_supported_3d_extension("hero.glb"))
        self.assertTrue(AssetManager.is_supported_3d_extension("hero.dae"))
        self.assertTrue(AssetManager.is_supported_3d_extension("hero.obj"))
        self.assertFalse(AssetManager.is_supported_3d_extension("hero.txt"))

        self.assertTrue(AssetManager.is_supported_texture_extension("tex.png"))
        self.assertTrue(AssetManager.is_supported_texture_extension("tex.ktx"))
        self.assertTrue(AssetManager.is_supported_texture_extension("tex.pvr"))
        self.assertFalse(AssetManager.is_supported_texture_extension("tex.exe"))

    def test_copy_3d_model(self):
        src_file = os.path.join(self.test_dir, "my_model.glb")
        with open(src_file, "wb") as f:
            f.write(b"GLB_BINARY_CONTENT")

        copied_name = AssetManager.copy_3d_model(src_file, self.sc3d_dir)
        self.assertEqual(copied_name, "my_model.glb")
        dest_file = os.path.join(self.sc3d_dir, "my_model.glb")
        self.assertTrue(os.path.isfile(dest_file))
        with open(dest_file, "rb") as f:
            self.assertEqual(f.read(), b"GLB_BINARY_CONTENT")

    def test_copy_texture(self):
        src_file = os.path.join(self.test_dir, "my_tex.png")
        with open(src_file, "wb") as f:
            f.write(b"PNG_DATA")

        copied_name = AssetManager.copy_texture(src_file, self.sc3d_dir)
        self.assertEqual(copied_name, "my_tex.png")
        dest_file = os.path.join(self.sc3d_dir, "my_tex.png")
        self.assertTrue(os.path.isfile(dest_file))


class TestCsvLogicManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.csv_logic_dir = os.path.join(self.test_dir, "csv_logic")
        self.loc_dir = os.path.join(self.test_dir, "localization")
        os.makedirs(self.csv_logic_dir, exist_ok=True)
        os.makedirs(self.loc_dir, exist_ok=True)

        # Create sample localization file
        with open(os.path.join(self.loc_dir, "texts.csv"), "w", newline="", encoding="utf-8") as f:
            f.write("TID,EN\nstring,string\nTID_SHELLY,Shelly\n")

        # Create sample cards.csv
        with open(os.path.join(self.csv_logic_dir, "cards.csv"), "w", newline="", encoding="utf-8") as f:
            f.write("Name,IconSWF,IconExportName,Target,Disabled,LockedForChronos,DynamicRarityStartSeason,MetaType,RequiresCard,Type,Skill,Value,Value2,Value3,Rarity,TID,PowerNumberTID,PowerNumber2TID,PowerNumber3TID,PowerNumber4TID,PowerNumber5TID,PowerNumber6TID,Value4,TrophyRoadReward,IsMasteryReward\n")
            f.write("String,String,String,String,boolean,boolean,int,int,String,String,String,int,int,int,String,String,String,String,String,String,String,String,int,boolean,boolean\n")
            f.write("ShotgunGirl_unlock,sc/ui.sc,,ShotgunGirl,,,,0,,unlock,,,,,common,,,,,,,,101,,\n")

        # Create sample characters.csv
        with open(os.path.join(self.csv_logic_dir, "characters.csv"), "w", newline="", encoding="utf-8") as f:
            f.write("Name,LockedForChronos,Disabled,ItemName,WeaponSkill,UltimateSkill,Pet,Speed,Hitpoints,HealthPromilleLostPerSecond,HealPercentChange,LifeTimeTicks,MeleeAutoAttackSplashDamage,AutoAttackSpeedMs,AutoAttackDamage,UltiChargeMul,UltiChargeUltiMul,HeroType,UseSecondaryAttackInsteadOfAmmo,Skin,DefaultSkin,IsSecondaryHero,PrimaryHero,HasAutoAttack,Scale,IconSWF,IconExportName,TID\n")
            f.write("string,boolean,boolean,string,string,string,string,int,int,int,int,int,boolean,int,int,int,int,string,boolean,string,string,boolean,string,boolean,int,string,string,string\n")
            f.write("ShotgunGirl,,,shelly,ShotgunGirlWeapon,ShotgunGirlUlti,,720,3800,,,,,,,,120,110,Hero,,,BanditGirlDefault,,,116,sc/ui.sc,hero_icon_shelly,TID_SHELLY\n")

        # Create sample skills.csv
        with open(os.path.join(self.csv_logic_dir, "skills.csv"), "w", newline="", encoding="utf-8") as f:
            f.write("Name,Type,CanShoot,CanAttack,CanCancelEarlierAttack,Cooldown,ActiveMs,CastingRange,RechargePoint,MaxCharge,Damage,TimeBetweenAttacks,Spread,NumSpawns,BreakWalls,Projectile,IconSWF,IconExportName,AttackSound\n")
            f.write("string,string,boolean,boolean,boolean,int,int,int,int,int,int,int,int,int,boolean,string,string,string,string\n")
            f.write("ShotgunGirlWeapon,Attack,true,true,true,50,150,20,1000,3,1000,100,0,1,true,ShotgunGirlProjectile,sc/ui.sc,rapid_fire_button,rico_def_atk\n")

        # Create sample skins.csv
        with open(os.path.join(self.csv_logic_dir, "skins.csv"), "w", newline="", encoding="utf-8") as f:
            f.write("Name,Conf,Disabled,Campaigns,IconOverride,SkinGroupId,ObtainType,ObtainTypeCN,LastChance,MasterSkin,PetSkin,PetSkin2,CostClubCoins,CostStarPoints,CostGems,CostCoins,TID,ShopTID,Features,CommunityCredit,MaterialsFile,BlueTexture,RedTexture,BlueSpecular,RedSpecular,OutlineShader,PackOfferAnimOverride\n")
            f.write("string,string,boolean,string,string,int,int,int,boolean,string,string,string,int,int,int,int,string,string,string,string,string,string,string,string,string,string,string\n")
            f.write("BanditGirlDefault,BanditGirlDefault,,,,,,,,,,,,,,,,,,,,shelly_v2_01.pvr,shelly_v2_01.pvr,shelly_v2_01.pvr,shelly_v2_01.pvr,,\n")

        # Create sample skin_confs.csv
        with open(os.path.join(self.csv_logic_dir, "skin_confs.csv"), "w", newline="", encoding="utf-8") as f:
            f.write("Name,Character,Model,ModelCNOverride,GadgetModel,PortraitCameraFile,IntroCameraFile,IdleAnim,WalkAnim,PrimarySkillAnim,MainAttackProjectile,UltiProjectile\n")
            f.write("string,string,string,string,string,string,string,string,string,string,string,string\n")
            f.write("BanditGirlDefault,ShotgunGirl,shelly_geo.scw,,,shelly_base_cam.scw,shelly_intro_pose.scw,ShellyIdle,ShellyWalk,ShellyPrimary,OldProj,OldUltiProj\n")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_update_localization(self):
        b = Brawler(brawlername="Shadow", description="Shadow warrior")
        CsvLogicManager.update_localization(self.loc_dir, b)

        loc_file = os.path.join(self.loc_dir, "texts.csv")
        with open(loc_file, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("TID_SHADOW,Shadow", content)
        self.assertIn("TID_SHADOW_DESC,Shadow warrior", content)

    def test_update_custom_3d_model_in_skin_confs(self):
        b = Brawler(brawlername="Shadow")
        custom_model = "custom_shadow.glb"
        base_anim = "BanditGirlDefault"

        CsvLogicManager.update_skin_confs(
            csv_logic_path=self.csv_logic_dir,
            brawler=b,
            chosen_model=CUSTOM_MODEL_LABEL,
            custom_model_filename=custom_model,
            base_anim_rig=base_anim
        )

        rows = CsvLogicManager._read_csv_rows(os.path.join(self.csv_logic_dir, "skin_confs.csv"))
        shadow_row = [r for r in rows if r and r[0] == "ShadowDefault"][0]

        # Verify Name, Character, Model
        self.assertEqual(shadow_row[0], "ShadowDefault")
        self.assertEqual(shadow_row[1], "Shadow")
        self.assertEqual(shadow_row[2], "custom_shadow.glb")  # Custom 3D model!
        # Verify inherited animations from BanditGirlDefault
        self.assertEqual(shadow_row[7], "ShellyIdle")
        self.assertEqual(shadow_row[8], "ShellyWalk")
        self.assertEqual(shadow_row[9], "ShellyPrimary")
        # Verify projectile overrides are cleared
        self.assertEqual(shadow_row[10], "")
        self.assertEqual(shadow_row[11], "")

    def test_update_custom_texture_in_skins(self):
        b = Brawler(brawlername="Shadow")
        custom_texture = "shadow_tex.png"

        CsvLogicManager.update_skins(
            csv_logic_path=self.csv_logic_dir,
            brawler=b,
            chosen_texture=CUSTOM_TEXTURE_LABEL,
            custom_texture_filename=custom_texture
        )

        rows = CsvLogicManager._read_csv_rows(os.path.join(self.csv_logic_dir, "skins.csv"))
        shadow_row = [r for r in rows if r and r[0] == "ShadowDefault"][0]

        self.assertEqual(shadow_row[0], "ShadowDefault")
        self.assertEqual(shadow_row[1], "ShadowDefault")
        # Verify texture columns
        header = rows[0]
        col_map = {col.lower(): i for i, col in enumerate(header)}
        self.assertEqual(shadow_row[col_map["bluetexture"]], "shadow_tex.png")
        self.assertEqual(shadow_row[col_map["redtexture"]], "shadow_tex.png")

    def test_update_characters(self):
        b = Brawler(brawlername="Shadow", speed="800", hp="5000", scale="120", icon="colt")
        CsvLogicManager.update_characters(self.csv_logic_dir, b)

        rows = CsvLogicManager._read_csv_rows(os.path.join(self.csv_logic_dir, "characters.csv"))
        shadow_row = [r for r in rows if r and r[0] == "Shadow"][0]
        header = rows[0]
        col_map = {col.lower(): i for i, col in enumerate(header)}

        self.assertEqual(shadow_row[col_map["speed"]], "800")
        self.assertEqual(shadow_row[col_map["hitpoints"]], "5000")
        self.assertEqual(shadow_row[col_map["scale"]], "120")
        self.assertEqual(shadow_row[col_map["defaultskin"]], "ShadowDefault")
        self.assertEqual(shadow_row[col_map["iconexportname"]], "hero_icon_colt")

    def test_update_cards(self):
        b = Brawler(brawlername="Shadow", rarity="legendary")
        CsvLogicManager.update_cards(self.csv_logic_dir, b)

        rows = CsvLogicManager._read_csv_rows(os.path.join(self.csv_logic_dir, "cards.csv"))
        unlock_row = [r for r in rows if r and r[0] == "Shadow_unlock"][0]
        header = rows[0]
        col_map = {col.lower(): i for i, col in enumerate(header)}

        self.assertEqual(unlock_row[col_map["rarity"]], "legendary")
        self.assertEqual(unlock_row[col_map["target"]], "Shadow")
        self.assertEqual(unlock_row[col_map["type"]], "unlock")


class TestApkManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.mgr = ApkManager(workspace_dir=self.test_dir)

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_create_backup_non_colliding(self):
        test_file = os.path.join(self.test_dir, "test.apk")
        with open(test_file, "w") as f:
            f.write("test")

        b1 = self.mgr.create_backup(test_file)
        self.assertTrue(os.path.isfile(b1))
        self.assertIn("test.apk", b1)

        b2 = self.mgr.create_backup(test_file)
        self.assertTrue(os.path.isfile(b2))
        self.assertIn("test_1.apk", b2)

    def test_extract_and_find_asset_paths(self):
        mock_apk = os.path.join(self.test_dir, "nbsoffline.apk")
        with zipfile.ZipFile(mock_apk, "w") as zf:
            zf.writestr("assets/csv_logic/characters.csv", "Name\n")
            zf.writestr("assets/localization/texts.csv", "TID\n")
            zf.writestr("assets/sc3d/shelly_geo.scw", b"DATA")

        extract_dir = os.path.join(self.test_dir, "extracted")
        self.mgr.extract_apk(mock_apk, extract_dir)
        paths = self.mgr.find_asset_paths(extract_dir)

        self.assertTrue(os.path.isdir(paths["csv_logic"]))
        self.assertTrue(os.path.isdir(paths["localization"]))
        self.assertTrue(os.path.isdir(paths["sc3d"]))
        self.assertEqual(os.path.basename(paths["csv_logic"]), "csv_logic")

    def test_repack_apk(self):
        folder = os.path.join(self.test_dir, "to_repack")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "hello.txt"), "w") as f:
            f.write("world")

        out_apk = os.path.join(self.test_dir, "repacked.apk")
        self.mgr.repack_apk(folder, out_apk)
        self.assertTrue(os.path.isfile(out_apk))

        with zipfile.ZipFile(out_apk, "r") as zf:
            self.assertIn("hello.txt", zf.namelist())
            self.assertEqual(zf.read("hello.txt").decode(), "world")

    def test_download_direct_streaming(self):
        # Mock requests.get for direct URL (such as https://dl.natesworks.com/nbsoffline.apk)
        mock_resp = MagicMock()
        mock_resp.headers = {"content-length": "10"}
        mock_resp.iter_content.return_value = [b"chunk1", b"chunk2"]
        mock_resp.__enter__.return_value = mock_resp

        dest_file = os.path.join(self.test_dir, "downloaded.apk")
        progress_calls = []

        with patch("requests.get", return_value=mock_resp):
            success = self.mgr.download_direct(
                "https://dl.natesworks.com/nbsoffline.apk",
                dest_file,
                progress_callback=lambda d, t: progress_calls.append((d, t))
            )

        self.assertTrue(success)
        self.assertTrue(os.path.isfile(dest_file))
        with open(dest_file, "rb") as f:
            self.assertEqual(f.read(), b"chunk1chunk2")
        self.assertTrue(len(progress_calls) > 0)

    def test_sign_apk_fallback_when_no_java(self):
        unsigned = os.path.join(self.test_dir, "unsigned.apk")
        with open(unsigned, "wb") as f:
            f.write(b"UNSIGNED_APK")
        target = os.path.join(self.test_dir, "final.apk")

        with patch("shutil.which", return_value=None):
            signed, output_path = self.mgr.sign_apk(unsigned, "dummy.jar", target)

        self.assertFalse(signed)
        self.assertEqual(output_path, target)
        self.assertTrue(os.path.isfile(target))
        with open(target, "rb") as f:
            self.assertEqual(f.read(), b"UNSIGNED_APK")


class TestEndToEndWorkflow(unittest.TestCase):
    """Full end-to-end simulation of adding custom 3D model to NBS Offline APK."""
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.mgr = ApkManager(workspace_dir=self.test_dir)

        # 1. Create a mock base NBS Offline APK
        self.apk_path = os.path.join(self.test_dir, "nbsoffline.apk")
        with zipfile.ZipFile(self.apk_path, "w") as zf:
            zf.writestr("assets/csv_logic/cards.csv",
                        "Name,IconSWF,IconExportName,Target,Disabled,LockedForChronos,DynamicRarityStartSeason,MetaType,RequiresCard,Type,Skill,Value,Value2,Value3,Rarity,TID,PowerNumberTID,PowerNumber2TID,PowerNumber3TID,PowerNumber4TID,PowerNumber5TID,PowerNumber6TID,Value4,TrophyRoadReward,IsMasteryReward\n"
                        "String,String,String,String,boolean,boolean,int,int,String,String,String,int,int,int,String,String,String,String,String,String,String,String,int,boolean,boolean\n"
                        "ShotgunGirl_unlock,sc/ui.sc,,ShotgunGirl,,,,0,,unlock,,,,,common,,,,,,,,101,,\n")
            zf.writestr("assets/csv_logic/characters.csv",
                        "Name,LockedForChronos,Disabled,ItemName,WeaponSkill,UltimateSkill,Pet,Speed,Hitpoints,HealthPromilleLostPerSecond,HealPercentChange,LifeTimeTicks,MeleeAutoAttackSplashDamage,AutoAttackSpeedMs,AutoAttackDamage,UltiChargeMul,UltiChargeUltiMul,HeroType,UseSecondaryAttackInsteadOfAmmo,Skin,DefaultSkin,IsSecondaryHero,PrimaryHero,HasAutoAttack,IconSWF,IconExportName,TID\n"
                        "string,boolean,boolean,string,string,string,string,int,int,int,int,int,boolean,int,int,int,int,string,boolean,string,string,boolean,string,boolean,string,string,string\n"
                        "ShotgunGirl,,,shelly,ShotgunGirlWeapon,ShotgunGirlUlti,,720,3800,,,,,,,,120,110,Hero,,,BanditGirlDefault,,,,sc/ui.sc,hero_icon_shelly,TID_SHELLY\n")
            zf.writestr("assets/csv_logic/skills.csv",
                        "Name,Type,CanShoot,CanAttack,CanCancelEarlierAttack,Cooldown,ActiveMs,CastingRange,RechargePoint,MaxCharge,Damage,TimeBetweenAttacks,Spread,NumSpawns,BreakWalls,Projectile,IconSWF,IconExportName,AttackSound\n"
                        "string,string,boolean,boolean,boolean,int,int,int,int,int,int,int,int,int,boolean,string,string,string,string\n"
                        "ShotgunGirlWeapon,Attack,true,true,true,50,150,20,1000,3,1000,100,0,1,true,ShotgunGirlProjectile,sc/ui.sc,rapid_fire_button,rico_def_atk\n")
            zf.writestr("assets/csv_logic/skins.csv",
                        "Name,Conf,Disabled,Campaigns,IconOverride,SkinGroupId,ObtainType,ObtainTypeCN,LastChance,MasterSkin,PetSkin,PetSkin2,CostClubCoins,CostStarPoints,CostGems,CostCoins,TID,ShopTID,Features,CommunityCredit,MaterialsFile,BlueTexture,RedTexture,BlueSpecular,RedSpecular,OutlineShader,PackOfferAnimOverride\n"
                        "string,string,boolean,string,string,int,int,int,boolean,string,string,string,int,int,int,int,string,string,string,string,string,string,string,string,string,string,string\n"
                        "BanditGirlDefault,BanditGirlDefault,,,,,,,,,,,,,,,,,,,,shelly_v2_01.pvr,shelly_v2_01.pvr,shelly_v2_01.pvr,shelly_v2_01.pvr,,\n")
            zf.writestr("assets/csv_logic/skin_confs.csv",
                        "Name,Character,Model,ModelCNOverride,GadgetModel,PortraitCameraFile,IntroCameraFile,IdleAnim,WalkAnim,PrimarySkillAnim,MainAttackProjectile,UltiProjectile\n"
                        "string,string,string,string,string,string,string,string,string,string,string,string\n"
                        "BanditGirlDefault,ShotgunGirl,shelly_geo.scw,,,shelly_base_cam.scw,shelly_intro_pose.scw,ShellyIdle,ShellyWalk,ShellyPrimary,OldProj,OldUltiProj\n")
            zf.writestr("assets/localization/texts.csv",
                        "TID,EN\nstring,string\nTID_SHELLY,Shelly\n")

        # 2. Create custom 3D model and texture files
        self.custom_model_file = os.path.join(self.test_dir, "mecha_knight.glb")
        with open(self.custom_model_file, "wb") as f:
            f.write(b"GLB_3D_MODEL_DATA")

        self.custom_tex_file = os.path.join(self.test_dir, "mecha_tex.png")
        with open(self.custom_tex_file, "wb") as f:
            f.write(b"PNG_TEXTURE_DATA")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_full_brawler_creation_pipeline(self):
        # 1. Extract NBS Offline APK
        extract_dir = os.path.join(self.test_dir, "nbsoffline")
        self.mgr.extract_apk(self.apk_path, extract_dir)
        paths = self.mgr.find_asset_paths(extract_dir)

        # 2. Configure custom brawler
        brawler = Brawler(
            brawlername="MechaKnight",
            description="A futuristic robotic warrior",
            rarity="epic",
            attack_name="Laser Blade",
            attack_description="Strikes forward with high energy",
            ulti_name="Energy Overload",
            ulti_description="Discharges plasma in all directions",
            speed="820",
            hp="6000",
            icon="bull",
            scale="130",
            damage="1800",
            range="18",
            chosen_model=CUSTOM_MODEL_LABEL,
            chosen_texture=CUSTOM_TEXTURE_LABEL,
            custom_model_path=self.custom_model_file,
            custom_texture_path=self.custom_tex_file,
            base_anim_rig="BanditGirlDefault"
        )

        # 3. Copy custom assets to assets/sc3d
        model_filename = AssetManager.copy_3d_model(brawler.custom_model_path, paths['sc3d'])
        tex_filename = AssetManager.copy_texture(brawler.custom_texture_path, paths['sc3d'])
        self.assertEqual(model_filename, "mecha_knight.glb")
        self.assertEqual(tex_filename, "mecha_tex.png")

        # 4. Update CSV files
        CsvLogicManager.update_localization(paths['localization'], brawler)
        CsvLogicManager.update_cards(paths['csv_logic'], brawler)
        CsvLogicManager.update_characters(paths['csv_logic'], brawler)
        CsvLogicManager.update_skills(paths['csv_logic'], brawler)
        CsvLogicManager.update_skins(paths['csv_logic'], brawler, CUSTOM_TEXTURE_LABEL, tex_filename)
        CsvLogicManager.update_skin_confs(paths['csv_logic'], brawler, CUSTOM_MODEL_LABEL, model_filename, brawler.base_anim_rig)

        # 5. Repack APK
        work_dir = os.path.join(self.test_dir, "nbsoffline-BrawlerMaker")
        os.rename(extract_dir, work_dir)
        repacked_apk = os.path.join(self.test_dir, "nbsoffline-BrawlerMaker.apk")
        self.mgr.repack_apk(work_dir, repacked_apk)

        # 6. Verify contents of repacked APK
        with zipfile.ZipFile(repacked_apk, "r") as zf:
            file_list = zf.namelist()
            self.assertIn("assets/sc3d/mecha_knight.glb", file_list)
            self.assertIn("assets/sc3d/mecha_tex.png", file_list)
            self.assertEqual(zf.read("assets/sc3d/mecha_knight.glb"), b"GLB_3D_MODEL_DATA")
            self.assertEqual(zf.read("assets/sc3d/mecha_tex.png"), b"PNG_TEXTURE_DATA")

            # Check skin_confs.csv
            skin_confs = zf.read("assets/csv_logic/skin_confs.csv").decode("utf-8")
            self.assertIn("MechaKnightDefault,MechaKnight,mecha_knight.glb", skin_confs)
            self.assertIn("ShellyIdle,ShellyWalk,ShellyPrimary", skin_confs)

            # Check skins.csv
            skins = zf.read("assets/csv_logic/skins.csv").decode("utf-8")
            self.assertIn("MechaKnightDefault,MechaKnightDefault", skins)
            self.assertIn("mecha_tex.png", skins)

            # Check localization
            texts = zf.read("assets/localization/texts.csv").decode("utf-8")
            self.assertIn("TID_MECHAKNIGHT,MechaKnight", texts)
            self.assertIn("Laser Blade", texts)

    def test_nbsoffline_luna_architecture_and_csv_generation(self):
        """Validates NBS Offline Luna directory discovery and authentic CSV generation."""
        # 1. Create simulated NBS Offline APK structure
        nbsoffline_dir = os.path.join(self.test_dir, "simulated_nbsoffline")
        luna_assets = os.path.join(nbsoffline_dir, "assets", "luna", "mods", "laser", "assets")
        luna_csv = os.path.join(luna_assets, "csv_logic")
        luna_loc = os.path.join(luna_assets, "localization")
        luna_sc3d = os.path.join(luna_assets, "sc3d")
        os.makedirs(luna_csv, exist_ok=True)
        os.makedirs(luna_loc, exist_ok=True)
        os.makedirs(luna_sc3d, exist_ok=True)

        # Copy authentic templates from templates/nbsoffline
        template_dir = os.path.join(os.path.dirname(__file__), "templates", "nbsoffline")
        for f in ["characters.csv", "skills.csv", "cards.csv", "skins.csv", "skin_confs.csv", "projectiles_logic.csv"]:
            src = os.path.join(template_dir, f)
            if os.path.exists(src):
                shutil.copy2(src, os.path.join(luna_csv, f))
        if os.path.exists(os.path.join(template_dir, "texts.csv")):
            shutil.copy2(os.path.join(template_dir, "texts.csv"), os.path.join(luna_loc, "texts.csv"))

        # Test path discovery
        paths = self.mgr.find_asset_paths(nbsoffline_dir)
        self.assertTrue(paths['is_nbsoffline'])
        self.assertEqual(paths['csv_logic'], luna_csv)
        self.assertEqual(paths['localization'], luna_loc)
        self.assertEqual(paths['sc3d'], luna_sc3d)
        self.assertEqual(self.mgr.detect_apk_type(nbsoffline_dir), "nbsoffline")

        # Test brawler generation into authentic NBS Offline CSVs
        brawler = Brawler(
            brawlername="NBSHero",
            description="Created for NBS Offline testing",
            attack_name="HyperStrike",
            ulti_name="MegaNova",
            chosen_texture="BanditGirlDefault",
            chosen_model="BanditGirlDefault",
            base_anim_rig="BanditGirlDefault",
            range="25",
            damage="1400",
            chosen_projectile="ShotgunGirlProjectile"
        )

        # Test CSV updates
        CsvLogicManager.update_localization(paths['localization'], brawler)
        CsvLogicManager.update_cards(paths['csv_logic'], brawler)
        CsvLogicManager.update_characters(paths['csv_logic'], brawler)
        CsvLogicManager.update_skills(paths['csv_logic'], brawler)
        CsvLogicManager.update_skins(paths['csv_logic'], brawler, "BanditGirlDefault")
        CsvLogicManager.update_skin_confs(paths['csv_logic'], brawler, "BanditGirlDefault", custom_model_filename="custom_hero.glb")

        # Verify characters.csv
        char_rows = CsvLogicManager._read_csv_rows(os.path.join(luna_csv, "characters.csv"))
        self.assertEqual(len(char_rows[-1]), len(char_rows[0]))
        self.assertEqual(char_rows[-1][0], "NBSHero")

        # Verify skills.csv
        skill_rows = CsvLogicManager._read_csv_rows(os.path.join(luna_csv, "skills.csv"))
        col_map = {c.strip().strip('\"').lower(): i for i, c in enumerate(skill_rows[0])}
        self.assertEqual(len(skill_rows[-1]), len(skill_rows[0]))
        self.assertEqual(skill_rows[-2][col_map['name']], "NBSHeroWeapon")
        self.assertEqual(skill_rows[-2][col_map['behaviortype']], "Attack")
        self.assertEqual(skill_rows[-2][col_map['equiptype']], "weapon")
        self.assertEqual(skill_rows[-1][col_map['name']], "NBSHeroUlti")
        self.assertEqual(skill_rows[-1][col_map['equiptype']], "ulti")

        # Verify cards.csv
        card_rows = CsvLogicManager._read_csv_rows(os.path.join(luna_csv, "cards.csv"))
        self.assertEqual(len(card_rows[-1]), len(card_rows[0]))
        card_col_map = {c.strip().strip('\"').lower(): i for i, c in enumerate(card_rows[0])}
        self.assertEqual(card_rows[-4][card_col_map['name']], "NBSHero_unlock")
        self.assertEqual(card_rows[-4][card_col_map['metatype']], "0")
        self.assertEqual(card_rows[-3][card_col_map['name']], "NBSHero_hp")
        self.assertEqual(card_rows[-3][card_col_map['powericon1exportname']], "genicon_health")

        # Verify skin_confs.csv
        sc_rows = CsvLogicManager._read_csv_rows(os.path.join(luna_csv, "skin_confs.csv"))
        sc_col_map = {c.strip().strip('\"').lower(): i for i, c in enumerate(sc_rows[0])}
        self.assertEqual(len(sc_rows[-1]), len(sc_rows[0]))
        self.assertEqual(sc_rows[-1][sc_col_map['name']], "NBSHeroDefault")
        self.assertEqual(sc_rows[-1][sc_col_map['model']], "custom_hero.glb")

        # Verify projectile listing
        projs = CsvLogicManager.get_all_projectiles(luna_csv)
        self.assertTrue(len(projs) > 100)
        self.assertIn("ShotgunGirlProjectile", projs)



class TestBuildWorkflowAndServer(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        import server
        server.app.config['TESTING'] = True
        self.client = server.app.test_client()

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_workflow_build_apk_and_exe(self):
        from build_workflow import build_tool_apk, build_tool_exe, ensure_dist_dir
        import pefile

        dist = ensure_dist_dir()
        self.assertTrue(os.path.isdir(dist))

        # Test build Brawler Maker Tool APK
        apk_path = build_tool_apk()
        self.assertTrue(os.path.isfile(apk_path))
        self.assertTrue(apk_path.endswith(".apk"))
        self.assertIn("AngelFire's Brawler Maker", os.path.basename(apk_path))

        # Verify APK package, classes.dex, and v1 signature
        with zipfile.ZipFile(apk_path, 'r') as zf:
            namelist = zf.namelist()
            self.assertIn("AndroidManifest.xml", namelist)
            self.assertIn("classes.dex", namelist)
            self.assertIn("META-INF/CERT.RSA", namelist)
            manifest_raw = zf.read("AndroidManifest.xml")
            has_package = (
                b"brawlermaker" in manifest_raw.lower() or
                "brawlermaker" in manifest_raw.decode("utf-16le", errors="ignore").lower() or
                "brawlermaker" in manifest_raw.replace(b"\x00", b"").decode("latin1", errors="ignore").lower()
            )
            self.assertTrue(has_package)

        # Test build Brawler Maker Tool Windows EXE
        exe_path = build_tool_exe()
        self.assertTrue(os.path.isfile(exe_path))
        pe = pefile.PE(exe_path)
        self.assertTrue(pe.is_exe())

    def test_server_routes(self):
        # Test index page
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"ANGELFIRE'S BRAWLER MAKER", resp.data)

        # Test artifacts API
        resp = self.client.get('/api/artifacts')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('artifacts', data)

        # Test build APK API endpoint
        resp = self.client.post('/api/build-apk', data={
            'brawlername': 'TestHero',
            'base_profile': 'nbsoffline'
        })
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.get_json()['success'])

        # Test build EXE API endpoint
        resp = self.client.post('/api/build-exe')
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.get_json()['success'])

    def test_tool_apk_nbsoffline_support_and_assets(self):
        """Verifies Tool APK has embedded NBS Offline assets and Kotlin source configs."""
        from build_workflow import build_tool_apk

        apk_path = build_tool_apk()
        with zipfile.ZipFile(apk_path, 'r') as zf:
            namelist = zf.namelist()
            # Assert NBS Offline templates embedded in assets
            self.assertIn("assets/templates/nbsoffline/characters.csv", namelist)
            self.assertIn("assets/templates/nbsoffline/skills.csv", namelist)
            self.assertIn("assets/templates/nbsoffline/cards.csv", namelist)
            self.assertIn("assets/templates/nbsoffline/projectiles_logic.csv", namelist)
            self.assertIn("assets/templates/nbsoffline/luna/laser_manifest.json", namelist)
            self.assertIn("assets/brawler_maker/csv_logic_manager.py", namelist)

        # Assert Kotlin core files configured for NBS Offline
        base_game_kt = open("core/src/main/kotlin/com/angelfirela/brawlermaker/core/BaseGame.kt").read()
        self.assertIn("NBS_PAGE_URL", base_game_kt)
        self.assertIn("NBS_REFERER", base_game_kt)
        self.assertIn("downloadNbsOffline", base_game_kt)

        game_data_kt = open("core/src/main/kotlin/com/angelfirela/brawlermaker/core/GameData.kt").read()
        self.assertIn("projectiles_logic", game_data_kt)
        self.assertIn("Projectiles", game_data_kt)
        self.assertIn("DiffuseTexture", game_data_kt)
        self.assertIn("isNbsoffline", game_data_kt)

        exporter_kt = open("core/src/main/kotlin/com/angelfirela/brawlermaker/core/Exporter.kt").read()
        self.assertIn("files.prefix", exporter_kt)

    def test_tool_apk_classes_dex_and_crash_prevention(self):
        """Verifies that classes.dex in the Tool APK contains real class definitions
        (class_defs_size > 0), including MainActivity and FileProvider, ensuring
        Android will not crash with ClassNotFoundException upon launch.
        """
        import struct
        from build_workflow import build_tool_apk
        import app

        apk_path = build_tool_apk()
        with zipfile.ZipFile(apk_path, 'r') as zf:
            dex = zf.read('classes.dex')
            self.assertTrue(len(dex) > 1000, "classes.dex must contain real bytecode")
            hdr = struct.unpack('<20I', dex[0x20:0x70])
            class_defs_size = hdr[14]
            self.assertGreater(class_defs_size, 0, "class_defs_size must be greater than 0")
            dex_text = dex.decode('latin-1')
            self.assertIn("MainActivity", dex_text)
            self.assertIn("FileProvider", dex_text)

        # Verify app.run_gui does not crash when headless
        with patch("server.run_server", return_value=None):
            app.run_gui()


if __name__ == "__main__":
    unittest.main()
