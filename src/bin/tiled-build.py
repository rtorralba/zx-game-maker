#!/usr/bin/env python3

import array
import json
import math
from collections import defaultdict
import os
import platform
from pprint import pprint
import subprocess
import sys
import unicodedata
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from builder.transliterate import transliterate

def exitWithErrorMessage(message):
    print('\n\n=====================================================================================')
    sys.exit('ERROR: ' + message + '\n=====================================================================================\n\n')

# Detectar el sistema operativo y en base a el el nombre del ejecutable zx0 
CURRENT_OS = platform.system()
if CURRENT_OS=='Darwin':
    ZX0_EXEC="bin/salvador-mac"
else:
    ZX0_EXEC="bin/salvador"

outputDir = 'output/'

f = open(outputDir + 'maps.json')

data = json.load(f)

# Screens count per row
screenWidth = data['editorsettings']['chunksize']['width']
screenHeight = data['editorsettings']['chunksize']['height']
cellsPerScreen = screenWidth * screenHeight

tileHeight = data['tileheight']
tileWidth = data['tilewidth']

screenPixelsWidth = screenWidth * tileWidth
screenPixelsHeight = screenHeight * tileHeight

spriteTileOffset = 0

maxEnemiesPerScreen = 3
maxAnimatedTilesPerScreen = 6

damageTiles = []
animatedTilesIds = []
ammoTile = 0
keyTile = 0
itemTile = 0
doorTile = "62"
lifeTile = 0
enemyDoorTile = "63"

for tileset in data['tilesets']:
    if tileset['name'] == 'tiles':
        for tile in tileset['tiles']:
            tile_type = tile.get('type') or tile.get('class')
            if tile_type == 'ammo':
                ammoTile = str(tile['id'])
            if tile_type == 'key':
                keyTile = str(tile['id'])
            if tile_type == 'item':
                itemTile = str(tile['id'])
            if tile_type == 'life':
                lifeTile = str(tile['id'])
            if tile_type == 'animated':
                animatedTilesIds.append(tile['id'])
            if tile_type == 'damage':
                damageTiles.append(tile['id'])
            if tile_type == 'animated-damage':
                animatedTilesIds.append(tile['id'])
                damageTiles.append(tile['id'])
    elif tileset['name'] == 'sprites':
        spriteTileOffset = tileset['firstgid']

if spriteTileOffset == 0:
    print('ERROR: Sprite tileset should be called "sprites"')
    exit

# Global properties

currentLanguage = os.getenv("ZXSGM_I18N_FOLDER", "default")

gameName = 'Game Name'
initialLife = 40
goalItems = 2
damageAmount = 5
lifeAmount = 5
bulletDistance = 0
enemiesRespawn = 0
shooting = 1
shouldKillEnemies = 0
enabled128K = 0
hiScore = 0

initialScreen = 2
initialMainCharacterX = 8
initialMainCharacterY = 8

spritesMergeModeXor = 0
spritesWithColors = 0

initTexts = ""

backgroundAttribute = 7

def frequencyToPeriod(freq):
    try:
        val = int(freq)
    except (ValueError, TypeError):
        return 10
    if val <= 0:
        return 0
    table = {1: 50, 2: 25, 3: 17, 4: 13, 5: 10, 6: 8, 7: 6, 8: 5, 9: 4, 10: 2}
    if val in table:
        return table[val]
    if val > 10:
        return min(255, val)
    return max(1, min(255, round(50 / val)))

animatePeriodTile = 10
animatePeriodPlatform = 10

password = ""

gameView = 'side'

killJumpingOnTop = 0

ammo = -1
ammoIncrement = 10

musicEnabled = 0

ink = 7
paper = 0
border = 0

keysEnabled = 1
itemsEnabled = 1

itemsCountdown = 0

useBreakableTile = "disabled"

waitPressKeyAfterLoad = 0

newBeeperPlayer = 1

redefineKeysEnabled = 0

mainCharacterExtraFrame = 1

idleTime = 0

arcadeMode = 0
arcadeModeFirstScreen = 0

jetPackFuel = 0

gravitySpeed = 2
jumpArrayCount = 5
jumpArray = "{-2, -2, -2, -2, -2}"

livesMode = 0

messagesEnabled = 0

laddersEnabled = 1

disableContinuousJump = 0

borderColorItem = 0
borderColorKey = 0
borderColorLife = 0

timerSeconds = 0

finishGameObjective = 0
finishGameEnemy = 0

itemsToOpenDoors = 0
useBreakableTileByTouch = 0
useBreakableTileByTouchFrames = 30

arcadeModeResetOnKill = 0

messagesDefaultPaper = 7
messagesDefaultInk = 0

arcadeShowIntermediateScreen = 0

arcadeModeUseSpriteId = 0

spriteCollisionPixelPerfect = 0

currentStageEnabled = 0

messagesFlashEnabled = 1

arcadeHurryUpSeconds = 0

platformMimicEnabled = 0

mainCharacterInvincible = 0

wallJumpEnabled = 0
dashEnabled = 0
dashAlwaysAvailable = 0

showIdleMessage = 0

swordEnabled = 0
swordKillEnemy = 1

controlledGameSpeed = 0

textsEnabled = 0
textsWindowX = 2
textsWindowY = 4
textsWindowWidth = 28
textsWindowHeight = 12
textsInk = 0
textsPaper = 7

enemyShootEnabled = 0
enemyShootSolidCollide = 0
rectangularMoveEnabled = 0

enemyStoppedShouldLookAtPlayer = 0

arcadeResetAmmoOnScreenClear = 0
arcadeShowBigIntermediateTitle = 0

objectsInheritBackground = 1

if 'properties' in data:
    for property in data['properties']:
        if property['name'] == 'gameName':
            gameName = property['value']
        elif property['name'] == 'goalItems':
            goalItems = property['value']
        elif property['name'] == 'damageAmount':
            damageAmount = property['value']
        elif property['name'] == 'lifeAmount':
            lifeAmount = property['value']
        elif property['name'] == 'initialLife':
            initialLife = property['value']
        elif property['name'] == 'bulletDistance':
            bulletDistance = property['value']
        elif property['name'] == 'enemiesRespawn':
            enemiesRespawn = 1 if property['value'] else 0
        elif property['name'] == 'shooting':
            shooting = 1 if property['value'] else 0
        elif property['name'] == 'shouldKillEnemies':
            shouldKillEnemies = 1 if property['value'] else 0
        elif property['name'] == '128Kenabled':
            enabled128K = 1 if property['value'] else 0
        elif property['name'] == 'hiScore':
            hiScore = 1 if property['value'] else 0
        elif property['name'] == 'maxEnemiesPerScreen':
            if property['value'] < 7:
                maxEnemiesPerScreen = property['value']
            else:
                maxEnemiesPerScreen = 6
        elif property['name'] == 'spritesMergeModeXor':
            spritesMergeModeXor = 1 if property['value'] else 0
        elif property['name'] == 'spritesWithColors':
            spritesWithColors = 1 if property['value'] else 0
        elif property['name'] == 'initTexts':
            initTexts = property['value']
        elif property['name'] == 'backgroundAttribute':
            backgroundAttribute = property['value']
        elif property['name'] in ('animateFrequencyTile', 'animatePeriodTile'):
            animatePeriodTile = frequencyToPeriod(property['value'])
        elif property['name'] in ('animateFrequencyPlatform', 'animatePeriodPlatform'):
            animatePeriodPlatform = frequencyToPeriod(property['value'])
        elif property['name'] == 'password':
            password = property['value']
        elif property['name'] == 'gameView':
            gameView = property['value']
        elif property['name'] == 'killJumpingOnTop':
            killJumpingOnTop = 1 if property['value'] else 0
        elif property['name'] == 'ammo':
            ammo = property['value']
        elif property['name'] == 'ammoIncrement':
            ammoIncrement = property['value']
        elif property['name'] == 'musicEnabled':
            musicEnabled = 1 if property['value'] else 0
        elif property['name'] == 'ink':
            ink = property['value']
        elif property['name'] == 'paper':
            paper = property['value']
        elif property['name'] == 'border':
            border = property['value']
        elif property['name'] == 'waitPressKeyAfterLoad':
            waitPressKeyAfterLoad = 1 if property['value'] else 0
        elif property['name'] == 'keysEnabled':
            keysEnabled = 1 if property['value'] else 0
        elif property['name'] == 'itemsEnabled':
            itemsEnabled = 1 if property['value'] else 0
        elif property['name'] == 'itemsCountdown':
            itemsCountdown = 1 if property['value'] else 0
        elif property['name'] == 'useBreakableTile':
            val = property['value']
            if isinstance(val, bool):
                useBreakableTile = 'all' if val else 'disabled'
            else:
                useBreakableTile = val
        elif property['name'] == 'maxAnimatedTilesPerScreen':
            maxAnimatedTilesPerScreen = property['value']
        elif property['name'] == 'newBeeperPlayer':
            newBeeperPlayer = 1 if property['value'] else 0
        elif property['name'] == 'redefineKeysEnabled':
            redefineKeysEnabled = 1 if property['value'] else 0
        elif property['name'] == 'mainCharacterExtraFrame':
            mainCharacterExtraFrame = 1 if property['value'] else 0
        elif property['name'] == 'idleTime':
            idleTime = property['value']
        elif property['name'] == 'arcadeMode':
            arcadeMode = 1 if property['value'] else 0
        elif property['name'] == 'arcadeModeFirstScreen':
            arcadeModeFirstScreen = property['value']
        elif property['name'] == 'jetPackFuel':
            jetPackFuel = property['value'] 
        elif property['name'] == 'jumpType':
            if property['value'] == 'accelerated':
                jumpArrayCount = 10
                jumpArray = "{-2, -2, -2, -2, -2, 0, 0, 0, 0, 0}"
        elif property['name'] == 'livesMode':
            if property['value'] == 'instant respawn':
                livesMode = 1
            elif property['value'] == 'show graveyard':
                livesMode = 2
        elif property['name'] == 'messagesEnabled':
            messagesEnabled = 1 if property['value'] else 0
        elif property['name'] == 'laddersEnabled':
            laddersEnabled = 1 if property['value'] else 0
        elif property['name'] == 'disableContinuousJump':
            disableContinuousJump = 1 if property['value'] else 0
        elif property['name'] == 'borderColorItem':
            borderColorItem = property['value']
        elif property['name'] == 'borderColorKey':
            borderColorKey = property['value']
        elif property['name'] == 'borderColorLife':
            borderColorLife = property['value']
        elif property['name'] == 'timerSeconds':
            timerSeconds = property['value']
        elif property['name'] == 'finishGameObjective':
            finishGameObjective = property['value']
        elif property['name'] == 'finishGameEnemy':
            finishGameEnemy = property['value']
        elif property['name'] == 'itemsToOpenDoors':
            itemsToOpenDoors = property['value']
        elif property['name'] == 'useBreakableTileByTouch':
            useBreakableTileByTouch = 1 if property['value'] else 0
        elif property['name'] == 'useBreakableTileByTouchFrames':
            useBreakableTileByTouchFrames = property['value']
        elif property['name'] == 'arcadeModeResetOnKill':
            arcadeModeResetOnKill = 1 if property['value'] else 0
        elif property['name'] == 'messagesDefaultPaper':
            messagesDefaultPaper = property['value']
        elif property['name'] == 'messagesDefaultInk':
            messagesDefaultInk = property['value']
        elif property['name'] == 'arcadeShowIntermediateScreen':
            arcadeShowIntermediateScreen = 1 if property['value'] else 0
        elif property['name'] == 'arcadeModeUseSpriteId':
            arcadeModeUseSpriteId = property['value']
        elif property['name'] == 'spriteCollisionPixelPerfect':
            spriteCollisionPixelPerfect = 1 if property['value'] else 0
        elif property['name'] == 'currentStageEnabled':
            currentStageEnabled = 1 if property['value'] else 0
        elif property['name'] == 'messagesFlashEnabled':
            messagesFlashEnabled = 1 if property['value'] else 0
        elif property['name'] == 'arcadeHurryUpSeconds':
            arcadeHurryUpSeconds = property['value']
        elif property['name'] == 'platformMimicEnabled':
            platformMimicEnabled = 1 if property['value'] else 0
        elif property['name'] == 'mainCharacterInvincible':
            mainCharacterInvincible = 1 if property['value'] else 0
        elif property['name'] == 'wallJumpEnabled':
            wallJumpEnabled = 1 if property['value'] else 0
        elif property['name'] == 'dashEnabled':
            dashEnabled = 1 if property['value'] else 0
        elif property['name'] == 'dashAlwaysAvailable':
            dashAlwaysAvailable = 1 if property['value'] else 0
        elif property['name'] == 'swordEnabled':
            swordEnabled = 1 if property['value'] else 0
        elif property['name'] == 'showIdleMessage':
            showIdleMessage = 1 if property['value'] else 0
        elif property['name'] == 'swordKillEnemy':
            swordKillEnemy = 1 if property['value'] else 0
        elif property['name'] == 'controlledGameSpeed':
            controlledGameSpeed = 1 if property['value'] else 0
        elif property['name'] == 'textsEnabled':
            textsEnabled = 1 if property['value'] else 0
        elif property['name'] == 'textsWindowOriginX':
            textsWindowOriginX = property['value']
        elif property['name'] == 'textsWindowOriginY':
            textsWindowOriginY = property['value']
        elif property['name'] == 'textsWindowWidth':
            textsWindowWidth = property['value']
        elif property['name'] == 'textsWindowHeight':
            textsWindowHeight = property['value']
        elif property['name'] == 'textsInk':
            textsInk = property['value']
        elif property['name'] == 'textsPaper':
            textsPaper = property['value']
        elif property['name'] == 'textsWindowX':
            textsWindowX = property['value']
        elif property['name'] == 'textsWindowY':
            textsWindowY = property['value']
        elif property['name'] == 'enemyShootEnabled':
            enemyShootEnabled = 1 if property['value'] else 0
        elif property['name'] == 'enemyShootSolidCollide':
            enemyShootSolidCollide = 1 if property['value'] else 0
        elif property['name'] == 'enemyStoppedShouldLookAtPlayer':
            enemyStoppedShouldLookAtPlayer = 1 if property['value'] else 0
        elif property['name'] == 'arcadeResetAmmoOnScreenClear':
            arcadeResetAmmoOnScreenClear = 1 if property['value'] else 0
        elif property['name'] == 'arcadeShowBigIntermediateTitle':
            arcadeShowBigIntermediateTitle = 1 if property['value'] else 0
        elif property['name'] == 'objectsInheritBackground':
            objectsInheritBackground = 1 if property['value'] else 0

if len(damageTiles) == 0:
    damageTiles.append(0)
 
damageTilesCount = len(damageTiles) - 1 if len(damageTiles) > 0 else 0
animatedTilesIdsCount = len(animatedTilesIds) - 1 if len(animatedTilesIds) > 0 else 0

configStr = "const MAX_ENEMIES_PER_SCREEN as ubyte = " + str(maxEnemiesPerScreen) + "\n"
configStr += "#define MAX_ANIMATED_TILES_PER_SCREEN " + str(maxAnimatedTilesPerScreen - 1) + "\n"
configStr += "const ANIMATED_TILES_COUNT as ubyte = " + str(animatedTilesIdsCount) + "\n"
configStr += "const screenWidth as uinteger = " + str(screenWidth) + "\n"
configStr += "const INITIAL_LIFE as ubyte = " + str(initialLife) + "\n"
configStr += "const MAX_LINE as ubyte = " + str(screenHeight * 2 - 4) + "\n"

if spriteCollisionPixelPerfect == 1:
    configStr += "#DEFINE SPRITE_COLLISION_SIZE 3\n"
else:
    configStr += "#DEFINE SPRITE_COLLISION_SIZE 2\n"

if platformMimicEnabled == 1:
    configStr += "#DEFINE PLATFORM_MIMIC_ENABLED\n"

if wallJumpEnabled == 1:
    configStr += "#DEFINE WALL_JUMP_ENABLED\n"

if dashEnabled == 1:
    configStr += "#DEFINE DASH_ENABLED\n"
    configStr += "Dim dashActive as ubyte = " + str(dashAlwaysAvailable) + "\n"

if swordEnabled == 1:
    configStr += "#DEFINE SWORD_ENABLED\n"
    if swordKillEnemy == 1:
        configStr += "#DEFINE SWORD_KILL_ENEMY\n"

if showIdleMessage == 1:
    configStr += "#DEFINE SHOW_IDLE_MESSAGE\n"

if controlledGameSpeed == 1:
    configStr += "#DEFINE CONTROLLED_GAME_SPEED\n"

if textsEnabled == 1:
    configStr += "#DEFINE TEXTS_ENABLED\n"
    configStr += "const TEXTS_WINDOW_X as ubyte = " + str(textsWindowX) + "\n"
    configStr += "const TEXTS_WINDOW_Y as ubyte = " + str(textsWindowY) + "\n"
    configStr += "const TEXTS_WINDOW_WIDTH as ubyte = " + str(textsWindowWidth) + "\n"
    configStr += "const TEXTS_WINDOW_HEIGHT as ubyte = " + str(textsWindowHeight) + "\n"
    configStr += "const TEXTS_INK as ubyte = " + str(textsInk) + "\n"
    configStr += "const TEXTS_PAPER as ubyte = " + str(textsPaper) + "\n"

if currentStageEnabled == 1:
    configStr += "#DEFINE CURRENT_STAGE_ENABLED\n"

if mainCharacterInvincible == 1:
    configStr += "#DEFINE MAIN_CHARACTER_INVINCIBLE\n"

if livesMode == 1:
    configStr += "#DEFINE LIVES_MODE_ENABLED\n"
    configStr += "#DEFINE LIVES_MODE_RESPAWN\n"
elif livesMode == 2:
    configStr += "#DEFINE LIVES_MODE_ENABLED\n"
    configStr += "#DEFINE LIVES_MODE_GRAVEYARD\n"
else:
    configStr += "const DAMAGE_AMOUNT as ubyte = " + str(damageAmount) + "\n"

configStr += "const LIFE_AMOUNT as ubyte = " + str(lifeAmount) + "\n"
configStr += "const BULLET_DISTANCE as ubyte = " + str(bulletDistance) + "\n"
configStr += "const SHOULD_KILL_ENEMIES as ubyte = " + str(shouldKillEnemies) + "\n"
configStr += "const KEY_TILE as ubyte = " + keyTile + "\n"
configStr += "const ITEM_TILE as ubyte = " + itemTile + "\n"
# configStr += "const DOOR_TILE as ubyte = " + doorTile + "\n"
configStr += "const LIFE_TILE as ubyte = " + lifeTile + "\n"
configStr += "const ANIMATE_PERIOD_TILE as ubyte = " + str(animatePeriodTile) + "\n"
configStr += "#define ANIMATE_PERIOD_PLATFORM " + str(animatePeriodPlatform) + "\n\n"

configStr += "const ITEMS_COUNTDOWN as ubyte = " + str(itemsCountdown) + "\n"
configStr += "dim itemsToFind as ubyte = " + str(goalItems) + "\n"
if itemsCountdown == 1 and not arcadeMode:
    configStr += "const ITEMS_INCREMENT as ubyte = -1\n"
    configStr += "const GOAL_ITEMS as ubyte = 0 \n"
    configStr += "dim currentItems as ubyte = " + str(goalItems) + "\n"
else:
    configStr += "const ITEMS_INCREMENT as ubyte = 1\n"
    configStr += "const GOAL_ITEMS as ubyte = " + str(goalItems) + "\n"
    configStr += "dim currentItems as ubyte = 0\n\n"


# save damage tiles in file .bin instead variable
with open("output/damageTiles.bin", "wb") as f:
    f.write(bytearray(damageTiles))

configStr += "#define ONSCREEN_2x2_SPRITES " + str(maxEnemiesPerScreen + 1) + "\n"

configStr += "const DAMAGE_TILES_COUNT as ubyte = " + str(damageTilesCount) + "\n"

if shooting == 1:
    configStr += "#DEFINE SHOOTING_ENABLED\n"

if newBeeperPlayer == 1:
    configStr += "#DEFINE NEW_BEEPER_PLAYER\n"

if keysEnabled == 1:
    configStr += "#DEFINE KEYS_ENABLED\n"

if itemsEnabled == 1:
    configStr += "#DEFINE ITEMS_ENABLED\n"

configStr += "const BACKGROUND_ATTRIBUTE as ubyte = " + str(backgroundAttribute) + "\n"

if arcadeMode == 1:
    configStr += "#DEFINE ARCADE_MODE\n"
    if arcadeModeResetOnKill == 1:
        configStr += "#DEFINE ARCADE_MODE_RESET_ON_KILL\n"
    if arcadeShowIntermediateScreen == 1:
        configStr += "#DEFINE ARCADE_SHOW_INTERMEDIATE_SCREEN\n"
    if arcadeModeUseSpriteId > 0:
        configStr += "#DEFINE ARCADE_MODE_SPRITE_ID " + str(arcadeModeUseSpriteId) + "\n"
    if arcadeHurryUpSeconds > 0:
        configStr += "#DEFINE HURRY_UP_SECONDS " + str(arcadeHurryUpSeconds) + "\n"

if messagesEnabled == 1:
    configStr += "#DEFINE MESSAGES_ENABLED\n"
    configStr += "Dim messageLoopCounter As Ubyte = 0\n"
    configStr += "#Define MESSAGE_LOOPS_VISIBLE 30\n"
    configStr += "Const MESSAGE_DEFAULT_PAPER As Ubyte = " + str(messagesDefaultPaper) + "\n"
    configStr += "Const MESSAGE_DEFAULT_INK As Ubyte = " + str(messagesDefaultInk) + "\n"
    configStr += "#DEFINE MESSAGES_FLASH_ENABLED " + str(messagesFlashEnabled) + "\n"

if laddersEnabled == 1:
    configStr += "#DEFINE LADDERS_ENABLED\n"

if disableContinuousJump == 1 and gameView == 'side':
    configStr += "#DEFINE DISABLE_CONTINUOUS_JUMP\n"
    configStr += "\n"

if borderColorItem != border and borderColorItem < 8:
    configStr += "#DEFINE BORDER_COLOR_ITEM " + str(borderColorItem) + "\n"

if borderColorKey != border and borderColorKey < 8:
    configStr += "#DEFINE BORDER_COLOR_KEY " + str(borderColorKey) + "\n"

if borderColorLife != border and borderColorLife < 8:
    configStr += "#DEFINE BORDER_COLOR_LIFE " + str(borderColorLife) + "\n"

if len(initTexts) > 0:
    configStr += "#DEFINE INIT_TEXTS\n"
    initTexts = initTexts.split("\n")
    configStr += "dim initTexts(" + str(len(initTexts) - 1) + ") as string\n"
    for idx, text in enumerate(initTexts):
        configStr += "initTexts(" + str(idx) + ") = \"" + transliterate(text) + "\"\n"

configStr += "\n"

if enabled128K == 1:
    configStr += "#DEFINE ENABLED_128k\n"

if hiScore == 1:
    configStr += "#DEFINE HISCORE_ENABLED\n\n"
    configStr += "dim score as uinteger = 0\n"
    configStr += "dim hiScore as uinteger = 0\n"

if spritesMergeModeXor == 1:
    configStr += "#DEFINE MERGE_WITH_XOR\n"

if spritesWithColors == 1:
    configStr += "#DEFINE SPRITES_WITH_COLORS\n"

if len(password) > 0:
    configStr += "#DEFINE PASSWORD_ENABLED\n"
    configStr += "dim password as string = \"" + str(password) + "\"\n"

if gameView == 'overhead':
    configStr += "#DEFINE OVERHEAD_VIEW\n"
else:
    configStr += "#DEFINE SIDE_VIEW\n"

if killJumpingOnTop == 1:
    configStr += "#DEFINE KILL_JUMPING_ON_TOP\n"

if ammo > -1:
    configStr += "#DEFINE AMMO_ENABLED\n"
    configStr += "const INITIAL_AMMO as ubyte = " + str(ammo) + "\n"
    configStr += "dim currentAmmo as ubyte = " + str(ammo) + "\n"
    configStr += "const AMMO_INCREMENT as ubyte = " + str(ammoIncrement) + "\n"

if musicEnabled == 1:
    configStr += "#DEFINE MUSIC_ENABLED\n"

configStr += "const INK_VALUE as ubyte = " + str(ink) + "\n"
configStr += "const PAPER_VALUE as ubyte = " + str(paper) + "\n"
configStr += "const BORDER_VALUE as ubyte = " + str(border) + "\n"

if waitPressKeyAfterLoad == 1:
    configStr += "#DEFINE WAIT_PRESS_KEY_AFTER_LOAD\n"
    configStr += "dim firstLoad as ubyte = 1\n"

if redefineKeysEnabled == 1:
    configStr += "#DEFINE REDEFINE_KEYS_ENABLED\n"

if jetPackFuel > 0:
    configStr += "#DEFINE JETPACK_FUEL "  + str(jetPackFuel) + "\n"

if mainCharacterExtraFrame == 1:
    configStr += "#DEFINE MAIN_CHARACTER_EXTRA_FRAME\n"

if idleTime > 0:
    configStr += "#DEFINE IDLE_ENABLED\n"
    configStr += "const IDLE_TIME as ubyte = " + str(idleTime) + "\n"

if finishGameObjective == 'items' or finishGameObjective == 0:
    configStr += "#define FINISH_GAME_OBJECTIVE_ITEM\n"
elif finishGameObjective == 'killSpecificEnemy':
    if finishGameEnemy == 0:
        exitWithErrorMessage('You must specify the enemyToKill property when finishGameObjective is set to killSpecificEnemy')
    configStr += "#define FINISH_GAME_OBJECTIVE_ENEMY\n"
    configStr += "Dim enemyToKillAlreadyKilled as ubyte = 0\n"
elif finishGameObjective == 'itemsAndKillEnemy':
    if finishGameEnemy == 0:
        exitWithErrorMessage('You must specify the enemyToKill property when finishGameObjective is set to itemsAndKillEnemy')
    configStr += "#define FINISH_GAME_OBJECTIVE_ITEMS_AND_ENEMY\n"
    configStr += "Dim enemyToKillAlreadyKilled as ubyte = 0\n"

configStr += "Const ITEMS_TO_OPEN_DOORS as ubyte = " + str(itemsToOpenDoors) + "\n"

if useBreakableTileByTouch == 1:
    configStr += "#DEFINE USE_BREAKABLE_TILE_BY_TOUCH\n"
    configStr += "Const BREAKABLE_BY_TOUCH_TILE_FRAMES as ubyte = " + str(useBreakableTileByTouchFrames) + "\n"

if objectsInheritBackground == 1:
    configStr += "#DEFINE OBJECTS_INHERIT_BACKGROUND\n"

breakableTilesCount = 0
screenObjectsCount = 0

animatedTilesArray = "{" + ', '.join(str(i) for i in animatedTilesIds) + "}"
configStr += "Dim animatedTiles(ANIMATED_TILES_COUNT) As Ubyte = " + animatedTilesArray + "\n"

breakableByBulletTile = '60'

for layer in data['layers']:
    if layer['type'] == 'tilelayer':
        screensCount = len(layer['chunks'])
        mapRows = layer['height']//screenHeight
        mapCols = layer['width']//screenWidth

        screens = []
        screenObjects = defaultdict(dict)

        collectableTiles = [keyTile, itemTile, doorTile, lifeTile, ammoTile]
        collectableCountByTile = defaultdict(int)

        for idx, screen in enumerate(layer['chunks']):
            screens.append(array.array('B', screen['data']))

            for jdx, cell in enumerate(screen['data']):
                mapX = jdx % screen['width']
                mapY = jdx // screen['width']

                tile = str(cell - 1)

                if tile == breakableByBulletTile:
                    breakableTilesCount += 1

                # screens[idx][mapY][mapX % screenWidth] = tile

                if tile in collectableTiles:
                    collectableCountByTile[tile] += 1
                    screenObjectsCount += 1
                
        print('Collectable items by tile:')
        print({
            'keyTile (' + keyTile + ')': collectableCountByTile[keyTile],
            'itemTile (' + itemTile + ')': collectableCountByTile[itemTile],
            'doorTile (' + doorTile + ')': collectableCountByTile[doorTile],
            'lifeTile (' + lifeTile + ')': collectableCountByTile[lifeTile],
            'ammoTile (' + ammoTile + ')': collectableCountByTile[ammoTile],
            'enemyDoorTile (' + enemyDoorTile + ')': collectableCountByTile[enemyDoorTile]
        })
        print('Total screen objects: ' + str(screenObjectsCount))

configStr += "const MAP_SCREENS_WIDTH_COUNT as ubyte = " + str(mapCols) + "\n"
configStr += "const SCREENS_COUNT as ubyte = " + str(screensCount - 1) + "\n\n"

configStr += "#ifdef SIDE_VIEW\n"
configStr += "  Const jumpStopValue As Ubyte = 255\n"
configStr += "  Dim landed As Ubyte = 1\n"
configStr += "  Dim jumpCurrentKey As Ubyte = jumpStopValue\n"
configStr += "  #ifndef JETPACK_FUEL\n"
configStr += "    Const jumpStepsCount As Ubyte = " + str(jumpArrayCount) + "\n"
configStr += "    Dim jumpArray(jumpStepsCount - 1) As Byte = " + jumpArray + "\n"
configStr += "  #else\n"
configStr += "    Const jumpStepsCount As Ubyte = JETPACK_FUEL\n"
configStr += "    Dim jumpEnergy As Ubyte = jumpStepsCount\n"
configStr += "  #endif\n"
configStr += "#endif\n"

with open("output/screenObjects.bin", "wb") as f:
    f.write(bytearray([0] * (screenObjectsCount) * 4))

configStr += "CONST SCREEN_OBJECTS_COUNT as ubyte = " + str(screenObjectsCount) + "\n"

with open("output/animatedTilesInScreen.bin", "wb") as f:
    for i in range(maxAnimatedTilesPerScreen):
        f.write(bytearray([0, 0, 0]))

# configStr += "dim screenObjectsInitial(" + str(screensCount - 1) + ", 3) as ubyte = { _\n"
# for screen in screenObjects:
#     configStr += '\t{' + str(screenObjects[screen]['item']) + ', ' + str(screenObjects[screen]['key']) + ', ' + str(screenObjects[screen]['door']) + ', ' + str(screenObjects[screen]['life']) + '}, _\n'
# configStr = configStr[:-4]
# configStr += " _\n}\n\n"

configStr += "const SCREEN_LENGTH as uinteger = " + str(len(screens[0]) - 1) + "\n"
configStr += "dim decompressedMap(SCREEN_LENGTH) as ubyte\n"

currentOffset = 0
screenOffsets = []
screenOffsets.append(currentOffset)

if shouldKillEnemies == 1:
    configStr += "#DEFINE SHOULD_KILL_ENEMIES_ENABLED\n"

if enemiesRespawn == 0:
    configStr += "#DEFINE ENEMIES_NOT_RESPAWN_ENABLED\n"

if shouldKillEnemies or enemiesRespawn == 0:
    configStr += "#DEFINE SHOULD_CHECK_SCREENS_WON\n"

with open("output/screensWon.bin", "wb") as f:
    f.write(bytearray([0] * screensCount))

if useBreakableTile == 'all':
    configStr += "#DEFINE USE_BREAKABLE_TILE_ALL\n"
    with open("output/brokenTiles.bin", "wb") as f:
        f.write(bytearray([0] * screensCount))
elif useBreakableTile == 'individual':
    configStr += "#DEFINE USE_BREAKABLE_TILE_INDIVIDUAL\n"
    configStr += "#DEFINE BREAKABLE_TILES_COUNT " + str(breakableTilesCount) + "\n"
    with open("output/brokenTiles.bin", "wb") as f:
        f.write(bytearray([0] * breakableTilesCount * 3))


for idx, screen in enumerate(screens):
    label = 'screen' + str(idx).zfill(3)
    with open(outputDir + label + '.bin', 'wb') as f:
        screen.tofile(f)
    subprocess.run([ZX0_EXEC, outputDir + label + '.bin', outputDir + label + '.bin.zx0'])
    currentOffset += os.path.getsize(outputDir + label + '.bin.zx0')
    screenOffsets.append(currentOffset)

with open(outputDir + "screenOffsets.bin", "wb") as f:
    for offset in screenOffsets:
        f.write(offset.to_bytes(2, byteorder='little'))

# Construct enemies

objects = {}
keys = {}
items = {}

if arcadeMode == 1:
    songsByScreen = {}

enemyIdCounter = 0

texts = defaultdict(dict)

freezeOnSightEnabled = 0
disableShootingScreens = []

for layer in data['layers']:
    if layer['type'] == 'objectgroup':
        for object in layer['objects']:
            xScreenPosition = math.ceil(object['x'] / screenPixelsWidth) - 1
            yScreenPosition = math.ceil(object['y'] / screenPixelsHeight) - 1
            screenId = xScreenPosition + (yScreenPosition * mapCols)

            if object['type'] == 'mainCharacter':
                if initialMainCharacterX == 8 and initialMainCharacterY == 8:
                    initialScreen = screenId
                    initialMainCharacterX = str(int((object['x'] % (tileWidth * screenWidth))) // 4)
                    initialMainCharacterY = str(int((object['y'] % (tileHeight * screenHeight))) // 4)

                    if int(initialMainCharacterX) < 2 or int(initialMainCharacterX) > 60 or int(initialMainCharacterY) < 0 or int(initialMainCharacterY) > 38:
                        exitWithErrorMessage('Main character initial position is out of bounds. X: ' + initialMainCharacterX + ', Y: ' + initialMainCharacterY)
                    
                if arcadeMode == 1:
                    # Voy guardando en un array cuyo indice sea la pantalla y el valor sea la posición de inicio
                    x = int((object['x'] % (tileWidth * screenWidth))) // 4
                    y = int((object['y'] % (tileHeight * screenHeight))) // 4
                    keys[str(screenId)] = [x, y]
            elif object['type'] == 'music1':
                if arcadeMode == 1:
                    songsByScreen[screenId] = 1
            elif object['type'] == 'music2':
                if arcadeMode == 1:
                    songsByScreen[screenId] = 2
                else:
                    configStr += "Const MUSIC_2_SCREEN_ID as Uinteger = " + str(screenId) + "\n"
                    configStr += "Dim music2alreadyPlayed as Ubyte = 0\n"
            elif object['type'] == 'music3':
                if arcadeMode == 1:
                    songsByScreen[screenId] = 3
                else:
                    configStr += "Const MUSIC_3_SCREEN_ID as Uinteger = " + str(screenId) + "\n"
                    configStr += "Dim music3alreadyPlayed as Ubyte = 0\n"
            elif object['type'] == 'ZXSGMEnemy' or object['type'] == 'platform':
                objects[str(object['id'])] = {
                    'name': object['name'],
                    'screenId': screenId,
                    'linIni': str(int((object['y'] % (tileHeight * screenHeight))) // 4),
                    'linEnd': "255",
                    'colIni': str(int((object['x'] % (tileWidth * screenWidth))) // 4),
                    'colEnd': str(int((object['x'] % (tileWidth * screenWidth))) // 4),
                    'tile': str(object['gid'] - spriteTileOffset),
                    'life': '1',
                    'speed': '3',
                    'move': '0',
                    'id': str(enemyIdCounter)
                }

                if finishGameObjective == 'killSpecificEnemy' or finishGameObjective == 'itemsAndKillEnemy':
                    if object['id'] == finishGameEnemy:
                        configStr += "Const ENEMY_TO_KILL as Ubyte = " + str(enemyIdCounter) + "\n"

                enemyIdCounter += 1

                if 'properties' in object and len(object['properties']) > 0:
                    for property in object['properties']:
                        if property['name'] == 'life':
                            objects[str(object['id'])]['life'] = str(property['value'])
                        elif property['name'] == 'speed':
                            if property['value'] in [0, 1, 2, 3]:
                                objects[str(object['id'])]['speed'] = str(property['value'])
                        elif property['name'] == 'move':
                            if property['value'] == 'default':
                                objects[str(object['id'])]['move'] = '0'
                            elif property['value'] == 'defaultWithShot':
                                objects[str(object['id'])]['move'] = '1'
                            elif property['value'] == 'rectangular':
                                objects[str(object['id'])]['move'] = '2'
                                rectangularMoveEnabled = 1
                            elif property['value'] == 'rectangularWithShot':
                                objects[str(object['id'])]['move'] = '3'
                                rectangularMoveEnabled = 1
                            elif property['value'] == 'stalker':
                                objects[str(object['id'])]['move'] = '4'
                            elif property['value'] == 'stalkerWithShot':
                                objects[str(object['id'])]['move'] = '5'
                            elif property['value'] == 'noReturn':
                                objects[str(object['id'])]['move'] = '6'       
                        elif property['name'] == 'freezeOnSight' and property['value']:
                            objects[str(object['id'])]['colEnd'] = '255'
                            freezeOnSightEnabled = 1

            elif object['type'] == 'ZXSGMText':
                has_text = False
                if 'properties' in object:
                    for prop in object['properties']:
                        prop_name = str(prop.get('name', '')).strip().lower()
                        prop_val = transliterate(str(prop.get('value', '')))
                        if prop_name:
                            texts[prop_name][screenId] = prop_val
                            has_text = True
                            if prop_name == 'default' and screenId not in texts['en']:
                                texts['en'][screenId] = prop_val
                            elif prop_name == 'en' and screenId not in texts['default']:
                                texts['default'][screenId] = prop_val
                if not has_text:
                    texts['default'][screenId] = "Text not set"
                    texts['en'][screenId] = "Text not set"
                    texts['es'][screenId] = "Texto sin establecer"
                    texts['pt'][screenId] = "Texto indefinido"
            elif object['type'] == 'ZXSGMPointer':
                # Pointers are processed in a second pass
                pass
            elif object['type'] == 'disableShooting':
                if screenId not in disableShootingScreens:
                    disableShootingScreens.append(screenId)
            else:
                exitWithErrorMessage('Unknown object type ' + object['type'] + '.')
                print(object)

if freezeOnSightEnabled == 1:
    configStr += "#DEFINE FREEZE_ON_SIGHT_ENABLED\n"

if enemyShootEnabled == 1:
    configStr += "#DEFINE ENEMY_SHOOT_ENABLED\n"
    configStr += "Const ENEMY_STOP_FRAMES As Ubyte = 20\n"

if enemyShootSolidCollide == 1:
    configStr += "#DEFINE ENEMY_SHOOT_SOLID_COLLIDE\n"

if rectangularMoveEnabled == 1:
    configStr += "#DEFINE RECTANGULAR_MOVE_ENABLED\n"

if enemyStoppedShouldLookAtPlayer == 1:
    configStr += "#DEFINE ENEMY_STOPPED_SHOULD_LOOK_AT_PLAYER\n"

if arcadeResetAmmoOnScreenClear == 1:
    configStr += "#DEFINE ARCADE_RESET_AMMO_ON_SCREEN_CLEAR\n"

if arcadeShowBigIntermediateTitle == 1:
    configStr += "#DEFINE ARCADE_SHOW_BIG_INTERMEDIATE_TITLE\n"

if len(disableShootingScreens) > 0 and shooting == 1:
    disableShootingScreens.sort()
    configStr += "#DEFINE DISABLE_SHOOTING_SCREENS_ENABLED\n"
    configStr += "Const DISABLE_SHOOTING_SCREENS_COUNT As Ubyte = " + str(len(disableShootingScreens) - 1) + "\n"
    configStr += "Dim disableShootingScreens(DISABLE_SHOOTING_SCREENS_COUNT) As Ubyte = {" + ", ".join(str(s) for s in disableShootingScreens) + "}\n"

# Find end of paths
for layer in data['layers']:
    if layer['type'] == 'objectgroup':
        for object in layer['objects']:
            if 'point' in object and object['point'] == True:
                xScreenPosition = math.ceil(object['x'] / screenPixelsWidth) - 1
                yScreenPosition = math.ceil(object['y'] / screenPixelsHeight) - 1
                screenId = xScreenPosition + (yScreenPosition * mapCols)
                if object['type'] == 'ZXSGMPointer' and 'properties' in object:
                    objects[str(object['properties'][0]['value'])]['linEnd'] = str(int((object['y'] % (tileHeight * screenHeight))) // 4)
                    objects[str(object['properties'][0]['value'])]['colEnd'] = str(int((object['x'] % (tileWidth * screenWidth))) // 4)
                    
if arcadeMode == 1: # Defino el array de posiciones iniciales del personaje principal
    configStr += "dim mainCharactersArray(" + str(screensCount - 1) + ", 1) as ubyte = { _\n"
    for key in keys:
        configStr += '\t{' + str(keys[key][0]) + ', ' + str(keys[key][1]) + '}, _\n'
    configStr = configStr[:-4]
    configStr += " _\n}\n\n"

    configStr += "dim musicPerScreenArray(" + str(screensCount - 1) + ") as ubyte = { _\n"
    for i in range(screensCount):
        if i in songsByScreen:
            configStr += "    " + str(songsByScreen[i]) + ", _\n"
        else:
            configStr += "    0, _\n"
    configStr = configStr[:-4]
    configStr += " _\n}\n\n"

screenEnemies = defaultdict(dict)

for enemyId in objects:
    enemy = objects[enemyId]
    if len(screenEnemies[enemy['screenId']]) == 0:
        screenEnemies[enemy['screenId']] = []
    screenEnemies[enemy['screenId']].append(enemy)

enemiesPerScreen = []

if arcadeMode == 1:
    if arcadeModeFirstScreen != 0:
        initialScreen = arcadeModeFirstScreen
    else:
        initialScreen = 0

configStr += "const INITIAL_SCREEN as ubyte = " + str(initialScreen) + "\n"
configStr += "const INITIAL_MAIN_CHARACTER_X as ubyte = " + str(initialMainCharacterX) + "\n"
configStr += "const INITIAL_MAIN_CHARACTER_Y as ubyte = " + str(initialMainCharacterY) + "\n"

enemiesArray = []

for layer in data['layers']:
    if layer['type'] == 'tilelayer':
        for idx, screen in enumerate(layer['chunks']):
            arrayBuffer = []
            if idx in screenEnemies:
                screen = screenEnemies[idx]
                enemiesPerScreen.append(0)
                for i in range(maxEnemiesPerScreen):
                    if i <= len(screen) - 1:
                        enemy = screen[i]
                        if (int(enemy['colIni']) < int(enemy['colEnd'])):
                            horizontalDirection = '255'
                        else:
                            horizontalDirection = '1'

                        if (int(enemy['linIni']) > int(enemy['linEnd'])):
                            verticalDirection = '1'
                        else:
                            verticalDirection = '255'

                        enemiesPerScreen[idx] = enemiesPerScreen[idx] + 1
                        arrayBuffer.append(int(enemy['tile']))
                        arrayBuffer.append(int(enemy['linIni']))
                        arrayBuffer.append(int(enemy['colIni']))
                        arrayBuffer.append(int(enemy['linEnd']))
                        arrayBuffer.append(int(enemy['colEnd']))
                        arrayBuffer.append(int(horizontalDirection))
                        arrayBuffer.append(int(enemy['linIni']))
                        arrayBuffer.append(int(enemy['colIni']))
                        arrayBuffer.append(int(enemy['life']))
                        arrayBuffer.append(int(enemy['move']))
                        arrayBuffer.append(int(verticalDirection))                  
                        arrayBuffer.append(int(enemy['speed']))
                        arrayBuffer.append(int(enemy['id']))               
                    else:
                        arrayBuffer.append(0)
                        arrayBuffer.append(0)
                        arrayBuffer.append(0)
                        arrayBuffer.append(0)
                        arrayBuffer.append(0)
                        arrayBuffer.append(0)
                        arrayBuffer.append(0)
                        arrayBuffer.append(0)
                        arrayBuffer.append(0)
                        arrayBuffer.append(0)
                        arrayBuffer.append(0) 
                        arrayBuffer.append(0)
                        arrayBuffer.append(0)
            else:
                for i in range(maxEnemiesPerScreen):
                    arrayBuffer.append(0)
                    arrayBuffer.append(0)
                    arrayBuffer.append(0)
                    arrayBuffer.append(0)
                    arrayBuffer.append(0)
                    arrayBuffer.append(0)
                    arrayBuffer.append(0)
                    arrayBuffer.append(0)
                    arrayBuffer.append(0)
                    arrayBuffer.append(1)
                    arrayBuffer.append(0)
                    arrayBuffer.append(0)
                    arrayBuffer.append(0)
                enemiesPerScreen.append(0)
            try:
                enemiesArray.append(array.array('B', arrayBuffer))
            except OverflowError:
                print('\n\nERROR: OverflowError creating enemy array')
                print('ArrayBuffer contents:', arrayBuffer)
                print('Screen index:', idx)
                if idx in screenEnemies:
                    print('Enemies in screen:')
                    for enemy in screenEnemies[idx]:
                        print('  Enemy ID:', enemy['id'], 'Tile:', enemy['tile'], 'Position:', enemy['colIni'], enemy['linIni'])
                exitWithErrorMessage('unsigned byte integer is greater than maximum - Check enemy values are within valid range (0-255)')

enemiesInScreenOffsets = []
enemiesInScreenOffsets.append(0)
currentOffset = 0
for idx, enemiesScreen in enumerate(enemiesArray):
    label = 'enemiesInScreen' + str(idx).zfill(3)
    with open(outputDir + label + '.bin', 'wb') as f:
        enemiesScreen.tofile(f)
    subprocess.run([ZX0_EXEC, outputDir + label + '.bin', outputDir + label + '.bin.zx0'])
    currentOffset += os.path.getsize(outputDir + label + '.bin.zx0')
    enemiesInScreenOffsets.append(currentOffset)

with open(outputDir + "enemiesInScreenOffsets.bin", "wb") as f:
    for offset in enemiesInScreenOffsets:
        f.write(offset.to_bytes(2, byteorder='little'))

with open("output/enemiesPerScreen.bin", "wb") as f:
    f.write(bytearray(enemiesPerScreen))

# configStr += "dim decompressedEnemiesScreen(" + str(maxEnemiesPerScreen - 1) + ", 11) as byte\n"

with open("output/decompressedEnemiesScreen.bin", "wb") as f:
    for i in range(maxEnemiesPerScreen):
        f.write(bytearray([0] * 13))

# Calculate and write texts binaries

def normalize_text_to_ascii(text):
    """Normalize text to ASCII, removing accents and special characters for ZX Spectrum compatibility"""
    return transliterate(text).encode('ascii', 'ignore')

textLocs = [] # List of tuples (screenId, index)

target_lang = currentLanguage.lower()
if target_lang not in texts or not texts[target_lang]:
    if 'default' in texts and texts['default']:
        target_lang = 'default'
    elif 'en' in texts and texts['en']:
        target_lang = 'en'

# Collect all screen IDs that contain a text object across any language
all_text_screen_ids = set()
for lang_dict in texts.values():
    all_text_screen_ids.update(lang_dict.keys())

# Sort screen IDs numerically
sorted_screen_ids = sorted(all_text_screen_ids, 
                           key=lambda x: int(x) if isinstance(x, int) or str(x).isdigit() else 99999)

# Generate binary file for current language only
binary_data = bytearray()

for idx, screen_id in enumerate(sorted_screen_ids):
    # Get text content for this screen, falling back to default/en if this specific screen lacks translation
    text_content = texts.get(target_lang, {}).get(screen_id) or texts.get('default', {}).get(screen_id) or texts.get('en', {}).get(screen_id) or ""
    
    # Capture the screen locations
    textLocs.append((int(screen_id), idx))

    # Normalize to ASCII and add to binary data
    binary_data.extend(normalize_text_to_ascii(text_content))
    binary_data.append(0xFF)  # Separator
    
with open(f"{outputDir}texts.bin", "wb") as f:
    f.write(binary_data)
        
# Add textLocations array to configStr
if len(textLocs) > 0:
    configStr += f"dim textLocations({len(textLocs) - 1}, 1) as ubyte = {{ _\n"
    for loc in textLocs:
        configStr += f"\t{{ {loc[0]}, {loc[1]} }}, _\n"
    configStr = configStr[:-4]  # Remove last comma and newline
    configStr += " _\n}\n\n"

# get hud.json
hudFile = open(outputDir + 'hud.json')
hudData = json.load(hudFile)
hudFile.close()

for i in hudData['layers'][1]['objects']:
    if i['name'] == "life":
        configStr += "#DEFINE HUD_LIFE_X " + str((i['x']//8)) + "\n"
        configStr += "#DEFINE HUD_LIFE_Y " + str((i['y']//8) - 1) + "\n"
    elif i['name'] == "ammo":
        if ammo > -1:
            configStr += "#DEFINE HUD_AMMO_X " + str((i['x']//8)) + "\n"
            configStr += "#DEFINE HUD_AMMO_Y " + str((i['y']//8) - 1) + "\n"
    elif i['name'] == "keys":
        if keysEnabled == 1:
            configStr += "#DEFINE HUD_KEYS_X " + str((i['x']//8)) + "\n"
            configStr += "#DEFINE HUD_KEYS_Y " + str((i['y']//8) - 1) + "\n"
    elif i['name'] == "score":
        if hiScore == 1:
            configStr += "#DEFINE HUD_HISCORE_X " + str((i['x']//8)) + "\n"
            configStr += "#DEFINE HUD_HISCORE_Y " + str((i['y']//8) - 1) + "\n"
            configStr += "#DEFINE HUD_HISCORE_Y_2 " + str((i['y']//8)) + "\n"
    elif i['name'] == "items":
        if itemsEnabled == 1:
            configStr += "#DEFINE HUD_ITEMS_X " + str((i['x']//8)) + "\n"
            configStr += "#DEFINE HUD_ITEMS_Y " + str((i['y']//8) - 1) + "\n"
    elif i['name'] == "fuel":
        if jetPackFuel > 0:
            configStr += "#DEFINE HUD_JETPACK_FUEL_X " + str((i['x']//8)) + "\n"
            configStr += "#DEFINE HUD_JETPACK_FUEL_Y " + str((i['y']//8) - 1) + "\n"
    elif i['name'] == "messages":
        if messagesEnabled == 1:
            configStr += "#DEFINE HUD_MESSAGE_X " + str((i['x']//8)) + "\n"
            configStr += "#DEFINE HUD_MESSAGE_Y " + str((i['y']//8) - 1) + "\n"
            configStr += "#DEFINE HUD_MESSAGE_Y_2 " + str((i['y']//8)) + "\n"
    elif i['name'] == "timer":
        if timerSeconds > 0:
            configStr += "#DEFINE TIMER_ENABLED\n"
            configStr += "#DEFINE HUD_TIMER_X " + str((i['x']//8)) + "\n"
            configStr += "#DEFINE HUD_TIMER_Y " + str((i['y']//8) - 1) + "\n"
            configStr += "Dim initialTimerSeconds as ubyte = " + str(timerSeconds) + "\n"
    elif i['name'] == "stage":
        configStr += "#DEFINE HUD_STAGE_X " + str((i['x']//8)) + "\n"
        configStr += "#DEFINE HUD_STAGE_Y " + str((i['y']//8) - 1) + "\n"

with open(outputDir + "config.bas", "w") as text_file:
    print(configStr, file=text_file)

with open(outputDir + 'map.bin.zx0', 'wb') as outfile:
    for idx in range(screensCount):
        label = 'screen' + str(idx).zfill(3)
        with open(outputDir + label + '.bin.zx0', 'rb') as infile:
            outfile.write(infile.read())

with open(outputDir + 'enemies.bin.zx0', 'wb') as outfile:
    for idx in range(screensCount):
        label = 'enemiesInScreen' + str(idx).zfill(3)
        with open(outputDir + label + '.bin.zx0', 'rb') as infile:
            outfile.write(infile.read())