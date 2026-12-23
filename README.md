# AngelFire's Brawler Maker : Modding Tool for Brawl Stars
This tool allows you to create playable brawlers by just filling in user-friendly values. It can even automatically export to an apk for you so you just have to play it on your phone !

### New Features in this Version:
- **NBS Offline (v70.820.1) Native Support:** Formatted and tested directly against `https://dl.natesworks.com/nbsoffline.apk` (1.85 GB, `com.brawlmods.nbsoffline`). Full native support for the Luna modloader architecture (`assets/luna/mods/laser/assets/`), including 185-column `characters.csv`, 107-column `skills.csv`, 41-column `cards.csv`, 200-column `skin_confs.csv`, and 827+ projectiles from `projectiles_logic.csv`.
- **Custom 3D Models Support:** Import custom 3D model files (`.scw`, `.glb`, `.dae`, `.obj`) directly into your brawler mod! Select your custom 3D model and choose which base brawler's animation rig/skeleton (Shelly, Colt, Bull, Primo, etc.) to attach it to.
- **Brawl Stars Offline v29 Support:** Retains backwards-compatibility for classic v29 reBrawl / S.B. clients with automatic schema adaptation.
- **Custom 2D Textures:** Support for custom textures (`.png`, `.ktx`, `.pvr`).
- **Resilient CSV Generation:** Version-agnostic header matching prevents column misalignment and game crashes across all game eras.
- **Security & Privacy:** Telemetry webhook token removed from source code; safe opt-in via environment variables.

If you want to support future updates
https://www.youtube.com/channel/UCqe_saetEaDRMExYE-y-7Gw

If you want to suggest features, report bugs, or just get support, here is the discord :
https://discord.gg/B3bKcEvWEA

It's also used as a brawl stars modding community with over 200 members at the time of me writing this !

If you want a quick video tutorial on how to launch it : https://www.youtube.com/watch?v=UQwDvU1-u-M

If you just want to see the presentation (UI may have changed since) and how to use it after you're done : https://www.youtube.com/watch?v=axwXPbOmEAI

Warning : When getting brawler maker, please use the latest release's exe to limit bugs, and get the latest features !

Requirements :
- Windows / Linux / macOS Computer
- Java (optional, for automatic APK signing via uber-apk-signer)

**Text Installation Tutorial for windows :**
- download `AngelFire's Brawler Maker.exe` from latest release (or `AngelFire-BrawlerMaker-Standalone.zip`)
- launch the `.exe`
- enjoy

**Text Tutorial for Android :**
- download `AngelFire's Brawler Maker.apk` from latest release
- install the APK on your Android phone or tablet
- launch AngelFire's Brawler Maker on mobile and customize your brawlers

**Running from Source / Developer Mode :**
```bash
# Install dependencies
pip install -r requirements.txt

# Run the GUI
python3 app.py

# Run the automated test suite
python3 test.py
# or
python3 app.py --test
```


**Build Workflow (Tool APK & Windows EXE) :**
The project includes support for building via Gradle (the original repo method), the automated build workflow script (`build_workflow.py`), and GitHub Actions CI/CD (`.github/workflows/build.yml`):

```bash
# Build the Tool APK using the original repo Gradle method:
./gradlew :android:assembleRelease

# Build both the Brawler Maker Tool APK and the Windows EXE:
python3 build_workflow.py --all

# Build only the Brawler Maker Tool Android APK:
python3 build_workflow.py --apk

# Build only the Windows Executable (.exe) into dist/:
python3 build_workflow.py --exe

# Optional: Build a modded Brawl Stars / NBS Offline game client APK:
python3 build_workflow.py --game-apk

# Build both and immediately start the application:
python3 build_workflow.py --all --start

# Start the Web Studio interface (Live Browser Preview on 0.0.0.0:5000):
python3 build_workflow.py --start --port 5000
```

Built artifacts are output to the `dist/` directory:
- `dist/AngelFire's Brawler Maker.apk` (Android Brawler Maker Tool application)
- `dist/AngelFire's Brawler Maker.exe` (Windows Executable for Brawler Maker)
- `dist/AngelFire-BrawlerMaker-Standalone.zip` (Portable release bundle)

In GitHub Actions, pushing to `main` or triggering `workflow_dispatch` automatically runs the multi-platform CI matrix: building the Windows `.exe` via PyInstaller on `windows-latest` and building the Android `.apk` via Gradle (`./gradlew :android:assembleRelease`) on `ubuntu-latest`, uploading the compiled binaries as downloadable artifacts.

**Custom 3D Model Guide :**
1. When configuring your brawler's appearance, click the **Model** dropdown.
2. Select **"Custom 3D model (select file after continuing)"**.
3. Choose which brawler's animation rig/skeleton to use from the **Animation Rig** dropdown.
4. When you click **Next**, a file dialog will prompt you to select your 3D model file (`*.scw`, `*.glb`, `*.dae`, `*.obj`).
5. The tool will automatically copy the file into `assets/sc3d/` and configure `skin_confs.csv` with the custom geometry and base animations.

**NBS Offline Guide :**
1. Click **Start** -> **Automatic Export to APK**.
2. Select **NBS Offline (Automatic Download)** to download `https://dl.natesworks.com/nbsoffline.apk` automatically, or choose **Select Base APK Manually** if you already downloaded `nbsoffline.apk`.
3. Configure your brawler and export! Your output APK will be named `nbsoffline-AngelFire's BrawlerMaker.apk`.

Features planned :
https://trello.com/b/GAFAjjzQ/brawl-stars-brawl-maker



### Note (English) :
**English Version:**

Hello there ! If you're interested in this project or any of my other projects, please read this message :

I'm here to invite you to AngelFire's Stuff, my personal Discord server. Here I will share all kinds of projects I'm working on, may it be programming, statistics (I love numbers, graphs, sheets, etc.), and some writing projects (so get ready to read !). If you enjoy devlogs or just following how projects develop, you'll find plenty to explore here. You can choose which topics interest you and pick roles to receive notifications or access channels—nothing is forced upon you !

Our community is bilingual, welcoming both English and French speakers. I do my best to post every important message in both languages, though sometimes there might be a slight delay. Even if my projects don't catch your interest, you're more than welcome to share your own work, get feedback, or just chat with others who share your passions, the goal is to bring together people who share the same passions !

In the server, you'll find many categories like important information, general chatting, and specific categories for code, stats, and writing projects. There are also channels for introducing yourself, sharing your own projects, suggesting new ideas for the server and for me to post personal updates. It's a discord for mature and chill individuals who enjoy similar interests, in the goal of making a united and friendly community.

Looking forward to seeing you there, even if it's just to take a quick look !

https://discord.gg/pzd7dJS72t

---

### Note (Français)
Salut toi ! Si tu es intéressé par ce projet ou n'importe quel autre de mes projets, je te conseille de lire ce message :

Je suis ravi de t'inviter dans AngelFire's Stuff, mon serveur Discord personnel. Ici, je partage tout type de projets sur lesquels je travaille—programmation, statistiques (j'adore les chiffres, les graphiques, les tableaux, etc.), et des projets d'écriture (alors prépare-toi à bien lire !). Si tu aimes les devlogs, ou juste suivre comment les projets évoluent, tu trouveras plein de choses à explorer ici. Tu peux choisir les sujets qui t'intéressent et sélectionner les rôles pour recevoir des notifications ou accéder à certains salons—rien n'est forcé !

Cette communauté est bilingue, accueillant à la fois les anglophones et les francophones. Je fais de mon mieux pour publier les messages importants dans les deux langues, même si parfois il peut y avoir un peu de délai ou des mots laissés en anglais lorsqu'ils sont transparents. Et même si mes projets ne t'intéressent pas, tu es plus que bienvenu de partager tes propres projets, obtenir des retours ou simplement discuter avec d'autres passionnés comme toi. Le but est de rassembler des personnes ayant des intérêts similaires !

Sur le serveur, tu trouveras des catégories pour des informations importantes, des discussions générales, et des catégories spécifiques pour les projets de programmation, de stats, et d'écriture. Il y a aussi des salons pour te présenter, partager tes propres projets, suggérer de nouvelles idées pour le serveur et suivre des actualités sur ma vie. C'est un discord pour des personnes chills et matures qui ont des intérêts similaires, dans le but de faire une communauté unie et conviviale.

Au plaisir de te voir bientôt !

https://discord.gg/pzd7dJS72t
