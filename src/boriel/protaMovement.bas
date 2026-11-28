Function checkProtaSolidCollision(x As Ubyte, y As Ubyte) As Ubyte
    Dim tile As Ubyte = CheckCollisionSolid(x, y)

    #ifdef MESSAGES_ENABLED
        If tile = ENEMY_DOOR_TILE Then
            #ifdef KILL_ALL_ENEMIES_LINE1
                printMessage(KILL_ALL_ENEMIES_LINE1, KILL_ALL_ENEMIES_LINE2, KILL_ALL_ENEMIES_PAPER, KILL_ALL_ENEMIES_INK)
            #endif
        End If
    #endif
    
    #ifdef KEYS_ENABLED
        If tile = KEY_DOOR_TILE Then
            If currentKeys <> 0 Then
                currentKeys = currentKeys - 1
                shouldPrintHud = 1
                BeepFX_Play(4)
                removeTilesFromScreen(KEY_DOOR_TILE)
            Else
                #ifdef MESSAGES_ENABLED
                    #ifdef NO_KEYS_LINE1
                        printMessage(NO_KEYS_LINE1, NO_KEYS_LINE2, NO_KEYS_PAPER, NO_KEYS_INK)
                    #endif
                #endif
            End If
        End If
        if tile = ITEMS_DOOR_TILE then
            #ifdef MESSAGES_ENABLED
                #ifdef NEED_ITEMS_LINE1
                    printMessage(NEED_ITEMS_LINE1, NEED_ITEMS_LINE2, NEED_ITEMS_PAPER, NEED_ITEMS_INK)
                #endif
            #endif
        end if
    #endif

    Return tile
End Function

#define canMoveLeft() (Not checkProtaSolidCollision(protaX - 1, protaY)) 

#define canMoveRight() (Not checkProtaSolidCollision(protaX + 1, protaY)) 

Function canMoveUp() As Ubyte
    #ifdef ARCADE_MODE
        If protaY = 0 Then
            protaY = 39
            Return 1
        End If
    #endif
    Return Not checkProtaSolidCollision(protaX, protaY - 1)
End Function

Function canMoveDown() As Ubyte
    #ifdef ARCADE_MODE
        If protaY > 39 Then
            protaY = 0
            Return 1
        End If
    #endif
    If checkProtaSolidCollision(protaX, protaY + 1) Then Return 0
    #ifdef SIDE_VIEW
        If checkPlatformByXY(protaX, protaY + 4) Then Return 0
        If checkTravesablePlatform(protaX, protaY + 4) Then Return 0
        If checkTravesablePlatform(protaX + 1, protaY + 4) Then Return 0
        If checkTravesablePlatform(protaX + 2, protaY + 4) Then Return 0
    #endif
    Return 1
End Function

#ifdef SIDE_VIEW
    #ifdef LADDERS_ENABLED
        Function getNextFrameLadder() As Ubyte
            If protaTile = 11 Then Return 12
            Return 11
        End Function
    #endif
#endif

Function getNextFrameRunning() As Ubyte
    #ifdef SIDE_VIEW
        #ifdef MAIN_CHARACTER_EXTRA_FRAME
            Dim oldLast As Ubyte
            If protaDirection = 1 Then
                oldLast = protaLastFrame
                protaLastFrame = protaFrame
                
                If protaFrame = 0 Or protaFrame = 2 Then Return 1
                If oldLast = 0 Then Return 2
                Return 0
            Else
                oldLast = protaLastFrame
                protaLastFrame = protaFrame
                
                If protaFrame = 4 Or protaFrame = 6 Then Return 5
                If oldLast = 4 Then Return 6
                Return 4
            End If
        #Else
            If protaDirection = 1 Then
                If protaFrame = 0 Then
                    Return 1
                Else
                    Return 0
                End If
            Else
                If protaFrame = 4 Then
                    Return 5
                Else
                    Return 4
                End If
            End If
        #endif
    #Else
        If protaDirection = 1 Then
            If protaFrame = 0 Then
                Return 1
            Else
                Return 0
            End If
        Elseif protaDirection = 0 Then
            If protaFrame = 2 Then
                Return 3
            Else
                Return 2
            End If
        Elseif protaDirection = 8 Then
            If protaFrame = 4 Then
                Return 5
            Else
                Return 4
            End If
        Else ' down
            If protaFrame = 6 Then
                Return 7
            Else
                Return 6
            End If
        End If
    #endif
End Function

#ifdef SIDE_VIEW
    #define getNextFrameJumpingFalling() (8 >> protaDirection)
    
    #ifndef JETPACK_FUEL
        Sub checkIsJumping()
            If isJumpStopped() Then Return
            If jumpCurrentKey >= jumpStepsCount - 1 Then
                stopJump()
                Return
            End If
            
            If protaY < 2 Then
                #ifdef ARCADE_MODE
                    protaY = 39
                #Else
                    moveScreen = 8 ' stop jumping
                #endif
                incrementJumpKey()
                Return
            End If
            
            If checkProtaSolidCollision(protaX, protaY + gB(jumpArray, jumpCurrentKey)) Or checkTravesablePlatformFromTop(protaX, protaY + gB(jumpArray, jumpCurrentKey)) Then
                If gB(jumpArray, jumpCurrentKey) > 0 Then
                    stopJump()
                Else
                    incrementJumpKey()
                End If
                Return
            End If
            
            saveProta(protaY + gB(jumpArray, jumpCurrentKey), protaX, getNextFrameJumpingFalling(), protaDirection)
            incrementJumpKey()
        End Sub
    #endif
    
    #ifdef JETPACK_FUEL
        Function pressingUp() As Ubyte
            Return ((kempston = 0 And MultiKeys(gUI(keyArray, UP)) <> 0) Or (kempston = 1 And In(31) bAND %1000 <> 0))
        End Function
        
        Sub checkIsFlying()
            If isJumpStopped() Then Return
            
            If protaY < 2 Then
                If jumpEnergy > 0 Then
                    #ifdef ARCADE_MODE
                        protaY = 39
                    #Else
                        moveScreen = 8 ' stop jumping
                    #endif
                End If
            End If
            
            If pressingUp() And jumpEnergy > 0 Then
                If Not checkProtaSolidCollision(protaX, protaY - 1) Then
                    saveProta(protaY - 1, protaX, getNextFrameJumpingFalling(), protaDirection)
                Else
                    saveProta(protaY, protaX, getNextFrameJumpingFalling(), protaDirection)
                End If
                incrementJumpKey()
                jumpEnergy = jumpEnergy - 1
                PrintPadded(jumpEnergy, 2, 7, HUD_JETPACK_FUEL_X, HUD_JETPACK_FUEL_Y)
                Return
            End If
            
            stopJump() ' stop flight
        End Sub
    #endif
    
    Function isFalling() As Ubyte
        Dim falling As Ubyte = canMoveDown()

        #ifdef LADDERS_ENABLED
            If falling Then
                If CheckCollisionLadder(protaX, protaY) Or CheckCollisionLadder(protaX, protaY + 2) Then
                    falling = 0
                    #ifdef WALL_JUMP_ENABLED
                        lastWallJumpSide = 0
                    #endif
                End If
            End If
        #endif

        If falling Then
            #ifdef JETPACK_FUEL
                If pressingUp() Then
                    jumpCurrentKey = 0
                End If
            #endif
            Return 1
        Else
            If landed = 0 And isJumpStopped() Then
                landed = 1
                #ifdef WALL_JUMP_ENABLED
                    wallJumpTimer = 0
                    lastWallJumpSide = 0
                #endif
                #ifdef DASH_ENABLED
                    isDashing = 0
                #endif
                stopJump()
                #ifdef JETPACK_FUEL
                    jumpEnergy = jumpStepsCount
                    shouldPrintHud = 1
                #endif
                If protaY bAND 1 <> 0 Then
                    protaY = protaY - 1
                End If
                If protaDirection Then
                    saveProta(protaY, protaX, FIRST_RUNNING_PROTA_SPRITE_RIGHT, protaDirection)
                Else
                    saveProta(protaY, protaX, FIRST_RUNNING_PROTA_SPRITE_LEFT, protaDirection)
                End If
            End If
            Return 0
        End If
    End Function
    
    Sub gravity()
        #ifdef DASH_ENABLED
            If dashTimer > 0 Then Return
        #endif
        If isJumpStopped() And isFalling() Then
            If protaY >= MAX_LINE Then
                moveScreen = 2
            Else
                #ifndef JETPACK_FUEL
                    #ifdef WALL_JUMP_ENABLED
                        If CheckCollisionSolid(protaX + 1, protaY) Or CheckCollisionSolid(protaX - 1, protaY) Then
                            saveProta(protaY + 1, protaX, getNextFrameJumpingFalling(), protaDirection)
                        Else
                            saveProta(protaY + 2, protaX, getNextFrameJumpingFalling(), protaDirection)
                        End If
                    #else
                        saveProta(protaY + 2, protaX, getNextFrameJumpingFalling(), protaDirection)
                    #endif
                #Else
                    saveProta(protaY + 1, protaX, getNextFrameJumpingFalling(), protaDirection)
                #endif
            End If
            landed = 0
        End If
    End Sub
    
    #ifdef SHOOTING_ENABLED
        Sub shoot()
            If Not noKeyPressedForShoot Then Return
            noKeyPressedForShoot = 0
            
            #ifdef DISABLE_SHOOTING_SCREENS_ENABLED
                If currentScreenDisableShooting Then
                    #ifdef MESSAGES_ENABLED
                        #ifdef SHOOTING_DISABLED_LINE1
                            printMessage(SHOOTING_DISABLED_LINE1, SHOOTING_DISABLED_LINE2, SHOOTING_DISABLED_PAPER, SHOOTING_DISABLED_INK)
                        #endif
                    #endif
                    Return
                End If
            #endif
            
            If bulletPositionX <> 0 Then Return
            
            #ifdef AMMO_ENABLED
                If currentAmmo = 0 Then Return
                currentAmmo = currentAmmo - 1
                shouldPrintHud = 1
            #endif
            
            bulletPositionY = protaY + 1
            bulletDirection = protaDirection
            
            If protaDirection Then ' Right
                #ifdef IDLE_ENABLED
                    saveProta(protaY, protaX, 1, 1)
                #endif
                currentBulletSpriteId = BULLET_SPRITE_RIGHT_ID
                bulletPositionX = protaX + 2
                bulletEndPositionX = maxXScreenRight
                If BULLET_DISTANCE <> 0 And protaX + BULLET_DISTANCE <= maxXScreenRight Then
                    bulletEndPositionX = protaX + BULLET_DISTANCE + 1
                End If
            Else ' Left
                #ifdef IDLE_ENABLED
                    saveProta(protaY, protaX, 5, 0)
                #endif
                currentBulletSpriteId = BULLET_SPRITE_LEFT_ID
                bulletPositionX = protaX
                bulletEndPositionX = maxXScreenLeft
                If BULLET_DISTANCE <> 0 And BULLET_DISTANCE <= protaX Then
                    bulletEndPositionX = protaX - BULLET_DISTANCE + 1
                End If
            End If
            
            BeepFX_Play(2)
        End Sub
    #endif
#endif

#ifdef OVERHEAD_VIEW
    #ifdef SHOOTING_ENABLED
        Sub shoot()
            If Not noKeyPressedForShoot Then Return
            noKeyPressedForShoot = 0
            
            #ifdef DISABLE_SHOOTING_SCREENS_ENABLED
                If currentScreenDisableShooting Then
                    #ifdef MESSAGES_ENABLED
                        #ifdef SHOOTING_DISABLED_LINE1
                            printMessage(SHOOTING_DISABLED_LINE1, SHOOTING_DISABLED_LINE2, SHOOTING_DISABLED_PAPER, SHOOTING_DISABLED_INK)
                        #endif
                    #endif
                    Return
                End If
            #endif
            
            #ifdef AMMO_ENABLED
                If currentAmmo = 0 Then Return
                currentAmmo = currentAmmo - 1
                shouldPrintHud = 1
            #endif
            
            If bulletPositionX <> 0 Then Return
            
            If protaDirection = 1 Then ' Right
                currentBulletSpriteId = BULLET_SPRITE_RIGHT_ID
                bulletPositionX = protaX + 2
                bulletPositionY = protaY + 1
                bulletEndPositionX = maxXScreenRight
                If BULLET_DISTANCE <> 0 And protaX + BULLET_DISTANCE <= maxXScreenRight Then
                    bulletEndPositionX = protaX + BULLET_DISTANCE + 1
                End If
            Elseif protaDirection = 0 ' Left
                currentBulletSpriteId = BULLET_SPRITE_LEFT_ID
                bulletPositionX = protaX
                bulletPositionY = protaY + 1
                bulletEndPositionX = maxXScreenLeft
                If BULLET_DISTANCE <> 0 And BULLET_DISTANCE <= protaX Then
                    bulletEndPositionX = protaX - BULLET_DISTANCE + 1
                End If
            Elseif protaDirection = 8 ' Up
                currentBulletSpriteId = BULLET_SPRITE_UP_ID
                bulletPositionX = protaX + 1
                bulletPositionY = protaY + 1
                bulletEndPositionY = maxYScreenTop
                If BULLET_DISTANCE <> 0 And BULLET_DISTANCE <= protaY Then
                    bulletEndPositionY = protaY - BULLET_DISTANCE + 1
                End If
            Else ' Down
                currentBulletSpriteId = BULLET_SPRITE_DOWN_ID
                bulletPositionX = protaX + 1
                bulletPositionY = protaY + 2
                bulletEndPositionY = maxYScreenBottom
                If BULLET_DISTANCE <> 0 And protaY + BULLET_DISTANCE <= maxYScreenBottom Then
                    bulletEndPositionY = protaY + BULLET_DISTANCE + 1
                End If
            End If
            
            bulletDirection = protaDirection
            BeepFX_Play(2)
        End Sub
    #endif
#endif

Sub leftKey()
    If protaDirection <> 0 Then
        #ifdef SWORD_ENABLED
            If swordTimer > 0 Then swordDirection = 0
        #endif
        #ifdef SIDE_VIEW
            protaFrame = 4
        #Else
            protaFrame = 2
        #endif
        protaDirection = 0
        saveProta(protaY, protaX, getNextFrameRunning(), protaDirection)
    End If
    
    If protaX = 0 Then
        #ifdef ARCADE_MODE
            protaX = 60
            Return
        #Else
            moveScreen = 4
        #endif
    Elseif canMoveLeft()
        #ifdef SIDE_VIEW
            #ifdef LADDERS_ENABLED
                If CheckCollisionLadder(protaX, protaY) Then
                    saveProta(protaY, protaX - 1, getNextFrameLadder(), 0)
                    Return
                End If
            #endif
        #endif
        protaFrame = getNextFrameRunning()
        Dim nextSprite as Ubyte = protaFrame + 1
        #ifdef SIDE_VIEW
            #ifdef DASH_ENABLED
                If dashTimer > 0 Then nextSprite = getNextFrameJumpingFalling()
            #endif
        #endif
        saveProta(protaY, protaX - 1, nextSprite, 0)
    End If
End Sub

Sub rightKey()
    If protaDirection <> 1 Then
        #ifdef SWORD_ENABLED
            If swordTimer > 0 Then swordDirection = 1
        #endif
        protaFrame = 0
        protaDirection = 1
        saveProta(protaY, protaX, getNextFrameRunning(), protaDirection)
    End If
    
    If protaX = 60 Then
        #ifdef ARCADE_MODE
            protaX = 0
            Return
        #Else
            moveScreen = 6
        #endif
    Elseif canMoveRight()
        #ifdef SIDE_VIEW
            #ifdef LADDERS_ENABLED
                If CheckCollisionLadder(protaX, protaY) Then
                    saveProta(protaY, protaX + 1, getNextFrameLadder(), 1)
                    Return
                End If
            #endif
        #endif
        protaFrame = getNextFrameRunning()
        Dim nextSprite as Ubyte = protaFrame + 1
        #ifdef SIDE_VIEW
            #ifdef DASH_ENABLED
                If dashTimer > 0 Then nextSprite = getNextFrameJumpingFalling()
            #endif
        #endif
        saveProta(protaY, protaX + 1, nextSprite, 1)
    End If
End Sub

Sub upKey()
    #ifdef SIDE_VIEW
        #ifdef LADDERS_ENABLED
            If CheckCollisionLadder(protaX, protaY) Then
                If protaY = 0 Then
                    #ifdef ARCADE_MODE
                        protaY = 39
                    #else
                        moveScreen = 8 ' stop jumping
                    #endif
                    Return
                End If
                If Not checkProtaSolidCollision(protaX, protaY - 1) Then
                    protaY = protaY - 1
                    protaTile = getNextFrameLadder()
                End If
            Else
                jump()
            End If
        #Else
            jump()
        #endif
    #Else
        If protaDirection <> 8 Then
            protaFrame = 4
            protaDirection = 8
        End If
        If canMoveUp() Then
            protaFrame = getNextFrameRunning()
            saveProta(protaY - 1, protaX, protaFrame + 1, 8)
            If protaY < 2 Then
                moveScreen = 8
            End If
        End If
    #endif
End Sub

#ifdef SWORD_ENABLED
    Sub checkSwordBreakableTiles()
        Dim swordX As Ubyte
        If swordDirection = 1 Then
            swordX = protaX + 4
            If swordX >= 60 Then swordX = 60
        Else
            If protaX >= 2 Then swordX = protaX - 2 Else swordX = 0
        End If
        
        Dim col1 As Ubyte = swordX >> 1
        Dim col2 As Ubyte = (swordX + 1) >> 1
        Dim lin1 As Ubyte = (protaY + 1) >> 1
        Dim lin2 As Ubyte = (protaY + 2) >> 1
        
        breakTileAt(col1, lin1)
        If lin2 <> lin1 Then breakTileAt(col1, lin2)
        If col2 <> col1 Then
            breakTileAt(col2, lin1)
            If lin2 <> lin1 Then breakTileAt(col2, lin2)
        End If
    End Sub
#endif

Sub downKey()
    ' Sword Attack Logic
    #ifdef SWORD_ENABLED
        If noKeyPressedForSword Then
            noKeyPressedForSword = 0
            
            Dim skip As Ubyte = 0
            #ifdef SIDE_VIEW
                #ifdef LADDERS_ENABLED
                    If CheckCollisionLadder(protaX, protaY) Or CheckCollisionLadder(protaX, protaY + 1) Then
                        skip = 1
                    End If
                #endif
            #endif
            If skip = 0 Then
                If swordTimer = 0 Then
                    swordTimer = SWORD_DURATION
                    swordDirection = protaDirection
                    checkSwordBreakableTiles()
                    #ifdef IDLE_ENABLED
                        protaLoopCounter = 0
                        
                        If protaDirection = 1 Then
                            saveProta(protaY, protaX, 1, 1) ' 1 = FIRST_RUNNING_PROTA_SPRITE_RIGHT
                        Else
                            saveProta(protaY, protaX, 5, 0) ' 5 = FIRST_RUNNING_PROTA_SPRITE_LEFT
                        End If
                    #endif
                    BeepFX_Play(2)
                End If
            End If
        End If
    #endif
    
    #ifdef OVERHEAD_VIEW
        If protaDirection <> 2 Then
            protaFrame = 6
            protaDirection = 2
        End If
        If canMoveDown() Then
            If protaY >= MAX_LINE Then
                #ifndef ARCADE_MODE
                    moveScreen = 2
                #endif
            Else
                protaFrame = getNextFrameRunning()
                saveProta(protaY + 1, protaX, protaFrame + 1, 2)
            End If
        End If
    #Else
        If checkProtaSolidCollision(protaX, protaY + 1) Then Return
        If checkTravesablePlatformFromTopAndAll(protaX, protaY + 4) Or checkTravesablePlatformFromTopAndAll(protaX + 1, protaY + 4) Or checkTravesablePlatformFromTopAndAll(protaX + 2, protaY + 4) Or checkTravesablePlatformFromTopAndAll(protaX, protaY + 2) Or checkTravesablePlatformFromTopAndAll(protaX + 1, protaY + 2) Or checkTravesablePlatformFromTopAndAll(protaX + 2, protaY + 2) Or checkTravesablePlatformFromTopAndAll(protaX, protaY) Or checkTravesablePlatformFromTopAndAll(protaX + 1, protaY) Or checkTravesablePlatformFromTopAndAll(protaX + 2, protaY) Then
            protaY = protaY + 2
            Return
        End If
        #ifdef LADDERS_ENABLED
            If CheckCollisionLadder(protaX, protaY) Or CheckCollisionLadder(protaX, protaY + 1) Then
                If protaY = MAX_LINE Then
                    #ifdef ARCADE_MODE
                        protaY = 0
                    #else
                        moveScreen = 2 ' stop jumping
                    #endif
                    Return
                End If
                protaY = protaY + 1
                protaTile = getNextFrameLadder()
            End If
        #endif
    #endif
End Sub

Sub fireKey()
    #ifdef SHOOTING_ENABLED
        shoot()
    #endif
End Sub

Function checkDashingOrWalljumping() As Ubyte
    #ifdef SIDE_VIEW
        #ifdef WALL_JUMP_ENABLED
            If wallJumpTimer > 0 Then
                Dim kLeft As Ubyte = 0
                Dim kRight As Ubyte = 0
                If kempston Then
                    Dim nJoy As Ubyte = In(31)
                    If nJoy bAND %10 Then kLeft = 1
                    If nJoy bAND %1 Then kRight = 1
                Else
                    kLeft = MultiKeys(gUI(keyArray, LEFT))
                    kRight = MultiKeys(gUI(keyArray, RIGHT))
                End If
                
                If (protaDirection = 0 And kRight <> 0) Or (protaDirection = 1 And kLeft <> 0) Then
                    wallJumpTimer = 0
                    #ifdef DISABLE_CONTINUOUS_JUMP
                        noKeyPressedForJump = 1
                    #endif
                    Return 0
                End If

                wallJumpTimer = wallJumpTimer - 1
                If protaDirection = 0 Then
                    If canMoveLeft() Then
                        leftKey()
                    Else
                        wallJumpTimer = 0
                        #ifdef DISABLE_CONTINUOUS_JUMP
                            noKeyPressedForJump = 1
                        #endif
                        Return 0
                    End If
                Else
                    If canMoveRight() Then
                        rightKey()
                    Else
                        wallJumpTimer = 0
                        #ifdef DISABLE_CONTINUOUS_JUMP
                            noKeyPressedForJump = 1
                        #endif
                        Return 0
                    End If
                End If
                
                If kempston Then
                    If In(31) bAND %10000 Then fireKey()
                Else
                    If MultiKeys(gUI(keyArray, FIRE))<>0 Then fireKey()
                End If
                Return 1
            End If
        #endif
        
        #ifdef DASH_ENABLED
            dashGhostActive = 0
            If dashTimer > 0 Then
                dashGhostX = protaX
                dashGhostY = protaY
                dashGhostTile = protaTile
                dashGhostActive = 1
                dashTimer = dashTimer - 1
                Dim i As Ubyte
                For i = 1 To 2
                    If protaDirection = 0 Then
                        leftKey()
                    Else
                        rightKey()
                    End If
                    #ifdef WALL_JUMP_ENABLED
                        If wallJumpTimer > 0 Then Exit For ' Break if wall hit (optional)
                    #endif
                Next i
                Return 1
            End If
        #endif
    #endif
    Return 0
End Function

Sub resetToFirstFrameOnStop()
    #ifdef SIDE_VIEW
        If isJumping() Then Return
        If canMoveDown() Then Return
        #ifdef LADDERS_ENABLED
            If CheckCollisionLadder(protaX, protaY) Then Return
        #endif
        If protaDirection = 1 Then
            If protaTile <> FIRST_RUNNING_PROTA_SPRITE_RIGHT Then
                protaFrame = 0
                saveProta(protaY, protaX, FIRST_RUNNING_PROTA_SPRITE_RIGHT, protaDirection)
            End If
        Else
            If protaTile <> FIRST_RUNNING_PROTA_SPRITE_LEFT Then
                protaFrame = 4
                saveProta(protaY, protaX, FIRST_RUNNING_PROTA_SPRITE_LEFT, protaDirection)
            End If
        End If
    #Else
        Dim baseFrame As Ubyte
        If protaDirection = 1 Then
            baseFrame = 0
        Elseif protaDirection = 0 Then
            baseFrame = 2
        Elseif protaDirection = 8 Then
            baseFrame = 4
        Else
            baseFrame = 6
        End If
        If protaTile <> baseFrame + 1 Then
            protaFrame = baseFrame
            saveProta(protaY, protaX, baseFrame + 1, protaDirection)
        End If
    #endif
End Sub

Sub keyboardListen()
    If kempston Then
        Dim n As Ubyte = In(31)
        If n bAND %10 Then leftKey()
        If n bAND %1 Then rightKey()
        If n bAND %1000 Then upKey()
        If n bAND %100 Then downKey()
        If n bAND %10000 Then fireKey()
        
        #ifdef SWORD_ENABLED
            If n bAND %100 = 0 Then noKeyPressedForSword = 1
        #endif
        #ifdef SHOOTING_ENABLED
            If n bAND %10000 = 0 Then noKeyPressedForShoot = 1
        #endif
        #ifdef SIDE_VIEW
            #ifdef DISABLE_CONTINUOUS_JUMP
                If n bAND %1000 = 0 Then noKeyPressedForJump = 1
            #endif
        #endif
        
        #ifdef IDLE_ENABLED
            If n = 0 Then
                If protaLoopCounter < IDLE_TIME Then protaLoopCounter = protaLoopCounter + 1
            Else
                protaLoopCounter = 0
            End If
        #endif
        If n bAND %1111 = 0 Then
            #ifdef IDLE_ENABLED
                If protaLoopCounter < IDLE_TIME Then resetToFirstFrameOnStop()
            #Else
                resetToFirstFrameOnStop()
            #endif
        End If
    Else
        Dim kLeft As Ubyte = MultiKeys(gUI(keyArray, LEFT))
        Dim kRight As Ubyte = MultiKeys(gUI(keyArray, RIGHT))
        Dim kUp As Ubyte = MultiKeys(gUI(keyArray, UP))
        Dim kDown As Ubyte = MultiKeys(gUI(keyArray, DOWN))
        Dim kFire As Ubyte = MultiKeys(gUI(keyArray, FIRE))
        
        If kLeft <> 0 Then leftKey()
        If kRight <> 0 Then rightKey()
        If kUp <> 0 Then upKey()
        If kDown <> 0 Then downKey()
        If kFire <> 0 Then fireKey()
        
        #ifdef SWORD_ENABLED
            If kDown = 0 Then noKeyPressedForSword = 1
        #endif
        #ifdef SHOOTING_ENABLED
            If kFire = 0 Then noKeyPressedForShoot = 1
        #endif
        #ifdef SIDE_VIEW
            #ifdef DISABLE_CONTINUOUS_JUMP
                If kUp = 0 Then noKeyPressedForJump = 1
            #endif
        #endif
        
        Dim anyDir As Ubyte = kLeft Or kRight Or kUp Or kDown
        
        #ifdef IDLE_ENABLED
            If anyDir = 0 And kFire = 0 Then
                If protaLoopCounter < IDLE_TIME Then protaLoopCounter = protaLoopCounter + 1
            Else
                protaLoopCounter = 0
            End If
        #endif
        
        If anyDir = 0 Then
            #ifdef IDLE_ENABLED
                If protaLoopCounter < IDLE_TIME Then resetToFirstFrameOnStop()
            #Else
                resetToFirstFrameOnStop()
            #endif
        End If
    End If
End Sub

Function checkTileObject(tile As Ubyte) As Ubyte
    If tile < 186 Then Return 0
    
    If tile = ITEM_TILE Then
        currentItems = currentItems + ITEMS_INCREMENT
        #ifdef HISCORE_ENABLED
            incrementScore(100)
        #endif
        #ifdef BORDER_COLOR_ITEM
            Border BORDER_COLOR_ITEM
            resetBorder = 1
        #endif
        shouldPrintHud = 1
        #ifdef MESSAGES_ENABLED
            #ifdef ITEM_FOUND_LINE1
                printMessage(ITEM_FOUND_LINE1, ITEM_FOUND_LINE2, ITEM_FOUND_PAPER, ITEM_FOUND_INK)
            #endif
        #endif
        #ifdef ARCADE_MODE
            If currentItems = itemsToFind Then
                drawKey()
            End If
        #endif
        
        If currentItems = ITEMS_TO_OPEN_DOORS Then
            removeTilesFromScreen(ITEMS_DOOR_TILE)
        End If
        BeepFX_Play(5)
        Return 1
    Elseif tile = KEY_TILE Then
        #ifdef ARCADE_MODE
            #ifdef ARCADE_SHOW_INTERMEDIATE_SCREEN
                moveScreen = 6
                Return 1
            #else
                #ifdef HISCORE_ENABLED
                    incrementScore(timerSeconds)
                #endif
                shouldPrintHud = 1
                If currentScreen = SCREENS_COUNT Then
                    ending()
                Else
                    moveScreen = 6
                    Return 1
                End If
            #endif
        #endif
        currentKeys = currentKeys + 1
        #ifdef BORDER_COLOR_KEY
            Border BORDER_COLOR_KEY
            resetBorder = 1
        #endif
        shouldPrintHud = 1
        #ifdef MESSAGES_ENABLED
            #ifdef KEY_FOUND_LINE1
                printMessage(KEY_FOUND_LINE1, KEY_FOUND_LINE2, KEY_FOUND_PAPER, KEY_FOUND_INK)
            #endif
        #endif
        BeepFX_Play(3)
        Return 1
    Elseif tile = LIFE_TILE Then
        currentLife = currentLife + LIFE_AMOUNT
        #ifdef BORDER_COLOR_LIFE
            Border BORDER_COLOR_LIFE
            resetBorder = 1
        #endif
        shouldPrintHud = 1
        #ifdef MESSAGES_ENABLED
            #ifdef LIFE_FOUND_LINE1
                printMessage(LIFE_FOUND_LINE1, LIFE_FOUND_LINE2, LIFE_FOUND_PAPER, LIFE_FOUND_INK)
            #endif
        #endif
        BeepFX_Play(6)
        Return 1
        #ifdef AMMO_ENABLED
        Elseif tile = AMMO_TILE Then
            If currentAmmo < 250 Then
                If currentAmmo + AMMO_INCREMENT > 250 Then
                    currentAmmo = 250
                Else
                    currentAmmo = currentAmmo + AMMO_INCREMENT
                End If
                shouldPrintHud = 1
                #ifdef MESSAGES_ENABLED
                    #ifdef AMMO_FOUND_LINE1
                        printMessage(AMMO_FOUND_LINE1, AMMO_FOUND_LINE2, AMMO_FOUND_PAPER, AMMO_FOUND_INK)
                    #endif
                #endif
                BeepFX_Play(6)
                Return 1
            End If
        #endif
        #ifdef DASH_ENABLED
        Elseif tile = 188 Then
            dashActive = 1
            #ifdef MESSAGES_ENABLED
                #ifdef DASH_ACTIVE_LINE1
                    printMessage(DASH_ACTIVE_LINE1, DASH_ACTIVE_LINE2, DASH_ACTIVE_PAPER, DASH_ACTIVE_INK)
                #endif
            #endif
            BeepFX_Play(6)
            Return 1
        #endif
        #ifdef TEXTS_ENABLED
        Elseif tile = 186 Then
            showTextInTheScreen(currentScreen, TEXTS_INK, TEXTS_PAPER)
            Return 0
        #endif
    End If
    Return 0
End Function

Sub processTileContact(tCol as Ubyte, tLin as Ubyte, bCol as Ubyte, bLin as Ubyte)
    Dim tile As Ubyte = GetTile(tCol, tLin)
    If checkTileObject(tile) Then
        #ifndef ARCADE_MODE
            addScreenObject(tile, tCol, tLin)
        #endif
        Dim besideTile As Ubyte = GetTile(bCol, bLin)
        If besideTile = 0 Then
            FillWithTileChecked(0, 1, 1, BACKGROUND_ATTRIBUTE, tCol, tLin)
        Else
            FillWithTileChecked(0, 1, 1, gUB(attrSet, besideTile), tCol, tLin)
        End If
    End If
End Sub

Sub checkObjectContact()
    Dim col As Ubyte = protaX >> 1
    Dim lin As Ubyte = protaY >> 1
    
    processTileContact(col, lin, col, lin - 1)
    processTileContact(col + 1, lin, col, lin)
    processTileContact(col, lin + 1, col, lin)
    processTileContact(col + 1, lin + 1, col, lin)
End Sub

Sub checkDamageByTile()
    If invincible Then Return
    
    If CheckCollisionDamage(protaX, protaY) Then
        decrementLife()
    End If
End Sub

#ifdef IDLE_ENABLED
    Sub animateIdle()
        If protaLoopCounter >= IDLE_TIME Then
            If isJumping() Then Return
            
            #ifdef SIDE_VIEW
                #ifdef JETPACK_FUEL
                    If isFalling() Then Return
                #endif
            #endif
            

            #ifdef LADDERS_ENABLED
                If CheckCollisionLadder(protaX, protaY) Then Return
            #endif
            
            saveProta(protaY, protaX, getNextProtaIdleSprite(), protaDirection)
        End If
    End Sub
#endif

#ifdef SWORD_ENABLED
    Sub updateSword()
        If swordTimer > 0 Then
            swordTimer = swordTimer - 1
            checkSwordBreakableTiles()
        End If
    End Sub
#endif

Sub protaMovement()
    #ifdef SWORD_ENABLED
        updateSword()
    #endif
    
    #ifdef LIVES_MODE_GRAVEYARD
        If invincible Then Return
    #endif
    
    If Not checkDashingOrWalljumping() Then
        keyboardListen()
    End If
    
    checkObjectContact()
    
    #ifdef SIDE_VIEW
        #ifndef JETPACK_FUEL
            checkIsJumping()
        #Else
            checkIsFlying()
        #endif
        gravity()
    #endif
    
    #ifdef MESSAGES_ENABLED
        checkMessageForDelete()
    #endif
End Sub