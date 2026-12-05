<img src="https://gm.retrojuegos.org/images/logo_boriel_200.png" alt="drawing" width="200" align="center"/>

# ZX Spectrum Game Maker

Herramienta para crear juegos para ZX Spectrum de manera visual usando [ZX Game Maker Studio](https://juntelart.itch.io/zx-game-maker).

Recomendamos usar [ZX Drawer](https://juntelart.itch.io/zxdrawer), pero puedes usar el editor que quieras siempre y cuando las imágenes cumplan las restricciones del ZX Spectrum (color, tamaño)

## Tech

ZX Game Maker usa [Boriel's ZX Basic](https://zxbasic.readthedocs.io/en/latest/), [GuSprites sprites library](https://github.com/gusmanb/GuSprites) y python para scripting

<a href="https://zxbasic.readthedocs.io/en/latest/" target="_blank">
    <img src="https://boriel-basic.net/static/media/zxbasic-icon.jpeg" alt="Boriel Basic" width="100"/>
</a>

### Compilación con Boriel ZX Basic 2.0

Es posible compilar usando la nueva versión nativa **Boriel ZX Basic 2.0** pasando el parámetro `--boriel2` (si no existe `src/bin/boriel-2.0`, se descarga automáticamente la versión correspondiente al sistema operativo y arquitectura):

```powershell
.\venv\Scripts\Activate.ps1; Set-Location src; python build.py --boriel2
```

#### Comparativa Boriel 1.18.7 vs Boriel 2.0.0

| Métrica | Boriel `1.18.7` | Boriel `2.0.0` | Diferencia |
|---|---:|---:|---:|
| **Tiempo `Compiling game`** | ~61.15 s | **0.85 s** | **~72× más rápido** |
| **`main.bin`** | 24.366 bytes | 24.404 bytes | +38 bytes |
| **Dirección final (`main.bin`)** | `$BD65` | `$BD8B` | 628 bytes libres hasta `$C000` |
| **`menu.bin`** | 2.529 bytes | 2.529 bytes | 0 bytes |
| **Warnings `[W520]`** | 4 warnings | 0 warnings | Limpio |

> **Nota**: En Boriel 2.0 los ~38 bytes adicionales en `main.bin` provienen de sustituir las rutinas genéricas `__ARRAY` / `__ARRAY_PTR` por el acceso especializado `__STATIC_ARRAY2_B1` (más rápido en ejecución Z80).

## Como empezar

Puedes aprender como usar el ZX Game Maker en la siguiente documentación

[Documentation](https://gm.retrojuegos.org/)

Grupo de Telegram: [https://t.me/zx_spectrum_game_maker](https://t.me/zx_spectrum_game_maker)

## Juegos hechos con ZX Spectrum Game Maker

En el siguiente enlace puedes ver los juegos hechos con el ZX Spectrum Game Maker:

[Juegos](https://github.com/rtorralba/zx-game-maker/blob/main/GAME_LIST.md)

## Créditos

### ZX Spectrum Game Maker Team

* [Raül Torralba](https://github.com/rtorralba) (Autor)
* [Juan Antonio](https://x.com/JuanAntonio1072) bin2tap example and loader.bin and Improved Beeper player
* [Conrado Badenas](https://conradobadenas.wordpress.com/) Contributor
* [Juan GM](https://jgajete.itch.io/) Contributor
* [programadorhedonista](https://github.com/programadorhedonista) Contributor
* [Isaías](https://isaiasdiaz.itch.io/) make-game.bat
* [Khan_Noonien_Singh](https://t.me/zx_spectrum_game_maker) Telegram group moderator

### Libraries
Libraries and other software that are included in this project or that it was in the past.

* [Juan J. Martínez](https://github.com/reidrac) png2src
* [Einar Saukas](https://github.com/einar-saukas) ZX0
* [Emmanuel Marty](https://github.com/emmanuel-marty) [salvador](https://github.com/emmanuel-marty/salvador)
* [PixelArtM](https://twitter.com/PixelArtM) Sprites
* [Jimmy Devesa](https://twitter.com/Jimmy_Devesa) Música In Game
* [Beyker](https://elbeyker.blogspot.com/?m=1) Music in title, ingame 2, ingame 3, ending, game over.
* [shiru8bit](http://shiru.untergrund.net) Beeper FX Sounds
* [r-lyeh](https://github.com/r-lyeh) Spectral emulator
* [S.V.Bulba](https://ay.strangled.net/) Vortex Tracker II
* [Freepik](https://www.flaticon.com/authors/freepik) Launcher Icons
* [Damien Guard](https://damieng.com/zx-origins) [ZX Origins font collection](https://damieng.com/zx-origins)
* Juan Segura Duran [Libro Boriel Basic (2023)](https://www.amazon.es/Boriel-Basic-para-ZX-Spectrum/dp/B0CQD65FXZ/)

## Special Thanks

* [Jose Rodriguez](https://github.com/boriel)
* [Agustín Gimenez Bernad](https://github.com/gusmanb)
* [Tiled](https://www.mapeditor.org/) specially to **eishiya**
* [Duefectu](https://twitter.com/Duefectu)
* [cmgonzalez](https://github.com/cmgonzalez)
* [Augusto Ruiz](https://github.com/AugustoRuiz)
* [@briefer_666](https://briefer.itch.io/)
* [cronomantic](https://github.com/cronomantic)
* [Juan Antonio](https://x.com/JuanAntonio1072)
* [Conrado Badenas](https://conradobadenas.wordpress.com/)
* [programadorhedonista](https://github.com/programadorhedonista)
* [Juan GM](https://jgajete.itch.io/)

Y a todo el grupo de ZX Basic de Boriel de Telegram

## Licencia

El ZX Spectrum Game Maker se distribuye bajo una licencia GNU AFFERO GENERAL PUBLIC LICENSE. Puedes hacer juegos como quieras, pero incluye en un lugar visible el logo en la pantalla de inicio del juego, y en la web donde lo distribuyas, tanto el logo como el enlace a esta página, así otras personas podrán beneficiarse del uso del motor:

<img src="https://gm.retrojuegos.org/images/logo_spectrum.png" alt="Logo ZX Spectrum Game Maker para ZX Spectrum">

**Si haces modificaciones sobre el código del motor en tu versión debes públicarla de acuerdo a la licencia GNU AFFERO GENERAL PUBLIC LICENSE**

Si usas assets del motor, cosa que desaconsejamos por aquello de la originalidad, debes mencionar en los créditos en funcion de lo que uses:

* Gráficos: al motor y a [PixelArtM](https://twitter.com/PixelArtM)
* Efectos de sonido: a [shiru8bit](http://shiru.untergrund.net)
* Fuente tipográfica: a [Damien Guard](https://damieng.com/zx-origins) ([ZX Origins](https://damieng.com/zx-origins))

Si quieres hacer copias físicas sólo tienes que añadir también el logo en un lugar visible y avisarnos, siempre es agradable saber de estos nuevos desarrollos.
