@echo off
setlocal EnableExtensions
title Horizon Go-Kart - Instalare automata Windows

set "REPO=%~dp0"
set "DIST_HNMOD=%REPO%dist\gokart_native.hnmod"
set "MOD_DIR=%REPO%mixins\gokart_native"

REM Calea preferata: fisierul .hnmod din dist\ (il foloseste si update-windows.bat).
REM Daca lipseste, cadem inapoi pe folderul sursa mixins\gokart_native.
if exist "%DIST_HNMOD%" (
    set "MOD_TARGET=%DIST_HNMOD%"
) else if exist "%MOD_DIR%\horizon-mixin.toml" (
    set "MOD_TARGET=%MOD_DIR%"
) else (
    echo [EROARE] Nu am gasit nici "%DIST_HNMOD%", nici "%MOD_DIR%\horizon-mixin.toml".
    echo Asigura-te ca ai dezarhivat INTREGUL folder HorizonMods inainte sa rulezi acest fisier!
    pause
    exit /b 1
)

set "LAUNCHER=%LOCALAPPDATA%\Programs\Horizon Launcher\horizon-launcher.exe"
if not exist "%LAUNCHER%" (
    for /f "usebackq delims=" %%P in (`powershell -NoProfile -Command "$p = (Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match 'horizon-launcher' } | Select-Object -First 1).Path; if ($p) { Write-Output $p }"`) do (
        set "LAUNCHER=%%P"
    )
)

if not exist "%LAUNCHER%" (
    where horizon-launcher.exe >nul 2>nul
    if %ERRORLEVEL% EQU 0 set "LAUNCHER=horizon-launcher.exe"
)

if not exist "%LAUNCHER%" if not "%LAUNCHER%"=="horizon-launcher.exe" (
    echo [EROARE] Nu am gasit horizon-launcher.exe in locatia implicita:
    echo   %LOCALAPPDATA%\Programs\Horizon Launcher\horizon-launcher.exe
    echo Porneste Horizon Launcher si incearca din nou, sau instaleaza modul din
    echo tab-ul Mods -^> Add native mod from GitHub:
    echo   https://github.com/ExMarius/HorizonMods/tree/arena/fb5f91ff-horizonmods
    pause
    exit /b 1
)

echo ==============================================================
echo   Horizon Go-Kart (gokart_native v0.13.15) - Instalare
echo ==============================================================
echo Launcher gasit: "%LAUNCHER%"
echo Mod:             "%MOD_TARGET%"
echo.
echo IMPORTANT: modul merge DOAR cu launcherul 0.2.69 si un client/server
echo Horizon 26.3 (sursa pinuita: 2026-11-13, nightly-source/2026-11-13-9f42064).
echo Launcherul 0.2.70+ refuza acest format cu "unsupported package path".
echo Fereste-te de orice actualizare automata a acestei instante la 0.2.70.
echo.
echo Prima compilare descarca automat Rust in Horizon Launcher si poate dura
echo 15-25 de minute. Urmatoarele compilari dureaza 1-2 minute.
echo.

"%LAUNCHER%" native-build "%MOD_TARGET%" --trust-native-code
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [EROARE] native-build a returnat codul %ERRORLEVEL%.
    echo Ce verifici:
    echo   - ca instante de joc ruleaza 26.3 pe nightly 2026-11-13 (9f42064c);
    echo   - ca nu ai actualizat launcherul peste 0.2.69;
    echo   - ca ai spatiu pe disc si conexiune la internet pentru prima compilare;
    echo   - incearca varianta cu folderul sursa: muta dist\gokart_native.hnmod temporar
    echo     si ruleaza din nou acest fisier (va folosi mixins\gokart_native).
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo ==============================================================
echo   GATA! Modul Go-Kart a fost compilat si activat in instanta ta.
echo   Mergi in Horizon Launcher si apasa butonul PLAY.
echo   In joc: /gokart kit  sau  /vehicle kit
echo   Vehicul direct (ai nevoie de operator / cheats):
    echo     /vehicle spawn go_kart        (sau: quad_bike, atv, off_roader,
    echo      police_car, ambulance, smurd, fire_truck, street_coupe,
    echo      muscle_car, supercar, city_suv, taxi, brigadeiro)
echo   Comenzi utile: [H] = girofar/sirena, [K] = Garaj (tuning + vopsea)
echo ==============================================================
pause
