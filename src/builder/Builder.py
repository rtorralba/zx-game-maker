from builder.ConvertZXPToGuSprites import ConvertZXPToGuSprites
from builder.MusicSetup import MusicSetup
from builder.ScreensCompressor import ScreensCompressor
from builder.TilesGenerator import TilesGenerator
from builder.BinaryFilesToTapMerger import BinaryFilesToTapMerger
from builder.SizesGetter import SizesGetter
from builder.ChartGenerator import ChartGenerator
from builder.ConfigWriter import ConfigWriter
from builder.TranslationsRetriever import TranslationsRetriever
from builder.helper import *

class Builder:
    def execute(self, title_scr=None):
        is128K = getEnabled128K()
        useBreakableTile = getUseBreakableTile()
        messagesEnabled = getMessagesEnabled()

        ScreensCompressor().execute(is128K, title_scr=title_scr)
        TilesGenerator().execute()
        MusicSetup().splitSongs()
        ConvertZXPToGuSprites.convert()
        BinaryFilesToTapMerger().execute(is128K, useBreakableTile)
        sizes = SizesGetter(OUTPUT_FOLDER, is128K, useBreakableTile).execute()
        ChartGenerator().execute(sizes, is128K)
        ConfigWriter(OUTPUT_FOLDER / "config.bas", INITIAL_ADDRESS, sizes).execute()
        if messagesEnabled:
            TranslationsRetriever().execute()

        return sizes
