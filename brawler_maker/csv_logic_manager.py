"""CSV logic management for cards, characters, skills, skins, skin_confs, and localization."""
import csv
import os
import random
from typing import Dict, List, Optional

from brawler_maker.config import CUSTOM_MODEL_LABEL, CUSTOM_TEXTURE_LABEL
from brawler_maker.model import Brawler


class CsvLogicManager:
    @staticmethod
    def _read_csv_rows(file_path: str) -> List[List[str]]:
        if not os.path.exists(file_path):
            return []
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            reader = csv.reader(f)
            return list(reader)

    @staticmethod
    def _write_csv_rows(file_path: str, rows: List[List[str]], mode: str = 'w'):
        with open(file_path, mode, newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(rows)

    @staticmethod
    def _append_csv_row(file_path: str, row: List[str]):
        with open(file_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(row)

    @classmethod
    def get_all_skin_names(cls, csv_logic_path: str) -> List[str]:
        """Returns sorted list of all skin names from skins.csv."""
        skins_file = os.path.join(csv_logic_path, 'skins.csv')
        rows = cls._read_csv_rows(skins_file)
        if len(rows) < 3:
            return []

        names = set()
        # Row 0 is header, Row 1 is types, data starts at Row 2
        for r in rows[2:]:
            if r and r[0].strip() and not r[0].strip().startswith('#'):
                names.add(r[0].strip().strip('\"'))
        return sorted(list(names))

    @classmethod
    def get_all_skin_confs_names(cls, csv_logic_path: str) -> List[str]:
        """Returns sorted list of all skin conf names from skin_confs.csv."""
        skin_confs_file = os.path.join(csv_logic_path, 'skin_confs.csv')
        rows = cls._read_csv_rows(skin_confs_file)
        if len(rows) < 3:
            return []

        names = set()
        for r in rows[2:]:
            if r and r[0].strip() and not r[0].strip().startswith('#'):
                names.add(r[0].strip().strip('\"'))
        return sorted(list(names))

    @classmethod
    def get_all_projectiles(cls, csv_logic_path: str) -> List[str]:
        """Returns sorted list of all projectile names from projectiles_logic.csv or projectiles.csv."""
        for filename in ['projectiles_logic.csv', 'projectiles.csv']:
            p_file = os.path.join(csv_logic_path, filename)
            if os.path.exists(p_file):
                rows = cls._read_csv_rows(p_file)
                if len(rows) >= 3:
                    names = set()
                    for r in rows[2:]:
                        if r and r[0].strip() and not r[0].strip().startswith('#'):
                            names.add(r[0].strip().strip('\"'))
                    return sorted(list(names))
        return []

    @classmethod
    def update_localization(cls, localization_folder_path: str, brawler: Brawler):
        """Appends brawler TID entries to all localization CSV files."""
        if not os.path.exists(localization_folder_path):
            os.makedirs(localization_folder_path, exist_ok=True)

        for filename in os.listdir(localization_folder_path):
            if filename.endswith('.csv'):
                file_path = os.path.join(localization_folder_path, filename)
                rows_to_append = [
                    ['TID_' + brawler.capbrawlername, brawler.brawlername],
                    ['TID_' + brawler.capbrawlername + '_DESC', brawler.description],
                    ['TID_' + brawler.capbrawlername + '_SHORT_DESC', "Made with AngelFire's Brawler Maker"],
                    ['TID_' + brawler.capbrawlername + '_WEAPON', brawler.attack_name],
                    ['TID_' + brawler.capbrawlername + '_WEAPON_DESC', brawler.attack_description],
                    ['TID_' + brawler.capbrawlername + '_ULTI', brawler.ulti_name],
                    ['TID_' + brawler.capbrawlername + '_ULTI_DESC', brawler.ulti_description],
                ]
                cls._write_csv_rows(file_path, rows_to_append, mode='a')
        print("Updated localization files.")

    @classmethod
    def update_cards(cls, csv_logic_path: str, brawler: Brawler):
        """Appends cards for brawler unlock, health, attack, and super to cards.csv,
        supporting both modern NBS Offline and classic v29 schemas.
        """
        cards_file = os.path.join(csv_logic_path, 'cards.csv')
        brawlnumber = random.randint(1000, 1999)

        rows = cls._read_csv_rows(cards_file)
        header = rows[0] if rows else []
        num_cols = len(header) if header else 25

        def build_card_row(name, export_name, meta_type, c_type, skill, rarity, tid, p1, p2, p4, val4):
            # If header is present, populate by column name
            if header:
                row = [''] * num_cols
                col_map = {col.strip().strip('\"').lower(): i for i, col in enumerate(header)}
                if 'name' in col_map: row[col_map['name']] = name
                if 'iconswf' in col_map: row[col_map['iconswf']] = 'sc/ui.sc'
                if 'iconexportname' in col_map: row[col_map['iconexportname']] = export_name
                if 'target' in col_map: row[col_map['target']] = brawler.brawlername
                if 'metatype' in col_map: row[col_map['metatype']] = str(meta_type)
                if 'type' in col_map: row[col_map['type']] = c_type
                if 'skill' in col_map: row[col_map['skill']] = skill
                if 'rarity' in col_map: row[col_map['rarity']] = rarity
                if 'tid' in col_map: row[col_map['tid']] = tid
                if 'powernumbertid' in col_map: row[col_map['powernumbertid']] = p1
                if 'powernumber2tid' in col_map: row[col_map['powernumber2tid']] = p2
                if 'powernumber4tid' in col_map: row[col_map['powernumber4tid']] = p4
                if 'powericon1exportname' in col_map: row[col_map['powericon1exportname']] = p4
                if 'value4' in col_map: row[col_map['value4']] = str(val4)
                if 'sortorder' in col_map: row[col_map['sortorder']] = '1'
                return row
            else:
                return [name, 'sc/ui.sc', export_name, brawler.brawlername, '', '', str(meta_type), '', c_type,
                        skill, '', '', '', rarity, tid, p1, p2, '', p4, '', str(val4), '']

        unlock_row = build_card_row(
            name=f"{brawler.brawlername}_unlock",
            export_name='',
            meta_type=0,
            c_type='unlock',
            skill='',
            rarity=brawler.rarity,
            tid='',
            p1='',
            p2='',
            p4='',
            val4=brawlnumber
        )
        hp_row = build_card_row(
            name=f"{brawler.brawlername}_hp",
            export_name='health_icon',
            meta_type=1,
            c_type='hp',
            skill='',
            rarity='common',
            tid='TID_ARMOR',
            p1='TID_ARMOR',
            p2='',
            p4='genicon_health',
            val4=''
        )
        abi_row = build_card_row(
            name=f"{brawler.brawlername}_abi",
            export_name='attack_icon',
            meta_type=2,
            c_type='skill',
            skill=f"{brawler.brawlername}Weapon",
            rarity='common',
            tid=f"TID_{brawler.capbrawlername}_WEAPON",
            p1='TID_STAT_DAMAGE',
            p2='',
            p4='genicon_damage',
            val4=''
        )
        ulti_row = build_card_row(
            name=f"{brawler.brawlername}_ulti",
            export_name='ulti_icon',
            meta_type=3,
            c_type='skill',
            skill=f"{brawler.brawlername}Ulti",
            rarity='common',
            tid=f"TID_{brawler.capbrawlername}_ULTI",
            p1='TID_STAT_DAMAGE',
            p2='',
            p4='genicon_damage',
            val4=''
        )

        cls._write_csv_rows(cards_file, [unlock_row, hp_row, abi_row, ulti_row], mode='a')
        print("Updated cards.csv.")

    @classmethod
    def update_characters(cls, csv_logic_path: str, brawler: Brawler):
        """Appends brawler entry to characters.csv, supporting modern NBS Offline and classic v29 schemas."""
        chars_file = os.path.join(csv_logic_path, 'characters.csv')
        rows = cls._read_csv_rows(chars_file)
        header = rows[0] if rows else []
        num_cols = len(header) if header else 94

        ultichargemul = random.randint(90, 135)
        ultichargeultimul = random.randint(90, 150)
        speed = brawler.clean_speed()
        hp = brawler.clean_hp()
        scale = brawler.clean_scale()
        icon = brawler.icon

        # Find a template hero row (e.g. Bull, ShotgunGirl/Shelly)
        template_row = None
        for r in rows[2:]:
            if not r:
                continue
            r_clean = [c.strip().strip('\"') for c in r]
            if len(r_clean) > 0 and r_clean[0].lower() in ('shotgungirl', 'bull', 'banditgirl'):
                template_row = list(r_clean)
                break
            if len(r_clean) > 4 and r_clean[4].lower() in ('shelly', 'bull'):
                template_row = list(r_clean)
                break
            if len(r_clean) > 3 and r_clean[3].lower() in ('shelly', 'bull'):
                template_row = list(r_clean)
                break
        if not template_row and len(rows) > 2:
            template_row = list([c.strip().strip('\"') for c in rows[2]])

        if template_row and len(template_row) == num_cols:
            new_row = list(template_row)
        else:
            new_row = [''] * max(num_cols, 94)

        if header:
            col_map = {col.strip().strip('\"').lower(): i for i, col in enumerate(header)}
            def set_col(c_name, val):
                if c_name.lower() in col_map:
                    new_row[col_map[c_name.lower()]] = str(val)

            set_col('name', brawler.brawlername)
            set_col('itemname', brawler.icon.lower() if brawler.icon else 'bull')
            set_col('weaponskill', f"{brawler.brawlername}Weapon")
            set_col('ultimateskill', f"{brawler.brawlername}Ulti")
            set_col('speed', speed)
            set_col('hitpoints', hp)
            set_col('ultichargemul', ultichargemul)
            set_col('ultichargeultimul', ultichargeultimul)
            set_col('herotype', 'Hero')
            set_col('type', 'Hero')
            set_col('defaultskin', f"{brawler.brawlername}Default")
            set_col('scale', scale)
            set_col('tid', f"TID_{brawler.capbrawlername}")
            # Use hero_portraits.sc if present or template uses it, else sc/ui.sc
            default_icon_swf = 'sc/hero_portraits.sc' if (template_row and 'hero_portraits' in str(template_row)) else 'sc/ui.sc'
            set_col('iconswf', default_icon_swf)
            set_col('iconexportname', f"hero_icon_{icon}")
            set_col('classarchetype', 'damage_dealer')
        else:
            # Position-based fallback
            new_row[0] = brawler.brawlername
            new_row[3] = 'bull'
            new_row[4] = f"{brawler.brawlername}Weapon"
            new_row[5] = f"{brawler.brawlername}Ulti"
            new_row[7] = speed
            new_row[8] = hp
            new_row[16] = '12'
            new_row[18] = str(ultichargemul)
            new_row[19] = str(ultichargeultimul)
            new_row[20] = "Hero"
            new_row[22] = f"{brawler.brawlername}Default"
            new_row[29] = 'takedamage_gen'
            new_row[30] = 'death_shotgun_girl'
            new_row[31] = 'Gen_move_fx'
            new_row[32] = 'reload_shotgun_girl'
            new_row[33] = 'No_ammo_shotgungirl'
            new_row[34] = 'Dry_fire_shotgungirl'
            new_row[53] = '30'
            new_row[55] = '80'
            new_row[56] = '80'
            new_row[59] = '35'
            new_row[60] = scale
            new_row[61] = '210'
            new_row[62] = '284'
            new_row[63] = '90'
            new_row[64] = '175'
            new_row[65] = '260'
            new_row[69] = '-25'
            new_row[70] = '40'
            new_row[71] = '120'
            new_row[72] = 'Medium'
            new_row[73] = '-48'
            new_row[75] = '450'
            new_row[78] = f"TID_{brawler.capbrawlername}"
            new_row[80] = 'sc/ui.sc'
            new_row[81] = f"hero_icon_{icon}"
            new_row[82] = '0'
            new_row[83] = 'human'
            new_row[84] = 'footstep'
            new_row[85] = '25'
            new_row[86] = '250'
            new_row[87] = '200'
            new_row[90] = '1'
            new_row[91] = '3'
            new_row[92] = '2'

        cls._append_csv_row(chars_file, new_row)
        print("Updated characters.csv.")

    @classmethod
    def update_skills(cls, csv_logic_path: str, brawler: Brawler):
        """Appends basic attack and super skills to skills.csv, supporting modern and classic schemas."""
        skills_file = os.path.join(csv_logic_path, 'skills.csv')
        rows = cls._read_csv_rows(skills_file)
        header = rows[0] if rows else []
        num_cols = len(header) if header else 56

        def build_skill_row(skill_name, equip_type, range_val, reload_val, ammo_val, dmg_val, spread_val, num_proj):
            if header:
                row = [''] * num_cols
                col_map = {col.strip().strip('\"').lower(): i for i, col in enumerate(header)}
                def set_c(c, v):
                    if c.lower() in col_map: row[col_map[c.lower()]] = str(v)

                set_c('name', skill_name)
                # Modern NBS Offline and Classic v29 attack types
                set_c('type', 'Attack')
                set_c('behaviortype', 'Attack')
                set_c('equiptype', equip_type)
                set_c('canshoot', 'true')
                set_c('canattack', 'true')
                set_c('cancancelearlierattack', 'true')
                set_c('canmoveatsametime', 'true')
                set_c('targeted', 'true')
                set_c('cooldown', '250')
                # Active time / duration
                set_c('activems', brawler.attackduration)
                set_c('activetime', brawler.attackduration)
                set_c('castingrange', range_val)
                # Reload & ammo
                set_c('rechargepoint', reload_val)
                set_c('rechargetime', reload_val)
                set_c('maxcharge', ammo_val)
                set_c('damage', dmg_val)
                # Intervals & projectiles
                set_c('timebetweenattacks', brawler.timebetweenattacks)
                set_c('msbetweenattacks', brawler.timebetweenattacks)
                set_c('spread', spread_val)
                set_c('numspawns', num_proj)
                set_c('numbulletsinoneattack', num_proj)
                set_c('breakwalls', 'true')
                # Projectile (legacy) and Projectiles (modern)
                set_c('projectile', brawler.chosen_projectile)
                set_c('projectiles', brawler.chosen_projectile)
                set_c('executefirstattackimmediately', 'true')
                set_c('attackeffect', 'shelly_def_atk' if equip_type == 'weapon' else 'shelly_def_ulti')
                set_c('iconswf', 'sc/ui.sc')
                set_c('iconexportname', 'rapid_fire_button')
                set_c('attacksound', 'rico_def_atk')
                return row
            else:
                row = [''] * 56
                row[0] = skill_name
                row[1] = 'Attack'
                row[2] = 'true'
                row[3] = 'true'
                row[4] = 'true'
                row[6] = '50'
                row[7] = brawler.attackduration
                row[9] = str(range_val)
                row[14] = str(reload_val)
                row[15] = str(ammo_val)
                row[16] = str(dmg_val)
                row[18] = brawler.timebetweenattacks
                row[19] = str(spread_val)
                row[21] = str(num_proj)
                row[23] = 'true'
                row[32] = brawler.chosen_projectile
                row[41] = 'sc/ui.sc'
                row[42] = 'rapid_fire_button'
                row[43] = 'rico_def_atk'
                return row

        attack_row = build_skill_row(
            skill_name=f"{brawler.brawlername}Weapon",
            equip_type="weapon",
            range_val=brawler.range,
            reload_val=brawler.clean_reloadtime(),
            ammo_val=brawler.clean_ammonumber(),
            dmg_val=brawler.clean_damage(),
            spread_val=brawler.clean_spread(),
            num_proj=brawler.clean_numberofprojectiles()
        )

        super_row = build_skill_row(
            skill_name=f"{brawler.brawlername}Ulti",
            equip_type="ulti",
            range_val=brawler.range,
            reload_val='',
            ammo_val='',
            dmg_val=brawler.clean_damage(),
            spread_val=brawler.clean_spread(),
            num_proj=brawler.clean_numberofprojectiles()
        )

        cls._write_csv_rows(skills_file, [attack_row, super_row], mode='a')
        print("Updated skills.csv.")

    @classmethod
    def update_skins(cls, csv_logic_path: str, brawler: Brawler,
                     chosen_texture: str, custom_texture_filename: Optional[str] = None):
        """Appends new brawler skin row to skins.csv with matching column count."""
        skins_file = os.path.join(csv_logic_path, 'skins.csv')
        rows = cls._read_csv_rows(skins_file)
        if not rows:
            return

        header = rows[0]
        num_cols = len(header)
        col_map = {col.strip().strip('\"').lower(): i for i, col in enumerate(header)}

        # Find base row to clone properties from
        base_row = None
        for r in rows[2:]:
            if r and len(r) > 0 and r[0].strip().strip('\"') in (chosen_texture, 'BanditGirlDefault'):
                base_row = list(r)
                break
        if not base_row and len(rows) > 2:
            base_row = list(rows[2])

        new_row = list(base_row) if base_row else [''] * num_cols
        # Ensure row matches num_cols
        if len(new_row) < num_cols:
            new_row.extend([''] * (num_cols - len(new_row)))
        elif len(new_row) > num_cols:
            new_row = new_row[:num_cols]

        skin_entry_name = f"{brawler.brawlername}Default"

        if 'name' in col_map: new_row[col_map['name']] = skin_entry_name
        if 'conf' in col_map: new_row[col_map['conf']] = skin_entry_name

        if custom_texture_filename:
            # Override texture columns with custom texture
            for tex_col in ['bluetexture', 'redtexture', 'bluespecular', 'redspecular']:
                if tex_col in col_map:
                    new_row[col_map[tex_col]] = custom_texture_filename

        cls._append_csv_row(skins_file, new_row)
        print(f"Updated skins.csv for skin '{skin_entry_name}'.")

    @classmethod
    def update_skin_confs(cls, csv_logic_path: str, brawler: Brawler,
                          chosen_model: str,
                          custom_model_filename: Optional[str] = None,
                          base_anim_rig: Optional[str] = None):
        """Appends new skin config to skin_confs.csv.
        
        Supports custom 3D model files (*.scw, *.glb, *.dae, *.obj) while
        preserving animation rigs from the chosen base brawler.
        """
        skin_confs_file = os.path.join(csv_logic_path, 'skin_confs.csv')
        rows = cls._read_csv_rows(skin_confs_file)
        if not rows:
            return

        header = rows[0]
        num_cols = len(header)
        col_map = {col.strip().strip('\"').lower(): i for i, col in enumerate(header)}

        # Determine which skin config to use as animation base
        model_to_clone = base_anim_rig or chosen_model
        if model_to_clone == CUSTOM_MODEL_LABEL:
            model_to_clone = 'BanditGirlDefault'

        base_row = None
        for r in rows[2:]:
            if r and len(r) > 0 and r[0].strip().strip('\"') == model_to_clone:
                base_row = list(r)
                break
        if not base_row:
            for r in rows[2:]:
                if r and len(r) > 0 and 'banditgirldefault' in r[0].strip().strip('\"').lower():
                    base_row = list(r)
                    break
        if not base_row and len(rows) > 2:
            base_row = list(rows[2])

        new_row = list(base_row) if base_row else [''] * num_cols
        if len(new_row) < num_cols:
            new_row.extend([''] * (num_cols - len(new_row)))
        elif len(new_row) > num_cols:
            new_row = new_row[:num_cols]

        skin_entry_name = f"{brawler.brawlername}Default"
        if 'name' in col_map: new_row[col_map['name']] = skin_entry_name
        if 'character' in col_map: new_row[col_map['character']] = brawler.brawlername

        # Custom 3D Model support
        if custom_model_filename:
            if 'model' in col_map:
                new_row[col_map['model']] = custom_model_filename
            if 'modelcnoverride' in col_map:
                new_row[col_map['modelcnoverride']] = ''
            print(f"Assigned custom 3D model '{custom_model_filename}' to skin_conf '{skin_entry_name}' (animations from '{model_to_clone}').")

        # Clear projectile and effect overrides so new brawler uses default effects
        columns_to_clear = [
            'mainattackprojectile', 'secondaryprojectile', 'ultiprojectile',
            'autoattackprojectile', 'projectileforshockystarpower',
            'incendiarystarpowerareaeffect'
        ]
        for col_name in columns_to_clear:
            if col_name in col_map:
                new_row[col_map[col_name]] = ''

        cls._append_csv_row(skin_confs_file, new_row)
        print(f"Updated skin_confs.csv for '{skin_entry_name}'.")
