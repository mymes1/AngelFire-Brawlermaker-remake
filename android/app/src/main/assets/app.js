document.addEventListener('DOMContentLoaded', () => {
    const btnExportMod = document.getElementById('btnExportMod');
    const btnExportCsv = document.getElementById('btnExportCsv');
    const outputMessage = document.getElementById('outputMessage');

    function showMessage(msg, isError = false) {
        outputMessage.style.display = 'block';
        outputMessage.style.borderColor = isError ? '#ff4444' : '#00ff88';
        outputMessage.style.color = isError ? '#ff4444' : '#00ff88';
        outputMessage.style.background = isError ? 'rgba(255, 68, 68, 0.1)' : 'rgba(0, 255, 136, 0.1)';
        outputMessage.innerHTML = msg;
    }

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
            animRig: document.getElementById('animRig').value,
            baseClient: document.querySelector('input[name="baseClient"]:checked').value
        };
    }

    // CSV Generator
    function generateCsvs(brawler) {
        const charName = brawler.name.toLowerCase().replace(/[^a-z0-9]/g, '');
        const titleName = brawler.name;

        const charactersCsv = [
            "Name,Speed,Hitpoints,Scale,Rarity",
            "string,int,int,int,string",
            `${titleName},${brawler.speed},${brawler.hp},120,${brawler.rarity}`
        ].join('\n');

        const cardsCsv = [
            "Name,Rarity,TID",
            "string,string,string",
            `card_${charName},${brawler.rarity},TID_${charName.toUpperCase()}`
        ].join('\n');

        const skillsCsv = [
            "Name,Damage,Range",
            "string,int,int",
            `${titleName}Weapon,${brawler.damage},${brawler.range}`
        ].join('\n');

        const textsCsv = [
            "TID,EN",
            "string,string",
            `TID_${charName.toUpperCase()},${titleName}`
        ].join('\n');

        return { charactersCsv, cardsCsv, skillsCsv, textsCsv };
    }

    btnExportCsv.addEventListener('click', () => {
        const brawler = getBrawlerData();
        const csvs = generateCsvs(brawler);

        const blob = new Blob([
            "=== characters.csv ===\n" + csvs.charactersCsv + "\n\n" +
            "=== cards.csv ===\n" + csvs.cardsCsv + "\n\n" +
            "=== skills.csv ===\n" + csvs.skillsCsv + "\n\n" +
            "=== texts.csv ===\n" + csvs.textsCsv
        ], { type: 'text/plain' });

        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${brawler.name}_Supercell_CSVs.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        showMessage(`<strong>Exported CSV Configuration!</strong><br>Generated configuration for brawler <em>${brawler.name}</em> with animation rig <em>${brawler.animRig}</em>.`);
    });

    btnExportMod.addEventListener('click', () => {
        const brawler = getBrawlerData();
        showMessage(`<strong>Brawler Mod Profile Ready!</strong><br>
            &bull; Brawler: <strong>${brawler.name}</strong> (${brawler.rarity})<br>
            &bull; HP: ${brawler.hp} | Damage: ${brawler.damage} | Speed: ${brawler.speed}<br>
            &bull; Rig: ${brawler.animRig}<br>
            &bull; Target Client: <strong>${brawler.baseClient}</strong><br>
            <em>Saved to local app state! To compile into full game APK, use Desktop Tool or Web Studio.</em>`);
    });
});
