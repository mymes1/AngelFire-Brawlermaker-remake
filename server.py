"""AngelFire's Brawler Maker - Web Studio & Live Preview Server.

Provides a modern browser interface to configure brawlers, upload custom 3D models and textures,
trigger APK/EXE builds, and download built artifacts.
"""
import os
import shutil
import tempfile
from typing import Dict, Any

from flask import Flask, jsonify, render_template_string, request, send_from_directory
from werkzeug.utils import secure_filename

from brawler_maker import (
    APK_CONFIGS,
    APK_NBS_OFFLINE,
    APK_V29,
    BRAWLER_NAMES_LIST,
    Brawler,
    CUSTOM_MODEL_LABEL,
    CUSTOM_TEXTURE_LABEL,
    DEFAULT_PROJECTILES,
)
from build_workflow import build_tool_apk, build_tool_exe, build_game_apk, ensure_dist_dir

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB limit for 3D models and textures
UPLOAD_DIR = os.path.join(tempfile.gettempdir(), "brawlermaker_uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AngelFire's Brawler Maker Studio</title>
    <link href="https://fonts.googleapis.com/css2?family=Lilita+One&family=Montserrat:wght@400;600;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --bs-yellow: #FFCE00;
            --bs-dark-blue: #0E1B38;
            --bs-card-blue: #1A2C56;
            --bs-cyan: #00E5FF;
            --bs-magenta: #FF0055;
            --bs-purple: #8B00FF;
            --bs-green: #00FF66;
            --text-light: #FFFFFF;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Montserrat', sans-serif;
            background: linear-gradient(135deg, #070D1E 0%, #152244 50%, #0B1630 100%);
            color: var(--text-light);
            min-height: 100vh;
            padding: 24px;
        }

        .header {
            text-align: center;
            margin-bottom: 28px;
        }

        .header h1 {
            font-family: 'Lilita One', cursive;
            font-size: 42px;
            color: var(--bs-yellow);
            text-shadow: 3px 3px 0px #000, -2px -2px 0px #000, 2px -2px 0px #000, -2px 2px 0px #000, 0 6px 15px rgba(255, 206, 0, 0.4);
            letter-spacing: 1px;
            margin-bottom: 8px;
        }

        .header .subtitle {
            font-size: 16px;
            font-weight: 600;
            color: var(--bs-cyan);
            text-shadow: 1px 1px 2px #000;
        }

        .badge {
            display: inline-block;
            background: rgba(0, 229, 255, 0.15);
            border: 1px solid var(--bs-cyan);
            border-radius: 20px;
            padding: 4px 14px;
            font-size: 12px;
            font-weight: 800;
            margin-top: 10px;
            color: var(--bs-cyan);
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 24px;
        }

        @media (max-width: 900px) {
            .container {
                grid-template-columns: 1fr;
            }
        }

        .card {
            background: var(--bs-card-blue);
            border: 2px solid rgba(255, 255, 255, 0.1);
            border-radius: 16px;
            padding: 24px;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.4);
            margin-bottom: 24px;
        }

        .card h2 {
            font-family: 'Lilita One', cursive;
            font-size: 22px;
            color: var(--bs-yellow);
            margin-bottom: 18px;
            display: flex;
            align-items: center;
            gap: 10px;
            text-shadow: 1px 1px 0 #000;
        }

        .form-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 16px;
        }

        .form-group {
            display: flex;
            flex-direction: column;
            gap: 6px;
            margin-bottom: 12px;
        }

        .form-group.full-width {
            grid-column: span 2;
        }

        label {
            font-size: 13px;
            font-weight: 700;
            color: #C3D0E8;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        input, select, textarea {
            background: #0D1935;
            border: 1.5px solid #2A4072;
            border-radius: 8px;
            padding: 10px 14px;
            color: #FFF;
            font-family: 'Montserrat', sans-serif;
            font-size: 14px;
            font-weight: 600;
            transition: all 0.2s ease;
        }

        input:focus, select:focus, textarea:focus {
            outline: none;
            border-color: var(--bs-cyan);
            box-shadow: 0 0 10px rgba(0, 229, 255, 0.3);
        }

        .file-upload-box {
            background: #0E1A36;
            border: 2px dashed #2E477D;
            border-radius: 10px;
            padding: 16px;
            text-align: center;
            cursor: pointer;
            transition: all 0.2s ease;
        }

        .file-upload-box:hover {
            border-color: var(--bs-yellow);
            background: #132349;
        }

        .btn {
            font-family: 'Lilita One', cursive;
            font-size: 20px;
            padding: 14px 24px;
            border-radius: 12px;
            border: none;
            cursor: pointer;
            width: 100%;
            text-align: center;
            text-shadow: 1px 1px 0 #000;
            transition: transform 0.1s ease, box-shadow 0.2s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            margin-bottom: 12px;
            text-decoration: none;
        }

        .btn:hover {
            transform: translateY(-2px);
        }

        .btn:active {
            transform: translateY(1px);
        }

        .btn-apk {
            background: linear-gradient(180deg, #00FF88 0%, #00AA55 100%);
            color: #052611;
            text-shadow: 0 1px 0 rgba(255,255,255,0.4);
            box-shadow: 0 6px 0 #007733, 0 10px 15px rgba(0, 255, 136, 0.3);
        }

        .btn-exe {
            background: linear-gradient(180deg, #FFCE00 0%, #E69500 100%);
            color: #2F1E00;
            text-shadow: 0 1px 0 rgba(255,255,255,0.4);
            box-shadow: 0 6px 0 #A86200, 0 10px 15px rgba(255, 206, 0, 0.3);
        }

        .btn-download {
            background: linear-gradient(180deg, #00E5FF 0%, #0088CC 100%);
            color: #002233;
            font-size: 15px;
            padding: 8px 14px;
            border-radius: 8px;
            box-shadow: 0 3px 0 #005588;
            margin-top: 6px;
        }

        .artifact-item {
            background: #0D1935;
            border: 1px solid #233763;
            border-radius: 10px;
            padding: 12px 16px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .artifact-info .name {
            font-weight: 700;
            font-size: 14px;
            color: #FFF;
        }

        .artifact-info .size {
            font-size: 11px;
            color: #8C9FBF;
            margin-top: 2px;
        }

        .log-box {
            background: #080E1E;
            border: 1px solid #1C2E52;
            border-radius: 10px;
            padding: 14px;
            font-family: 'Courier New', monospace;
            font-size: 12px;
            color: #4AF626;
            height: 180px;
            overflow-y: auto;
            white-space: pre-wrap;
        }

        .status-spinner {
            display: none;
            width: 20px;
            height: 20px;
            border: 3px solid rgba(255,255,255,0.3);
            border-radius: 50%;
            border-top-color: #FFF;
            animation: spin 0.8s ease-in-out infinite;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>ANGELFIRE'S BRAWLER MAKER</h1>
        <div class="subtitle">Custom 3D Models & NBS Offline Edition</div>
        <div class="badge">LIVE BROWSER STUDIO</div>
    </div>

    <div class="container">
        <!-- Main Form Column -->
        <div class="left-col">
            <form id="brawlerForm" enctype="multipart/form-data">
                <!-- Card 1: Core Details -->
                <div class="card">
                    <h2>⭐ 1. BRAWLER IDENTITY</h2>
                    <div class="form-grid">
                        <div class="form-group">
                            <label>Brawler Name</label>
                            <input type="text" name="brawlername" value="AngelFire" required>
                        </div>
                        <div class="form-group">
                            <label>Rarity</label>
                            <select name="rarity">
                                <option value="common">Common</option>
                                <option value="rare">Rare</option>
                                <option value="super_rare">Super Rare</option>
                                <option value="epic">Epic</option>
                                <option value="mega_epic">Mythic</option>
                                <option value="legendary" selected>Legendary</option>
                            </select>
                        </div>
                        <div class="form-group full-width">
                            <label>Brawler Description</label>
                            <input type="text" name="description" value="Official custom brawler created with AngelFire's Brawler Maker">
                        </div>
                        <div class="form-group">
                            <label>Health Points (HP)</label>
                            <input type="number" name="hp" value="4500" min="1" max="30000">
                        </div>
                        <div class="form-group">
                            <label>Movement Speed (720 default)</label>
                            <input type="number" name="speed" value="780" min="1" max="10000">
                        </div>
                        <div class="form-group">
                            <label>Model Scale (116 default)</label>
                            <input type="number" name="scale" value="120" min="1" max="580">
                        </div>
                        <div class="form-group">
                            <label>UI Icon Source</label>
                            <select name="icon">
                                {% for key in brawlers_list %}
                                <option value="{{ key }}" {% if key == 'shelly' %}selected{% endif %}>{{ key|capitalize }}</option>
                                {% endfor %}
                            </select>
                        </div>
                    </div>
                </div>

                <!-- Card 2: 3D Models & Textures -->
                <div class="card">
                    <h2>🎨 2. CUSTOM 3D MODEL & TEXTURES</h2>
                    <div class="form-grid">
                        <div class="form-group full-width">
                            <label>3D Model Geometry</label>
                            <select id="modelChoice" name="model_choice" onchange="toggleCustom3D(this.value)">
                                <option value="custom_3d" selected>Custom 3D Model (*.scw, *.glb, *.dae, *.obj)</option>
                                <option value="BanditGirlDefault">BanditGirlDefault (Shelly)</option>
                                <option value="GunSlingerDefault">GunSlingerDefault (Colt)</option>
                                <option value="BullDudeDefault">BullDudeDefault (Bull)</option>
                                <option value="PrimoDefDefault">PrimoDefDefault (El Primo)</option>
                            </select>
                        </div>

                        <div id="custom3dBox" class="form-group full-width">
                            <label>Upload 3D Model File (*.scw, *.glb, *.dae, *.obj)</label>
                            <div class="file-upload-box" onclick="document.getElementById('modelFile').click()">
                                <input type="file" id="modelFile" name="custom_model_file" accept=".scw,.glb,.dae,.obj" style="display:none;" onchange="updateFileName(this, 'modelFileName')">
                                <span id="modelFileName">📁 Click to select 3D Model (.glb / .scw)</span>
                            </div>
                        </div>

                        <div id="animRigBox" class="form-group full-width">
                            <label>Animation Rig & Skeleton Base</label>
                            <select name="base_anim_rig">
                                <option value="BanditGirlDefault" selected>Shelly (BanditGirlDefault) - Fast / Shotgun</option>
                                <option value="GunSlingerDefault">Colt (GunSlingerDefault) - Gunslinger / Dual</option>
                                <option value="BullDudeDefault">Bull (BullDudeDefault) - Tank / Charge</option>
                                <option value="PrimoDefDefault">El Primo (PrimoDefDefault) - Brawler / Fists</option>
                            </select>
                        </div>

                        <div class="form-group full-width">
                            <label>Texture</label>
                            <select id="textureChoice" name="texture_choice" onchange="toggleCustomTex(this.value)">
                                <option value="custom_tex">Custom Texture (*.png, *.ktx, *.pvr)</option>
                                <option value="BanditGirlDefault" selected>BanditGirlDefault (Shelly Texture)</option>
                                <option value="GunSlingerDefault">GunSlingerDefault (Colt Texture)</option>
                            </select>
                        </div>

                        <div id="customTexBox" class="form-group full-width" style="display:none;">
                            <label>Upload Custom Texture File (*.png, *.ktx, *.pvr)</label>
                            <div class="file-upload-box" onclick="document.getElementById('texFile').click()">
                                <input type="file" id="texFile" name="custom_texture_file" accept=".png,.ktx,.pvr" style="display:none;" onchange="updateFileName(this, 'texFileName')">
                                <span id="texFileName">🖼️ Click to select Texture (.png / .pvr)</span>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Card 3: Attacks -->
                <div class="card">
                    <h2>💥 3. ATTACK & SUPER</h2>
                    <div class="form-grid">
                        <div class="form-group">
                            <label>Main Attack Name</label>
                            <input type="text" name="attack_name" value="Fireblast">
                        </div>
                        <div class="form-group">
                            <label>Main Attack Damage (per projectile)</label>
                            <input type="number" name="damage" value="1200" min="1" max="10000">
                        </div>
                        <div class="form-group">
                            <label>Range (20 default)</label>
                            <input type="number" name="range" value="22" min="1" max="100">
                        </div>
                        <div class="form-group">
                            <label>Number of Projectiles</label>
                            <input type="number" name="numberofprojectiles" value="3" min="1" max="20">
                        </div>
                        <div class="form-group">
                            <label>Super Attack Name</label>
                            <input type="text" name="ulti_name" value="Inferno Nova">
                        </div>
                        <div class="form-group">
                            <label>Super Damage</label>
                            <input type="number" name="super_damage" value="2500" min="1" max="20000">
                        </div>
                    </div>
                </div>
            </form>
        </div>

        <!-- Action / Build Panel Column -->
        <div class="right-col">
            <!-- Build Actions Card -->
            <div class="card">
                <h2>🚀 4. BUILD & EXPORT</h2>
                <div class="form-group">
                    <label>Target Base Client</label>
                    <select id="baseProfile" name="base_profile">
                        <option value="nbsoffline" selected>NBS Offline (dl.natesworks.com)</option>
                        <option value="BrawlStarsOfflinev29">Brawl Stars Offline v29 (reBrawl/S.B.)</option>
                    </select>
                </div>

                <button class="btn btn-apk" onclick="startBuildApk()">
                    <span id="apkSpinner" class="status-spinner"></span>
                    <span>⚡ BUILD BRAWLER MAKER APK</span>
                </button>

                <button class="btn btn-exe" onclick="startBuildExe()">
                    <span id="exeSpinner" class="status-spinner"></span>
                    <span>📦 BUILD WINDOWS EXE</span>
                </button>

                <button class="btn btn-download" style="margin-top: 10px; width: 100%;" onclick="startBuildGameApk()">
                    <span id="gameSpinner" class="status-spinner"></span>
                    <span>🎮 BUILD MODDED GAME CLIENT APK</span>
                </button>
            </div>

            <!-- Build Logs Card -->
            <div class="card">
                <h2>📋 BUILD OUTPUT LOGS</h2>
                <div id="logBox" class="log-box">> AngelFire Brawler Maker Studio ready.\n> Select options and click Build APK or Build EXE.</div>
            </div>

            <!-- Artifacts Card -->
            <div class="card">
                <h2>📁 BUILT ARTIFACTS</h2>
                <div id="artifactList">
                    {% if artifacts %}
                        {% for item in artifacts %}
                        <div class="artifact-item">
                            <div class="artifact-info">
                                <div class="name">{{ item.name }}</div>
                                <div class="size">{{ item.size }}</div>
                            </div>
                            <a href="/download/{{ item.name }}" class="btn btn-download" download>Download</a>
                        </div>
                        {% endfor %}
                    {% else %}
                        <div style="font-size: 13px; color: #8C9FBF; text-align: center; padding: 12px;">No builds generated yet.</div>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>

    <script>
        function toggleCustom3D(val) {
            const isCustom = (val === 'custom_3d');
            document.getElementById('custom3dBox').style.display = isCustom ? 'block' : 'none';
            document.getElementById('animRigBox').style.display = isCustom ? 'block' : 'none';
        }

        function toggleCustomTex(val) {
            const isCustom = (val === 'custom_tex');
            document.getElementById('customTexBox').style.display = isCustom ? 'block' : 'none';
        }

        function updateFileName(input, targetId) {
            if (input.files && input.files[0]) {
                document.getElementById(targetId).textContent = '✅ ' + input.files[0].name;
            }
        }

        function log(msg) {
            const box = document.getElementById('logBox');
            box.textContent += '\\n' + msg;
            box.scrollTop = box.scrollHeight;
        }

        async function startBuildApk() {
            const form = document.getElementById('brawlerForm');
            const formData = new FormData(form);
            formData.append('base_profile', document.getElementById('baseProfile').value);

            const spinner = document.getElementById('apkSpinner');
            spinner.style.display = 'inline-block';
            log('> Starting APK Build Workflow ...');

            try {
                const resp = await fetch('/api/build-apk', {
                    method: 'POST',
                    body: formData
                });
                const data = await resp.json();
                if (data.success) {
                    log('> [SUCCESS] ' + data.message);
                    log('> Output File: ' + data.filename);
                    refreshArtifacts();
                } else {
                    log('> [ERROR] ' + data.error);
                }
            } catch (err) {
                log('> [ERROR] Build request failed: ' + err);
            } finally {
                spinner.style.display = 'none';
            }
        }

        async function startBuildExe() {
            const spinner = document.getElementById('exeSpinner');
            spinner.style.display = 'inline-block';
            log('> Starting Executable Build Workflow ...');

            try {
                const resp = await fetch('/api/build-exe', { method: 'POST' });
                const data = await resp.json();
                if (data.success) {
                    log('> [SUCCESS] ' + data.message);
                    log('> Output File: ' + data.filename);
                    refreshArtifacts();
                } else {
                    log('> [ERROR] ' + data.error);
                }
            } catch (err) {
                log('> [ERROR] Build request failed: ' + err);
            } finally {
                spinner.style.display = 'none';
            }
        }

        async function startBuildGameApk() {
            const form = document.getElementById('brawlerForm');
            const formData = new FormData(form);
            const spinner = document.getElementById('gameSpinner');
            spinner.style.display = 'inline-block';
            log('> Starting Modded Game Client APK Build ...');

            try {
                const resp = await fetch('/api/build-game-apk', {
                    method: 'POST',
                    body: formData
                });
                const data = await resp.json();
                if (data.success) {
                    log('> [SUCCESS] ' + data.message);
                    log('> Output File: ' + data.filename);
                    refreshArtifacts();
                } else {
                    log('> [ERROR] ' + data.error);
                }
            } catch (err) {
                log('> [ERROR] Build request failed: ' + err);
            } finally {
                spinner.style.display = 'none';
            }
        }

        async function refreshArtifacts() {
            try {
                const resp = await fetch('/api/artifacts');
                const data = await resp.json();
                const container = document.getElementById('artifactList');
                if (data.artifacts && data.artifacts.length > 0) {
                    container.innerHTML = data.artifacts.map(a => `
                        <div class="artifact-item">
                            <div class="artifact-info">
                                <div class="name">${a.name}</div>
                                <div class="size">${a.size}</div>
                            </div>
                            <a href="/download/${encodeURIComponent(a.name)}" class="btn btn-download" download>Download</a>
                        </div>
                    `).join('');
                }
            } catch (e) {
                console.error(e);
            }
        }
    </script>
</body>
</html>
"""


def get_artifacts_list():
    dist_dir = ensure_dist_dir()
    items = []
    if os.path.exists(dist_dir):
        for f in sorted(os.listdir(dist_dir)):
            full_p = os.path.join(dist_dir, f)
            if os.path.isfile(full_p):
                size_bytes = os.path.getsize(full_p)
                if size_bytes > 1024 * 1024:
                    size_str = f"{size_bytes / (1024*1024):.2f} MB"
                else:
                    size_str = f"{size_bytes / 1024:.1f} KB"
                items.append({'name': f, 'size': size_str})
    return items


@app.route('/')
def index():
    artifacts = get_artifacts_list()
    brawlers_list = sorted(list(BRAWLER_NAMES_LIST.keys()))
    return render_template_string(HTML_TEMPLATE, artifacts=artifacts, brawlers_list=brawlers_list)


@app.route('/api/artifacts')
def api_artifacts():
    return jsonify({'artifacts': get_artifacts_list()})


@app.route('/download/<path:filename>')
def download_artifact(filename):
    dist_dir = ensure_dist_dir()
    return send_from_directory(dist_dir, filename, as_attachment=True)


@app.route('/api/build-apk', methods=['POST'])
def api_build_apk():
    try:
        base_profile = request.form.get('base_profile', APK_NBS_OFFLINE)
        brawlername = request.form.get('brawlername', 'AngelFire')
        description = request.form.get('description', 'Custom Brawler')
        rarity = request.form.get('rarity', 'legendary')
        hp = request.form.get('hp', '4500')
        speed = request.form.get('speed', '780')
        scale = request.form.get('scale', '120')
        icon = request.form.get('icon', 'shelly')
        attack_name = request.form.get('attack_name', 'Fireblast')
        damage = request.form.get('damage', '1200')
        range_val = request.form.get('range', '22')
        num_proj = request.form.get('numberofprojectiles', '3')
        ulti_name = request.form.get('ulti_name', 'Inferno Nova')
        base_anim_rig = request.form.get('base_anim_rig', 'BanditGirlDefault')

        model_choice = request.form.get('model_choice', 'custom_3d')
        texture_choice = request.form.get('texture_choice', 'BanditGirlDefault')

        # File uploads for 3D model
        custom_model_path = None
        if 'custom_model_file' in request.files and request.files['custom_model_file'].filename:
            file = request.files['custom_model_file']
            fname = secure_filename(file.filename)
            save_path = os.path.join(UPLOAD_DIR, fname)
            file.save(save_path)
            custom_model_path = save_path
        elif model_choice == 'custom_3d':
            # Create a sample 3D model if none uploaded
            sample_glb = os.path.join(UPLOAD_DIR, f"{brawlername.lower()}_model.glb")
            with open(sample_glb, "wb") as f:
                f.write(b"SAMPLE_CUSTOM_3D_GLB_DATA")
            custom_model_path = sample_glb

        # File uploads for texture
        custom_texture_path = None
        if 'custom_texture_file' in request.files and request.files['custom_texture_file'].filename:
            file = request.files['custom_texture_file']
            fname = secure_filename(file.filename)
            save_path = os.path.join(UPLOAD_DIR, fname)
            file.save(save_path)
            custom_texture_path = save_path

        brawler = Brawler(
            brawlername=brawlername,
            description=description,
            rarity=rarity,
            attack_name=attack_name,
            attack_description=f"Strikes with {attack_name}",
            ulti_name=ulti_name,
            ulti_description=f"Unleashes {ulti_name}",
            speed=speed,
            hp=hp,
            icon=icon,
            scale=scale,
            damage=damage,
            range=range_val,
            numberofprojectiles=num_proj,
            chosen_model=CUSTOM_MODEL_LABEL if custom_model_path else model_choice,
            chosen_texture=CUSTOM_TEXTURE_LABEL if custom_texture_path else texture_choice,
            custom_model_path=custom_model_path,
            custom_texture_path=custom_texture_path,
            base_anim_rig=base_anim_rig
        )

        final_path = build_tool_apk()

        return jsonify({
            'success': True,
            'message': 'Brawler Maker Tool APK built and packaged successfully!',
            'filename': os.path.basename(final_path),
            'download_url': f'/download/{os.path.basename(final_path)}'
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/build-exe', methods=['POST'])
def api_build_exe():
    try:
        final_exe = build_tool_exe()
        return jsonify({
            'success': True,
            'message': 'Brawler Maker Tool Executable (.exe) and distribution package built successfully!',
            'filename': os.path.basename(final_exe),
            'download_url': f'/download/{os.path.basename(final_exe)}'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/build-game-apk', methods=['POST'])
def api_build_game_apk():
    try:
        base_profile = request.form.get('base_profile', APK_NBS_OFFLINE)
        final_game_apk = build_game_apk(base_profile=base_profile)
        return jsonify({
            'success': True,
            'message': f'Modded game client APK ({base_profile}) built successfully!',
            'filename': os.path.basename(final_game_apk),
            'download_url': f'/download/{os.path.basename(final_game_apk)}'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


def run_server(host: str = "0.0.0.0", port: int = 5000):
    print(f"Starting AngelFire Brawler Maker Studio on http://{host}:{port} ...")
    app.run(host=host, port=port, debug=False)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description="AngelFire Brawler Maker Studio Server")
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind')
    parser.add_argument('--port', type=int, default=5000, help='Port to bind')
    args, _ = parser.parse_known_args()
    run_server(host=args.host, port=args.port)
