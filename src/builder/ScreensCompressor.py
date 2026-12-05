from pathlib import Path
import shutil
from builder.helper import *

class ScreensCompressor:
    def execute(self, is128k, title_scr=None):
        self.__compressScreen("title", custom_file=title_scr)
        self.__compressScreen("ending")
        self.__compressScreen("hud")

        if is128k:
            if screenExists("intro"):
                self.__compressScreen("intro")
            if screenExists("gameover"):
                self.__compressScreen("gameover")

        language = os.getenv("ZXSGM_I18N_FOLDER", "default")

        if language == "default":
            shutil.copy(SCREENS_FOLDER / "loading.scr", OUTPUT_FOLDER / "loading.bin")
        else:
            try:
                shutil.copy(SCREENS_FOLDER / language / "loading.scr", OUTPUT_FOLDER / "loading.bin")
            except:
                shutil.copy(SCREENS_FOLDER / "loading.scr", OUTPUT_FOLDER / "loading.bin")

    def __resolveCustomScreen(self, custom_file):
        candidate = Path(custom_file)
        if candidate.is_file():
            return str(candidate.resolve())

        language = os.getenv("ZXSGM_I18N_FOLDER", "default")
        if language != "default":
            lang_candidate = SCREENS_FOLDER / language / custom_file
            if lang_candidate.is_file():
                return str(lang_candidate.resolve())

        screens_candidate = SCREENS_FOLDER / custom_file
        if screens_candidate.is_file():
            return str(screens_candidate.resolve())

        raise FileNotFoundError(f"Custom screen file not found: {custom_file}")

    def __compressScreen(self, screen_name, custom_file=None):
        if custom_file:
            scrFile = self.__resolveCustomScreen(custom_file)
        else:
            scrFile = str((SCREENS_FOLDER / screen_name).with_suffix(".scr"))
            
            language = os.getenv("ZXSGM_I18N_FOLDER", "default")
            if language != "default":
                file = str((SCREENS_FOLDER / language / screen_name).with_suffix(".scr"))
                if Path(file).exists():
                    scrFile = file

        runCommand('"' + str(BIN_FOLDER / getZx0()) + '" "' + scrFile + '" "' + str((OUTPUT_FOLDER / screen_name).with_suffix(".scr.zx0")) + '"')
