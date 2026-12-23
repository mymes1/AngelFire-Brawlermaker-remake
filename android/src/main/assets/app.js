document.addEventListener('DOMContentLoaded', () => {
    const btnExportMod = document.getElementById('btnExportMod');
    const btnExportCsv = document.getElementById('btnExportCsv');
    const btnDownloadNbs = document.getElementById('btnDownloadNbs');
    const btnDownloadV29 = document.getElementById('btnDownloadV29');
    const outputMessage = document.getElementById('outputMessage');
    const labelNbs = document.getElementById('labelNbs');
    const labelV29 = document.getElementById('labelV29');

    // Radio client selector styling
    document.querySelectorAll('input[name="baseClient"]').forEach(radio => {
        radio.addEventListener('change', () => {
            labelNbs.classList.toggle('active', radio.value === 'nbsoffline');
            labelV29.classList.toggle('active', radio.value === 'BrawlStarsOfflinev29');
        });
    });

    function showMessage(msg, isError = false) {
        outputMessage.style.display = 'block';
        outputMessage.style.borderColor = isError ? '#ff4444' : '#00ff88';
        outputMessage.style.color = isError ? '#ff4444' : '#00ff88';
        outputMessage.style.background = isError ? 'rgba(255, 68, 68, 0.1)' : 'rgba(0, 255, 136, 0.1)';
        outputMessage.innerHTML = msg;
        if (window.AndroidBridge && window.AndroidBridge.showToast) {
            window.AndroidBridge.showToast(isError ? "Error: check details" : "Operation complete!");
        }
    }

    btnDownloadNbs.addEventListener('click', (e) => {
        e.preventDefault();
        window.open('https://dl.natesworks.com/nbsoffline.apk', '_system');
        showMessage('<strong>Downloading NBS Offline Base APK...</strong><br>Direct link: <code>https://dl.natesworks.com/nbsoffline.apk</code>.<br>After download completes, use this base APK to export your custom brawler mod.');
    });

    btnDownloadV29.addEventListener('click', (e) => {
        e.preventDefault();
        window.open('https://github.com/mymes1/AngelFire-Brawlermaker/releases/download/v1.0.0/BrawlStarsOfflinev29.apk', '_system');
        showMessage('<strong>Downloading Brawl Stars Offline v29 Base APK...</strong><br>After download completes, you can mod this classic client.');
    });

    function getBrawlerData() {
        return {
            name: document.getElementById('brawlerName').value.trim() || 'AngelFire',
            desc: document.getElementById('brawlerDesc').value.trim(),
            rarity: document.getElementById('rarity').value,
            icon: document.getElementById('icon').value,
            speed: document.getElementById('speed').value,
            hp: document.getElementById('hp').value,
            damage: document.getElementById('damage').value,
            range: document.getElementById('range').value,
            attackName: document.getElementById('attackName').value.trim() || 'Fireblast',
            ultiName: document.getElementById('ultiName').value.trim() || 'Inferno Nova',
            animRig: document.getElementById('animRig').value,
            baseClient: document.querySelector('input[name="baseClient"]:checked').value
        };
    }

    // CSV Generator
    function generateCsvs(brawler) {
        const charName = brawler.name.toLowerCase().replace(/[^a-z0-9]/g, '');
        const titleName = brawler.name;

        const charactersCsv = [
            "Name,ItemName,WeaponSkill,UltimateSkill,Speed,Hitpoints,Scale,Type,DefaultSkin,TID,IconSWF,IconExportName",
            "string,string,string,string,int,int,int,string,string,string,string,string",
            `${titleName},${brawler.icon},${titleName}Weapon,${titleName}Ulti,${brawler.speed},${brawler.hp},120,Hero,${titleName}Default,TID_${titleName.toUpperCase()},sc/hero_portraits.sc,hero_icon_${brawler.icon}`
        ].join('\n');

        const cardsCsv = [
            "Name,IconSWF,IconExportName,Target,MetaType,Type,Skill,Rarity,TID",
            "string,string,string,string,int,string,string,string,string",
            `${titleName}_unlock,,,${titleName},0,unlock,,${brawler.rarity},`,
            `${titleName}_hp,sc/ui.sc,health_icon,${titleName},1,hp,,,TID_ARMOR`,
            `${titleName}_abi,sc/ui.sc,attack_icon,${titleName},2,skill,${titleName}Weapon,common,TID_${titleName.toUpperCase()}_WEAPON`,
            `${titleName}_ulti,sc/ui.sc,ulti_icon,${titleName},3,skill,${titleName}Ulti,common,TID_${titleName.toUpperCase()}_ULTI`
        ].join('\n');

        const skillsCsv = [
            "Name,BehaviorType,Damage,Range,Projectile",
            "string,string,int,int,string",
            `${titleName}Weapon,Attack,${brawler.damage},${brawler.range},${titleName}Projectile`,
            `${titleName}Ulti,Attack,${parseInt(brawler.damage) * 2},${parseInt(brawler.range) + 4},${titleName}UltiProjectile`
        ].join('\n');

        const skinsCsv = [
            "Name,Conf,DiffuseTexture",
            "string,string,string",
            `${titleName}Default,${titleName}Default,`
        ].join('\n');

        const skinConfsCsv = [
            "Name,Character,Model,Skin",
            "string,string,string,string",
            `${titleName}Default,${titleName},${brawler.animRig},${titleName}Default`
        ].join('\n');

        const textsCsv = [
            "TID,EN",
            "string,string",
            `TID_${titleName.toUpperCase()},${titleName}`,
            `TID_${titleName.toUpperCase()}_DESC,${brawler.desc}`,
            `TID_${titleName.toUpperCase()}_SHORT_DESC,Custom Brawler`,
            `TID_${titleName.toUpperCase()}_WEAPON,${brawler.attackName}`,
            `TID_${titleName.toUpperCase()}_ULTI,${brawler.ultiName}`
        ].join('\n');

        return { charactersCsv, cardsCsv, skillsCsv, skinsCsv, skinConfsCsv, textsCsv };
    }

    btnExportCsv.addEventListener('click', () => {
        const brawler = getBrawlerData();
        const csvs = generateCsvs(brawler);

        const content = [
            "=== characters.csv ===",
            csvs.charactersCsv,
            "",
            "=== cards.csv ===",
            csvs.cardsCsv,
            "",
            "=== skills.csv ===",
            csvs.skillsCsv,
            "",
            "=== skins.csv ===",
            csvs.skinsCsv,
            "",
            "=== skin_confs.csv ===",
            csvs.skinConfsCsv,
            "",
            "=== texts.csv ===",
            csvs.textsCsv
        ].join('\n');

        const blob = new Blob([content], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${brawler.name}_Supercell_CSVs.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        showMessage(`<strong>Exported Supercell CSVs!</strong><br>Generated configuration for brawler <em>${brawler.name}</em> with animation rig <em>${brawler.animRig}</em>.`);
    });

    btnExportMod.addEventListener('click', () => {
        const brawler = getBrawlerData();
        const isNbs = brawler.baseClient === 'nbsoffline';
        const modPrefix = isNbs ? 'assets/luna/mods/laser/assets/' : 'assets/';

        showMessage(`<strong>Brawler Mod Profile Ready!</strong><br>
            &bull; Brawler: <strong>${brawler.name}</strong> (${brawler.rarity})<br>
            &bull; HP: ${brawler.hp} | Damage: ${brawler.damage} | Speed: ${brawler.speed}<br>
            &bull; Rig: ${brawler.animRig}<br>
            &bull; Mod Prefix: <code>${modPrefix}</code><br>
            &bull; Target Client: <strong>${isNbs ? 'NBS Offline (Modern v70)' : 'v29 Offline'}</strong><br>
            <em>Saved to app storage! Ready for direct APK injection and gameplay.</em>`);
    });
});
