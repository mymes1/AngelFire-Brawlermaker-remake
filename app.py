"""AngelFire's Brawler Maker: Modding Tool for Brawl Stars.

Supports Brawl Stars Offline v29 and NBS Offline (dl.natesworks.com).
Includes support for custom 3D models (*.scw, *.glb, *.dae, *.obj) and custom textures (*.png, *.ktx, *.pvr).
"""
import os
import platform
import shutil
import sys
import time

from brawler_maker import (
    APK_CONFIGS,
    APK_FILETYPES,
    APK_NBS_OFFLINE,
    APK_V29,
    ApkManager,
    AssetManager,
    BRAWLER_NAMES_LIST,
    Brawler,
    CsvLogicManager,
    CUSTOM_MODEL_LABEL,
    CUSTOM_TEXTURE_LABEL,
    DEFAULT_PROJECTILES,
    MODEL_FILETYPES,
    TEXTURE_FILETYPES,
    send_message_to_webhook,
)


def is_windows() -> bool:
    return platform.system().lower() == 'windows'


def my_path(path_name: str) -> str:
    """Return the appropriate path for data files based on execution context."""
    if getattr(sys, 'frozen', False):
        p1 = os.path.join(sys._MEIPASS, path_name)
        if os.path.exists(p1):
            return p1
        p2 = os.path.join(sys._MEIPASS, "files", path_name)
        if os.path.exists(p2):
            return p2
        return p1

    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        path_name,
        os.path.join(base_dir, path_name),
        os.path.join(base_dir, "files", path_name),
        os.path.join(os.getcwd(), "files", path_name),
        os.path.join(os.getcwd(), path_name),
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return path_name


# Application State
current_path = os.path.abspath(os.getcwd())
apk_manager = ApkManager(workspace_dir=current_path)
csv_manager = CsvLogicManager()
asset_manager = AssetManager()

brawler = Brawler()
active_apk_name = APK_NBS_OFFLINE
chosen_option = 0
csv_logic_path = ""
csv_localization_path = ""
sc3d_path = ""
projectiles_dict = DEFAULT_PROJECTILES
brawler_names_list = BRAWLER_NAMES_LIST


def find_free_port(start_port: int = 5000) -> int:
    """Finds an available TCP port."""
    import socket
    for p in range(start_port, start_port + 50):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('0.0.0.0', p))
                return p
        except OSError:
            continue
    return start_port


def run_gui():
    """Initializes and runs the Tkinter Graphical User Interface."""
    global csv_logic_path, csv_localization_path, sc3d_path, chosen_option, active_apk_name, brawler

    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
        from PIL import Image, ImageTk
        root = tk.Tk()
    except Exception as e:
        print(f"Tkinter/GUI display is not available in this environment: {e}")
        port = find_free_port(5000)
        print(f"Launching AngelFire Brawler Maker Studio web server on http://0.0.0.0:{port} ...")
        try:
            from server import run_server
            run_server(port=port)
        except Exception as se:
            print(f"Web server note: {se}")
            print("You can run tests via `python3 test.py` or use the brawler_maker package directly.")
        return
    taskbar_height = 0
    if is_windows():
        try:
            from win32api import GetMonitorInfo, MonitorFromPoint
            monitor_info = GetMonitorInfo(MonitorFromPoint((0, 0)))
            monitor_area = monitor_info.get("Monitor")
            work_area = monitor_info.get("Work")
            if monitor_area and work_area:
                taskbar_height = monitor_area[3] - work_area[3]
        except Exception:
            pass

    try:
        root.state('zoomed')
    except Exception:
        pass

    width = root.winfo_screenwidth()
    height = root.winfo_screenheight()
    root.geometry(f"{width}x{height - taskbar_height}+0+0")
    root.title("AngelFire's Brawler Maker")
    height -= taskbar_height

    # Load and scale background images
    bg_raw = Image.open(my_path("BG.gif"))
    main_menu_raw = Image.open(my_path("mainmenu.gif"))
    rarity_raw = Image.open(my_path("rarity.gif"))
    stop_raw = Image.open(my_path("stopresponding.gif"))
    ready_raw = Image.open(my_path("yourfolderisready.gif"))

    rarity_image = ImageTk.PhotoImage(rarity_raw.resize((width, height), Image.LANCZOS))
    background = ImageTk.PhotoImage(bg_raw.resize((width, height), Image.LANCZOS))
    main_menu = ImageTk.PhotoImage(main_menu_raw.resize((width, height), Image.LANCZOS))
    program_may_stop_responding = ImageTk.PhotoImage(stop_raw.resize((width, height), Image.LANCZOS))
    your_folder_is_ready = ImageTk.PhotoImage(ready_raw.resize((width, height), Image.LANCZOS))

    canvas = tk.Canvas(root, height=height, width=width)
    canvas.pack()

    background_label = tk.Label(root, image=main_menu)
    background_label.place(x=0, y=0, relwidth=1, relheight=1)

    warning_banner = tk.Label(
        root,
        text="Supports NBS Offline (dl.natesworks.com) & v29 Offline (reBrawl/S.B.) | Custom 3D Models Supported!",
        font=("Times", 18, "bold"),
        fg="darkred"
    )
    warning_banner.place(x=0, y=0)

    # --- Step 1: Start Button ---
    def on_start_clicked():
        startButton.place_forget()
        apk_or_csv__csv.place(x=width / 1.5, y=height / 2, anchor=tk.CENTER)
        apk_or_csv__apk.place(x=width / 3, y=height / 2, anchor=tk.CENTER)
        background_label.configure(image=background)

    startButton = tk.Button(root, text="Start", font=("Times", 40, "bold"), fg="black", command=on_start_clicked)
    startButton.place(x=width / 2, y=height / 2, anchor=tk.CENTER)

    # --- Step 2: Mode Choice (Automatic vs Manual) ---
    def show_apk_selection_menu():
        apk_or_csv__csv.place_forget()
        apk_or_csv__apk.place_forget()
        ProgramStoppedResponding.place(x=width / 2, y=height / 5.5, anchor=tk.CENTER)
        nbs_offline__apk.place(x=width / 2, y=height / 3.2, anchor=tk.CENTER)
        normal_brawlers__apk.place(x=width / 2, y=height / 2.1, anchor=tk.CENTER)
        startButtonManual.place(x=width / 2, y=height / 1.5, anchor=tk.CENTER)

    apk_or_csv__apk = tk.Button(
        root,
        text="Automatic Export to APK",
        font=("Times", 34, "bold"),
        fg="black",
        command=show_apk_selection_menu
    )
    apk_or_csv__csv = tk.Button(
        root,
        text="Manual Setup \n(advanced users only)",
        font=("Times", 34, "bold"),
        fg="black",
        command=lambda: start_manual_csv_setup()
    )

    ProgramStoppedResponding = tk.Label(
        root,
        text="AngelFire's Brawler Maker will prepare the base APK files.\nSelect NBS Offline (Modern) or Brawl Stars Offline v29 (Classic), or select a local APK.\n(Downloading and extracting may take a moment).",
        font=("Times", 20, "bold"),
        fg="black"
    )

    # --- Step 3: Automatic APK selection buttons ---
    def prepare_automatic_apk(profile_key: str):
        global chosen_option, active_apk_name, csv_logic_path, csv_localization_path, sc3d_path
        chosen_option = 3
        active_apk_name = profile_key

        ProgramStoppedResponding.place_forget()
        nbs_offline__apk.place_forget()
        normal_brawlers__apk.place_forget()
        startButtonManual.place_forget()

        cfg = APK_CONFIGS[profile_key]
        apk_file = os.path.join(current_path, cfg['apk_filename'])
        zip_file = os.path.join(current_path, cfg['zip_filename'])

        # Check local files first, download if needed
        if not os.path.exists(apk_file) and not os.path.exists(zip_file):
            print(f"Base APK not found locally. Starting download from {cfg['download_url']} ...")
            success = apk_manager.download_base_apk(profile_key)
            if not success:
                messagebox.showerror(
                    "Download Error",
                    f"Could not download base APK from {cfg['download_url']}.\n"
                    "Please download it manually and select it via 'Select Base APK Manually'."
                )
                show_apk_selection_menu()
                return

        archive_to_extract = apk_file if os.path.exists(apk_file) else zip_file
        extract_folder = os.path.join(current_path, profile_key)

        print(f"Extracting base APK '{archive_to_extract}' into '{extract_folder}' ...")
        apk_manager.extract_apk(archive_to_extract, extract_folder)

        paths = apk_manager.find_asset_paths(extract_folder)
        csv_logic_path = paths['csv_logic']
        csv_localization_path = paths['localization']
        sc3d_path = paths['sc3d']
        print(f"Asset paths discovered: csv_logic='{csv_logic_path}', localization='{csv_localization_path}', sc3d='{sc3d_path}'")

        set_brawler_texts_csv_1()

    def on_manual_apk_chosen():
        global chosen_option, active_apk_name, csv_logic_path, csv_localization_path, sc3d_path
        chosen_option = 3

        file_path = filedialog.askopenfilename(
            title="Select Base Brawl Stars / NBS Offline APK or ZIP",
            filetypes=APK_FILETYPES
        )
        if not file_path:
            return

        ProgramStoppedResponding.place_forget()
        nbs_offline__apk.place_forget()
        normal_brawlers__apk.place_forget()
        startButtonManual.place_forget()

        # Determine base name from file name
        base_filename = os.path.basename(file_path)
        base_name, _ = os.path.splitext(base_filename)
        active_apk_name = base_name

        extract_folder = os.path.join(current_path, active_apk_name)
        print(f"Extracting selected APK '{file_path}' into '{extract_folder}' ...")
        apk_manager.extract_apk(file_path, extract_folder)

        paths = apk_manager.find_asset_paths(extract_folder)
        csv_logic_path = paths['csv_logic']
        csv_localization_path = paths['localization']
        sc3d_path = paths['sc3d']
        print(f"Asset paths discovered: csv_logic='{csv_logic_path}', localization='{csv_localization_path}', sc3d='{sc3d_path}'")

        set_brawler_texts_csv_1()

    nbs_offline__apk = tk.Button(
        root,
        text="NBS Offline (Automatic Download)\n[https://dl.natesworks.com/nbsoffline.apk]",
        font=("Times", 24, "bold"),
        fg="darkblue",
        command=lambda: prepare_automatic_apk(APK_NBS_OFFLINE)
    )
    normal_brawlers__apk = tk.Button(
        root,
        text="Brawl Stars Offline v29 (Automatic Download)\n[Classic reBrawl / S.B.]",
        font=("Times", 24, "bold"),
        fg="black",
        command=lambda: prepare_automatic_apk(APK_V29)
    )
    startButtonManual = tk.Button(
        root,
        text="Select Base APK Manually\n(Supports NBS Offline, v29, or Custom APK)",
        font=("Times", 24, "bold"),
        fg="black",
        command=on_manual_apk_chosen
    )

    # --- Manual CSV Mode ---
    def start_manual_csv_setup():
        global chosen_option
        chosen_option = 1
        apk_or_csv__csv.place_forget()
        apk_or_csv__apk.place_forget()
        openFolder.place(x=width / 2, y=height / 2, anchor=tk.CENTER)

    def csv_logic_path_selector():
        global csv_logic_path
        path = filedialog.askdirectory(title="Select Csv Logic Folder")
        if path:
            csv_logic_path = os.path.normpath(path)
            local_target = os.path.join(current_path, "csv_logic")
            if os.path.normpath(csv_logic_path) != os.path.normpath(local_target):
                if os.path.exists(local_target):
                    shutil.rmtree(local_target)
                shutil.copytree(csv_logic_path, local_target)
                csv_logic_path = local_target
            openFolder.place_forget()
            openLocalization.place(x=width / 2, y=height / 2, anchor=tk.CENTER)

    def csv_localization_pack_selector():
        global csv_localization_path
        path = filedialog.askdirectory(title="Select Localization Folder")
        if path:
            csv_localization_path = os.path.normpath(path)
            local_target = os.path.join(current_path, "localization")
            if os.path.normpath(csv_localization_path) != os.path.normpath(local_target):
                if os.path.exists(local_target):
                    shutil.rmtree(local_target)
                shutil.copytree(csv_localization_path, local_target)
                csv_localization_path = local_target
            openLocalization.place_forget()
            openSc3d.place(x=width / 2, y=height / 2, anchor=tk.CENTER)

    def sc3d_pack_selector():
        global sc3d_path
        path = filedialog.askdirectory(title="Select sc3d Folder")
        if path:
            sc3d_path = os.path.normpath(path)
            local_target = os.path.join(current_path, "sc3d")
            if os.path.normpath(sc3d_path) != os.path.normpath(local_target):
                if os.path.exists(local_target):
                    shutil.rmtree(local_target)
                shutil.copytree(sc3d_path, local_target)
                sc3d_path = local_target
            openSc3d.place_forget()
            set_brawler_texts_csv_1()

    openFolder = tk.Button(root, text="Open CSV Logic Folder", font=("Times", 40, "bold"), fg="black",
                           command=csv_logic_path_selector)
    openLocalization = tk.Button(root, text="Open Localization Folder", font=("Times", 40, "bold"), fg="black",
                                 command=csv_localization_pack_selector)
    openSc3d = tk.Button(root, text="Open sc3d Folder", font=("Times", 40, "bold"), fg="black",
                         command=sc3d_pack_selector)

    # Text entries & labels
    text_entry1 = tk.Entry(root, font=("Times", 20))
    text_entry2 = tk.Entry(root, font=("Times", 20))
    text_entry3 = tk.Entry(root, font=("Times", 20))
    text_entry4 = tk.Entry(root, font=("Times", 20))
    text_entry5 = tk.Entry(root, font=("Times", 20))
    text_entry6 = tk.Entry(root, font=("Times", 20))
    text_entry7 = tk.Entry(root, font=("Times", 20))
    text_entry8 = tk.Entry(root, font=("Times", 20))
    text_entry9 = tk.Entry(root, font=("Times", 20))

    brawlerNameButton = tk.Label(root, text="Enter Brawler Name", font=("Times", 20, "bold"))
    brawlerDescriptionButton = tk.Label(root, text="Enter Brawler Description", font=("Times", 20, "bold"))
    brawlerAttackName = tk.Label(root, text="Enter the Name of the Attack of your brawler", font=("Times", 20, "bold"))
    brawlerAttackDescription = tk.Label(root, text="Enter the Description of the Attack of your brawler", font=("Times", 20, "bold"))
    brawlerUltiName = tk.Label(root, text="Enter the Name of the Super of your brawler", font=("Times", 20, "bold"))
    brawlerUltiDescription = tk.Label(root, text="Enter the Description of the Super of your brawler", font=("Times", 20, "bold"))
    confirmTextsButton = tk.Button(root, text="Next", font=("Times", 30, "bold"))

    def hide_and_clear_texts():
        for e in [text_entry1, text_entry2, text_entry3, text_entry4, text_entry5,
                  text_entry6, text_entry7, text_entry8, text_entry9]:
            e.place_forget()
            e.delete(0, tk.END)
        projectiles_dropdown.place_forget()
        projectiles_dropdown.current(0)
        icons_dropdown.place_forget()
        icons_dropdown.current(0)
        model_dropdown.place_forget()
        modelDropdownLabel.place_forget()
        skin_dropdown.place_forget()
        skinDropdownLabel.place_forget()
        animRigDropdown.place_forget()
        animRigLabel.place_forget()

    # --- Step 4: Text Entries (Name, Description, Skills) ---
    def set_brawler_texts_csv_1():
        text_entry1.place(x=width / 19.2, y=height / 5.16)
        text_entry2.place(x=width / 1.92, y=height / 5.4)
        text_entry3.place(x=width / 19.2, y=height / 2.16)
        text_entry4.place(x=width / 19.2, y=height / 1.54)
        text_entry5.place(x=width / 1.92, y=height / 2.16)
        text_entry6.place(x=width / 1.92, y=height / 1.54)

        brawlerNameButton.place(x=width / 19.2, y=height / 4)
        brawlerDescriptionButton.place(x=width / 1.92, y=height / 4)
        brawlerAttackName.place(x=width / 19.2, y=height / 1.96)
        brawlerAttackDescription.place(x=width / 19.2, y=height / 1.44)
        brawlerUltiName.place(x=width / 1.92, y=height / 1.96)
        brawlerUltiDescription.place(x=width / 1.92, y=height / 1.44)

        confirmTextsButton.config(command=lambda: set_brawler_texts_csv_2())
        confirmTextsButton.place(x=width / 2.25, y=height / 1.24, anchor=tk.CENTER)

    def set_brawler_texts_csv_2():
        brawler.brawlername = text_entry1.get() or "AngelFire"
        brawler.description = text_entry2.get() or "I'm the creator of AngelFire's Brawler Maker !"
        brawler.attack_name = text_entry3.get() or "Attack Name"
        brawler.attack_description = text_entry4.get() or "Attack Description"
        brawler.ulti_name = text_entry5.get() or "Ulti Name"
        brawler.ulti_description = text_entry6.get() or "Ulti Description"
        brawler.capbrawlername = brawler.brawlername.upper()

        csv_manager.update_localization(csv_localization_path, brawler)

        hide_and_clear_texts()
        confirmTextsButton.place_forget()
        brawlerNameButton.place_forget()
        brawlerDescriptionButton.place_forget()
        brawlerAttackName.place_forget()
        brawlerAttackDescription.place_forget()
        brawlerUltiName.place_forget()
        brawlerUltiDescription.place_forget()

        background_label.configure(image=rarity_image)
        brawlerRarityCommon.place(x=width / 6.4, y=height / 7.2)
        brawlerRarityRare.place(x=width / 6.4, y=height / 1.96)
        brawlerRaritySuperRare.place(x=width / 2.4, y=height / 1.96)
        brawlerRarityEpic.place(x=width / 1.47, y=height / 1.96)
        brawlerRarityMythic.place(x=width / 2.4, y=height / 7.2)
        brawlerRarityLegendary.place(x=width / 1.47, y=height / 7.2)

    # --- Step 5: Rarity Buttons ---
    common_rarity_image = tk.PhotoImage(file=my_path("common_rarity.gif"))
    rare_rarity_image = tk.PhotoImage(file=my_path("rare_rarity.gif"))
    super_rare_rarity_image = tk.PhotoImage(file=my_path("super_rare_rarity.gif"))
    epic_rarity_image = tk.PhotoImage(file=my_path("epic_rarity.gif"))
    mythic_rarity_image = tk.PhotoImage(file=my_path("mythic_rarity.gif"))
    legendary_rarity_image = tk.PhotoImage(file=my_path("legendary_rarity.gif"))

    def set_brawler_cards_csv(rarity: str):
        brawler.rarity = rarity
        background_label.configure(image=background)
        for btn in [brawlerRarityCommon, brawlerRarityRare, brawlerRaritySuperRare,
                    brawlerRarityEpic, brawlerRarityMythic, brawlerRarityLegendary]:
            btn.place_forget()

        csv_manager.update_cards(csv_logic_path, brawler)
        set_brawler_characters_csv_1()

    brawlerRarityCommon = tk.Button(root, image=common_rarity_image, command=lambda: set_brawler_cards_csv("common"))
    brawlerRarityRare = tk.Button(root, image=rare_rarity_image, command=lambda: set_brawler_cards_csv("rare"))
    brawlerRaritySuperRare = tk.Button(root, image=super_rare_rarity_image, command=lambda: set_brawler_cards_csv("super_rare"))
    brawlerRarityEpic = tk.Button(root, image=epic_rarity_image, command=lambda: set_brawler_cards_csv("epic"))
    brawlerRarityMythic = tk.Button(root, image=mythic_rarity_image, command=lambda: set_brawler_cards_csv("mega_epic"))
    brawlerRarityLegendary = tk.Button(root, image=legendary_rarity_image, command=lambda: set_brawler_cards_csv("legendary"))

    # --- Step 6: Character Attributes, Custom 3D Model & Textures ---
    brawlerSpeedButton = tk.Label(root, text="Enter Brawler Speed \n(720 is default)", font=("Times", 20, "bold"))
    brawlerHealthButton = tk.Label(root, text="Enter Brawler Health", font=("Times", 20, "bold"))
    brawlerIconButton = tk.Label(root, text="From which brawler do you want the icon", font=("Times", 20, "bold"))
    brawlerScaleButton = tk.Label(root, text="Enter Brawler Scale \n(116 is default)", font=("Times", 20, "bold"))

    skinDropdownLabel = tk.Label(root, text="Which brawler's skin do you want to use for the TEXTURE", font=("Times", 20, "bold"))
    modelDropdownLabel = tk.Label(root, text="Which brawler's skin do you want to use for the MODEL", font=("Times", 20, "bold"))
    animRigLabel = tk.Label(root, text="Which brawler's animation rig should the 3D model use:", font=("Times", 16, "bold"), fg="darkblue")

    big_font = ("Times", 18)
    icons_dropdown = ttk.Combobox(root, values=list(brawler_names_list.keys()), font=big_font, state="readonly", width=22)
    skin_dropdown = ttk.Combobox(root, values=[], font=big_font, state="readonly", width=22)
    model_dropdown = ttk.Combobox(root, values=[], font=big_font, state="readonly", width=22)
    animRigDropdown = ttk.Combobox(root, values=[], font=big_font, state="readonly", width=22)

    def on_model_selection_changed(event):
        if model_dropdown.get() == CUSTOM_MODEL_LABEL:
            animRigLabel.place(x=width / 1.92, y=height / 1.34)
            animRigDropdown.place(x=width / 1.92, y=height / 1.25)
        else:
            animRigLabel.place_forget()
            animRigDropdown.place_forget()

    model_dropdown.bind("<<ComboboxSelected>>", on_model_selection_changed)

    confirmCharacterButton = tk.Button(root, text="Next", font=("Times", 30, "bold"))

    def set_brawler_characters_csv_1():
        skins = csv_manager.get_all_skin_names(csv_logic_path)
        skin_confs = csv_manager.get_all_skin_confs_names(csv_logic_path)
        all_models = skin_confs if skin_confs else skins

        skin_dropdown["values"] = [CUSTOM_TEXTURE_LABEL] + skins
        skin_dropdown.current(0)

        # Added Custom 3D Model support in dropdown
        model_dropdown["values"] = [CUSTOM_MODEL_LABEL] + all_models
        model_dropdown.current(0)

        animRigDropdown["values"] = all_models
        animRigDropdown.current(0)

        hide_and_clear_texts()

        text_entry1.place(x=width / 19.2, y=height / 3.5)
        text_entry2.place(x=width / 1.92, y=height / 4)
        text_entry3.place(x=width / 19.2, y=height / 1.8)
        icons_dropdown.place(x=width / 19.2, y=height / 1.44)
        skin_dropdown.place(x=width / 1.92, y=height / 2.3)
        model_dropdown.place(x=width / 1.92, y=height / 1.55)

        brawlerSpeedButton.place(x=width / 19.2, y=height / 5)
        brawlerHealthButton.place(x=width / 1.92, y=height / 5)
        brawlerScaleButton.place(x=width / 19.2, y=height / 2.16)
        brawlerIconButton.place(x=width / 19.2, y=height / 1.54)
        skinDropdownLabel.place(x=width / 1.92, y=height / 2.7)
        modelDropdownLabel.place(x=width / 1.92, y=height / 1.8)

        # Show animation rig selection initially if Custom 3D model is active
        if model_dropdown.get() == CUSTOM_MODEL_LABEL:
            animRigLabel.place(x=width / 1.92, y=height / 1.34)
            animRigDropdown.place(x=width / 1.92, y=height / 1.25)

        confirmCharacterButton.place(x=width / 2.25, y=height / 1.15, anchor=tk.CENTER)
        confirmCharacterButton.config(command=lambda: set_brawler_characters_csv_2())

    def set_brawler_characters_csv_2():
        global sc3d_path
        brawler.speed = text_entry1.get() or "720"
        brawler.hp = text_entry2.get() or "4000"
        brawler.scale = text_entry3.get() or "116"

        chosen_icon = icons_dropdown.get()
        if chosen_icon.lower() not in brawler_names_list:
            chosen_icon = "shelly"
        brawler.icon = brawler_names_list[chosen_icon]

        # Update characters.csv
        csv_manager.update_characters(csv_logic_path, brawler)

        chosen_texture = skin_dropdown.get()
        chosen_model = model_dropdown.get()
        chosen_anim_rig = animRigDropdown.get() if animRigDropdown.get() else "BanditGirlDefault"

        target_sc3d = sc3d_path
        if not target_sc3d:
            target_sc3d = os.path.join(current_path, active_apk_name, "assets", "sc3d")
            os.makedirs(target_sc3d, exist_ok=True)
            sc3d_path = target_sc3d

        custom_tex_filename = None
        if chosen_texture == CUSTOM_TEXTURE_LABEL:
            tex_file = filedialog.askopenfilename(
                title="Select your brawler's texture file (*.png, *.ktx, *.pvr)",
                filetypes=TEXTURE_FILETYPES
            )
            if tex_file:
                custom_tex_filename = asset_manager.copy_texture(tex_file, target_sc3d)
                brawler.custom_texture_path = tex_file

        custom_model_filename = None
        if chosen_model == CUSTOM_MODEL_LABEL:
            model_file = filedialog.askopenfilename(
                title="Select your custom 3D model file (*.scw, *.glb, *.dae, *.obj)",
                filetypes=MODEL_FILETYPES
            )
            if model_file:
                custom_model_filename = asset_manager.copy_3d_model(model_file, target_sc3d)
                brawler.custom_model_path = model_file

        csv_manager.update_skins(csv_logic_path, brawler, chosen_texture, custom_tex_filename)
        csv_manager.update_skin_confs(csv_logic_path, brawler, chosen_model, custom_model_filename, chosen_anim_rig)

        set_brawler_skill_csv_attack_1()

    # --- Step 7: Basic Attack Setup ---
    MainAttackLabel = tk.Label(root, text="Brawler's Main Attack", font=("Times", 30, "bold"), fg="black")
    brawlerAttackRange = tk.Label(root, text="Enter Attack Range \n(see wiki for example values)", font=("Times", 20, "bold"))
    brawlerAttackReloadTime = tk.Label(root, text="Enter Reload time per ammo \n(in milliseconds so 1s=1000)", font=("Times", 20, "bold"))
    brawlerAttackAmmoNumber = tk.Label(root, text="Enter Number of Ammo \n(may crash for too big number)", font=("Times", 20, "bold"))
    brawlerAttackDamage = tk.Label(root, text="Enter Attack Damage \n(per projectile)", font=("Times", 20, "bold"))
    brawlerAttackSpread = tk.Label(root, text="Enter Attack Spread \n(how wide is an attack)\n(see wiki for example values)", font=("Times", 20, "bold"))
    brawlerAttackProjectileNumber = tk.Label(root, text="How many projectiles do you want your attack to have ?", font=("Times", 20, "bold"))
    brawlerAttackProjectile = tk.Label(root, text="From which Brawler do you want the projectile from ", font=("Times", 20, "bold"))

    projectiles_dropdown = ttk.Combobox(root, values=sorted(list(projectiles_dict.keys())), font=big_font, state="readonly", width=22)
    NextButton = tk.Button(root, text="Next", font=("Times", 30, "bold"))

    def set_brawler_skill_csv_attack_1():
        hide_and_clear_texts()
        confirmCharacterButton.place_forget()
        brawlerSpeedButton.place_forget()
        brawlerHealthButton.place_forget()
        brawlerScaleButton.place_forget()
        brawlerIconButton.place_forget()

        # Populate projectiles dropdown from active APK (e.g. projectiles_logic.csv in NBS Offline)
        projs = csv_manager.get_all_projectiles(csv_logic_path)
        if projs:
            combined_projs = sorted(list(set(list(projectiles_dict.keys()) + projs)))
            projectiles_dropdown["values"] = combined_projs
        else:
            projectiles_dropdown["values"] = sorted(list(projectiles_dict.keys()))

        text_entry1.place(x=width / 19.2, y=height / 3.8)
        projectiles_dropdown.place(x=width / 1.92, y=height / 4.32)
        text_entry5.place(x=width / 19.2, y=height / 1.7)
        text_entry6.place(x=width / 1.92, y=height / 1.37)
        text_entry7.place(x=width / 1.92, y=height / 1.85)
        text_entry8.place(x=width / 19.2, y=height / 1.3)
        text_entry9.place(x=width / 19.2, y=height / 2.25)

        brawlerAttackRange.place(x=width / 19.2, y=height / 5.4)
        brawlerAttackProjectile.place(x=width / 1.92, y=height / 5.4)
        brawlerAttackProjectileNumber.place(x=width / 19.2, y=height / 1.85)
        brawlerAttackDamage.place(x=width / 1.92, y=height / 1.54)
        brawlerAttackReloadTime.place(x=width / 1.92, y=height / 2.16)
        brawlerAttackAmmoNumber.place(x=width / 19.2, y=height / 1.45)
        brawlerAttackSpread.place(x=width / 19.2, y=height / 3)
        MainAttackLabel.place(x=width / 2, y=height / 10, anchor=tk.CENTER)

        NextButton.place(x=width / 2.25, y=height / 1.24, anchor=tk.CENTER)
        NextButton.config(command=lambda: set_brawler_skill_csv_attack_2())

    def set_brawler_skill_csv_attack_2():
        brawler.range = text_entry1.get() or "20"
        proj_choice = projectiles_dropdown.get()
        if proj_choice in projectiles_dict:
            brawler.chosen_projectile = projectiles_dict[proj_choice]
        elif proj_choice:
            brawler.chosen_projectile = proj_choice
        else:
            brawler.chosen_projectile = "ShotgunGirlProjectile"

        brawler.numberofprojectiles = text_entry5.get() or "1"
        brawler.damage = text_entry6.get() or "1000"
        brawler.reloadtime = text_entry7.get() or "1000"
        brawler.ammonumber = text_entry8.get() or "3"
        brawler.spread = text_entry9.get() or "0"

        set_brawler_skill_csv_super_1()

    # --- Step 8: Super Attack Setup ---
    SuperLabel = tk.Label(root, text="Brawler's Super", font=("Times", 30, "bold"), fg="black")
    brawlerSuperRange = tk.Label(root, text="Enter Super Range \n(see wiki for example values)", font=("Times", 20, "bold"))
    brawlerSuperDamage = tk.Label(root, text="Enter Super Damage \n(per projectile)", font=("Times", 20, "bold"))
    brawlerSuperSpread = tk.Label(root, text="Enter Super Spread \n(how wide is a super)\n(see wiki for example values)", font=("Times", 20, "bold"))
    brawlerSuperProjectileNumber = tk.Label(root, text="How many projectiles do you want your super to have ?", font=("Times", 20, "bold"))
    brawlerSuperProjectile = tk.Label(root, text="From which Brawler do you want the projectile from", font=("Times", 20, "bold"))

    def set_brawler_skill_csv_super_1():
        hide_and_clear_texts()
        MainAttackLabel.place_forget()
        NextButton.place_forget()
        brawlerAttackRange.place_forget()
        brawlerAttackAmmoNumber.place_forget()
        brawlerAttackDamage.place_forget()
        brawlerAttackProjectile.place_forget()
        brawlerAttackProjectileNumber.place_forget()
        brawlerAttackReloadTime.place_forget()
        brawlerAttackSpread.place_forget()

        text_entry1.place(x=width / 19.2, y=height / 3.8)
        projectiles_dropdown.place(x=width / 1.92, y=height / 4.32)
        text_entry5.place(x=width / 19.2, y=height / 1.7)
        text_entry6.place(x=width / 1.92, y=height / 1.37)
        text_entry9.place(x=width / 19.2, y=height / 2.25)

        brawlerSuperRange.place(x=width / 19.2, y=height / 5.4)
        brawlerSuperProjectile.place(x=width / 1.92, y=height / 5.4)
        brawlerSuperProjectileNumber.place(x=width / 19.2, y=height / 1.85)
        brawlerSuperDamage.place(x=width / 1.92, y=height / 1.54)
        brawlerSuperSpread.place(x=width / 19.2, y=height / 3)
        SuperLabel.place(x=width / 2, y=height / 10, anchor=tk.CENTER)

        NextButton.place(x=width / 2.25, y=height / 1.24, anchor=tk.CENTER)
        NextButton.config(command=lambda: set_brawler_skill_csv_super_2())

    def set_brawler_skill_csv_super_2():
        brawler.range = text_entry1.get() or "20"
        proj_choice = projectiles_dropdown.get()
        if proj_choice in projectiles_dict:
            brawler.chosen_projectile = projectiles_dict[proj_choice]
        elif proj_choice:
            brawler.chosen_projectile = proj_choice
        else:
            brawler.chosen_projectile = "ShotgunGirlProjectile"
        brawler.numberofprojectiles = text_entry5.get() or "1"
        brawler.damage = text_entry6.get() or "1000"
        brawler.spread = text_entry9.get() or "0"

        # Update skills.csv
        csv_manager.update_skills(csv_logic_path, brawler)

        hide_and_clear_texts()
        brawlerSuperRange.place_forget()
        brawlerSuperProjectile.place_forget()
        brawlerSuperProjectileNumber.place_forget()
        brawlerSuperDamage.place_forget()
        brawlerSuperSpread.place_forget()
        SuperLabel.place_forget()
        NextButton.place_forget()

        if chosen_option == 1:
            print("Done creating brawler in manual mode.")
            background_label.configure(image=your_folder_is_ready)
            return

        # Automatic Export: Packaging & Signing
        source_folder = os.path.join(current_path, active_apk_name)
        maker_folder = os.path.join(current_path, f"{active_apk_name}-BrawlerMaker")

        if os.path.exists(maker_folder):
            shutil.rmtree(maker_folder)

        print(f"Renaming '{source_folder}' to '{maker_folder}' ...")
        # Safe retry rename
        renamed = False
        for _ in range(10):
            try:
                os.rename(source_folder, maker_folder)
                renamed = True
                break
            except (PermissionError, OSError):
                time.sleep(0.5)
        if not renamed and os.path.exists(source_folder):
            shutil.copytree(source_folder, maker_folder)
            shutil.rmtree(source_folder)

        unsigned_apk = os.path.join(current_path, f"{active_apk_name}-BrawlerMaker.apk")
        apk_manager.repack_apk(maker_folder, unsigned_apk)

        # Output target APK name
        final_apk_name = f"{active_apk_name}-AngelFire's BrawlerMaker.apk"
        final_apk_path = os.path.join(current_path, final_apk_name)

        uber_signer_jar = my_path("uber-apk-signer.jar")
        signed, output_file = apk_manager.sign_apk(unsigned_apk, uber_signer_jar, final_apk_path)

        if signed:
            print(f"Successfully created and signed APK: {output_file}")
        else:
            print(f"Created unsigned APK: {output_file}. (Java was not detected; sign with APK Editor if needed).")

        # Cleanup intermediate unsigned file if it still exists
        if os.path.exists(unsigned_apk) and os.path.abspath(unsigned_apk) != os.path.abspath(output_file):
            try:
                os.remove(unsigned_apk)
            except OSError:
                pass

        send_message_to_webhook(brawler)
        background_label.configure(image=your_folder_is_ready)
        print("Done making brawler in automatic mode!")

    root.mainloop()


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("--test", "-t"):
        import unittest
        loader = unittest.TestLoader()
        suite = loader.discover(".", pattern="test.py")
        runner = unittest.TextTestRunner(verbosity=2)
        runner.run(suite)
    else:
        run_gui()


if __name__ == "__main__":
    main()
