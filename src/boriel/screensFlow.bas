#ifdef ENABLED_128k
Sub showMenu()
    Dim menuChoice As Ubyte = 0
    Do
        #ifdef MUSIC_ENABLED
            VortexTracker_Stop()
        #endif
        inMenu = 1
        Border 0 : clsCustom(7)
        SetBank(screensBank)
        dzx0Standard(TITLE_SCREEN_ADDRESS, $4000)
        SetBank(0)
        #ifdef MUSIC_ENABLED
            #ifdef MUSIC_TITLE_ENABLED
                VortexTracker_Play(MUSIC_TITLE_ADDRESS)
            #endif
        #endif
        
        SetBank(7)
        Poke Uinteger 65520, @keyArray(0)
        Poke 65522, kempstonInterfaceAvailable
        #ifdef HISCORE_ENABLED
            Poke Uinteger 65523, CAST(Uinteger, hiScore)
        #endif
        Asm
            call 49152
        End Asm
        kempstonInterfaceAvailable = Peek(65522)
        menuChoice = Peek(65525)
        SetBank(0)
        
        If menuChoice = 1 Then
            kempston = 0
            playGame()
            Exit Do
        ElseIf menuChoice = 2 Then
            kempston = 1
            playGame()
            Exit Do
        End If
    Loop
End Sub
#else
Sub showMenu()
    inMenu = 1
    Border 0 : clsCustom(7)
    dzx0Standard(TITLE_SCREEN_ADDRESS, $4000)
    
    #ifdef HISCORE_ENABLED
        PrintString("HI:", 7, 6, 23)
        PrintZeroPadded(hiScore, 5, 7, 9, 23)
    #endif
    
    Do
        waitretrace
        Dim n As Ubyte = In(31)
        If (n bAND %11111) < 31 Then kempstonInterfaceAvailable = 1
        kempston = 0
        If MultiKeys(KEY1) Then
            If Not gUI(keyArray, LEFT) Then
                sI(keyArray, LEFT, KEYO)
                sI(keyArray, RIGHT, KEYP)
                sI(keyArray, UP, KEYQ)
                sI(keyArray, DOWN, KEYA)
                sI(keyArray, FIRE, KEYSPACE)
            End If
            playGame()
        elseif MultiKeys(KEY2) Then
            kempston = 1
            playGame()
        elseif MultiKeys(KEY3) Then
            sI(keyArray, LEFT, KEY6)
            sI(keyArray, RIGHT, KEY7)
            sI(keyArray, UP, KEY9)
            sI(keyArray, DOWN, KEY8)
            sI(keyArray, FIRE, KEY0)
            playGame()
            #ifdef REDEFINE_KEYS_ENABLED
            elseif MultiKeys(KEY4) Then
                redefineKeys()
            #endif
        ElseIf kempstonInterfaceAvailable Then
            If n bAND %10000 Then
                kempston = 1
                playGame()
            End If
        End If
    Loop
End Sub
#endif


#ifdef PASSWORD_ENABLED
    Function LeerTecla() As Uinteger
        Do Loop While GetKeyScanCode()
        Do Loop Until GetKeyScanCode()
        Return GetKeyScanCode()
    End Function
    
    Sub passwordScreen()
        If passwordOk Then Return
        
        clsCustom(7)
        
        Dim failed As Ubyte = 0
        
        PrintString("PASS", 7, 12, 9)
        
        Dim i As Ubyte
        For i=0 To 4
            LeerTecla()
            PrintChar(42, 7, 12 + i, 10)
            If Inkey$ <> password(i) Then
                failed = 1
            End If
        Next i
        
        If failed Then
            showMenu()
        End If
        
        passwordOk = 1
        
        playGame()
    End Sub
#endif

#ifndef ENABLED_128k
    #ifdef REDEFINE_KEYS_ENABLED
        #ifndef PASSWORD_ENABLED
            Function LeerTecla() As Uinteger
                Do Loop While GetKeyScanCode()
                Do Loop Until GetKeyScanCode()
                Return GetKeyScanCode()
            End Function
        #endif
        Sub redefineKeys()
            clsCustom(7)
            
            PrintChar(60, 7, 16, 8)    
            sI(keyArray, LEFT, LeerTecla())
            
            PrintChar(62, 7, 16, 8)
            sI(keyArray, RIGHT, LeerTecla())
            
            PrintChar(94, 7, 16, 8)
            sI(keyArray, UP, LeerTecla())
            
            PrintChar(118, 7, 16, 8)
            sI(keyArray, DOWN, LeerTecla())
            
            #ifdef SHOOTING_ENABLED
                PrintString("FIRE", 7, 16, 8)
                sI(keyArray, FIRE, LeerTecla())
            #endif
            
            showMenu()
        End Sub
    #endif
#endif

Sub playGame()
    inMenu = 0
    #ifdef PASSWORD_ENABLED
        passwordScreen()
    #Endif
    
    #ifdef ENABLED_128k
        #ifdef MUSIC_ENABLED
            #ifdef MUSIC_TITLE_ENABLED
                VortexTracker_Stop()
            #endif
        #endif
    #endif
    
    #ifdef ENABLED_128k
        #ifdef INTRO_SCREEN_ENABLED
            SetBank(screensBank)
            dzx0Standard(INTRO_SCREEN_ADDRESS, $4000)
            SetBank(0)
            #ifdef MUSIC_ENABLED
                #ifdef MUSIC_INTRO_ENABLED
                    VortexTracker_Play(MUSIC_INTRO_ADDRESS)
                #endif
            #endif
            Do
            Loop Until skipScreenPressed()
        #endif
    #endif
    
    Border BORDER_VALUE
    
    currentScreen = INITIAL_SCREEN
    
    #ifdef INIT_TEXTS
        Dim i As Ubyte
        For i=0 To 2
            showInitTexts(initTexts(i))
        Next i
    #endif
    
    #ifdef ENABLED_128k
        SetBank(screensBank)
        dzx0Standard(HUD_SCREEN_ADDRESS, $4000)
        SetBank(0)
        #ifndef ARCADE_MODE
            #ifdef MUSIC_ENABLED
                VortexTracker_Play(MUSIC_ADDRESS)
            #endif
        #endif
    #Else
        dzx0Standard(HUD_SCREEN_ADDRESS, $4000)
    #endif
    
    #ifndef ARCADE_MODE
        #ifdef LIVES_MODE_ENABLED
            protaXRespawn = INITIAL_MAIN_CHARACTER_X
            protaYRespawn = INITIAL_MAIN_CHARACTER_Y
        #endif
        
        saveProta(INITIAL_MAIN_CHARACTER_Y, INITIAL_MAIN_CHARACTER_X, 1, 1)
    #endif
    resetValues()
    swapScreen()
    
    #ifdef NEW_BEEPER_PLAYER
        Let lastFrameBeep = framec
    #endif
    
    #ifdef HISCORE_ENABLED
        PrintZeroPadded(hiScore, 5, 7, HUD_HISCORE_X, HUD_HISCORE_Y)
        PrintZeroPadded(0, 5, 7, HUD_HISCORE_X, HUD_HISCORE_Y + 1)
    #endif
    
    Do
        #ifdef CONTROLLED_GAME_SPEED
            waitretrace
        #endif
        #ifdef ARCADE_MODE
            #ifdef MESSAGES_ENABLED
                #ifdef HURRY_UP_SECONDS
                    If timerSeconds > HURRY_UP_SECONDS Then
                        If currentItems = itemsToFind Then
                            #ifdef ARCADE_GOAL_LINE1
                                printMessage(ARCADE_GOAL_LINE1, ARCADE_GOAL_LINE2, ARCADE_GOAL_PAPER, ARCADE_GOAL_INK)
                            #endif
                        End If
                    End If
                #else
                    If currentItems = itemsToFind Then
                        #ifdef ARCADE_GOAL_LINE1
                            printMessage(ARCADE_GOAL_LINE1, ARCADE_GOAL_LINE2, ARCADE_GOAL_PAPER, ARCADE_GOAL_INK)
                        #endif
                    End If
                #endif
            #endif
            
            #ifdef ARCADE_MODE_RESET_ON_KILL
                If arcadeModeResetObjects Then
                    arcadeModeResetObjects = 0
                    clearKey()
                    mapDrawOnlyItems()
                    currentItems = 0
                    dzx0Standard(ENEMIES_DATA_ADDRESS + gUI(enemiesInScreenOffsets, currentScreen), arrayBasePtr(decompressedEnemiesScreen))
                End If
            #endif
            
            #ifdef ARCADE_MODE_SPRITE_ID
                If showKeySprite Then
                    Draw2x2Sprite(ARCADE_MODE_SPRITE_ID, currentScreenKeyX * 2, (currentScreenKeyY * 2) - 2)
                End If
            #endif
        #endif
        
        #ifdef TIMER_ENABLED
            updateTimer()
        #endif
        
        #ifdef USE_BREAKABLE_TILE_BY_TOUCH
            If lastFrameOnBreakableTiles <> 0 Then
                If framec - lastFrameOnBreakableTiles >= BREAKABLE_BY_TOUCH_TILE_FRAMES Then
                    lastFrameOnBreakableTiles = 0
                    replaceTileWithBackground(tileToBreakByTouchX, tileToBreakByTouchY)
                    BeepFX_Play(0)
                End If
            End If
        #endif
        
        If resetBorder Then
            Border BORDER_VALUE
            resetBorder = 0
        End If
        
        protaMovement()
        
        If moveScreen <> 0 Then
            moveToScreen(moveScreen)
            moveScreen = 0
            Continue Do
        End If
        
        checkDamageByTile()
        moveEnemies()
        #ifdef SHOOTING_ENABLED
            moveBullet()
        #endif
        #ifdef ENEMY_SHOOT_ENABLED
            moveEnemyBullet()
        #endif
        drawSprites()
        
        RenderFrame()

        If shouldPrintHud Then
            shouldPrintHud = 0
            printHud()
        End If
        
        makeAnimations()
        
        If currentLife = 0 Then gameOver()
        
        If invincible Then
            If framec - invincibleFrame >= INVINCIBLE_FRAMES Then
                invincible = 0
                invincibleFrame = 0
            End If
            
            #ifdef LIVES_MODE_GRAVEYARD
                if Not invincible Then saveProta(protaYRespawn, protaXRespawn, 1, protaDirection)
            #endif
        End If
        
        #ifdef NEW_BEEPER_PLAYER
            If framec - lastFrameBeep >= BEEP_PERIOD Then
                BeepFX_NextNote()
                Let lastFrameBeep = framec
            End If
        #endif
        
        #ifndef ARCADE_MODE
            checkGameObjective()
        #endif
        
        #ifdef TEXTS_ENABLED
            If messageCoolDown > 0 Then
                messageCoolDown = messageCoolDown - 1
            End If
        #endif
        
        mainLoopCounter = mainLoopCounter + 1
    Loop
End Sub

#ifdef ARCADE_MODE
    #ifdef HISCORE_ENABLED
        Sub showIntermediateScreen()
            VortexTracker_Stop()
            clearScreen()
            
            Dim currentLives As Ubyte = currentLife
            
            PrintString("TIME LEFT:      ", 7, 8, 6)
            PrintPadded(timerSeconds, 3, 7, 21, 6)
            
            PrintString("LIVES LEFT:    ", 7, 8, 8)
            PrintPadded(currentLives, 3, 7, 21, 8)
            
            PrintString("SCORE:          ", 7, 8, 10)
            PrintPadded(score, 5, 7, 19, 10)
            
            #ifdef ARCADE_SHOW_BIG_INTERMEDIATE_TITLE
                doubleSizeTexto(10, 160, "SCREEN CLEARED!")
            #else
                PrintString("SCREEN CLEARED!", 7, 10, 2)
            #endif
            
            ' Print current score and remaining time and subtractr second and increase score
            #ifdef TIMER_ENABLED
                protaX = 30
                protaY = 26
                protaTile = PROTA_IDLE_SPRITE_ID
                
                While timerSeconds > 0
                    timerSeconds = timerSeconds - 1
                    incrementScore(1)
                    
                    PrintPadded(timerSeconds, 3, 7, 21, 6)
                    PrintPadded(score, 5, 7, 19, 10)
                    Beep .01, 12
                    
                    protaTile = getNextProtaIdleSprite()
                    Draw2x2Sprite(protaTile, protaX, protaY)
                    RenderFrame()
                Wend
                
                While currentLives > 0
                    currentLives = currentLives - 1
                    incrementScore(50)
                    
                    PrintPadded(currentLives, 3, 7, 21, 8)
                    PrintPadded(score, 5, 7, 19, 10)
                    Beep .01, 12
                    
                    protaTile = getNextProtaIdleSprite()
                    Draw2x2Sprite(protaTile, protaX, protaY)
                    RenderFrame()
                Wend
                
                Border BORDER_VALUE
                printScore()
                
                PrintString("PRESS ENTER To Continue", 135, 4, 18)
                
                If score > hiScore Then
                    hiScore = score
                End If
            #endif
            
            Do
                animateProtaForIntermediateScreen()
            Loop Until skipScreenPressed()
            
            #ifndef ARCADE_MODE
                If music2alreadyPlayed = 0 Then
                    VortexTracker_Play(MUSIC_ADDRESS)
                Else If music2alreadyPlayed = 1 And music3alreadyPlayed = 0 Then
                    VortexTracker_Play(MUSIC_2_ADDRESS)
                Else If music3alreadyPlayed = 1 Then
                    VortexTracker_Play(MUSIC_3_ADDRESS)
                End If
            #endif
            
            Border BORDER_VALUE
            
            If currentScreen <= SCREENS_COUNT Then
                swapScreen()
            Else
                ending()
            End If
        End Sub
        
        Dim lastIntermediateFrame As Ubyte = 0
        Sub animateProtaForIntermediateScreen()
            If framec - lastIntermediateFrame >= 50 Then
                protaTile = getNextProtaIdleSprite()
                lastIntermediateFrame = framec
            End If
            Draw2x2Sprite(protaTile, protaX, protaY)
            RenderFrame()
        End Sub
    #endif
#else
    Sub checkGameObjective()
        #ifdef FINISH_GAME_OBJECTIVE_ITEM
            If currentItems = GOAL_ITEMS Then
                ending()
            End If
        #endif
        
        #ifdef FINISH_GAME_OBJECTIVE_ENEMY
            If enemyToKillAlreadyKilled Then
                ending()
            End If
        #endif
        
        #ifdef FINISH_GAME_OBJECTIVE_ITEMS_AND_ENEMY
            If currentItems = GOAL_ITEMS Then
                If enemyToKillAlreadyKilled Then
                    ending()
                End If
            End If
        #endif
    End Sub
#endif

Sub makeAnimations()
    If framec - lastFrameTiles >= ANIMATE_PERIOD_TILE Then
        animateAnimatedTiles()
        #ifdef IDLE_ENABLED
            animateIdle()
        #endif
        Let lastFrameTiles = framec
    End If
End sub

Sub ending()
    #ifdef ENABLED_128k
        #ifdef MUSIC_ENABLED
            #ifdef MUSIC_ENDING_ENABLED
                VortexTracker_Play(MUSIC_ENDING_ADDRESS)
            #endif
            #ifndef MUSIC_ENDING_ENABLED
                VortexTracker_Stop()
            #endif
        #endif
        SetBank(screensBank)
        dzx0Standard(ENDING_SCREEN_ADDRESS, $4000)
        SetBank(0)
    #Else
        dzx0Standard(ENDING_SCREEN_ADDRESS, $4000)
    #endif
    Do
    Loop Until skipScreenPressed()
    showMenu()
End Sub

Sub gameOver()
    #ifdef ENABLED_128k
        #ifdef MUSIC_ENABLED
            #ifdef MUSIC_GAMEOVER_ENABLED
                VortexTracker_Play(MUSIC_GAMEOVER_ADDRESS)
            #endif
            #ifndef MUSIC_GAMEOVER_ENABLED
                VortexTracker_Stop()
            #endif
        #endif
    #endif
    
    #ifdef NEW_BEEPER_PLAYER
        BeepFX_Reset()
    #endif
    
    #ifdef ENABLED_128k
        #ifdef GAMEOVER_SCREEN_ENABLED
            SetBank(screensBank)
            dzx0Standard(GAMEOVER_SCREEN_ADDRESS, $4000)
            SetBank(0)
        #Else
            saveProta(protaY, protaX, 15, 0)
            PrintString("GAME OVER", 7, 12, 7)
        #endif
    #Else
        saveProta(protaY, protaX, 15, 0)
        PrintString("GAME OVER", 7, 12, 7)
    #endif
    
    Do
    Loop Until skipScreenPressed()
    showMenu()
End Sub

Sub resetValues()
    Dim i As Ubyte
    #ifdef SHOOTING_ENABLED
        bulletPositionX = 0
    #endif
    #ifdef ENEMY_SHOOT_ENABLED
        enemyBulletX = 0
    #endif
    #ifdef SIDE_VIEW
        stopJump()
    #endif
    
    invincible = 0
    invincibleBlink = 0
    invincibleFrame = 0
    
    currentLife = INITIAL_LIFE
    currentKeys = 0
    moveScreen = 0
    
    #ifdef USE_BREAKABLE_TILE_INDIVIDUAL
        For i = 0 To BREAKABLE_TILES_COUNT
            brokenTiles(i, 0) = 0
            brokenTiles(i, 1) = 0
            brokenTiles(i, 2) = 0
        Next i
    #endif
    
    For i = 0 To SCREEN_OBJECTS_COUNT - 1
        screenObjects(i, 0) = 0
        screenObjects(i, 1) = 0
        screenObjects(i, 2) = 0
        screenObjects(i, 3) = 0
    Next i

    For i = 0 To MAX_ENEMIES_PER_SCREEN
        sB(currentEnemyFrame, i, 0)
        sB(resetReturnMovement, i, 0)
    Next i
    
    #ifdef ARCADE_MODE
        currentItems = 0
    #Else
        #if ITEMS_COUNTDOWN <> 0
            currentItems = itemsToFind
        #Else
            currentItems = 0
        #endif
    #endif
    
    #ifdef LIVES_MODE_ENABLED
        protaXRespawn = INITIAL_MAIN_CHARACTER_X
        protaYRespawn = INITIAL_MAIN_CHARACTER_Y
    #endif
    
    For i = 0 To SCREENS_COUNT
        sB(screensWon, i, 0)
    Next i
    #ifdef USE_BREAKABLE_TILE_ALL
        For i = 0 To SCREENS_COUNT
            sB(brokenTiles, i, 0)
        Next i
    #endif
    #ifdef HISCORE_ENABLED
        score = 0
    #endif
    
    currentAmmo = INITIAL_AMMO
    
    brokenTilesCurrentIndex = 0
    screenObjectsCurrentIndex = 0
    
    #ifdef MUSIC_2_ENABLED
        music2alreadyPlayed = 0
    #endif
    #ifdef MUSIC_3_ENABLED
        music3alreadyPlayed = 0
    #endif
    
    #ifdef TIMER_ENABLED
        resetTimer()
    #endif
    #ifdef FINISH_GAME_OBJECTIVE_ENEMY
        enemyToKillAlreadyKilled = 0
    #endif
    #ifdef FINISH_GAME_OBJECTIVE_ITEMS_AND_ENEMY
        enemyToKillAlreadyKilled = 0
    #endif
    #ifdef DASH_ENABLED
        dashActive = 0
        isDashing = 0
    #endif
End Sub

Sub swapScreen()
    dzx0Standard(MAPS_DATA_ADDRESS + gUI(screensOffsets, currentScreen), arrayBasePtr(decompressedMap))
    dzx0Standard(ENEMIES_DATA_ADDRESS + gUI(enemiesInScreenOffsets, currentScreen), arrayBasePtr(decompressedEnemiesScreen))
    #ifdef SHOOTING_ENABLED
        bulletPositionX = 0
    #endif
    #ifdef ARCADE_MODE
        countItemsOnTheScreen()
        saveProta(mainCharactersArray(currentScreen, 1), mainCharactersArray(currentScreen, 0), 1, 1)
        
        #ifdef LIVES_MODE_ENABLED
            protaXRespawn = mainCharactersArray(currentScreen, 0)
            protaYRespawn = mainCharactersArray(currentScreen, 1)
        #endif
        #ifdef AMMO_ENABLED
            #ifdef ARCADE_RESET_AMMO_ON_SCREEN_CLEAR
                currentAmmo = INITIAL_AMMO
            #endif
        #endif
    #endif
    
    #ifdef ENABLED_128k
        #ifdef MUSIC_ENABLED
            #ifdef ARCADE_MODE
                dim musicNumber as ubyte = gUB(musicPerScreenArray, currentScreen)
                If musicNumber = 1 Then
                    VortexTracker_Play(MUSIC_ADDRESS)
                ElseIf musicNumber = 2 Then
                    VortexTracker_Play(MUSIC_2_ADDRESS)
                ElseIf musicNumber = 3 Then
                    VortexTracker_Play(MUSIC_3_ADDRESS)
                End If
            #else
                #ifdef MUSIC_2_ENABLED
                    If currentScreen = MUSIC_2_SCREEN_ID Then
                        If music2alreadyPlayed = 0 Then
                            VortexTracker_Play(MUSIC_2_ADDRESS)
                            music2alreadyPlayed = 1
                        End If
                    End If
                #endif
                #ifdef MUSIC_3_ENABLED
                    If currentScreen = MUSIC_3_SCREEN_ID Then
                        If music3alreadyPlayed = 0 Then
                            VortexTracker_Play(MUSIC_3_ADDRESS)
                            music3alreadyPlayed = 1
                        End If
                    End If
                #endif
            #endif
        #endif
    #endif
    
    #ifdef TIMER_ENABLED
        resetTimer()
        updateTimerDisplay()
    #endif
    redrawScreen()
    
    #ifdef DISABLE_SHOOTING_SCREENS_ENABLED
        currentScreenDisableShooting = 0
        Dim dsIdx As Ubyte
        For dsIdx = 0 To DISABLE_SHOOTING_SCREENS_COUNT
            If gUB(disableShootingScreens, dsIdx) = currentScreen Then
                currentScreenDisableShooting = 1
                Exit For
            End If
        Next dsIdx
        #ifdef MESSAGES_ENABLED
            If currentScreenDisableShooting Then
                #ifdef SHOOTING_DISABLED_LINE1
                    printMessage(SHOOTING_DISABLED_LINE1, SHOOTING_DISABLED_LINE2, SHOOTING_DISABLED_PAPER, SHOOTING_DISABLED_INK)
                #endif
            End If
        #endif
    #endif
    
    if CheckCollisionSolid(protaX, protaY) Then
        protaX = protaX + 2
    End If
End Sub