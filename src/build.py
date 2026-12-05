from configuration.folders import BIN_FOLDER
import argparse
import os
import sys
from pathlib import Path
import time
import shutil,subprocess
sys.path.append(str(Path(__file__).resolve().parent / 'src'))

from builder.Boriel2Downloader import ensure_boriel2_compiler
from builder.Builder import Builder 
from builder.helper import *

if os.getenv('VIRTUAL_ENV') is None:
    print("Please activate the virtual environment before running this script.")
    sys.exit(1)

verbose = False

totalExecutionTime = 0

python_executable = str(Path(sys.executable)) + " "

TILED_SCRIPT = BIN_FOLDER / "tiled-build.py"

alternativeCompiler = r"C:\Users\rault\Downloads\zxbasic-v1.19-beta11-win32\zxbasic\zxbc.exe"
# alternativeCompiler = r"C:\Users\rault\Downloads\zxbasic-v1.19.0-beta10-win32\zxbasic\zxbc.exe"
useAlternativeCompiler = False

def tiledBuild():
    runPythonScriptFile(str(TILED_SCRIPT))

def hudScrToPng():
    from builder.helper import scrToPng
    scrToPng(str(ASSETS_FOLDER / "screens/hud.scr"), str(ASSETS_FOLDER / "screens/hud.png"))

def buildingFilesAndConfig(title_scr=None):
    return Builder().execute(title_scr=title_scr)

def compilingGame(use_boriel2=False):
    if use_boriel2:
        compiler = f'"{ensure_boriel2_compiler()}"'
    elif useAlternativeCompiler:
        compiler = f'"{alternativeCompiler}"'
    else:
        compiler = "zxbc"

    runCommand(compiler + " --version")
    runCommand(compiler + " -W160 -W170 -W130 -W190 -W150 -W100 -H 128 --heap-address 23755 -S 24120 -O 4 \"" + str(Path("boriel/main.bas")) + "\" --mmap \"" + str(OUTPUT_FOLDER / "map.txt") + "\" -D HIDE_LOAD_MSG -o \"" + str(OUTPUT_FOLDER / "main.bin") + "\"")
    if getEnabled128K():
        runCommand(compiler + " -W160 -W170 -W130 -W190 -W150 -W100 -H 64 -S 49152 -O 4 \"" + str(Path("boriel/menu128.bas")) + "\" -o \"" + str(OUTPUT_FOLDER / "menu.bin") + "\"")

def checkMemory():
    runPythonScriptFile(str(BIN_FOLDER / "check-memory.py"))

def tapsBuild(outputFile):    
    # runCommand("zxbin2tap \"" + str(BIN_FOLDER / "loader.bin") + "\" \"" + str(OUTPUT_FOLDER / "loader.tap") + "\" 10 --header \"" + getProjectName() + "\" --block_type 1")
    runCommand("zxbin2tap \"" + str(OUTPUT_FOLDER / "loading.bin") + "\" \"" + str(OUTPUT_FOLDER / "loading.tap") + "\" 16384")
    runCommand("zxbin2tap \"" + str(OUTPUT_FOLDER / "main.bin") + "\" \"" + str(OUTPUT_FOLDER / "main.tap") + "\" 24120")

    if getEnabled128K():
        runCommand("zxbin2tap \"" + str(OUTPUT_FOLDER / "title.scr.zx0") + "\" \"" + str(OUTPUT_FOLDER / "title.tap") + "\" 49152")
        runCommand("zxbin2tap \"" + str(OUTPUT_FOLDER / "ending.scr.zx0") + "\" \"" + str(OUTPUT_FOLDER / "ending.tap") + "\" 16384")
        runCommand("zxbin2tap \"" + str(OUTPUT_FOLDER / "hud.scr.zx0") + "\" \"" + str(OUTPUT_FOLDER / "hud.tap") + "\" 24120")
        input_files = [
            str(BIN_FOLDER / "loader.tap"),
            str(OUTPUT_FOLDER / "loading.tap"),
            str(OUTPUT_FOLDER / "main.tap"),
            str(ASSETS_FOLDER / "fx/fx.tap"),
            str(OUTPUT_FOLDER / "files.tap"),
            str(BIN_FOLDER / "vtplayer.tap"),
            str(OUTPUT_FOLDER / "music.tap"),
            str(OUTPUT_FOLDER / "music-title.tap"),
            str(OUTPUT_FOLDER / "music2.tap"),
            str(OUTPUT_FOLDER / "music3.tap"),
            str(OUTPUT_FOLDER / "music-ending.tap"),
            str(OUTPUT_FOLDER / "music-gameover.tap"),
            str(OUTPUT_FOLDER / "music-stage-clear.tap"),
            str(OUTPUT_FOLDER / "music-intro.tap"),
            str(OUTPUT_FOLDER / "title.tap"),
            str(OUTPUT_FOLDER / "ending.tap"),
            str(OUTPUT_FOLDER / "hud.tap")
        ]

        if not getMusicEnabled():
            input_files.remove(str(BIN_FOLDER / "vtplayer.tap"))
            input_files.remove(str(OUTPUT_FOLDER / "music.tap"))
            input_files.remove(str(OUTPUT_FOLDER / "music-title.tap"))
            input_files.remove(str(OUTPUT_FOLDER / "music2.tap"))
            input_files.remove(str(OUTPUT_FOLDER / "music3.tap"))
            input_files.remove(str(OUTPUT_FOLDER / "music-ending.tap"))
            input_files.remove(str(OUTPUT_FOLDER / "music-gameover.tap"))
            input_files.remove(str(OUTPUT_FOLDER / "music-stage-clear.tap"))
            input_files.remove(str(OUTPUT_FOLDER / "music-intro.tap"))
        else:
            if not musicExists("title"):
                input_files.remove(str(OUTPUT_FOLDER / "music-title.tap"))
            
            if not musicExists("music2"):
                input_files.remove(str(OUTPUT_FOLDER / "music2.tap"))

            if not musicExists("music3"):
                input_files.remove(str(OUTPUT_FOLDER / "music3.tap"))
            
            if not musicExists("ending"):
                input_files.remove(str(OUTPUT_FOLDER / "music-ending.tap"))
            
            if not musicExists("gameover"):
                input_files.remove(str(OUTPUT_FOLDER / "music-gameover.tap"))
            
            if not musicExists("stage-clear"):
                input_files.remove(str(OUTPUT_FOLDER / "music-stage-clear.tap"))
            
            if not musicExists("intro"):
                input_files.remove(str(OUTPUT_FOLDER / "music-intro.tap"))

        if screenExists("intro"):
            runCommand("zxbin2tap \"" + str(OUTPUT_FOLDER / "intro.scr.zx0") + "\" \"" + str(OUTPUT_FOLDER / "intro.tap") + "\" 49152")
            input_files.append(OUTPUT_FOLDER / "intro.tap")
        
        if screenExists("gameover"):
            runCommand("zxbin2tap \"" + str(OUTPUT_FOLDER / "gameover.scr.zx0") + "\" \"" + str(OUTPUT_FOLDER / "gameover.tap") + "\" 49152")
            input_files.append(OUTPUT_FOLDER / "gameover.tap")
        
        if os.path.isfile(OUTPUT_FOLDER / "menu.bin"):
            runCommand("zxbin2tap \"" + str(OUTPUT_FOLDER / "menu.bin") + "\" \"" + str(OUTPUT_FOLDER / "menu.tap") + "\" 49152 --header menu")
            input_files.append(OUTPUT_FOLDER / "menu.tap")

        if os.path.isfile(OUTPUT_FOLDER / "texts.bin"):
            runCommand("zxbin2tap \"" + str(OUTPUT_FOLDER / "texts.bin") + "\" \"" + str(OUTPUT_FOLDER / "texts.tap") + "\" 53248 --header texts")
            input_files.append(OUTPUT_FOLDER / "texts.tap")
    else:
        input_files = [
            str(OUTPUT_FOLDER / "loader.tap"),
            str(OUTPUT_FOLDER / "loading.tap"),
            str(OUTPUT_FOLDER / "main.tap"),
            str(ASSETS_FOLDER / "fx/fx.tap"),
            str(OUTPUT_FOLDER / "files.tap"),
        ]

    concatenateFiles(outputFile.with_suffix(".tap"), input_files)

def snaBuild(outputFile):
    # Find tap2sna.py next to the current Python executable so it always
    # uses the venv interpreter, regardless of PATH configuration.
    tap2sna_script = Path(sys.executable).parent / "tap2sna.py"
    tap2sna_arg = f'"{tap2sna_script}"' if tap2sna_script.exists() else "-m skoolkit.tap2sna"
    runPythonScript(f'{tap2sna_arg} --sim-load-config machine=128 "{outputFile.with_suffix(".tap")}" "{outputFile.with_suffix(".z80")}"')

def exeBuild(outputFile):
    concatenateFiles(outputFile.with_suffix(".exe"), [BIN_FOLDER / "spectral.exe", outputFile.with_suffix(".z80")])
    concatenateFiles(outputFile.with_name(getProjectFileName() + "-RF").with_suffix(".exe"), [BIN_FOLDER / "spectral-rf.exe", outputFile.with_suffix(".z80")])

def macBuild(outputFile):
    z=outputFile.with_suffix(".z80")
    for s in("","-RF"):
        src=BIN_FOLDER/("spectral.app" if s=="" else "spectral-rf.app")
        d=DIST_FOLDER/f"{getProjectFileName()}{s}.app"
        shutil.rmtree(d,ignore_errors=True);shutil.copytree(src,d)
        m=d/"Contents"/"MacOS";shutil.move(m/"spectral",m/"spectral.bin")
        (m/"spectral").write_text(f'''#!/bin/bash
DIR="$(cd "$(dirname "$0")"&&pwd)"
"$DIR/spectral.bin" -a "$DIR/{getProjectFileName()}.z80"
''')
        shutil.copy2(z,m/f"{getProjectFileName()}.z80")
        if os.name != 'nt':
            for p in(m/"spectral.bin",m/"spectral"):subprocess.run(["chmod","+x",str(p)])

def linuxBuild(outputFile):
    concatenateFiles(outputFile.with_suffix(".linux"), [BIN_FOLDER / "spectral.linux", outputFile.with_suffix(".z80")])
    concatenateFiles(outputFile.with_name(getProjectFileName() + "-RF").with_suffix(".linux"), [BIN_FOLDER / "spectral-rf.linux", outputFile.with_suffix(".z80")])
    #check if os is not windows to run chmod
    if os.name != 'nt':
        runCommand("chmod +x \"" + str(outputFile.with_name(getProjectFileName() + "-RF").with_suffix(".linux")) + "\"")
        runCommand("chmod +x \"" + str(outputFile.with_suffix(".linux")) + "\"")

def distBuild():
    outputFolder = DIST_FOLDER
    language = os.getenv("ZXSGM_I18N_FOLDER", "default")
    if language != "default":
        if not os.path.exists(DIST_FOLDER / language):
            os.makedirs(DIST_FOLDER / language)
        outputFolder = DIST_FOLDER / language

    outputFile = outputFolder / getProjectFileName()
    tapsBuild(outputFile)
    snaBuild(outputFile)
    z80File = outputFile.with_suffix(".z80")
    if not z80File.exists():
        raise RuntimeError(
            f"Z80 snapshot not created: {z80File}\n"
            "Make sure 'skoolkit' is installed in the virtual environment "
            "and the TAP file loaded correctly."
        )
    exeBuild(outputFile)
    linuxBuild(outputFile)
    macBuild(outputFile)


def removeTempFiles():
    # Evitar borrar sprites.png ya que ahora se genera en OUTPUT_FOLDER y se usa para previews
    if not os.path.isdir(OUTPUT_FOLDER):
        return
    for file in os.listdir(OUTPUT_FOLDER):
        if file == "sprites.png":
            continue
        if file.endswith(".zx0") or file.endswith(".bin") or file.endswith(".tap") or file.endswith(".bas"):
            try:
                os.remove(os.path.join(OUTPUT_FOLDER, file))
            except Exception:
                pass

def build(verbose = False, title_scr = None, use_boriel2 = False):
    global totalExecutionTime
    totalExecutionTime = 0

    setVerbose(verbose)
    title_scr = title_scr or os.getenv("ZXSGM_TITLE_SCR")
    use_boriel2 = use_boriel2 or os.getenv("ZXSGM_BORIEL2", "").lower() in ("1", "true", "yes")

    language = os.getenv("ZXSGM_I18N_FOLDER", "default")
    if language == "default":
        language = "EN"

    print(f"Compiling for language: {language}\n")
    if title_scr:
        print(f"Using custom title screen: {title_scr}\n")
    if use_boriel2:
        print("Using Boriel ZX Basic 2.0 compiler\n")

    executeFunction(removeTempFiles, "Removing temporary files")
    executeFunction(tiledExport, "Exporting game from Tiled")
    executeFunction(hudTiledExport, "Exporting HUD from Tiled")
    executeFunction(hudScrToPng, "Converting HUD screen to PNG")
    executeFunction(tiledBuild, "Building Tiled maps")
    sizes = executeFunction(lambda: buildingFilesAndConfig(title_scr), "Building files and config")
    executeFunction(lambda: compilingGame(use_boriel2), "Compiling game")
    if getEnabled128K():
        executeFunction(checkMemory, "Checking memory")
    executeFunction(distBuild, "Building TAP, Z80 and EXE files")
    if not verbose:
        executeFunction(removeTempFiles, "Removing temporary files")

    print("\nTotal execution time: " + f"{totalExecutionTime:.2f}s")

    print("============================================\n")

    print("MEMORY USAGE:\n")

    if getEnabled128K():
        sizes.printAllSizesByMemoryBankFor128()
        mode = "128K"
    else:
        sizes.printAllSizesByMemoryBankFor48()
        mode = "48K"
    
    print("\nFor more detailed information about memory check bank charts (png) in dist folder.\n")

    print("Game compiled for " + mode + " successfully at dist/" + getProjectFileName() + ".tap!.\n")

def buildFromStudio(verbose = False, title_scr = None, use_boriel2 = False):
    global totalExecutionTime
    totalExecutionTime = 0

    setVerbose(verbose)
    title_scr = title_scr or os.getenv("ZXSGM_TITLE_SCR")
    use_boriel2 = use_boriel2 or os.getenv("ZXSGM_BORIEL2", "").lower() in ("1", "true", "yes")

    print(f"Compiling for language: {os.getenv('ZXSGM_I18N_FOLDER', 'default')}\n")
    if title_scr:
        print(f"Using custom title screen: {title_scr}\n")
    if use_boriel2:
        print("Using Boriel ZX Basic 2.0 compiler\n")

    executeFunction(hudScrToPng, "Converting HUD screen to PNG")
    executeFunction(tiledBuild, "Building Tiled maps")
    sizes = executeFunction(lambda: buildingFilesAndConfig(title_scr), "Building files and config")
    executeFunction(lambda: compilingGame(use_boriel2), "Compiling game")
    if getEnabled128K():
        executeFunction(checkMemory, "Checking memory")
    executeFunction(distBuild, "Building TAP, Z80 and EXE files")
    if not verbose:
        executeFunction(removeTempFiles, "Removing temporary files")

    print("\nTotal execution time: " + f"{totalExecutionTime:.2f}s")

    print("============================================\n")

    print("MEMORY USAGE:\n")

    if getEnabled128K():
        sizes.printAllSizesByMemoryBankFor128()
        mode = "128K"
    else:
        sizes.printAllSizesByMemoryBankFor48()
        mode = "48K"
    
    print("\nFor more detailed information about memory check bank charts (png) in dist folder.\n")

    print("Game compiled for " + mode + " successfully at dist/" + getProjectFileName() + ".tap!.\n")

def executeFunction(function, message):
    global totalExecutionTime

    print(message, end="", flush=True)  # Forzar el vaciado del búfer
    start_time = time.time()
    result = function()
    end_time = time.time()
    elapsed_time = end_time - start_time
    totalExecutionTime += elapsed_time
    padding = 33 - len(message)

    elapsedTimeLenght = len(f"{elapsed_time:.2f}s")

    paddingElapsed = 8 - elapsedTimeLenght

    print("." * padding + "OK!" + " " * paddingElapsed + f"{elapsed_time:.2f}s", flush=True)  # Forzar el vaciado del búfer

    return result

def printSizes(sizes):
    print("Sizes:")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build ZX Game Maker project.")
    parser.add_argument("--title-scr", dest="title_scr", default=None, help="Ruta o nombre de archivo .scr personalizado para usar como pantalla de título (en lugar de title.scr).")
    parser.add_argument("--boriel2", dest="use_boriel2", action="store_true", help="Compilar usando Boriel ZX Basic 2.0 (lo descarga automáticamente en bin/boriel-2.0 si no existe).")
    parser.add_argument("--lang", dest="lang", default=None, help="Carpeta de idioma (equivalente a ZXSGM_I18N_FOLDER).")
    parser.add_argument("--verbose", "-v", action="store_true", help="Mostrar salida detallada y conservar archivos temporales.")
    parser.add_argument("--studio", action="store_true", help="Ejecutar flujo buildFromStudio.")
    args = parser.parse_args()

    if args.lang:
        os.environ["ZXSGM_I18N_FOLDER"] = args.lang

    if args.studio:
        buildFromStudio(verbose=args.verbose, title_scr=args.title_scr, use_boriel2=args.use_boriel2)
    else:
        build(verbose=args.verbose, title_scr=args.title_scr, use_boriel2=args.use_boriel2)
