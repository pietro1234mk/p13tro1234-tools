import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import webbrowser
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    TkBase = TkinterDnD.Tk
except ImportError:
    DND_FILES = None
    TkBase = tk.Tk

APP = "P13TRO1234 TOOLS"
VERSION = "1.0.0.0.7"
DATA = Path.home() / ".p13tro1234-tools"
MANIFEST = DATA / "mods.json"
GAME_LIBRARY = DATA / "games.json"
DISABLED = DATA / "disabled"
LUA_DIR = DATA / "lua"
BACKUPS = DATA / "backups"
SETTINGS_FILE = DATA / "settings.json"
COLORS = {
    "bg": "#10151d", "panel": "#171f2a", "panel2": "#202b39",
    "text": "#edf2f8", "muted": "#9aa9bb", "cyan": "#70b8ff",
    "blue": "#367bd6", "purple": "#547fb5", "pink": "#7f9ec5",
    "green": "#55bd8a", "orange": "#d29b58", "yellow": "#dfc46d",
    "red": "#d96f79"
}


LANGUAGES = ["Italiano", "English", "Español", "Français", "Deutsch",
             "Português", "Polski", "Русский", "日本語", "中文"]

TRANSLATIONS = {
    "English": {
        "Centro di controllo per giochi, mod, script Lua e utilità.": "Control center for games, mods, Lua scripts and utilities.",
        "ACCESSO RAPIDO": "QUICK ACCESS", "LIBRERIA GIOCHI": "GAME LIBRARY", "Nome / AppID:": "Name / AppID:",
        "RISULTATI": "RESULTS", "SCHEDA GIOCO": "GAME DETAILS", "MOD MANAGER": "MOD MANAGER",
        "LIBRERIA LUA LOCALE": "LOCAL LUA LIBRARY", "TOOL FUSION": "TOOL FUSION",
        "FIX & UTILITIES": "FIX & UTILITIES", "CONTROLLO COMPATIBILITÀ": "COMPATIBILITY CHECK",
        "AGGIORNA DIAGNOSTICA": "REFRESH DIAGNOSTICS", "APRI": "OPEN", "RILEVA STEAM": "DETECT STEAM",
        "AGGIUNGI CON APPID": "ADD BY APPID", "AGGIUNGI CARTELLA": "ADD FOLDER",
        "IMPORTA CARTELLA MOD / LUA": "IMPORT MOD / LUA FOLDER", "APRI CARTELLA GIOCO": "OPEN GAME FOLDER",
        "APRI STEAM": "OPEN STEAM", "CERCA NELLO STORE": "SEARCH STORE", "APRI PAGINA STEAM": "OPEN STEAM PAGE",
        "COLLEGA CARTELLA INSTALLATA": "LINK INSTALLED FOLDER", "APRI LIBRERIA LOCALE": "OPEN LOCAL LIBRARY",
        "IMPORTA ZIP": "IMPORT ZIP", "ACCENDI / SPEGNI": "ENABLE / DISABLE", "BACKUP ZIP": "BACKUP ZIP",
        "DISINSTALLA": "UNINSTALL", "CERCA LUA ONLINE": "SEARCH LUA ONLINE",
        "SCARICA SCRIPT SELEZIONATI": "DOWNLOAD SELECTED SCRIPTS", "IMPORTA SCRIPT LUA": "IMPORT LUA SCRIPT",
        "IMPORTA CARTELLA LUA": "IMPORT LUA FOLDER", "APRI CARTELLA LUA": "OPEN LUA FOLDER",
        "AVVIA FUSIONE SELEZIONATA": "RUN SELECTED TOOLS", "ESEGUI SOLO I FIX SELEZIONATI": "RUN SELECTED FIXES",
        "INSTALLA FIX DA ZIP NEL GIOCO SELEZIONATO": "INSTALL FIX ZIP TO SELECTED GAME",
        "INSTALLA FIX DA CARTELLA NEL GIOCO SELEZIONATO": "INSTALL FIX FOLDER TO SELECTED GAME",
        "ANALIZZA MOD REGISTRATE": "CHECK REGISTERED MODS", "Home": "Home", "Libreria": "Library",
        "Game Store": "Game Store", "Mod Manager": "Mod Manager", "Lua Tools": "Lua Tools",
        "Tool Fusion": "Tool Fusion", "Fix & Utilities": "Fix & Utilities", "Compatibilità": "Compatibility",
        "Impostazioni": "Settings", "PERSONALIZZA APP": "CUSTOMIZE APP", "LINGUA INTERFACCIA": "INTERFACE LANGUAGE",
        "SFONDO PERSONALIZZATO": "CUSTOM BACKGROUND", "SCEGLI IMMAGINE…": "CHOOSE IMAGE…",
        "RIMUOVI SFONDO": "REMOVE BACKGROUND",
        "Le modifiche vengono salvate sul computer e applicate al riavvio.": "Changes are saved on this computer and applied after restart."
    },
    "Español": {
        "ACCESSO RAPIDO": "ACCESO RÁPIDO", "LIBRERIA GIOCHI": "BIBLIOTECA DE JUEGOS", "Nome / AppID:": "Nombre / AppID:",
        "RISULTATI": "RESULTADOS", "SCHEDA GIOCO": "DETALLES DEL JUEGO", "MOD MANAGER": "GESTOR DE MODS",
        "LIBRERIA LUA LOCALE": "BIBLIOTECA LUA LOCAL", "TOOL FUSION": "FUSIÓN DE HERRAMIENTAS",
        "FIX & UTILITIES": "REPARACIONES Y UTILIDADES", "CONTROLLO COMPATIBILITÀ": "COMPROBAR COMPATIBILIDAD",
        "AGGIORNA DIAGNOSTICA": "ACTUALIZAR DIAGNÓSTICO", "APRI": "ABRIR", "RILEVA STEAM": "DETECTAR STEAM",
        "AGGIUNGI CON APPID": "AÑADIR POR APPID", "AGGIUNGI CARTELLA": "AÑADIR CARPETA",
        "IMPORTA CARTELLA MOD / LUA": "IMPORTAR CARPETA MOD / LUA", "APRI CARTELLA GIOCO": "ABRIR CARPETA DEL JUEGO",
        "APRI STEAM": "ABRIR STEAM", "CERCA NELLO STORE": "BUSCAR EN LA TIENDA",
        "APRI PAGINA STEAM": "ABRIR PÁGINA DE STEAM", "COLLEGA CARTELLA INSTALLATA": "VINCULAR CARPETA INSTALADA",
        "APRI LIBRERIA LOCALE": "ABRIR BIBLIOTECA LOCAL", "IMPORTA ZIP": "IMPORTAR ZIP",
        "ACCENDI / SPEGNI": "ACTIVAR / DESACTIVAR", "BACKUP ZIP": "COPIA ZIP", "DISINSTALLA": "DESINSTALAR",
        "CERCA LUA ONLINE": "BUSCAR LUA ONLINE", "SCARICA SCRIPT SELEZIONATI": "DESCARGAR SCRIPTS SELECCIONADOS",
        "IMPORTA SCRIPT LUA": "IMPORTAR SCRIPT LUA", "IMPORTA CARTELLA LUA": "IMPORTAR CARPETA LUA",
        "APRI CARTELLA LUA": "ABRIR CARPETA LUA", "AVVIA FUSIONE SELEZIONATA": "INICIAR HERRAMIENTAS SELECCIONADAS",
        "ESEGUI SOLO I FIX SELEZIONATI": "EJECUTAR REPARACIONES SELECCIONADAS",
        "ANALIZZA MOD REGISTRATE": "ANALIZAR MODS REGISTRADOS", "Home": "Inicio", "Libreria": "Biblioteca",
        "Game Store": "Tienda de juegos", "Mod Manager": "Gestor de mods", "Lua Tools": "Lua Tools",
        "Tool Fusion": "Fusión", "Fix & Utilities": "Reparaciones", "Compatibilità": "Compatibilidad",
        "Impostazioni": "Ajustes", "PERSONALIZZA APP": "PERSONALIZAR APLICACIÓN",
        "LINGUA INTERFACCIA": "IDIOMA DE LA INTERFAZ", "SFONDO PERSONALIZZATO": "FONDO PERSONALIZADO",
        "SCEGLI IMMAGINE…": "ELEGIR IMAGEN…", "RIMUOVI SFONDO": "QUITAR FONDO"
    },
    "Français": {
        "ACCESSO RAPIDO": "ACCÈS RAPIDE", "LIBRERIA GIOCHI": "BIBLIOTHÈQUE DE JEUX", "Nome / AppID:": "Nom / AppID :",
        "RISULTATI": "RÉSULTATS", "SCHEDA GIOCO": "DÉTAILS DU JEU", "MOD MANAGER": "GESTIONNAIRE DE MODS",
        "LIBRERIA LUA LOCALE": "BIBLIOTHÈQUE LUA LOCALE", "TOOL FUSION": "FUSION D’OUTILS",
        "FIX & UTILITIES": "CORRECTIFS ET UTILITAIRES", "CONTROLLO COMPATIBILITÀ": "VÉRIFICATION DE COMPATIBILITÉ",
        "AGGIORNA DIAGNOSTICA": "ACTUALISER LE DIAGNOSTIC", "APRI": "OUVRIR", "RILEVA STEAM": "DÉTECTER STEAM",
        "AGGIUNGI CON APPID": "AJOUTER PAR APPID", "AGGIUNGI CARTELLA": "AJOUTER UN DOSSIER",
        "IMPORTA CARTELLA MOD / LUA": "IMPORTER UN DOSSIER MOD / LUA", "APRI CARTELLA GIOCO": "OUVRIR LE DOSSIER DU JEU",
        "APRI STEAM": "OUVRIR STEAM", "CERCA NELLO STORE": "RECHERCHER DANS LA BOUTIQUE",
        "APRI PAGINA STEAM": "OUVRIR LA PAGE STEAM", "COLLEGA CARTELLA INSTALLATA": "LIER LE DOSSIER INSTALLÉ",
        "APRI LIBRERIA LOCALE": "OUVRIR LA BIBLIOTHÈQUE LOCALE", "IMPORTA ZIP": "IMPORTER ZIP",
        "ACCENDI / SPEGNI": "ACTIVER / DÉSACTIVER", "BACKUP ZIP": "SAUVEGARDE ZIP", "DISINSTALLA": "DÉSINSTALLER",
        "CERCA LUA ONLINE": "RECHERCHER LUA EN LIGNE", "SCARICA SCRIPT SELEZIONATI": "TÉLÉCHARGER LES SCRIPTS SÉLECTIONNÉS",
        "IMPORTA SCRIPT LUA": "IMPORTER UN SCRIPT LUA", "IMPORTA CARTELLA LUA": "IMPORTER UN DOSSIER LUA",
        "APRI CARTELLA LUA": "OUVRIR LE DOSSIER LUA", "AVVIA FUSIONE SELEZIONATA": "LANCER LES OUTILS SÉLECTIONNÉS",
        "ESEGUI SOLO I FIX SELEZIONATI": "EXÉCUTER LES CORRECTIFS SÉLECTIONNÉS",
        "ANALIZZA MOD REGISTRATE": "ANALYSER LES MODS ENREGISTRÉS",
        "Home": "Accueil", "Libreria": "Bibliothèque", "Game Store": "Boutique de jeux",
        "Mod Manager": "Gestionnaire de mods", "Lua Tools": "Lua Tools", "Tool Fusion": "Fusion",
        "Fix & Utilities": "Correctifs", "Compatibilità": "Compatibilité", "Impostazioni": "Paramètres",
        "PERSONALIZZA APP": "PERSONNALISER L’APPLICATION", "LINGUA INTERFACCIA": "LANGUE DE L’INTERFACE",
        "SFONDO PERSONALIZZATO": "ARRIÈRE-PLAN PERSONNALISÉ", "SCEGLI IMMAGINE…": "CHOISIR UNE IMAGE…",
        "RIMUOVI SFONDO": "SUPPRIMER L’ARRIÈRE-PLAN"
    },
    "Deutsch": {
        "ACCESSO RAPIDO": "SCHNELLZUGRIFF", "LIBRERIA GIOCHI": "SPIELEBIBLIOTHEK", "Nome / AppID:": "Name / AppID:",
        "RISULTATI": "ERGEBNISSE", "SCHEDA GIOCO": "SPIELEDETAILS", "MOD MANAGER": "MOD-VERWALTUNG",
        "LIBRERIA LUA LOCALE": "LOKALE LUA-BIBLIOTHEK", "TOOL FUSION": "TOOL-FUSION",
        "FIX & UTILITIES": "FIXES & WERKZEUGE", "CONTROLLO COMPATIBILITÀ": "KOMPATIBILITÄTSPRÜFUNG",
        "AGGIORNA DIAGNOSTICA": "DIAGNOSE AKTUALISIEREN", "APRI": "ÖFFNEN", "RILEVA STEAM": "STEAM ERKENNEN",
        "AGGIUNGI CON APPID": "ÜBER APPID HINZUFÜGEN", "AGGIUNGI CARTELLA": "ORDNER HINZUFÜGEN",
        "IMPORTA CARTELLA MOD / LUA": "MOD-/LUA-ORDNER IMPORTIEREN", "APRI CARTELLA GIOCO": "SPIELEORDNER ÖFFNEN",
        "APRI STEAM": "STEAM ÖFFNEN", "CERCA NELLO STORE": "IM STORE SUCHEN", "APRI PAGINA STEAM": "STEAM-SEITE ÖFFNEN",
        "COLLEGA CARTELLA INSTALLATA": "INSTALLIERTEN ORDNER VERKNÜPFEN",
        "APRI LIBRERIA LOCALE": "LOKALE BIBLIOTHEK ÖFFNEN", "IMPORTA ZIP": "ZIP IMPORTIEREN",
        "ACCENDI / SPEGNI": "AKTIVIEREN / DEAKTIVIEREN", "BACKUP ZIP": "ZIP-SICHERUNG", "DISINSTALLA": "DEINSTALLIEREN",
        "CERCA LUA ONLINE": "LUA ONLINE SUCHEN", "SCARICA SCRIPT SELEZIONATI": "AUSGEWÄHLTE SKRIPTE HERUNTERLADEN",
        "IMPORTA SCRIPT LUA": "LUA-SKRIPT IMPORTIEREN", "IMPORTA CARTELLA LUA": "LUA-ORDNER IMPORTIEREN",
        "APRI CARTELLA LUA": "LUA-ORDNER ÖFFNEN", "AVVIA FUSIONE SELEZIONATA": "AUSGEWÄHLTE TOOLS STARTEN",
        "ESEGUI SOLO I FIX SELEZIONATI": "NUR AUSGEWÄHLTE FIXES AUSFÜHREN",
        "ANALIZZA MOD REGISTRATE": "REGISTRIERTE MODS PRÜFEN", "Home": "Start",
        "Libreria": "Bibliothek", "Game Store": "Spiele-Store", "Mod Manager": "Mod-Verwaltung",
        "Lua Tools": "Lua Tools", "Tool Fusion": "Tool-Fusion", "Fix & Utilities": "Fixes",
        "Compatibilità": "Kompatibilität", "Impostazioni": "Einstellungen", "PERSONALIZZA APP": "APP ANPASSEN",
        "LINGUA INTERFACCIA": "SPRACHE DER OBERFLÄCHE", "SFONDO PERSONALIZZATO": "EIGENER HINTERGRUND",
        "SCEGLI IMMAGINE…": "BILD AUSWÄHLEN…", "RIMUOVI SFONDO": "HINTERGRUND ENTFERNEN"
    },
    "Português": {
        "ACCESSO RAPIDO": "ACESSO RÁPIDO", "LIBRERIA GIOCHI": "BIBLIOTECA DE JOGOS", "Nome / AppID:": "Nome / AppID:",
        "RISULTATI": "RESULTADOS", "SCHEDA GIOCO": "DETALHES DO JOGO", "MOD MANAGER": "GESTOR DE MODS",
        "LIBRERIA LUA LOCALE": "BIBLIOTECA LUA LOCAL", "TOOL FUSION": "FUSÃO DE FERRAMENTAS",
        "FIX & UTILITIES": "CORREÇÕES E UTILITÁRIOS", "CONTROLLO COMPATIBILITÀ": "VERIFICAR COMPATIBILIDADE",
        "AGGIORNA DIAGNOSTICA": "ATUALIZAR DIAGNÓSTICO", "APRI": "ABRIR", "RILEVA STEAM": "DETETAR STEAM",
        "AGGIUNGI CON APPID": "ADICIONAR POR APPID", "AGGIUNGI CARTELLA": "ADICIONAR PASTA",
        "IMPORTA CARTELLA MOD / LUA": "IMPORTAR PASTA MOD / LUA", "APRI CARTELLA GIOCO": "ABRIR PASTA DO JOGO",
        "APRI STEAM": "ABRIR STEAM", "CERCA NELLO STORE": "PESQUISAR NA LOJA", "APRI PAGINA STEAM": "ABRIR PÁGINA STEAM",
        "COLLEGA CARTELLA INSTALLATA": "LIGAR PASTA INSTALADA", "APRI LIBRERIA LOCALE": "ABRIR BIBLIOTECA LOCAL",
        "IMPORTA ZIP": "IMPORTAR ZIP", "ACCENDI / SPEGNI": "ATIVAR / DESATIVAR", "BACKUP ZIP": "CÓPIA ZIP",
        "DISINSTALLA": "DESINSTALAR", "CERCA LUA ONLINE": "PESQUISAR LUA ONLINE",
        "SCARICA SCRIPT SELEZIONATI": "TRANSFERIR SCRIPTS SELECIONADOS", "IMPORTA SCRIPT LUA": "IMPORTAR SCRIPT LUA",
        "IMPORTA CARTELLA LUA": "IMPORTAR PASTA LUA", "APRI CARTELLA LUA": "ABRIR PASTA LUA",
        "AVVIA FUSIONE SELEZIONATA": "INICIAR FERRAMENTAS SELECIONADAS",
        "ESEGUI SOLO I FIX SELEZIONATI": "EXECUTAR APENAS AS CORREÇÕES SELECIONADAS",
        "ANALIZZA MOD REGISTRATE": "ANALISAR MODS REGISTADOS", "Home": "Início", "Libreria": "Biblioteca",
        "Game Store": "Loja de jogos", "Mod Manager": "Gestor de mods", "Lua Tools": "Lua Tools",
        "Tool Fusion": "Fusão", "Fix & Utilities": "Correções", "Compatibilità": "Compatibilidade",
        "Impostazioni": "Definições", "PERSONALIZZA APP": "PERSONALIZAR A APLICAÇÃO",
        "LINGUA INTERFACCIA": "IDIOMA DA INTERFACE", "SFONDO PERSONALIZZATO": "FUNDO PERSONALIZADO",
        "SCEGLI IMMAGINE…": "ESCOLHER IMAGEM…", "RIMUOVI SFONDO": "REMOVER FUNDO"
    },
    "Polski": {
        "ACCESSO RAPIDO": "SZYBKI DOSTĘP", "LIBRERIA GIOCHI": "BIBLIOTEKA GIER", "Nome / AppID:": "Nazwa / AppID:",
        "RISULTATI": "WYNIKI", "SCHEDA GIOCO": "SZCZEGÓŁY GRY", "MOD MANAGER": "MENEDŻER MODÓW",
        "LIBRERIA LUA LOCALE": "LOKALNA BIBLIOTEKA LUA", "TOOL FUSION": "ŁĄCZENIE NARZĘDZI",
        "FIX & UTILITIES": "NAPRAWY I NARZĘDZIA", "CONTROLLO COMPATIBILITÀ": "SPRAWDŹ ZGODNOŚĆ",
        "AGGIORNA DIAGNOSTICA": "ODŚWIEŻ DIAGNOSTYKĘ", "APRI": "OTWÓRZ", "RILEVA STEAM": "WYKRYJ STEAM",
        "AGGIUNGI CON APPID": "DODAJ PRZEZ APPID", "AGGIUNGI CARTELLA": "DODAJ FOLDER",
        "IMPORTA CARTELLA MOD / LUA": "IMPORTUJ FOLDER MOD / LUA", "APRI CARTELLA GIOCO": "OTWÓRZ FOLDER GRY",
        "APRI STEAM": "OTWÓRZ STEAM", "CERCA NELLO STORE": "SZUKAJ W SKLEPIE", "APRI PAGINA STEAM": "OTWÓRZ STRONĘ STEAM",
        "COLLEGA CARTELLA INSTALLATA": "POŁĄCZ ZAINSTALOWANY FOLDER", "APRI LIBRERIA LOCALE": "OTWÓRZ LOKALNĄ BIBLIOTEKĘ",
        "IMPORTA ZIP": "IMPORTUJ ZIP", "ACCENDI / SPEGNI": "WŁĄCZ / WYŁĄCZ", "BACKUP ZIP": "KOPIA ZIP",
        "DISINSTALLA": "ODINSTALUJ", "CERCA LUA ONLINE": "SZUKAJ LUA ONLINE",
        "SCARICA SCRIPT SELEZIONATI": "POBIERZ WYBRANE SKRYPTY", "IMPORTA SCRIPT LUA": "IMPORTUJ SKRYPT LUA",
        "IMPORTA CARTELLA LUA": "IMPORTUJ FOLDER LUA", "APRI CARTELLA LUA": "OTWÓRZ FOLDER LUA",
        "AVVIA FUSIONE SELEZIONATA": "URUCHOM WYBRANE NARZĘDZIA", "ESEGUI SOLO I FIX SELEZIONATI": "URUCHOM WYBRANE NAPRAWY",
        "ANALIZZA MOD REGISTRATE": "SPRAWDŹ ZAREJESTROWANE MODY",
        "Home": "Start", "Libreria": "Biblioteka", "Game Store": "Sklep z grami", "Mod Manager": "Menedżer modów",
        "Lua Tools": "Lua Tools", "Tool Fusion": "Połączenie narzędzi", "Fix & Utilities": "Naprawy",
        "Compatibilità": "Zgodność", "Impostazioni": "Ustawienia", "PERSONALIZZA APP": "DOSTOSUJ APLIKACJĘ",
        "LINGUA INTERFACCIA": "JĘZYK INTERFEJSU", "SFONDO PERSONALIZZATO": "WŁASNE TŁO",
        "SCEGLI IMMAGINE…": "WYBIERZ OBRAZ…", "RIMUOVI SFONDO": "USUŃ TŁO"
    },
    "Русский": {
        "ACCESSO RAPIDO": "БЫСТРЫЙ ДОСТУП", "LIBRERIA GIOCHI": "БИБЛИОТЕКА ИГР", "Nome / AppID:": "Название / AppID:",
        "RISULTATI": "РЕЗУЛЬТАТЫ", "SCHEDA GIOCO": "ИНФОРМАЦИЯ ОБ ИГРЕ", "MOD MANAGER": "МЕНЕДЖЕР МОДОВ",
        "LIBRERIA LUA LOCALE": "ЛОКАЛЬНАЯ БИБЛИОТЕКА LUA", "TOOL FUSION": "ОБЪЕДИНЕНИЕ ИНСТРУМЕНТОВ",
        "FIX & UTILITIES": "ИСПРАВЛЕНИЯ И УТИЛИТЫ", "CONTROLLO COMPATIBILITÀ": "ПРОВЕРКА СОВМЕСТИМОСТИ",
        "AGGIORNA DIAGNOSTICA": "ОБНОВИТЬ ДИАГНОСТИКУ", "APRI": "ОТКРЫТЬ", "RILEVA STEAM": "НАЙТИ STEAM",
        "AGGIUNGI CON APPID": "ДОБАВИТЬ ПО APPID", "AGGIUNGI CARTELLA": "ДОБАВИТЬ ПАПКУ",
        "IMPORTA CARTELLA MOD / LUA": "ИМПОРТИРОВАТЬ ПАПКУ MOD / LUA", "APRI CARTELLA GIOCO": "ОТКРЫТЬ ПАПКУ ИГРЫ",
        "APRI STEAM": "ОТКРЫТЬ STEAM", "CERCA NELLO STORE": "ПОИСК В МАГАЗИНЕ", "APRI PAGINA STEAM": "ОТКРЫТЬ СТРАНИЦУ STEAM",
        "COLLEGA CARTELLA INSTALLATA": "ПРИВЯЗАТЬ ПАПКУ ИГРЫ", "APRI LIBRERIA LOCALE": "ОТКРЫТЬ ЛОКАЛЬНУЮ БИБЛИОТЕКУ",
        "IMPORTA ZIP": "ИМПОРТ ZIP", "ACCENDI / SPEGNI": "ВКЛЮЧИТЬ / ВЫКЛЮЧИТЬ", "BACKUP ZIP": "РЕЗЕРВНАЯ КОПИЯ ZIP",
        "DISINSTALLA": "УДАЛИТЬ", "CERCA LUA ONLINE": "ПОИСК LUA В ИНТЕРНЕТЕ",
        "SCARICA SCRIPT SELEZIONATI": "СКАЧАТЬ ВЫБРАННЫЕ СКРИПТЫ", "IMPORTA SCRIPT LUA": "ИМПОРТ СКРИПТА LUA",
        "IMPORTA CARTELLA LUA": "ИМПОРТ ПАПКИ LUA", "APRI CARTELLA LUA": "ОТКРЫТЬ ПАПКУ LUA",
        "AVVIA FUSIONE SELEZIONATA": "ЗАПУСТИТЬ ВЫБРАННЫЕ ИНСТРУМЕНТЫ",
        "ESEGUI SOLO I FIX SELEZIONATI": "ЗАПУСТИТЬ ВЫБРАННЫЕ ИСПРАВЛЕНИЯ",
        "ANALIZZA MOD REGISTRATE": "ПРОВЕРИТЬ ЗАРЕГИСТРИРОВАННЫЕ МОДЫ",
        "Home": "Главная", "Libreria": "Библиотека", "Game Store": "Магазин игр", "Mod Manager": "Менеджер модов",
        "Lua Tools": "Lua Tools", "Tool Fusion": "Объединение", "Fix & Utilities": "Исправления",
        "Compatibilità": "Совместимость", "Impostazioni": "Настройки", "PERSONALIZZA APP": "НАСТРОИТЬ ПРИЛОЖЕНИЕ",
        "LINGUA INTERFACCIA": "ЯЗЫК ИНТЕРФЕЙСА", "SFONDO PERSONALIZZATO": "СВОЙ ФОН",
        "SCEGLI IMMAGINE…": "ВЫБРАТЬ ИЗОБРАЖЕНИЕ…", "RIMUOVI SFONDO": "УДАЛИТЬ ФОН"
    },
    "日本語": {
        "ACCESSO RAPIDO": "クイックアクセス", "LIBRERIA GIOCHI": "ゲームライブラリ", "Nome / AppID:": "名前 / AppID:",
        "RISULTATI": "検索結果", "SCHEDA GIOCO": "ゲーム詳細", "MOD MANAGER": "MOD管理",
        "LIBRERIA LUA LOCALE": "ローカルLuaライブラリ", "TOOL FUSION": "ツール統合",
        "FIX & UTILITIES": "修復とユーティリティ", "CONTROLLO COMPATIBILITÀ": "互換性チェック",
        "AGGIORNA DIAGNOSTICA": "診断を更新", "APRI": "開く", "RILEVA STEAM": "Steamを検出",
        "AGGIUNGI CARTELLA": "フォルダーを追加", "IMPORTA ZIP": "ZIPをインポート",
        "ACCENDI / SPEGNI": "有効 / 無効", "BACKUP ZIP": "ZIPバックアップ", "DISINSTALLA": "アンインストール",
        "CERCA LUA ONLINE": "Luaをオンライン検索", "APRI STEAM": "Steamを開く",
        "Home": "ホーム", "Libreria": "ライブラリ", "Game Store": "ゲームストア", "Mod Manager": "MOD管理",
        "Lua Tools": "Luaツール", "Tool Fusion": "ツール統合", "Fix & Utilities": "修復ツール",
        "Compatibilità": "互換性", "Impostazioni": "設定", "PERSONALIZZA APP": "アプリをカスタマイズ",
        "LINGUA INTERFACCIA": "表示言語", "SFONDO PERSONALIZZATO": "カスタム背景",
        "SCEGLI IMMAGINE…": "画像を選択…", "RIMUOVI SFONDO": "背景を削除"
    },
    "中文": {
        "ACCESSO RAPIDO": "快速访问", "LIBRERIA GIOCHI": "游戏库", "Nome / AppID:": "名称 / AppID:",
        "RISULTATI": "搜索结果", "SCHEDA GIOCO": "游戏详情", "MOD MANAGER": "模组管理器",
        "LIBRERIA LUA LOCALE": "本地 Lua 库", "TOOL FUSION": "工具融合", "FIX & UTILITIES": "修复与工具",
        "CONTROLLO COMPATIBILITÀ": "兼容性检查", "AGGIORNA DIAGNOSTICA": "刷新诊断", "APRI": "打开",
        "RILEVA STEAM": "检测 Steam", "AGGIUNGI CARTELLA": "添加文件夹", "IMPORTA ZIP": "导入 ZIP",
        "ACCENDI / SPEGNI": "启用 / 禁用", "BACKUP ZIP": "ZIP 备份", "DISINSTALLA": "卸载",
        "CERCA LUA ONLINE": "在线搜索 Lua", "APRI STEAM": "打开 Steam",
        "Home": "首页", "Libreria": "游戏库", "Game Store": "游戏商店", "Mod Manager": "模组管理器",
        "Lua Tools": "Lua 工具", "Tool Fusion": "工具融合", "Fix & Utilities": "修复工具",
        "Compatibilità": "兼容性", "Impostazioni": "设置", "PERSONALIZZA APP": "自定义应用",
        "LINGUA INTERFACCIA": "界面语言", "SFONDO PERSONALIZZATO": "自定义背景",
        "SCEGLI IMMAGINE…": "选择图片…", "RIMUOVI SFONDO": "移除背景"
    }
}


TRANSLATIONS["English"].update({
    "FUSIONE TOOLS": "TOOLS FUSION",
    "Controlli locali: non modifica i giochi né installa fix.": "Local checks: does not modify games or install fixes.",
    "La tua libreria locale: cerca per nome o AppID, aggiungi giochi e seleziona un gioco prima di importare mod o Lua.": "Your local library: search by name or AppID, add games, and select one before importing mods or Lua.",
    "TRASCINA QUI UNA CARTELLA CON FILE MOD / LUA O UN ARCHIVIO ZIP": "DROP A FOLDER WITH MOD / LUA FILES OR A ZIP ARCHIVE HERE",
    "Cerca nel catalogo Steam per nome o AppID e consulta la scheda del gioco. ": "Search the Steam catalog by name or AppID and view game details. ",
    "Cerca gioco / AppID:": "Search game / AppID:",
    "TRASCINA QUI UNA CARTELLA MOD / LUA O UNO ZIP — seleziona prima il gioco nella Libreria locale": "DROP A MOD / LUA FOLDER OR ZIP HERE — select the game in the local Library first",
    "Prima collega la cartella del gioco e selezionalo nella Libreria locale. Poi puoi trascinare qui ": "First link the game folder and select it in the local Library. Then drop files here: ",
    "MOD MANAGER": "MOD MANAGER",
    "Le mod vengono installate solo nei giochi selezionati. I file già esistenti non vengono sovrascritti.": "Mods are installed only in the selected game. Existing files are never overwritten.",
    "Cerca progetti Lua pubblici su GitHub e importa automaticamente i file .lua. ": "Search public Lua projects on GitHub and import .lua files. ",
    "Fusione delle funzioni compatibili DDI Tools, Lua Tools, Steam Tools e Project Light. Seleziona le aree da aprire; non incorpora né modifica software di terze parti.": "Fusion of compatible DDI Tools, Lua Tools, Steam Tools and Project Light functions. Select areas to open; third-party software is not embedded or modified.",
    "Scegli manualmente un fix oppure importa un pacchetto ZIP/cartella nel gioco selezionato. Nessun fix viene applicato all'avvio senza il tuo comando.": "Choose a fix manually or import a ZIP/folder package into the selected game. No fix is applied at startup without your command.",
    "Lingua:": "Language:",
    "Le modifiche vengono salvate sul computer e applicate al riavvio.": "Changes are saved on this computer and applied after restart.",
    "Scegli un'immagine dal tuo computer (PNG, JPG, GIF, BMP o WebP). Il percorso viene salvato solo sul tuo dispositivo.": "Choose an image from your computer (PNG, JPG, GIF, BMP or WebP). Its path is stored only on this device.",
    "Lingua e sfondo sono salvati in un file settings.json nella cartella dati locale dell'app. L'immagine non viene caricata online.": "Language and background are saved in settings.json in the app's local data folder. The image is not uploaded.",
    "Nessuna immagine selezionata.": "No image selected.",
    "DDI Tools · Diagnostica": "DDI Tools · Diagnostics",
    "Lua Tools · Catalogo script": "Lua Tools · Script catalog",
    "Steam Tools · Game Store": "Steam Tools · Game Store",
    "Steam Tools · Libreria giochi": "Steam Tools · Game library",
    "Project Light · Fix manuali": "Project Light · Manual fixes",
    "Mod Manager · Gestione mod": "Mod Manager · Mod management",
    "Backup · Archivio": "Backup · Archive",
    "Cartella dati P13TRO": "P13TRO data folder",
    "Rileva di nuovo i giochi Steam": "Rescan Steam games",
    "Apri Steam": "Open Steam",
    "Guida verifica / riparazione file tramite Steam": "Steam file verification / repair guide",
    "Apri cartella backup": "Open backup folder",
    "Apri catalogo Lua": "Open Lua catalog",
    "Apri cartella dati dell'app": "Open app data folder"
});

def read_settings():
    try:
        value = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}

def write_settings(settings):
    DATA.mkdir(parents=True, exist_ok=True)
    temp = SETTINGS_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(settings, indent=2, ensure_ascii=False), encoding="utf-8")
    temp.replace(SETTINGS_FILE)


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

def read_game_library():
    try:
        value = json.loads(GAME_LIBRARY.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, ValueError):
        return {}

def write_game_library(data):
    DATA.mkdir(parents=True, exist_ok=True)
    temp = GAME_LIBRARY.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temp.replace(GAME_LIBRARY)

def inside(path, root):
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except (ValueError, OSError):
        return False

class App(TkBase):
    def __init__(self):
        super().__init__()
        self.title(f"{APP} — {VERSION}")
        self.geometry("1280x820")
        self.minsize(980, 650)
        self.configure(bg=COLORS["bg"])
        DATA.mkdir(parents=True, exist_ok=True)
        LUA_DIR.mkdir(parents=True, exist_ok=True)
        BACKUPS.mkdir(parents=True, exist_ok=True)
        self.games = {}
        self.game_ids = {}
        self.game_labels = {}
        self.manual_games = read_game_library()
        self.mods = read_manifest()
        self.settings = read_settings()
        self.language_name = tk.StringVar(value=self.settings.get("language", "Italiano"))
        if self.language_name.get() not in LANGUAGES:
            self.language_name.set("Italiano")
        self.wallpaper_path = self.settings.get("wallpaper", "")
        self.translatable_widgets = []
        self.tab_titles = []
        self.page_frames = []
        self._wallpaper_source = None
        self._wallpaper_labels = {}
        self.game_filter = tk.StringVar()
        self.store_query = tk.StringVar()
        self.store_results = []
        self.store_cache = {}
        self.status = tk.StringVar(value="Pronto. Seleziona un gioco per iniziare.")
        self._style()
        self._build()
        self.apply_language()
        self.apply_wallpaper()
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

    def tr(self, text):
        language = self.language_name.get() if hasattr(self, "language_name") else "Italiano"
        return TRANSLATIONS.get(language, {}).get(text, TRANSLATIONS["English"].get(text, text))

    def _label(self, parent, **kwargs):
        original = kwargs.get("text")
        if isinstance(original, str):
            kwargs["text"] = self.tr(original)
        widget = tk.Label(parent, **kwargs)
        if isinstance(original, str):
            widget._p13tro_text = original
            self.translatable_widgets.append(widget)
        return widget

    def _checkbutton(self, parent, **kwargs):
        original = kwargs.get("text")
        if isinstance(original, str):
            kwargs["text"] = self.tr(original)
        widget = tk.Checkbutton(parent, **kwargs)
        if isinstance(original, str):
            widget._p13tro_text = original
            self.translatable_widgets.append(widget)
        return widget

    def _button(self, parent, text, command, color=None):
        widget = tk.Button(parent, text=self.tr(text), command=command, bg=color or COLORS["purple"],
                           fg="white", activebackground=COLORS["cyan"], activeforeground="#071020",
                           relief="flat", bd=0, padx=12, pady=8, font=("TkDefaultFont", 9, "bold"),
                           cursor="hand2")
        widget._p13tro_text = text
        self.translatable_widgets.append(widget)
        return widget

    def save_settings(self):
        self.settings["language"] = self.language_name.get()
        self.settings["wallpaper"] = self.wallpaper_path
        try:
            write_settings(self.settings)
        except OSError as exc:
            messagebox.showerror(APP, f"Impossibile salvare le impostazioni: {exc}")

    def apply_language(self, _event=None):
        for widget in getattr(self, "translatable_widgets", []):
            try:
                if widget.winfo_exists():
                    original = getattr(widget, "_p13tro_text", None)
                    if original is not None:
                        if widget in self.page_buttons.values():
                            frame = next((p for p, b in self.page_buttons.items() if b is widget), None)
                            symbol = self.nav_icons.get(frame, "")
                            widget.configure(text=f"{symbol}   {self.tr(original)}")
                        else:
                            widget.configure(text=self.tr(original))
            except (tk.TclError, AttributeError):
                pass
        self.save_settings()

    def choose_wallpaper(self):
        filename = filedialog.askopenfilename(
            title="Scegli lo sfondo dell'app",
            filetypes=[("Immagini", "*.png *.jpg *.jpeg *.gif *.bmp *.webp"), ("Tutti i file", "*.*")]
        )
        if filename:
            self.wallpaper_path = filename
            self.apply_wallpaper()
            self.save_settings()

    def clear_wallpaper(self):
        self.wallpaper_path = ""
        self.apply_wallpaper()
        self.save_settings()

    def apply_wallpaper(self):
        if not self.wallpaper_path or not Path(self.wallpaper_path).is_file():
            for label in self._wallpaper_labels.values():
                try:
                    label.configure(image="")
                    label.image = None
                except tk.TclError:
                    pass
            self._wallpaper_source = None
            if hasattr(self, "wallpaper_status"):
                self.wallpaper_status.configure(text="Nessuna immagine selezionata.")
            return
        try:
            from PIL import Image, ImageTk
            self._wallpaper_source = Image.open(self.wallpaper_path).convert("RGB")
            for frame in self.page_frames:
                label = self._wallpaper_labels.get(frame)
                if label is None or not label.winfo_exists():
                    label = self._label(frame, bd=0, highlightthickness=0)
                    label.place(x=0, y=0, relwidth=1, relheight=1)
                    self._wallpaper_labels[frame] = label

                def resize_background(event, target=label):
                    if self._wallpaper_source is None or event.width < 2 or event.height < 2:
                        return
                    try:
                        source = self._wallpaper_source
                        scale = max(event.width / source.width, event.height / source.height)
                        size = (max(1, int(source.width * scale)), max(1, int(source.height * scale)))
                        resized = source.resize(size)
                        left = max(0, (resized.width - event.width) // 2)
                        top = max(0, (resized.height - event.height) // 2)
                        cropped = resized.crop((left, top, left + event.width, top + event.height))
                        photo = ImageTk.PhotoImage(cropped)
                        target.configure(image=photo)
                        target.image = photo
                        target.lower()
                    except (tk.TclError, OSError):
                        pass

                frame.bind("<Configure>", resize_background, add="+")
                frame.after_idle(lambda f=frame, cb=resize_background: cb(
                    type("ResizeEvent", (), {"width": max(2, f.winfo_width()), "height": max(2, f.winfo_height())})()
                ))
            if hasattr(self, "wallpaper_status"):
                self.wallpaper_status.configure(text=f"Sfondo selezionato: {Path(self.wallpaper_path).name}")
        except ImportError:
            messagebox.showerror(APP, "Per usare gli sfondi personalizzati è necessario Pillow.")
        except Exception as exc:
            messagebox.showerror(APP, f"Impossibile caricare lo sfondo: {exc}")
            self.wallpaper_path = ""
        self.save_settings()

    def _panel(self, parent, title, accent):
        frame = tk.Frame(parent, bg=COLORS["panel"], highlightbackground=accent,
                         highlightthickness=1, padx=12, pady=10)
        self._label(frame, text=title, bg=COLORS["panel"], fg=accent,
                 font=("TkDefaultFont", 13, "bold")).pack(anchor="w", pady=(0, 7))
        return frame

    def _build(self):
        shell = tk.Frame(self, bg=COLORS["bg"])
        shell.pack(fill="both", expand=True)

        sidebar = tk.Frame(shell, bg="#121923", width=226, padx=14, pady=14)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg="#121923")
        brand.pack(fill="x", pady=(2, 20))
        self._label(brand, text="P13TRO", bg="#121923", fg=COLORS["cyan"],
                    font=("TkDefaultFont", 20, "bold")).pack(anchor="w")
        self._label(brand, text="TOOLS  /  GAME HUB", bg="#121923", fg=COLORS["muted"],
                    font=("TkDefaultFont", 8, "bold")).pack(anchor="w", pady=(1, 0))
        tk.Frame(sidebar, bg="#2b3848", height=1).pack(fill="x", pady=(0, 14))

        self._label(sidebar, text="WORKSPACE", bg="#121923", fg=COLORS["muted"],
                    font=("TkDefaultFont", 8, "bold")).pack(anchor="w", pady=(0, 8))

        self.tabs = tk.Frame(shell, bg=COLORS["bg"])
        self.tabs.pack(side="left", fill="both", expand=True, padx=(8, 14), pady=(12, 8))

        self.home = tk.Frame(self.tabs, bg=COLORS["bg"], padx=18, pady=18)
        self.store_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=18, pady=18)
        self.games_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=18, pady=18)
        self.mods_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=18, pady=18)
        self.lua_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=18, pady=18)
        self.fix_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=18, pady=18)
        self.compat_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=18, pady=18)
        self.fusion_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=18, pady=18)
        self.settings_tab = tk.Frame(self.tabs, bg=COLORS["bg"], padx=18, pady=18)

        self.page_frames = [self.home, self.store_tab, self.games_tab, self.mods_tab, self.lua_tab,
                            self.fix_tab, self.compat_tab, self.fusion_tab, self.settings_tab]
        navigation = [
            (self.home, "Home", "⌂"),
            (self.store_tab, "Game Store", "▦"),
            (self.games_tab, "Libreria", "▣"),
            (self.mods_tab, "Mod Manager", "◇"),
            (self.lua_tab, "Lua Tools", "⌘"),
            (self.fix_tab, "Fix & Utilities", "⚙"),
            (self.compat_tab, "Compatibilità", "✓"),
            (self.fusion_tab, "Tool Fusion", "✦"),
            (self.settings_tab, "Impostazioni", "⚑"),
        ]
        self.tab_titles = []
        self.page_buttons = {}
        self.nav_icons = {}
        for frame, title, symbol in navigation:
            button = tk.Button(
                sidebar, text=f"{symbol}   {self.tr(title)}",
                command=lambda page=frame: self.show_page(page),
                bg="#121923", fg=COLORS["muted"], activebackground=COLORS["panel2"],
                activeforeground=COLORS["text"], relief="flat", bd=0, anchor="w",
                padx=10, pady=10, font=("TkDefaultFont", 10, "bold"), cursor="hand2"
            )
            button.pack(fill="x", pady=2)
            button._p13tro_text = title
            self.translatable_widgets.append(button)
            self.page_buttons[frame] = button
            self.nav_icons[frame] = symbol
            self.tab_titles.append((frame, title))
            frame.place(x=0, y=0, relwidth=1, relheight=1)

        tk.Frame(sidebar, bg="#2b3848", height=1).pack(fill="x", pady=(16, 10))
        self._label(sidebar, text="WINDOWS  •  LINUX", bg="#121923", fg=COLORS["green"],
                    font=("TkDefaultFont", 8, "bold")).pack(anchor="w")
        self._label(sidebar, text=f"VERSION  {VERSION}", bg="#121923", fg=COLORS["muted"],
                    font=("TkDefaultFont", 8)).pack(anchor="w", pady=(3, 0))
        self._label(sidebar, text="Dati e preferenze salvati in locale.",
                    bg="#121923", fg=COLORS["muted"], wraplength=185,
                    justify="left", font=("TkDefaultFont", 8)).pack(side="bottom", anchor="w", pady=(8, 0))

        self._build_home()
        self._build_games()
        self._build_store()
        self._build_mods()
        self._build_lua()
        self._build_fusion()
        self._build_fix()
        self._build_compat()
        self._build_settings()

        footer = tk.Frame(self, bg="#17212c", padx=14, pady=7)
        footer.pack(fill="x", side="bottom")
        self._label(footer, textvariable=self.status, bg="#17212c",
                    fg=COLORS["green"], anchor="w").pack(fill="x")
        self.show_page(self.home)

    def show_page(self, frame):
        if frame not in self.page_frames:
            return
        frame.tkraise()
        self.active_page = frame
        for page, button in self.page_buttons.items():
            selected = page is frame
            button.configure(
                bg=COLORS["panel2"] if selected else "#121923",
                fg=COLORS["cyan"] if selected else COLORS["muted"],
                activebackground=COLORS["panel2"]
            )

    def _build_home(self):
        # Home scrollabile: dashboard, collegamenti rapidi e diagnostica locale.
        shell = tk.Frame(self.home, bg=COLORS["bg"])
        shell.pack(fill="both", expand=True)
        canvas = tk.Canvas(shell, bg=COLORS["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(shell, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        content = tk.Frame(canvas, bg=COLORS["bg"], padx=14, pady=14)
        window_id = canvas.create_window((0, 0), window=content, anchor="nw")

        def update_scroll_region(_event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def fit_content(event):
            canvas.itemconfigure(window_id, width=event.width)
            update_scroll_region()

        content.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", fit_content)
        canvas.bind_all("<MouseWheel>", lambda event: canvas.yview_scroll(int(-event.delta / 120), "units"))
        canvas.bind_all("<Button-4>", lambda _event: canvas.yview_scroll(-1, "units"))
        canvas.bind_all("<Button-5>", lambda _event: canvas.yview_scroll(1, "units"))

        self._label(content, text="FUSIONE TOOLS", bg=COLORS["bg"], fg=COLORS["yellow"],
                 font=("TkDefaultFont", 25, "bold")).pack(anchor="w")
        self._label(content, text="Centro di controllo per giochi, mod, script Lua e utilità.",
                 bg=COLORS["bg"], fg=COLORS["muted"]).pack(anchor="w", pady=(0, 12))

        diag = self._panel(content, "DIAGNOSTICA SISTEMA", COLORS["cyan"])
        diag.pack(fill="x", pady=(0, 12))
        self.diag_vars = {}
        diag_grid = tk.Frame(diag, bg=COLORS["panel"])
        diag_grid.pack(fill="x")
        diagnostics = [
            ("sistema", "Sistema operativo"),
            ("steam", "Steam"),
            ("giochi", "Giochi rilevati"),
            ("mod", "Mod registrate"),
            ("file_mod", "File mod mancanti"),
            ("lua", "Script Lua"),
            ("backup", "Backup disponibili"),
            ("cartella", "Dati app"),
        ]
        for index, (key, label) in enumerate(diagnostics):
            cell = tk.Frame(diag_grid, bg=COLORS["panel2"], padx=9, pady=8)
            cell.grid(row=index // 4, column=index % 4, sticky="nsew", padx=4, pady=4)
            self._label(cell, text=label, bg=COLORS["panel2"], fg=COLORS["muted"],
                     font=("TkDefaultFont", 9, "bold")).pack(anchor="w")
            self.diag_vars[key] = tk.StringVar(value="In attesa…")
            self._label(cell, textvariable=self.diag_vars[key], bg=COLORS["panel2"],
                     fg=COLORS["text"], font=("TkDefaultFont", 10, "bold"),
                     wraplength=175, justify="left").pack(anchor="w", pady=(4, 0))
        for col in range(4):
            diag_grid.columnconfigure(col, weight=1)
        diag_actions = tk.Frame(diag, bg=COLORS["panel"])
        diag_actions.pack(fill="x", pady=(7, 0))
        self._button(diag_actions, "AGGIORNA DIAGNOSTICA", self.refresh_home_diagnostics,
                     COLORS["blue"]).pack(side="left")
        self._label(diag_actions, text="Controlli locali: non modifica i giochi né installa fix.",
                 bg=COLORS["panel"], fg=COLORS["muted"]).pack(side="left", padx=10)

        self._label(content, text="ACCESSO RAPIDO", bg=COLORS["bg"], fg=COLORS["pink"],
                 font=("TkDefaultFont", 14, "bold")).pack(anchor="w", pady=(2, 6))
        grid = tk.Frame(content, bg=COLORS["bg"])
        grid.pack(fill="both", expand=True)
        cards = [
            ("GAME LIBRARY", "Gestisci i giochi installati e collega le cartelle.", COLORS["cyan"], self.games_tab),
            ("GAME STORE", "Cerca i titoli Steam per nome o AppID.", COLORS["pink"], self.store_tab),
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
            self._label(card, text=title, bg=COLORS["panel"], fg=color,
                     font=("TkDefaultFont", 13, "bold")).pack(anchor="w")
            self._label(card, text=desc, bg=COLORS["panel"], fg=COLORS["text"],
                     wraplength=220, justify="left").pack(anchor="w", pady=9)
            self._button(card, "APRI", lambda t=target: self.show_page(t), color).pack(anchor="w")
        for col in range(3):
            grid.columnconfigure(col, weight=1)
        for row in range((len(cards) + 2) // 3):
            grid.rowconfigure(row, weight=1)
        self.refresh_home_diagnostics()

    def refresh_home_diagnostics(self):
        if not hasattr(self, "diag_vars"):
            return
        roots = steam_roots()
        total_mods = len(self.mods)
        missing = 0
        active = 0
        inactive = 0
        for key, item in self.mods.items():
            game = Path(item.get("game_path", ""))
            enabled = item.get("enabled", True)
            if enabled:
                active += 1
            else:
                inactive += 1
            for raw in item.get("files", []):
                original = Path(raw)
                try:
                    relative = original.resolve().relative_to(game.resolve())
                    expected = original if enabled else (DISABLED / key / relative)
                    if not expected.exists():
                        missing += 1
                except (ValueError, OSError):
                    missing += 1
        lua_count = sum(1 for path in LUA_DIR.rglob("*.lua") if path.is_file()) if LUA_DIR.exists() else 0
        backup_count = sum(1 for path in BACKUPS.iterdir() if path.is_file()) if BACKUPS.exists() else 0
        system_name = "Windows" if sys.platform == "win32" else ("Linux" if sys.platform.startswith("linux") else sys.platform)
        values = {
            "sistema": system_name,
            "steam": f"Rilevato ({len(roots)} librerie)" if roots else "Non rilevato",
            "giochi": str(len(self.games)),
            "mod": f"{total_mods} totali · {active} attive · {inactive} spente",
            "file_mod": str(missing),
            "lua": str(lua_count),
            "backup": str(backup_count),
            "cartella": str(DATA),
        }
        for key, value in values.items():
            self.diag_vars[key].set(value)
        self.status.set("Diagnostica aggiornata.")
 
    def _build_games(self):
        self._label(self.games_tab, text="LIBRERIA GIOCHI", bg=COLORS["bg"], fg=COLORS["cyan"],
                 font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        self._label(self.games_tab,
                 text="La tua libreria locale: cerca per nome o AppID, aggiungi giochi e seleziona un gioco prima di importare mod o Lua.",
                 bg=COLORS["bg"], fg=COLORS["muted"], wraplength=950).pack(anchor="w", pady=(3, 7))
        bar = tk.Frame(self.games_tab, bg=COLORS["bg"])
        bar.pack(fill="x", pady=5)
        self._label(bar, text="Nome / AppID:", bg=COLORS["bg"], fg=COLORS["text"]).pack(side="left")
        entry = tk.Entry(bar, textvariable=self.game_filter, bg=COLORS["panel"], fg="white",
                         insertbackground="white", relief="flat")
        entry.pack(side="left", fill="x", expand=True, padx=8)
        entry.bind("<KeyRelease>", lambda _e: self.render_games())
        self._button(bar, "RILEVA STEAM", self.scan_games, COLORS["blue"]).pack(side="left")
        actions = tk.Frame(self.games_tab, bg=COLORS["bg"])
        actions.pack(fill="x", pady=(0, 7))
        self._button(actions, "AGGIUNGI CON APPID", self.add_game_by_id, COLORS["purple"]).pack(side="left")
        self._button(actions, "AGGIUNGI CARTELLA", self.add_game_folder, COLORS["orange"]).pack(side="left", padx=7)
        self._button(actions, "IMPORTA CARTELLA MOD / LUA", self.import_folder_dialog, COLORS["green"]).pack(side="left")
        self.game_list = tk.Listbox(self.games_tab, bg=COLORS["panel"], fg=COLORS["text"],
                                    selectbackground=COLORS["purple"], relief="flat",
                                    font=("TkDefaultFont", 11))
        self.game_list.pack(fill="both", expand=True, pady=5)
        bottom = tk.Frame(self.games_tab, bg=COLORS["bg"])
        bottom.pack(fill="x", pady=6)
        self._button(bottom, "APRI CARTELLA GIOCO", self.open_game, COLORS["cyan"]).pack(side="left")
        self._button(bottom, "APRI STEAM", self.open_steam, COLORS["blue"]).pack(side="left", padx=8)
        self.drop_zone = self._label(
            self.games_tab,
            text="TRASCINA QUI UNA CARTELLA CON FILE MOD / LUA O UN ARCHIVIO ZIP",
            bg=COLORS["panel2"], fg=COLORS["yellow"], pady=12,
            font=("TkDefaultFont", 10, "bold"), relief="groove"
        )
        self.drop_zone.pack(fill="x", pady=(4, 0))
        self._enable_drop(self.drop_zone)


    def _build_store(self):
        self._label(self.store_tab, text="GAME STORE", bg=COLORS["bg"], fg=COLORS["pink"],
                 font=("TkDefaultFont", 19, "bold")).pack(anchor="w")
        self._label(
            self.store_tab,
            text="Cerca nel catalogo Steam per nome o AppID e consulta la scheda del gioco. "
                 "Lo Store non scarica giochi, non sblocca contenuti e non installa nulla da solo.",
            bg=COLORS["bg"], fg=COLORS["muted"], wraplength=950, justify="left"
        ).pack(anchor="w", pady=(3, 10))
        search = tk.Frame(self.store_tab, bg=COLORS["bg"])
        search.pack(fill="x", pady=(0, 9))
        self._label(search, text="Cerca gioco / AppID:", bg=COLORS["bg"], fg=COLORS["text"]).pack(side="left")
        entry = tk.Entry(search, textvariable=self.store_query, bg=COLORS["panel"], fg="white",
                         insertbackground="white", relief="flat")
        entry.pack(side="left", fill="x", expand=True, padx=8)
        entry.bind("<Return>", lambda _event: self.search_store())
        self._button(search, "CERCA NELLO STORE", self.search_store, COLORS["pink"]).pack(side="left")
        body = tk.Frame(self.store_tab, bg=COLORS["bg"])
        body.pack(fill="both", expand=True)
        left = tk.Frame(body, bg=COLORS["bg"])
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self._label(left, text="RISULTATI", bg=COLORS["bg"], fg=COLORS["cyan"],
                 font=("TkDefaultFont", 11, "bold")).pack(anchor="w")
        self.store_list = tk.Listbox(left, bg=COLORS["panel"], fg=COLORS["text"],
                                     selectbackground=COLORS["purple"], relief="flat",
                                     font=("TkDefaultFont", 10), width=42)
        self.store_list.pack(fill="both", expand=True, pady=5)
        self.store_list.bind("<<ListboxSelect>>", lambda _event: self.show_store_details())
        right = tk.Frame(body, bg=COLORS["panel"], padx=12, pady=10,
                         highlightbackground=COLORS["purple"], highlightthickness=1)
        right.pack(side="left", fill="both", expand=True)
        self._label(right, text="SCHEDA GIOCO", bg=COLORS["panel"], fg=COLORS["yellow"],
                 font=("TkDefaultFont", 11, "bold")).pack(anchor="w")
        self.store_details = tk.Text(right, bg=COLORS["panel"], fg=COLORS["text"],
                                     insertbackground="white", relief="flat", wrap="word",
                                     height=14, state="disabled")
        self.store_details.pack(fill="both", expand=True, pady=5)
        buttons = tk.Frame(self.store_tab, bg=COLORS["bg"])
        buttons.pack(fill="x", pady=(8, 3))
        self._button(buttons, "APRI PAGINA STEAM", self.open_store_page, COLORS["blue"]).pack(side="left")
        self._button(buttons, "COLLEGA CARTELLA INSTALLATA", self.associate_store_game_folder,
                     COLORS["green"]).pack(side="left", padx=8)
        self._button(buttons, "APRI LIBRERIA LOCALE", lambda: self.show_page(self.games_tab),
                     COLORS["orange"]).pack(side="left")
        self.store_drop_zone = self._label(
            self.store_tab,
            text="TRASCINA QUI UNA CARTELLA MOD / LUA O UNO ZIP — seleziona prima il gioco nella Libreria locale",
            bg=COLORS["panel2"], fg=COLORS["yellow"], pady=12,
            font=("TkDefaultFont", 10, "bold"), relief="groove"
        )
        self.store_drop_zone.pack(fill="x", pady=(8, 3))
        self._enable_drop(self.store_drop_zone)
        self._label(
            self.store_tab,
            text="Prima collega la cartella del gioco e selezionalo nella Libreria locale. Poi puoi trascinare qui "
                 "la cartella mod/Lua oppure uno ZIP. L'app chiede conferma prima di copiare i file.",
            bg=COLORS["bg"], fg=COLORS["muted"], wraplength=950, justify="left"
        ).pack(anchor="w", pady=(3, 0))

    def _steam_json(self, url):
        request = Request(url, headers={"User-Agent": "P13TRO1234-TOOLS/1.0"})
        with urlopen(request, timeout=9) as response:
            return json.loads(response.read().decode("utf-8"))

    def _fetch_store_details(self, appid):
        key = str(appid)
        if key in self.store_cache:
            return self.store_cache[key]
        url = "https://store.steampowered.com/api/appdetails/?" + urlencode({
            "appids": key, "cc": "it", "l": "italian"
        })
        payload = self._steam_json(url)
        record = payload.get(key, {})
        if not record.get("success") or not isinstance(record.get("data"), dict):
            raise ValueError("Steam non ha restituito i dettagli per questo AppID.")
        self.store_cache[key] = record["data"]
        return record["data"]

    def search_store(self):
        query = self.store_query.get().strip()
        if not query:
            return messagebox.showinfo(APP, "Scrivi il nome di un gioco o il suo AppID.")
        self.store_list.delete(0, "end")
        self.store_results = []
        self._set_store_details("Ricerca nel catalogo Steam…")
        try:
            if query.isdigit():
                details = self._fetch_store_details(query)
                item = {"id": int(query), "name": details.get("name", "App " + query), "type": "app"}
                self.store_results = [item]
                self.store_cache[str(query)] = details
            else:
                url = "https://store.steampowered.com/api/storesearch/?" + urlencode({
                    "term": query, "l": "italian", "cc": "it"
                })
                payload = self._steam_json(url)
                items = payload.get("items", [])
                self.store_results = [
                    item for item in items
                    if isinstance(item, dict) and item.get("id") and item.get("name")
                    and item.get("type", "app") == "app"
                ][:30]
            for item in self.store_results:
                appid = str(item.get("id", ""))
                self.store_list.insert("end", f"{item.get('name', 'Titolo')}  •  AppID {appid}")
            if not self.store_results:
                self._set_store_details("Nessun risultato. Controlla il nome o l'AppID e riprova.")
                self.status.set("Ricerca Store: nessun risultato.")
            else:
                self.store_list.selection_set(0)
                self.store_list.event_generate("<<ListboxSelect>>")
                self.status.set(f"Catalogo Steam: {len(self.store_results)} risultati.")
        except Exception as exc:
            self._set_store_details(
                "Impossibile collegarsi al catalogo Steam.\n\n"
                "Controlla la connessione e riprova. Il servizio di ricerca può cambiare o limitare le richieste.\n\n"
                f"Dettaglio: {exc}"
            )
            self.status.set("Ricerca Store non riuscita.")

    def _set_store_details(self, text):
        self.store_details.configure(state="normal")
        self.store_details.delete("1.0", "end")
        self.store_details.insert("end", text)
        self.store_details.configure(state="disabled")

    def _selected_store_item(self):
        selected = self.store_list.curselection()
        if not selected or selected[0] >= len(self.store_results):
            return None
        return self.store_results[selected[0]]

    def show_store_details(self):
        item = self._selected_store_item()
        if not item:
            return
        appid = str(item.get("id", ""))
        try:
            details = self._fetch_store_details(appid)
            platforms = details.get("platforms", {})
            platform_text = ", ".join(
                label for key, label in (("windows", "Windows"), ("linux", "Linux"), ("mac", "macOS"))
                if platforms.get(key)
            ) or "Non indicato"
            genres = ", ".join(g.get("description", "") for g in details.get("genres", [])
                               if isinstance(g, dict) and g.get("description")) or "Non indicati"
            developers = ", ".join(details.get("developers", [])) or "Non indicato"
            release = details.get("release_date", {}).get("date", "Non indicata")
            description = re.sub(r"<[^>]+>", "", details.get("short_description", "") or "")
            description = description[:1400]
            text = (
                f"{details.get('name', item.get('name', 'Gioco'))}\n"
                f"Steam AppID: {appid}\n"
                f"Tipo: {details.get('type', item.get('type', 'app'))}\n"
                f"Piattaforme dichiarate: {platform_text}\n"
                f"Generi: {genres}\n"
                f"Sviluppatore: {developers}\n"
                f"Uscita: {release}\n\n"
                f"{description}\n\n"
                "Compatibilità di mod e script: da verificare per il singolo gioco. "
                "La scheda Store non garantisce che una mod o uno script Lua funzioni."
            )
            self._set_store_details(text)
        except Exception as exc:
            self._set_store_details(
                f"{item.get('name', 'Gioco')}\nSteam AppID: {appid}\n\n"
                "Dettagli aggiuntivi non disponibili in questo momento.\n"
                f"{exc}"
            )

    def open_store_page(self):
        item = self._selected_store_item()
        if not item:
            return messagebox.showinfo(APP, "Seleziona prima un titolo nei risultati.")
        webbrowser.open(f"https://store.steampowered.com/app/{item.get('id')}/")

    def associate_store_game_folder(self):
        item = self._selected_store_item()
        if not item:
            return messagebox.showinfo(APP, "Cerca e seleziona prima un gioco nello Store.")
        folder = filedialog.askdirectory(title=f"Seleziona la cartella installata di {item.get('name')}")
        if not folder:
            return
        path = Path(folder).resolve()
        appid = str(item.get("id"))
        self.manual_games[appid] = {"name": item.get("name", path.name), "path": str(path)}
        write_game_library(self.manual_games)
        self.game_filter.set("")
        self.scan_games()
        for index in range(self.game_list.size()):
            label = self.game_list.get(index)
            if label in self.game_labels and self.game_labels[label] == item.get("name"):
                self.game_list.selection_clear(0, "end")
                self.game_list.selection_set(index)
                self.game_list.see(index)
                break
        self.show_page(self.games_tab)
        self.status.set(f"{item.get('name')} collegato alla Libreria locale.")

    def _build_mods(self):
        self._label(self.mods_tab, text="MOD MANAGER", bg=COLORS["bg"], fg=COLORS["green"],
                 font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        self._label(self.mods_tab, text="Le mod vengono installate solo nei giochi selezionati. I file già esistenti non vengono sovrascritti.",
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
        self._label(self.lua_tab, text="LUA TOOLS · ONLINE LIBRARY", bg=COLORS["bg"], fg=COLORS["orange"],
                 font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        self._label(
            self.lua_tab,
            text="Cerca progetti Lua pubblici su GitHub e importa automaticamente i file .lua. "
                 "Sono mostrati solo repository con licenza dichiarata. Gli script vengono archiviati, "
                 "mai eseguiti automaticamente.",
            bg=COLORS["bg"], fg=COLORS["muted"], wraplength=950, justify="left"
        ).pack(anchor="w", pady=5)
        search = tk.Frame(self.lua_tab, bg=COLORS["bg"]); search.pack(fill="x", pady=5)
        self.lua_online_query = tk.StringVar()
        entry = tk.Entry(search, textvariable=self.lua_online_query, bg=COLORS["panel"], fg="white",
                         insertbackground="white", relief="flat")
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry.bind("<Return>", lambda _event: self.search_lua_online())
        self._button(search, "CERCA LUA ONLINE", self.search_lua_online, COLORS["pink"]).pack(side="left")
        self.lua_online_list = tk.Listbox(self.lua_tab, bg=COLORS["panel"], fg=COLORS["text"],
                                          selectbackground=COLORS["purple"], relief="flat", height=7)
        self.lua_online_list.pack(fill="both", expand=True, pady=5)
        online_actions = tk.Frame(self.lua_tab, bg=COLORS["bg"]); online_actions.pack(fill="x")
        self._button(online_actions, "SCARICA SCRIPT SELEZIONATI", self.download_selected_lua_repo,
                     COLORS["green"]).pack(side="left")
        self._label(self.lua_tab, text="LIBRERIA LUA LOCALE", bg=COLORS["bg"], fg=COLORS["cyan"],
                 font=("TkDefaultFont", 11, "bold")).pack(anchor="w", pady=(9, 2))
        self.lua_list = tk.Listbox(self.lua_tab, bg=COLORS["panel"], fg=COLORS["text"],
                                   selectbackground=COLORS["purple"], relief="flat", height=6)
        self.lua_list.pack(fill="both", expand=True, pady=5)
        row = tk.Frame(self.lua_tab, bg=COLORS["bg"]); row.pack(fill="x")
        self._button(row, "IMPORTA SCRIPT LUA", self.import_lua, COLORS["orange"]).pack(side="left")
        self._button(row, "IMPORTA CARTELLA LUA", self.import_lua_folder_dialog, COLORS["purple"]).pack(side="left", padx=8)
        self._button(row, "APRI CARTELLA LUA", lambda: self.open_path(LUA_DIR), COLORS["blue"]).pack(side="left")

    def search_lua_online(self):
        query = self.lua_online_query.get().strip()
        if not query:
            return messagebox.showinfo(APP, "Scrivi il nome del gioco o una parola chiave Lua.")
        self.lua_online_list.delete(0, "end")
        self.lua_online_results = []
        self.lua_online_list.insert("end", "Ricerca repository pubblici...")
        self.update_idletasks()
        try:
            url = "https://api.github.com/search/repositories?" + urlencode({
                "q": query + " language:Lua", "sort": "stars", "order": "desc", "per_page": 20
            })
            request = Request(url, headers={"User-Agent": "P13TRO1234-TOOLS/1.0",
                                            "Accept": "application/vnd.github+json"})
            with urlopen(request, timeout=15) as response:
                payload = json.loads(response.read().decode("utf-8"))
            self.lua_online_list.delete(0, "end")
            for item in payload.get("items", []):
                license_info = item.get("license") or {}
                license_id = license_info.get("spdx_id", "")
                full_name = item.get("full_name", "")
                branch = item.get("default_branch") or "main"
                if not full_name or not license_id or license_id in ("NOASSERTION", "NONE"):
                    continue
                self.lua_online_results.append({
                    "full_name": full_name, "license": license_id, "branch": branch,
                    "description": item.get("description") or "Nessuna descrizione"
                })
            for item in self.lua_online_results:
                self.lua_online_list.insert(
                    "end", f"{item['full_name']}  ·  {item['license']}  ·  {item['description'][:65]}"
                )
            if not self.lua_online_results:
                self.lua_online_list.insert("end", "Nessun repository con licenza dichiarata trovato.")
            self.status.set(f"Catalogo Lua online: {len(self.lua_online_results)} risultati.")
        except Exception as exc:
            self.lua_online_list.delete(0, "end")
            self.lua_online_list.insert("end", "Ricerca non disponibile. Controlla la connessione.")
            self.status.set("Ricerca Lua online non riuscita.")
            messagebox.showerror(APP, f"Ricerca Lua online non riuscita: {exc}")

    def download_selected_lua_repo(self):
        selection = self.lua_online_list.curselection()
        if not selection or selection[0] >= len(getattr(self, "lua_online_results", [])):
            return messagebox.showinfo(APP, "Seleziona un repository valido dai risultati.")
        item = self.lua_online_results[selection[0]]
        if not messagebox.askyesno(
            APP, f"Scaricare i file .lua da {item['full_name']}?\nLicenza dichiarata: {item['license']}\n"
                 "I file saranno solo archiviati e non verranno eseguiti."
        ):
            return
        owner, name = item["full_name"].split("/", 1)
        url = f"https://codeload.github.com/{owner}/{name}/zip/refs/heads/{item['branch']}"
        added = []
        try:
            import io
            request = Request(url, headers={"User-Agent": "P13TRO1234-TOOLS/1.0"})
            with urlopen(request, timeout=30) as response:
                data = response.read(25 * 1024 * 1024 + 1)
            if len(data) > 25 * 1024 * 1024:
                raise ValueError("Repository troppo grande: limite download 25 MB.")
            destination = LUA_DIR / re.sub(r"[^A-Za-z0-9_-]", "_", item["full_name"])
            destination.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                entries = [info for info in archive.infolist()
                           if not info.is_dir() and info.filename.casefold().endswith(".lua")
                           and info.file_size <= 2 * 1024 * 1024]
                if not entries:
                    raise ValueError("Il repository non contiene file .lua scaricabili.")
                for info in entries:
                    parts = Path(info.filename).parts
                    relative_parts = parts[1:] if len(parts) > 1 else parts
                    if not relative_parts or any(part in ("..", "") for part in relative_parts):
                        continue
                    target = destination.joinpath(*relative_parts)
                    if not inside(target, destination) or target.exists():
                        continue
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(info) as source, target.open("xb") as output:
                        shutil.copyfileobj(source, output)
                    added.append(target)
            if not added:
                raise ValueError("Nessun nuovo script importato: i file potrebbero essere già presenti.")
            self.refresh_lua()
            self.status.set(f"Scaricati {len(added)} file Lua da {item['full_name']}.")
            messagebox.showinfo(APP, f"Importati {len(added)} script Lua. Non sono stati eseguiti.")
        except Exception as exc:
            for path in added:
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    pass
            messagebox.showerror(APP, f"Download Lua non riuscito: {exc}")

    def _build_fusion(self):
        self._label(self.fusion_tab, text="TOOL FUSION", bg=COLORS["bg"], fg=COLORS["yellow"],
                 font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        self._label(self.fusion_tab, text="Fusione delle funzioni compatibili DDI Tools, Lua Tools, Steam Tools e Project Light. Seleziona le aree da aprire; non incorpora né modifica software di terze parti.",
                 bg=COLORS["bg"], fg=COLORS["muted"], wraplength=900).pack(anchor="w", pady=6)
        self.fusion_vars = {}
        # Fusione delle aree interne compatibili: ogni voce apre una funzione reale dell'app.
        # Non vengono incorporati né eseguiti software di terze parti.
        choices = [
            ("DDI Tools · Diagnostica", lambda: (self.show_page(self.home), self.refresh_home_diagnostics())),
            ("Lua Tools · Catalogo script", lambda: self.show_page(self.lua_tab)),
            ("Steam Tools · Game Store", lambda: self.show_page(self.store_tab)),
            ("Steam Tools · Libreria giochi", lambda: self.show_page(self.games_tab)),
            ("Project Light · Fix manuali", lambda: self.show_page(self.fix_tab)),
            ("Mod Manager · Gestione mod", lambda: self.show_page(self.mods_tab)),
            ("Backup · Archivio", lambda: self.open_path(BACKUPS)),
            ("Cartella dati P13TRO", lambda: self.open_path(DATA)),
        ]
        for label, callback in choices:
            var = tk.BooleanVar(value=True)
            self.fusion_vars[label] = (var, callback)
            self._checkbutton(self.fusion_tab, text=label, variable=var, bg=COLORS["bg"],
                           fg=COLORS["text"], selectcolor=COLORS["panel"],
                           activebackground=COLORS["bg"], activeforeground=COLORS["cyan"]).pack(anchor="w", pady=4)
        self._button(self.fusion_tab, "AVVIA FUSIONE SELEZIONATA", self.run_fusion, COLORS["yellow"]).pack(anchor="w", pady=12)

    def _build_fix(self):
        self._label(self.fix_tab, text="FIX & UTILITIES", bg=COLORS["bg"], fg=COLORS["pink"],
                 font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        self._label(
            self.fix_tab,
            text="Scegli manualmente un fix oppure importa un pacchetto ZIP/cartella nel gioco selezionato. Nessun fix viene applicato all'avvio senza il tuo comando.",
            bg=COLORS["bg"], fg=COLORS["muted"], wraplength=950, justify="left"
        ).pack(anchor="w", pady=8)
        self.fix_vars = {}
        choices = [
            ("Rileva di nuovo i giochi Steam", self.scan_games),
            ("Apri Steam", self.open_steam),
            ("Guida verifica / riparazione file tramite Steam", self.steam_verify_help),
            ("Apri cartella backup", lambda: self.open_path(BACKUPS)),
            ("Apri catalogo Lua", lambda: self.open_path(LUA_DIR)),
            ("Apri cartella dati dell'app", lambda: self.open_path(DATA)),
        ]
        for label, callback in choices:
            var = tk.BooleanVar(value=False)
            self.fix_vars[label] = (var, callback)
            self._checkbutton(
                self.fix_tab, text=label, variable=var, bg=COLORS["bg"], fg=COLORS["text"],
                selectcolor=COLORS["panel"], activebackground=COLORS["bg"],
                activeforeground=COLORS["cyan"], anchor="w"
            ).pack(fill="x", anchor="w", pady=4)
        self._button(self.fix_tab, "ESEGUI SOLO I FIX SELEZIONATI",
                     self.run_selected_fixes, COLORS["pink"]).pack(anchor="w", pady=(12, 6))
        self._button(self.fix_tab, "INSTALLA FIX DA ZIP NEL GIOCO SELEZIONATO",
                     self.install_zip, COLORS["green"]).pack(anchor="w", pady=4)
        self._button(self.fix_tab, "INSTALLA FIX DA CARTELLA NEL GIOCO SELEZIONATO",
                     self.import_folder_dialog, COLORS["orange"]).pack(anchor="w", pady=4)

        self._button(self.fix_tab, "DIAGNOSTICA STEAM", self.steam_diagnostics,
                     COLORS["blue"]).pack(anchor="w", pady=(12, 4))
        self._button(self.fix_tab, "APRI IMPOSTAZIONI DOWNLOAD STEAM",
                     self.open_steam_download_settings, COLORS["purple"]).pack(anchor="w", pady=4)

    def steam_diagnostics(self):
        roots = steam_roots()
        report = ["DIAGNOSTICA STEAM", ""]
        if not roots:
            report.append("Steam non è stato rilevato nei percorsi standard.")
        else:
            report.append(f"Installazioni Steam trovate: {len(roots)}")
            for root in roots:
                report.append(f"\\nCartella: {root}")
                report.append(f"steamapps: {'OK' if (root / 'steamapps').is_dir() else 'MANCANTE'}")
                try:
                    usage = shutil.disk_usage(root)
                    free_gb = usage.free / (1024 ** 3)
                    report.append(f"Spazio libero sul disco: {free_gb:.1f} GB")
                except OSError:
                    report.append("Spazio libero: non disponibile")
        running = False
        try:
            if sys.platform == "win32":
                result = subprocess.run(["tasklist", "/FI", "IMAGENAME eq steam.exe"],
                                        capture_output=True, text=True, timeout=5)
                running = "steam.exe" in result.stdout.casefold()
            elif sys.platform.startswith("linux"):
                result = subprocess.run(["pgrep", "-x", "steam"],
                                        capture_output=True, text=True, timeout=5)
                running = result.returncode == 0
        except (OSError, subprocess.SubprocessError):
            pass
        report.append(f"\\nProcesso Steam: {'in esecuzione' if running else 'non rilevato'}")
        report.append("\\nQuesto controllo è di sola lettura: non elimina cache e non modifica file.")
        messagebox.showinfo("Diagnostica Steam", "\\n".join(report))
        self.status.set("Diagnostica Steam completata (sola lettura).")

    def open_steam_download_settings(self):
        try:
            if sys.platform == "win32":
                os.startfile("steam://open/settings/downloads")
            elif sys.platform.startswith("linux"):
                subprocess.Popen(["xdg-open", "steam://open/settings/downloads"])
            else:
                webbrowser.open("steam://open/settings/downloads")
            self.status.set("Aperta la sezione Download di Steam.")
        except Exception as exc:
            messagebox.showerror(APP, f"Impossibile aprire le impostazioni Download di Steam: {exc}")

    def _build_compat(self):
        self._label(self.compat_tab, text="CONTROLLO COMPATIBILITÀ", bg=COLORS["bg"],
                 fg=COLORS["purple"], font=("TkDefaultFont", 17, "bold")).pack(anchor="w")
        self.compat_text = tk.Text(self.compat_tab, bg=COLORS["panel"], fg=COLORS["text"],
                                   insertbackground="white", relief="flat", wrap="word")
        self.compat_text.pack(fill="both", expand=True, pady=8)
        self._button(self.compat_tab, "ANALIZZA MOD REGISTRATE", self.check_compat, COLORS["purple"]).pack(anchor="w")


    def _build_settings(self):
        self._label(self.settings_tab, text="PERSONALIZZA APP", bg=COLORS["bg"], fg=COLORS["cyan"],
                    font=("TkDefaultFont", 18, "bold")).pack(anchor="w", pady=(0, 12))
        language_panel = self._panel(self.settings_tab, "LINGUA INTERFACCIA", COLORS["purple"])
        language_panel.pack(fill="x", pady=(0, 12))
        row = tk.Frame(language_panel, bg=COLORS["panel"])
        row.pack(fill="x")
        self._label(row, text="Lingua:", bg=COLORS["panel"], fg=COLORS["text"]).pack(side="left", padx=(0, 10))
        language_box = ttk.Combobox(row, textvariable=self.language_name, values=LANGUAGES,
                                    state="readonly", width=18)
        language_box.pack(side="left")
        language_box.bind("<<ComboboxSelected>>", self.apply_language)
        self._label(language_panel, text="Le modifiche vengono salvate sul computer e applicate al riavvio.",
                    bg=COLORS["panel"], fg=COLORS["muted"]).pack(anchor="w", pady=(8, 0))

        wallpaper_panel = self._panel(self.settings_tab, "SFONDO PERSONALIZZATO", COLORS["pink"])
        wallpaper_panel.pack(fill="x", pady=(0, 12))
        self.wallpaper_status = self._label(wallpaper_panel, text="Nessuna immagine selezionata.",
                                           bg=COLORS["panel"], fg=COLORS["text"])
        self.wallpaper_status.pack(anchor="w", pady=(0, 8))
        actions = tk.Frame(wallpaper_panel, bg=COLORS["panel"])
        actions.pack(fill="x")
        self._button(actions, "SCEGLI IMMAGINE…", self.choose_wallpaper, COLORS["blue"]).pack(side="left")
        self._button(actions, "RIMUOVI SFONDO", self.clear_wallpaper, COLORS["red"]).pack(side="left", padx=8)
        self._label(wallpaper_panel,
                    text="Scegli un'immagine dal tuo computer (PNG, JPG, GIF, BMP o WebP). Il percorso viene salvato solo sul tuo dispositivo.",
                    bg=COLORS["panel"], fg=COLORS["muted"], wraplength=900, justify="left").pack(anchor="w", pady=(8, 0))

        privacy = self._panel(self.settings_tab, "PRIVACY", COLORS["yellow"])
        privacy.pack(fill="x")
        self._label(privacy,
                    text="Lingua e sfondo sono salvati in un file settings.json nella cartella dati locale dell'app. L'immagine non viene caricata online.",
                    bg=COLORS["panel"], fg=COLORS["muted"], wraplength=900, justify="left").pack(anchor="w")

    def scan_games(self):
        self.games.clear()
        self.game_ids.clear()
        for root in steam_roots():
            for lib in steam_libraries(root):
                apps = lib / "steamapps"
                if apps.is_dir():
                    for manifest in apps.glob("appmanifest_*.acf"):
                        try:
                            raw = manifest.read_text(errors="ignore")
                            match = re.search(r'"name"\s+"([^"]+)"', raw)
                            appid_match = re.fullmatch(r"appmanifest_(\d+)\.acf", manifest.name)
                            if match:
                                name = match.group(1)
                                appid = appid_match.group(1) if appid_match else "?"
                                game_path = apps / "common" / name
                                if game_path.is_dir():
                                    self.games[name] = game_path
                                    self.game_ids[name] = appid
                        except OSError:
                            pass
        for appid, item in self.manual_games.items():
            try:
                game_path = Path(item.get("path", ""))
                name = item.get("name") or game_path.name
                if game_path.is_dir():
                    self.games[name] = game_path
                    self.game_ids[name] = str(appid)
            except (OSError, TypeError):
                continue
        self.render_games()
        self.status.set(f"Libreria aggiornata: {len(self.games)} giochi.")

    def render_games(self):
        self.game_list.delete(0, "end")
        self.game_labels.clear()
        query = self.game_filter.get().casefold().strip()
        for name in sorted(self.games):
            appid = self.game_ids.get(name, "LOCAL")
            display = f"{appid}  |  {name}"
            if query in name.casefold() or query in str(appid).casefold():
                self.game_list.insert("end", display)
                self.game_labels[display] = name
        if not self.game_labels:
            self.game_list.insert("end", "Nessun gioco corrispondente. Usa AGGIUNGI CON APPID o AGGIUNGI CARTELLA.")

    def selected_game(self):
        sel = self.game_list.curselection()
        if not sel:
            return None
        name = self.game_labels.get(self.game_list.get(sel[0]))
        return self.games.get(name) if name else None

    def add_game_by_id(self):
        appid = simpledialog.askstring("Aggiungi gioco", "Inserisci lo Steam AppID numerico:")
        if appid is None:
            return
        appid = appid.strip()
        if not appid.isdigit():
            return messagebox.showwarning(APP, "L'AppID deve contenere solo numeri.")
        folder = filedialog.askdirectory(title="Seleziona la cartella di installazione del gioco")
        if not folder:
            return
        path = Path(folder).resolve()
        self.manual_games[appid] = {"name": path.name, "path": str(path)}
        write_game_library(self.manual_games)
        self.scan_games()
        self.status.set(f"Gioco {path.name} aggiunto con AppID {appid}.")

    def add_game_folder(self):
        folder = filedialog.askdirectory(title="Seleziona la cartella del gioco")
        if not folder:
            return
        path = Path(folder).resolve()
        local_id = "LOCAL-" + re.sub(r"[^A-Za-z0-9_-]", "-", path.name)[:40]
        self.manual_games[local_id] = {"name": path.name, "path": str(path)}
        write_game_library(self.manual_games)
        self.scan_games()
        self.status.set(f"Gioco locale aggiunto: {path.name}.")

    def _enable_drop(self, widget):
        if DND_FILES is None:
            widget.configure(text=widget.cget("text") + "  •  Trascinamento non disponibile: usa il pulsante IMPORTA.")
            return
        try:
            widget.drop_target_register(DND_FILES)
            widget.dnd_bind("<<Drop>>", self.on_drop)
        except (AttributeError, tk.TclError):
            widget.configure(text=widget.cget("text") + "  •  Usa il pulsante IMPORTA se il drag-and-drop non è supportato.")

    def on_drop(self, event):
        try:
            dropped = self.tk.splitlist(event.data)
        except tk.TclError:
            dropped = [event.data]
        for raw in dropped:
            path = Path(str(raw).strip())
            if path.is_dir():
                self.import_folder(path)
            elif path.is_file() and path.suffix.casefold() == ".zip":
                self.install_zip_file(path)
            elif path.is_file() and path.suffix.casefold() == ".lua":
                self.import_lua_files([path])
            else:
                messagebox.showwarning(APP, f"Elemento non supportato: {path.name}")

    def import_folder_dialog(self):
        folder = filedialog.askdirectory(title="Seleziona la cartella che contiene mod o script Lua")
        if folder:
            self.import_folder(Path(folder))

    def import_lua_folder_dialog(self):
        folder = filedialog.askdirectory(title="Seleziona una cartella di script Lua")
        if folder:
            self.import_lua_folder(Path(folder))

    def import_folder(self, folder):
        folder = Path(folder).resolve()
        files = [p for p in folder.rglob("*") if p.is_file()]
        if not files:
            return messagebox.showinfo(APP, "La cartella non contiene file.")
        if all(p.suffix.casefold() == ".lua" for p in files):
            if messagebox.askyesno(
                "Importazione Lua",
                "La cartella contiene solo script Lua. Vuoi copiarli nel Catalogo Lua?\n"
                "Scegli No per installarli come mod nel gioco selezionato."
            ):
                self.import_lua_folder(folder)
                return
        self.install_folder_as_mod(folder)

    def import_lua_folder(self, folder):
        folder = Path(folder).resolve()
        files = [p for p in folder.rglob("*.lua") if p.is_file()]
        if not files:
            return messagebox.showinfo(APP, "Nessun file .lua trovato nella cartella.")
        destination = LUA_DIR / folder.name
        planned = [(p, destination / p.relative_to(folder)) for p in files]
        conflicts = [str(dst.relative_to(LUA_DIR)) for _, dst in planned if dst.exists()]
        if conflicts:
            return messagebox.showwarning(APP, "Alcuni file esistono già: " + ", ".join(conflicts[:5]))
        copied = []
        try:
            for source, target in planned:
                if not inside(source, folder):
                    raise ValueError("Percorso Lua non valido.")
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
                copied.append(target)
        except Exception as exc:
            for target in copied:
                target.unlink(missing_ok=True)
            return messagebox.showerror(APP, str(exc))
        self.refresh_lua()
        self.status.set(f"Importati {len(copied)} script Lua nel catalogo. Non sono stati eseguiti.")

    def install_folder_as_mod(self, folder):
        game = self.selected_game()
        if not game or not game.is_dir():
            return messagebox.showinfo(APP, "Seleziona prima un gioco nella Libreria Giochi.")
        files = [p for p in folder.rglob("*") if p.is_file()]
        planned = []
        for source in files:
            if not inside(source, folder):
                return messagebox.showerror(APP, "La cartella contiene un percorso non consentito.")
            relative = source.relative_to(folder)
            target = game / relative
            if target == game or not inside(target, game):
                return messagebox.showerror(APP, "Percorso di installazione non valido.")
            planned.append((source, target))
        conflicts = [str(dst.relative_to(game)) for _, dst in planned if dst.exists()]
        if conflicts:
            return messagebox.showwarning(
                APP, "Non ho copiato nulla: alcuni file esistono già nel gioco: " + ", ".join(conflicts[:6])
            )
        if not messagebox.askyesno(
            APP, f"Installare {len(planned)} file dalla cartella '{folder.name}' in '{game.name}'?"
        ):
            return
        added = []
        try:
            for source, target in planned:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
                added.append(str(target))
            base = re.sub(r"[^a-zA-Z0-9_-]", "_", folder.name) or "cartella"
            key = base + f"-{len(self.mods) + 1}"
            while key in self.mods:
                key += "_"
            self.mods[key] = {
                "name": folder.name, "game": game.name, "game_path": str(game.resolve()),
                "files": added, "enabled": True
            }
            write_manifest(self.mods)
            self.refresh_mods()
            self.status.set(f"Cartella importata come mod: {folder.name}")
            messagebox.showinfo(APP, f"Installati {len(added)} file. La compatibilità dipende dal gioco.")
        except Exception as exc:
            for raw in added:
                try:
                    Path(raw).unlink(missing_ok=True)
                except OSError:
                    pass
            messagebox.showerror(APP, str(exc))

    def run_selected_fixes(self):
        selected = [callback for var, callback in self.fix_vars.values() if var.get()]
        if not selected:
            return messagebox.showinfo(APP, "Seleziona almeno un fix o strumento.")
        for callback in selected:
            try:
                callback()
            except Exception as exc:
                messagebox.showwarning(APP, str(exc))
        self.status.set(f"Eseguiti {len(selected)} strumenti selezionati manualmente.")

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
        archive = filedialog.askopenfilename(filetypes=[("Archivio ZIP", "*.zip")])
        if archive:
            self.install_zip_file(Path(archive))

    def install_zip_file(self, archive):
        game = self.selected_game()
        if not game or not game.is_dir():
            return messagebox.showinfo(APP, "Seleziona prima un gioco nella Libreria Giochi.")
        archive = Path(archive)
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
            base = re.sub(r"[^a-zA-Z0-9_-]", "_", archive.stem) or "mod"
            key = base + f"-{len(self.mods) + 1}"
            while key in self.mods:
                key += "_"
            self.mods[key] = {"name": archive.stem, "game": game.name,
                              "game_path": str(game.resolve()), "files": added, "enabled": True}
            write_manifest(self.mods)
            self.refresh_mods()
            self.status.set(f"Mod installata: {archive.name}")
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
        self.import_lua_files([Path(raw) for raw in files])

    def import_lua_files(self, files):
        copied = 0
        for src in files:
            if src.is_file() and src.suffix.casefold() == ".lua":
                dest = LUA_DIR / src.name
                if not dest.exists():
                    shutil.copy2(src, dest)
                    copied += 1
        self.refresh_lua()
        self.status.set(f"Catalogo Lua aggiornato: {copied} script importati. Gli script non vengono eseguiti.")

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
