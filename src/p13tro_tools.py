import json, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP = "P13TRO1234 TOOLS"
DATA = Path.home() / ".p13tro1234-tools"
MANIFEST = DATA / "mods.json"

def steam_roots():
    if sys.platform == "win32":
        roots = [Path(os.environ.get(k, "")) / "Steam" for k in ("PROGRAMFILES(X86)", "PROGRAMFILES") if os.environ.get(k)]
    elif sys.platform == "darwin":
        roots = [Path.home() / "Library/Application Support/Steam"]
    else:
        roots = [Path.home()/".steam/steam", Path.home()/".local/share/Steam", Path.home()/".var/app/com.valvesoftware.Steam/.local/share/Steam"]
    return [p for p in roots if p.is_dir()]

def steam_libraries(root):
    result = [root]
    vdf = root / "steamapps/libraryfolders.vdf"
    if vdf.exists():
        try:
            for raw in re.findall(r'"path"\s+"([^"]+)"', vdf.read_text(errors="ignore")):
                p = Path(raw.replace("\\\\", "\\"))
                if p.is_dir() and p not in result: result.append(p)
        except OSError: pass
    return result

def read_manifest():
    try: return json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, ValueError): return {}

def write_manifest(data):
    DATA.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(data, indent=2), encoding="utf-8")

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title(APP); self.geometry("850x560"); self.minsize(680,440)
        self.games = {}; self.mods = read_manifest(); self.build_ui(); self.scan_games(); self.refresh_mods(); self.refresh_lua()
    def build_ui(self):
        ttk.Label(self, text=APP, font=("TkDefaultFont", 20, "bold"), padding=12).pack(anchor="w")
        tabs = ttk.Notebook(self); tabs.pack(fill="both", expand=True, padx=10, pady=8)
        games = ttk.Frame(tabs, padding=10); mods = ttk.Frame(tabs, padding=10); lua = ttk.Frame(tabs, padding=10)
        tabs.add(games, text="Giochi Steam"); tabs.add(mods, text="Mod manager"); tabs.add(lua, text="Lua tools")
        self.game_list = tk.Listbox(games); self.game_list.pack(fill="both", expand=True)
        row = ttk.Frame(games); row.pack(fill="x", pady=8)
        ttk.Button(row, text="Rileva giochi", command=self.scan_games).pack(side="left")
        ttk.Button(row, text="Apri cartella", command=self.open_game).pack(side="left", padx=8)
        ttk.Label(mods, text="Importa ZIP nella cartella del gioco selezionato. I file esistenti non vengono sovrascritti.").pack(anchor="w")
        self.mod_list = tk.Listbox(mods); self.mod_list.pack(fill="both", expand=True, pady=8)
        row = ttk.Frame(mods); row.pack(fill="x")
        ttk.Button(row, text="Importa ZIP", command=self.install_zip).pack(side="left")
        ttk.Button(row, text="Disinstalla", command=self.uninstall_mod).pack(side="left", padx=8)
        ttk.Label(lua, text="Catalogo locale di script Lua: l'app li conserva ma non li esegue.").pack(anchor="w")
        ttk.Button(lua, text="Importa script Lua", command=self.import_lua).pack(anchor="w", pady=8)
        self.lua_list = tk.Listbox(lua); self.lua_list.pack(fill="both", expand=True)
        ttk.Label(self, text="Compatibilità dipendente dal gioco. Nessuno sblocco giochi/DLC o aggiramento DRM.", padding=8).pack(fill="x")
    def scan_games(self):
        self.games.clear(); self.game_list.delete(0, "end")
        for root in steam_roots():
            for lib in steam_libraries(root):
                apps = lib / "steamapps"
                if apps.is_dir():
                    for f in apps.glob("appmanifest_*.acf"):
                        try:
                            match = re.search(r'"name"\s+"([^"]+)"', f.read_text(errors="ignore"))
                            if match: self.games[match.group(1)] = apps / "common" / match.group(1)
                        except OSError: pass
        for name in sorted(self.games): self.game_list.insert("end", name)
        if not self.games: self.game_list.insert("end", "Nessun gioco trovato nelle librerie Steam standard.")
    def selected_game(self):
        sel = self.game_list.curselection()
        return self.games.get(self.game_list.get(sel[0])) if sel else None
    def open_path(self, path):
        if not path or not path.is_dir(): return messagebox.showwarning(APP, "Cartella non trovata.")
        try:
            if sys.platform == "win32": os.startfile(path)
            elif sys.platform == "darwin": subprocess.Popen(["open", str(path)])
            else: subprocess.Popen(["xdg-open", str(path)])
        except Exception as exc: messagebox.showerror(APP, str(exc))
    def open_game(self): self.open_path(self.selected_game())
    def refresh_mods(self):
        self.mod_list.delete(0, "end")
        for key, item in self.mods.items(): self.mod_list.insert("end", f"{item.get('game','?')} — {item.get('name',key)}")
    def install_zip(self):
        game = self.selected_game()
        if not game: return messagebox.showinfo(APP, "Seleziona un gioco Steam.")
        archive = filedialog.askopenfilename(filetypes=[("Archivio ZIP", "*.zip")])
        if not archive: return
        added = []
        try:
            with zipfile.ZipFile(archive) as z:
                entries = [i for i in z.infolist() if not i.is_dir()]
                base = game.resolve()
                for info in entries:
                    target = (game / info.filename).resolve()
                    if target != base and base not in target.parents: raise ValueError("Lo ZIP contiene un percorso non consentito.")
                conflicts = [i.filename for i in entries if (game / i.filename).exists()]
                if conflicts: raise FileExistsError("File già presenti; nessun file sovrascritto: " + ", ".join(conflicts[:3]))
                for info in entries:
                    target = game / info.filename; target.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(info) as src, target.open("xb") as dst: shutil.copyfileobj(src, dst)
                    added.append(str(target))
            key = str(len(self.mods) + 1) + "-" + Path(archive).stem
            self.mods[key] = {"name": Path(archive).stem, "game": game.name, "files": added}
            write_manifest(self.mods); self.refresh_mods()
            messagebox.showinfo(APP, f"Importati {len(added)} file. Verifica la compatibilità della mod.")
        except Exception as exc:
            for name in added:
                try: Path(name).unlink(missing_ok=True)
                except OSError: pass
            messagebox.showerror(APP, str(exc))
    def uninstall_mod(self):
        sel = self.mod_list.curselection()
        if not sel: return messagebox.showinfo(APP, "Seleziona una mod.")
        key = list(self.mods)[sel[0]]; item = self.mods[key]
        if not messagebox.askyesno(APP, "Rimuovere i file registrati per questa mod?" ): return
        for raw in item.get("files", []):
            try:
                p = Path(raw); p.unlink(missing_ok=True)
                parent = p.parent
                while parent != parent.parent and parent.exists() and not any(parent.iterdir()): parent.rmdir(); parent = parent.parent
            except OSError: pass
        del self.mods[key]; write_manifest(self.mods); self.refresh_mods()
    def refresh_lua(self):
        self.lua_list.delete(0, "end"); folder = DATA / "lua"; folder.mkdir(parents=True, exist_ok=True)
        for p in sorted(folder.glob("*.lua")): self.lua_list.insert("end", p.name)
    def import_lua(self):
        files = filedialog.askopenfilenames(filetypes=[("Script Lua", "*.lua")])
        folder = DATA / "lua"; folder.mkdir(parents=True, exist_ok=True)
        for raw in files:
            src = Path(raw); dest = folder / src.name
            if not dest.exists(): shutil.copy2(src, dest)
        self.refresh_lua()

if __name__ == "__main__": App().mainloop()
