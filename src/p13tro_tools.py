import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP = "P13TRO1234 TOOLS"
VERSION = "1.0.0.0.2"
DATA = Path.home() / ".p13tro1234-tools"
MANIFEST = DATA / "mods.json"
DISABLED = DATA / "disabled"
LUA_DIR = DATA / "lua"
BACKUPS = DATA / "backups"
COLORS = {
    "bg": "#090d25", "panel": "#121a3b", "panel2": "#1a2450",
    "text": "#f4f6ff", "muted": "#aab5dc", "cyan": "#00d9ff",
    "blue": "#287bff", "purple": "#a020f0", "pink": "#ff3bd4",
    "green": "#20e070", "orange": "#ff941f", "yellow": "#ffd51c",
    "red": "#ff4565"
}

def steam_roots():
    if sys.platform == "win32":
        roots = [Path(os.environ.get(k, "")) / "Steam"
                 for k in ("PROGRAMFILES(X86)", "PROGRAMFILES") if os.environ.get(k)]
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam")
            roots.append(Path(winreg.QueryValueEx(key, "SteamPath")[0]))
        except (OSError, ImportError):
            pass
    elif sys.platform.startswith("linux"):
        roots = [Path.home()/".steam/steam", Path.home()/".local/share/Steam",
                 Path.home()/".var/app/com.valvesoftware.Steam/.local/share/Steam"]
    else:
        roots = []
    return list(dict.fromkeys(p for p in roots if p.is_dir()))

def steam_libraries(root):
    result = [root]
    vdf = root / "steamapps/libraryfolders.vdf"
    if vdf.exists():
        try:
            for raw in re.findall(r'"path"\s+"([^"]+)"', vdf.read_text(errors="ignore")):
                p = Path(raw.replace("\\\\", "\\"))
                if p.is_dir() and p not in result:
                    result.append(p)
        except OSError:
            pass
    return result

def read_manifest():
    try:
        value = json.loads(MANIFEST.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}

def write_manifest(data):
    DATA.mkdir(parents=True, exist_ok=True)
    temp = MANIFEST.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temp.replace(MANIFEST)

def inside(path, root):
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (ValueError, OSError):
        return False

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP} — {VERSION}")
        self.geometry("1120x740")
        self.minsize(850, 580)
        self.configure(bg=COLORS["bg"])
        DATA.mkdir(parents=True, exist_ok=True)
        LUA_DIR.mkdir(parents=True, exist_ok=True)
        BACKUPS.mkdir(parents=True, exist_ok=True)
        self.games = {}
        self.mods = read_manifest()
        self.game_filter = tk.StringVar()
        self.status = tk.StringVar(value="Pronto. Seleziona un gioco per iniziare.")
        self._style()
        self._build()
        self.scan_games()
        self.refresh_mods()
        self.refresh_lua()

    def _style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TNotebook", background=COLORS["bg"], borderwidth=0)
        style.configure("TNotebook.Tab", background=COLORS["panel"], foreground=COLORS["text"],
                        padding=(14, 9), font=("TkDefaultFont", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", COLORS["purple"])],
                  foreground=[("selected", "white")])
        style.configure("Treeview", background=COLORS["panel"], fieldbackground=COLORS["panel"],
                        foreground=COLORS["text"], rowheight=27)
        style.configure("Treeview.Heading", background=COLORS["panel2"], foreground=COLORS["cyan"])
        style.configure("TEntry", fieldbackground=COLORS["panel"], foreground=COLORS["text"])
        style.configure("TCombobox", fieldbackground=COLORS["panel"], foreground=COLORS["text"])

    def _button(self, parent, text, command, color=None):
        return tk.Button(parent, text=text, command=command, bg=color or COLORS["purple"],
                         fg="white", activebackground=COLORS["cyan"], activeforeground="#071020",
                         relief="flat", bd=0, padx=12, pady=8, font=("TkDefaultFont", 9, "bold"),
                         cursor="hand2")

    def _panel(self, parent, title, accent):
        frame = tk.Frame(parent, bg=COLORS["panel"], highlightbackground=accent,
                         highlightthickness=1, padx=12, pady=10)
        tk.Label(frame, text=title, bg=COLORS["panel"], fg=accent,
                 font=("TkDefaultFont", 13, "bold")).pack(anchor="w", pady=(0, 7))
        return frame

    def _build(self):
        header = tk.Frame(self, bg=COLORS["bg"], padx=16, pady=12)
        header.pack(fill="x")
        tk.Label(header, text="🎮  P13TRO1234 TOOLS", bg=COLORS["bg"], fg=COLORS["cyan"],
                 font=("TkDefaultFont", 20, "bold")).pack(side="left")
        tk.Label(header, text=f"FUSIONE TOOLS  •  v{VERSION}", bg=COLORS["bg"],
                 fg=COLORS["pink"], font=("TkDefaultFont", 11, "bold")).pack(side="right")
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=6)
        self.home = tk.Frame(self.tabs, bg=COLORS["bg"], padx=14, pady=14)
        self.games_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=14, pady=14)
        self.mods_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=14, pady=14)
        self.lua_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=14, pady=14)
        self.fusion_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=14, pady=14)
        self.fix_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=14, pady=14)
        self.compat_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=14, pady=14)
        for frame, title in [(self.home, "Home"), (self.games_tab, "Giochi"),
                             (self.mods_tab, "Mod Manager"), (self.lua_tab, "Lua Tools"),
                             (self.fusion_tab, "Tool Fusion"), (self.fix_tab, "Fix & Utilities"),
                             (self.compat_tab, "Compatibilità")]:
            self.tabs.add(frame, text=title)
        self._build_home()
        self._build_games()
        self._build_mods()
        self._build_lua()
        self._build_fusion()
        self._build_fix()
        self._build_compat()
        footer = tk.Frame(self, bg=COLORS["panel"], padx=12, pady=7)
        footer.pack(fill="x", side="bottom")
        tk.Label(footer, textvariable=self.status, bg=COLORS["panel"], fg=COLORS["green"],
                 anchor="w").pack(fill="x")

    def _build_home(self):
        tk.Label(self.home, text="FUSIONE TOOLS", bg=COLORS["bg"], fg=COLORS["yellow"],
                 font=("TkDefaultFont", 25, "bold")).pack(anchor="w")
        tk.Label(self.home, text="Un unico centro per gestire giochi, mod, script e utilità.",
                 bg=COLORS["bg"], fg=COLORS["muted"]).pack(anchor="w", pady=(0, 15))
        grid = tk.Frame(self.home, bg=COLORS["bg"])
        grid.pack(fill="both", expand=True)
        cards = [
            ("GAME TOOLS", "Rileva giochi Steam e apri le cartelle.", COLORS["cyan"], self.games_tab),
            ("MOD MANAGER", "Importa ZIP, attiva, disattiva e rimuovi mod.", COLORS["green"], self.mods_tab),
            ("LUA TOOLS", "Conserva e organizza script Lua.", COLORS["orange"], self.lua_tab),
            ("TOOL FUSION", "Apri insieme gli strumenti selezionati.", COLORS["yellow"], self.fusion_tab),
            ("FIX & UTILITIES", "Apri Steam, cartelle e strumenti di verifica.", COLORS["pink"], self.fix_tab),
            ("COMPATIBILITÀ", "Controlla i file registrati e i conflitti.", COLORS["purple"], self.compat_tab),
        ]
        for index, (title, desc, color, target) in enumerate(cards):
            card = tk.Frame(grid, bg=COLORS["panel"], highlightbackground=color,
                            highlightthickness=2, padx=14, pady=13)
            card.grid(row=index // 3, column=index % 3, sticky="nsew", padx=6, pady=6)
            tk.Label(card, text=title, bg=COLORS["panel"], fg=color,
                     font=("TkDefaultFont", 13, "bold")).pack(anchor="w")
            tk.Label(card, text=desc, bg=COLORS["panel"], fg=COLORS["text"],
                     wraplength=220, justify="left").pack(anchor="w", pady=9)
            self._button(card, "APRI", lambda t=target: self.tabs.select(t), color).pack(anchor="w")
        for col in range(3):
            grid.columnconfigure(col, weight=1)
        for row in range(2):
            grid.rowconfigure(row, weight=1)

    def _build_games(self):
        tk.Label(self.games_tab, text="GIOCHI STEAM", bg=COLORS["bg"], fg=COLORS["cyan"],
                 font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        bar = tk.Frame(self.games_tab, bg=COLORS["bg"])
        bar.pack(fill="x", pady=8)
        tk.Label(bar, text="Cerca:", bg=COLORS["bg"], fg=COLORS["text"]).pack(side="left")
        entry = tk.Entry(bar, textvariable=self.game_filter, bg=COLORS["panel"], fg="white",
                         insertbackground="white", relief="flat")
        entry.pack(side="left", fill="x", expand=True, padx=8)
        entry.bind("<KeyRelease>", lambda _e: self.render_games())
        self._button(bar, "RILEVA", self.scan_games, COLORS["blue"]).pack(side="left")
        self.game_list = tk.Listbox(self.games_tab, bg=COLORS["panel"], fg=COLORS["text"],
                                    selectbackground=COLORS["purple"], relief="flat",
                                    font=("TkDefaultFont", 11))
        self.game_list.pack(fill="both", expand=True, pady=5)
        actions = tk.Frame(self.games_tab, bg=COLORS["bg"])
        actions.pack(fill="x", pady=6)
        self._button(actions, "APRI CARTELLA GIOCO", self.open_game, COLORS["cyan"]).pack(side="left")
        self._button(actions, "APRI STEAM", self.open_steam, COLORS["blue"]).pack(side="left", padx=8)

    def _build_mods(self):
        tk.Label(self.mods_tab, text="MOD MANAGER", bg=COLORS["bg"], fg=COLORS["green"],
                 font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        tk.Label(self.mods_tab, text="Le mod vengono installate solo nei giochi selezionati. I file già esistenti non vengono sovrascritti.",
                 bg=COLORS["bg"], fg=COLORS["muted"], wraplength=900).pack(anchor="w", pady=5)
        self.mod_list = tk.Listbox(self.mods_tab, bg=COLORS["panel"], fg=COLORS["text"],
                                   selectbackground=COLORS["purple"], relief="flat",
                                   font=("TkDefaultFont", 10))
        self.mod_list.pack(fill="both", expand=True, pady=8)
        row = tk.Frame(self.mods_tab, bg=COLORS["bg"])
        row.pack(fill="x")
        self._button(row, "IMPORTA ZIP", self.install_zip, COLORS["green"]).pack(side="left")
        self._button(row, "ACCENDI / SPEGNI", self.toggle_mod, COLORS["blue"]).pack(side="left", padx=7)
        self._button(row, "BACKUP ZIP", self.backup_mod, COLORS["orange"]).pack(side="left")
        self._button(row, "DISINSTALLA", self.uninstall_mod, COLORS["red"]).pack(side="left", padx=7)

    def _build_lua(self):
        tk.Label(self.lua_tab, text="LUA TOOLS", bg=COLORS["bg"], fg=COLORS["orange"],
                 font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        tk.Label(self.lua_tab, text="Catalogo locale: gli script vengono archiviati, non eseguiti dall'app.",
                 bg=COLORS["bg"], fg=COLORS["muted"]).pack(anchor="w", pady=5)
        self.lua_list = tk.Listbox(self.lua_tab, bg=COLORS["panel"], fg=COLORS["text"],
                                   selectbackground=COLORS["purple"], relief="flat")
        self.lua_list.pack(fill="both", expand=True, pady=8)
        row = tk.Frame(self.lua_tab, bg=COLORS["bg"]); row.pack(fill="x")
        self._button(row, "IMPORTA SCRIPT LUA", self.import_lua, COLORS["orange"]).pack(side="left")
        self._button(row, "APRI CARTELLA LUA", lambda: self.open_path(LUA_DIR), COLORS["blue"]).pack(side="left", padx=8)

    def _build_fusion(self):
        tk.Label(self.fusion_tab, text="TOOL FUSION", bg=COLORS["bg"], fg=COLORS["yellow"],
                 font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        tk.Label(self.fusion_tab, text="Seleziona più strumenti e aprili in sequenza: non combina né modifica software di terze parti.",
                 bg=COLORS["bg"], fg=COLORS["muted"], wraplength=900).pack(anchor="w", pady=6)
        self.fusion_vars = {}
        choices = [("Steam", self.open_steam), ("Cartella dati P13TRO", lambda: self.open_path(DATA)),
                   ("Catalogo Lua", lambda: self.open_path(LUA_DIR)),
                   ("Backup", lambda: self.open_path(BACKUPS)), ("Giochi Steam", lambda: self.tabs.select(self.games_tab)),
                   ("Mod Manager", lambda: self.tabs.select(self.mods_tab))]
        for label, callback in choices:
            var = tk.BooleanVar(value=True)
            self.fusion_vars[label] = (var, callback)
            tk.Checkbutton(self.fusion_tab, text=label, variable=var, bg=COLORS["bg"],
                           fg=COLORS["text"], selectcolor=COLORS["panel"],
                           activebackground=COLORS["bg"], activeforeground=COLORS["cyan"]).pack(anchor="w", pady=4)
        self._button(self.fusion_tab, "AVVIA FUSIONE SELEZIONATA", self.run_fusion, COLORS["yellow"]).pack(anchor="w", pady=12)

    def _build_fix(self):
        tk.Label(self.fix_tab, text="FIX & UTILITIES", bg=COLORS["bg"], fg=COLORS["pink"],
                 font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        tk.Label(self.fix_tab, text="Scorciatoie sicure per la manutenzione. La verifica dei file di gioco viene eseguita da Steam.",
                 bg=COLORS["bg"], fg=COLORS["muted"], wraplength=900).pack(anchor="w", pady=8)
        self._button(self.fix_tab, "APRI STEAM", self.open_steam, COLORS["blue"]).pack(anchor="w", pady=5)
        self._button(self.fix_tab, "APRI CARTELLA DATI APP", lambda: self.open_path(DATA), COLORS["purple"]).pack(anchor="w", pady=5)
        self._button(self.fix_tab, "APRI CARTELLA BACKUP", lambda: self.open_path(BACKUPS), COLORS["orange"]).pack(anchor="w", pady=5)
        self._button(self.fix_tab, "COME VERIFICARE I FILE SU STEAM", self.steam_verify_help, COLORS["green"]).pack(anchor="w", pady=5)

    def _build_compat(self):
        tk.Label(self.compat_tab, text="CONTROLLO COMPATIBILITÀ", bg=COLORS["bg"],
                 fg=COLORS["purple"], font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        self.compat_text = tk.Text(self.compat_tab, bg=COLORS["panel"], fg=COLORS["text"],
                                   insertbackground="white", relief="flat", wrap="word")
        self.compat_text.pack(fill="both", expand=True, pady=8)
        self._button(self.compat_tab, "ANALIZZA MOD REGISTRATE", self.check_compat, COLORS["purple"]).pack(anchor="w")

    def scan_games(self):
        self.games.clear()
        for root in steam_roots():
            for lib in steam_libraries(root):
                apps = lib / "steamapps"
                if apps.is_dir():
                    for f in apps.glob("appmanifest_*.acf"):
                        try:
                            raw = f.read_text(errors="ignore")
                            match = re.search(r'"name"\s+"([^"]+)"', raw)
                            if match:
                                self.games[match.group(1)] = apps / "common" / match.group(1)
                        except OSError:
                            pass
        self.render_games()
        self.status.set(f"Rilevati {len(self.games)} giochi Steam.")

    def render_games(self):
        self.game_list.delete(0, "end")
        query = self.game_filter.get().casefold()
        for name in sorted(self.games):
            if query in name.casefold():
                self.game_list.insert("end", name)
        if not self.games:
            self.game_list.insert("end", "Nessun gioco trovato nelle librerie Steam standard.")

    def selected_game(self):
        sel = self.game_list.curselection()
        if not sel:
            return None
        name = self.game_list.get(sel[0])
        return self.games.get(name)

    def open_path(self, path):
        path = Path(path)
        if not path.is_dir():
            messagebox.showwarning(APP, f"Cartella non trovata: {path}")
            return
        try:
            if sys.platform == "win32":
                os.startfile(str(path))
            elif sys.platform.startswith("linux"):
                subprocess.Popen(["xdg-open", str(path)])
        except Exception as exc:
            messagebox.showerror(APP, str(exc))

    def open_game(self):
        game = self.selected_game()
        if game:
            self.open_path(game)
        else:
            messagebox.showinfo(APP, "Seleziona un gioco dall'elenco.")

    def open_steam(self):
        try:
            if sys.platform == "win32":
                os.startfile("steam://open/main")
            else:
                subprocess.Popen(["xdg-open", "steam://open/main"])
        except Exception as exc:
            messagebox.showerror(APP, f"Impossibile aprire Steam: {exc}")

    def refresh_mods(self):
        self.mod_list.delete(0, "end")
        for key, item in self.mods.items():
            state = "ATTIVA" if item.get("enabled", True) else "SPENTA"
            self.mod_list.insert("end", f"[{state}] {item.get('game', '?')} — {item.get('name', key)}")

    def selected_mod(self):
        sel = self.mod_list.curselection()
        if not sel:
            return None, None
        key = list(self.mods)[sel[0]]
        return key, self.mods[key]

    def install_zip(self):
        game = self.selected_game()
        if not game or not game.is_dir():
            return messagebox.showinfo(APP, "Seleziona un gioco Steam installato.")
        archive = filedialog.askopenfilename(filetypes=[("Archivio ZIP", "*.zip")])
        if not archive:
            return
        added = []
        try:
            with zipfile.ZipFile(archive) as z:
                entries = [i for i in z.infolist() if not i.is_dir()]
                base = game.resolve()
                for info in entries:
                    target = (game / info.filename).resolve()
                    if target == base or not inside(target, base):
                        raise ValueError("Lo ZIP contiene un percorso non consentito.")
                conflicts = [i.filename for i in entries if (game / i.filename).exists()]
                if conflicts:
                    raise FileExistsError("File già presenti; nessun file sovrascritto: " + ", ".join(conflicts[:4]))
                for info in entries:
                    target = game / info.filename
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(info) as src, target.open("xb") as dst:
                        shutil.copyfileobj(src, dst)
                    added.append(str(target))
            key = re.sub(r"[^a-zA-Z0-9_-]", "_", Path(archive).stem) + f"-{len(self.mods)+1}"
            self.mods[key] = {"name": Path(archive).stem, "game": game.name,
                              "game_path": str(game.resolve()), "files": added, "enabled": True}
            write_manifest(self.mods)
            self.refresh_mods()
            self.status.set(f"Mod installata: {Path(archive).name}")
            messagebox.showinfo(APP, f"Importati {len(added)} file. La compatibilità dipende dal gioco.")
        except Exception as exc:
            for name in added:
                try:
                    Path(name).unlink(missing_ok=True)
                except OSError:
                    pass
            messagebox.showerror(APP, str(exc))

    def toggle_mod(self):
        key, item = self.selected_mod()
        if not item:
            return messagebox.showinfo(APP, "Seleziona una mod.")
        game = Path(item.get("game_path", ""))
        if not game.is_dir():
            return messagebox.showerror(APP, "Cartella del gioco non trovata. Rileva nuovamente i giochi.")
        stash = DISABLED / key
        try:
            if item.get("enabled", True):
                moved = []
                for raw in item.get("files", []):
                    source = Path(raw)
                    if not inside(source, game) or not source.exists():
                        continue
                    relative = source.resolve().relative_to(game.resolve())
                    target = stash / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if target.exists():
                        raise FileExistsError(f"File già presente nell'archivio disattivato: {relative}")
                    shutil.move(str(source), str(target))
                    moved.append((source, target))
                item["enabled"] = False
            else:
                moved = []
                for raw in item.get("files", []):
                    original = Path(raw)
                    if not inside(original, game):
                        raise ValueError("Percorso registrato non valido.")
                    relative = original.resolve().relative_to(game.resolve())
                    stored = stash / relative
                    if stored.exists():
                        if original.exists():
                            raise FileExistsError(f"Impossibile riattivare: il file esiste già ({relative}).")
                        original.parent.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(stored), str(original))
                        moved.append((stored, original))
                item["enabled"] = True
            write_manifest(self.mods)
            self.refresh_mods()
            self.status.set("Mod " + ("disattivata." if not item["enabled"] else "riattivata."))
        except Exception as exc:
            messagebox.showerror(APP, f"Operazione interrotta: {exc}")

    def backup_mod(self):
        key, item = self.selected_mod()
        if not item:
            return messagebox.showinfo(APP, "Seleziona una mod.")
        dest = filedialog.asksaveasfilename(initialdir=BACKUPS, initialfile=f"{item.get('name','mod')}-backup.zip",
                                            defaultextension=".zip", filetypes=[("Archivio ZIP", "*.zip")])
        if not dest:
            return
        game = Path(item.get("game_path", ""))
        stash = DISABLED / key
        try:
            with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
                count = 0
                for raw in item.get("files", []):
                    original = Path(raw)
                    if item.get("enabled", True) and original.is_file():
                        z.write(original, original.name); count += 1
                    else:
                        relative = original.resolve().relative_to(game.resolve())
                        stored = stash / relative
                        if stored.is_file():
                            z.write(stored, original.name); count += 1
            if count == 0:
                raise FileNotFoundError("Non ci sono file della mod da salvare.")
            self.status.set(f"Backup creato: {dest}")
            messagebox.showinfo(APP, f"Backup ZIP creato con {count} file.")
        except Exception as exc:
            messagebox.showerror(APP, str(exc))

    def uninstall_mod(self):
        key, item = self.selected_mod()
        if not item:
            return messagebox.showinfo(APP, "Seleziona una mod.")
        if not messagebox.askyesno(APP, "Rimuovere i file registrati per questa mod?"):
            return
        game = Path(item.get("game_path", ""))
        stash = DISABLED / key
        for raw in item.get("files", []):
            original = Path(raw)
            try:
                if item.get("enabled", True) and inside(original, game):
                    original.unlink(missing_ok=True)
                if inside(original, game):
                    relative = original.resolve().relative_to(game.resolve())
                    (stash / relative).unlink(missing_ok=True)
                parent = original.parent
                while inside(parent, game) and parent != game and parent.exists() and not any(parent.iterdir()):
                    parent.rmdir()
                    parent = parent.parent
            except OSError:
                pass
        shutil.rmtree(stash, ignore_errors=True)
        del self.mods[key]
        write_manifest(self.mods)
        self.refresh_mods()
        self.status.set("Mod disinstallata. Nessun file originale sovrascritto dall'app.")

    def refresh_lua(self):
        self.lua_list.delete(0, "end")
        LUA_DIR.mkdir(parents=True, exist_ok=True)
        for p in sorted(LUA_DIR.glob("*.lua")):
            self.lua_list.insert("end", p.name)

    def import_lua(self):
        files = filedialog.askopenfilenames(filetypes=[("Script Lua", "*.lua")])
        for raw in files:
            src = Path(raw)
            dest = LUA_DIR / src.name
            if not dest.exists():
                shutil.copy2(src, dest)
        self.refresh_lua()
        self.status.set("Catalogo Lua aggiornato. Gli script non vengono eseguiti.")

    def run_fusion(self):
        selected = [callback for var, callback in self.fusion_vars.values() if var.get()]
        if not selected:
            return messagebox.showinfo(APP, "Seleziona almeno uno strumento.")
        for callback in selected:
            try:
                callback()
            except Exception as exc:
                messagebox.showwarning(APP, str(exc))
        self.status.set(f"Avviati {len(selected)} strumenti selezionati.")

    def steam_verify_help(self):
        messagebox.showinfo("Verifica file Steam",
            "In Steam: Libreria → clic destro sul gioco → Proprietà → File installati → Verifica integrità dei file. "
            "La verifica viene eseguita da Steam, non da questa app.")

    def check_compat(self):
        self.compat_text.delete("1.0", "end")
        if not self.mods:
            self.compat_text.insert("end", "Nessuna mod registrata.\n")
        for key, item in self.mods.items():
            game = Path(item.get("game_path", ""))
            missing = []
            for raw in item.get("files", []):
                original = Path(raw)
                relative = original.resolve().relative_to(game.resolve()) if game.exists() and inside(original, game) else None
                active_path = original if item.get("enabled", True) else (DISABLED / key / relative if relative else original)
                if not active_path.exists():
                    missing.append(original.name)
            state = "ATTIVA" if item.get("enabled", True) else "DISATTIVATA"
            result = "File registrati presenti" if not missing else "File mancanti: " + ", ".join(missing[:5])
            self.compat_text.insert("end", f"{item.get('name', key)} — {item.get('game', '?')}\n  Stato: {state}\n  {result}\n\n")
        self.compat_text.insert("end", "Nota: il controllo verifica i file, non può garantire che una mod funzioni nel gioco.\n")
        self.status.set("Controllo compatibilità completato.")

if __name__ == "__main__":
    App().mainloop()
