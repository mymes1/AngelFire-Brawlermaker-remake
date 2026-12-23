"""Data models for AngelFire Brawler Maker."""


class Brawler:
    def __init__(self, brawlername="AngelFire",
                 description="I'm the creator of AngelFire's Brawler Maker !",
                 rarity="rare",
                 attack_name="attack name",
                 attack_description="attack description",
                 ulti_name="Ulti name",
                 ulti_description="Ulti description",
                 speed="720",
                 hp="4000",
                 icon="shelly",
                 scale="116",
                 range="20",
                 reloadtime="1000",
                 ammonumber="3",
                 damage="1000",
                 spread="0",
                 numberofprojectiles="1",
                 projectile="shelly",
                 timebetweenattacks="100",
                 attackduration="150",
                 chosen_projectile="ShotGunGirl",
                 chosen_model="BanditGirlDefault",
                 chosen_texture="BanditGirlDefault",
                 custom_model_path=None,
                 custom_texture_path=None,
                 base_anim_rig="BanditGirlDefault"):
        self.brawlername = brawlername
        self.capbrawlername = brawlername.upper()
        self.description = description
        self.rarity = rarity
        self.attack_name = attack_name
        self.attack_description = attack_description
        self.ulti_name = ulti_name
        self.ulti_description = ulti_description
        self.speed = str(speed)
        self.hp = str(hp)
        self.icon = icon
        self.scale = str(scale)
        self.range = str(range)
        self.reloadtime = str(reloadtime)
        self.ammonumber = str(ammonumber)
        self.damage = str(damage)
        self.spread = str(spread)
        self.numberofprojectiles = str(numberofprojectiles)
        self.projectile = projectile
        self.timebetweenattacks = str(timebetweenattacks)
        self.attackduration = str(attackduration)
        self.chosen_projectile = chosen_projectile

        # 3D Model and Texture settings
        self.chosen_model = chosen_model
        self.chosen_texture = chosen_texture
        self.custom_model_path = custom_model_path
        self.custom_texture_path = custom_texture_path
        self.base_anim_rig = base_anim_rig

    def clean_speed(self) -> str:
        try:
            val = int(self.speed)
        except (ValueError, TypeError):
            val = 720
        return str(max(1, min(val, 10000)))

    def clean_hp(self) -> str:
        try:
            val = int(self.hp)
        except (ValueError, TypeError):
            val = 4000
        return str(max(1, min(val, 30000)))

    def clean_scale(self) -> str:
        try:
            val = int(self.scale)
        except (ValueError, TypeError):
            val = 116
        return str(max(1, min(val, 580)))

    def clean_damage(self) -> str:
        try:
            val = int(self.damage)
        except (ValueError, TypeError):
            val = 1000
        return str(max(1, min(val, 10000)))

    def clean_reloadtime(self) -> str:
        try:
            val = int(self.reloadtime)
        except (ValueError, TypeError):
            val = 1000
        return str(max(1, min(val, 4999)))

    def clean_ammonumber(self) -> str:
        try:
            val = int(self.ammonumber)
        except (ValueError, TypeError):
            val = 3
        return str(max(1, min(val, 4)))

    def clean_spread(self) -> str:
        try:
            val = int(self.spread)
        except (ValueError, TypeError):
            val = 0
        return str(max(0, min(val, 359)))

    def clean_numberofprojectiles(self) -> str:
        try:
            val = int(self.numberofprojectiles)
        except (ValueError, TypeError):
            val = 1
        return str(max(1, min(val, 20)))

    def __str__(self):
        return (f"Name: {self.brawlername}\n"
                f"Description: {self.description}\n"
                f"Rarity: {self.rarity}\n"
                f"Attack Name: {self.attack_name}\n"
                f"Attack Description: {self.attack_description}\n"
                f"Ultimate Name: {self.ulti_name}\n"
                f"Ultimate Description: {self.ulti_description}\n"
                f"Speed: {self.speed}\n"
                f"HP: {self.hp}\n"
                f"Icon: {self.icon}\n"
                f"Scale: {self.scale}\n"
                f"Range: {self.range}\n"
                f"Reload Time: {self.reloadtime}\n"
                f"Ammo Number: {self.ammonumber}\n"
                f"Damage: {self.damage}\n"
                f"Spread: {self.spread}\n"
                f"Number of Projectiles: {self.numberofprojectiles}\n"
                f"Projectile: {self.projectile}\n"
                f"Time Between Attacks: {self.timebetweenattacks}\n"
                f"Attack Duration: {self.attackduration}\n"
                f"Chosen Projectile: {self.chosen_projectile}\n"
                f"Chosen Model: {self.chosen_model}\n"
                f"Custom 3D Model: {self.custom_model_path}\n"
                f"Base Animation Rig: {self.base_anim_rig}\n"
                f"Chosen Texture: {self.chosen_texture}\n"
                f"Custom Texture: {self.custom_texture_path}")

    def __repr__(self):
        return self.__str__()
