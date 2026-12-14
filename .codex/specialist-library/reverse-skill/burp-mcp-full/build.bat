@echo off
setlocal enabledelayedexpansion

:: BurpSuite MCP Full Control - Windows Build Script
:: Produces: build\libs\burp-mcp-full.jar (fat jar, Burp-loadable)

set "SCRIPT_DIR=%~dp0"
set "SRC=%SCRIPT_DIR%src\main\java\com\burpmcp"
set "RES=%SCRIPT_DIR%src\main\resources"
set "LIB=%SCRIPT_DIR%lib"
set "OUT=%SCRIPT_DIR%build\classes"
set "DIST=%SCRIPT_DIR%build\libs"

:: ===== Detect JDK (JAVA_HOME -> PATH) =====
set "JAVAC="
set "JAR_CMD="

if defined JAVA_HOME (
    if exist "%JAVA_HOME%\bin\javac.exe" (
        set "JAVAC=%JAVA_HOME%\bin\javac.exe"
        set "JAR_CMD=%JAVA_HOME%\bin\jar.exe"
    )
)

if not defined JAVAC (
    where javac >nul 2>nul
    if not errorlevel 1 (
        for /f "delims=" %%i in ('where javac') do (
            set "JAVAC=%%i"
            goto :javac_found
        )
    )
)
:javac_found

if not defined JAR_CMD (
    for %%I in ("%JAVAC%") do set "JAR_CMD=%%~dpIjar.exe"
)
if not exist "%JAR_CMD%" (
    echo ERROR: jar.exe not found beside javac. Set JAVA_HOME to a complete JDK.
    exit /b 1
)

if not defined JAVAC (
    echo ERROR: javac not found in JAVA_HOME or PATH.
    echo Set JAVA_HOME to your JDK 21+ install directory, e.g.:
    echo     set JAVA_HOME=^<JDK install directory on this computer^>
    exit /b 1
)

echo [1/4] Downloading dependencies...
if not exist "%LIB%" mkdir "%LIB%"
if not exist "%LIB%\montoya-api.jar" curl -sL -o "%LIB%\montoya-api.jar" "https://repo1.maven.org/maven2/net/portswigger/burp/extensions/montoya-api/2025.5/montoya-api-2025.5.jar"
if not exist "%LIB%\gson.jar"        curl -sL -o "%LIB%\gson.jar"        "https://repo1.maven.org/maven2/com/google/code/gson/gson/2.11.0/gson-2.11.0.jar"
if not exist "%LIB%\nanohttpd.jar"   curl -sL -o "%LIB%\nanohttpd.jar"   "https://repo1.maven.org/maven2/org/nanohttpd/nanohttpd/2.3.1/nanohttpd-2.3.1.jar"

echo [2/4] Compiling...
if not exist "%OUT%" mkdir "%OUT%"
"%JAVAC%" --release 21 -encoding UTF-8 -cp "%LIB%\montoya-api.jar;%LIB%\gson.jar;%LIB%\nanohttpd.jar" -d "%OUT%" "%SRC%\*.java"
if errorlevel 1 (
    echo COMPILE FAILED
    exit /b 1
)

:: Copy resources (extension descriptor) so the jar is loadable by Burp
xcopy /e /i /y "%RES%\META-INF" "%OUT%\META-INF" >nul

echo [3/4] Packaging fat jar...
if not exist "%DIST%" mkdir "%DIST%"

:: Extract dependencies into classes dir
cd /d "%OUT%"
"%JAR_CMD%" xf "%LIB%\gson.jar" com
"%JAR_CMD%" xf "%LIB%\nanohttpd.jar" fi
cd /d "%SCRIPT_DIR%"

:: Create jar
"%JAR_CMD%" cf "%DIST%\burp-mcp-full.jar" -C "%OUT%" .

echo [4/4] Done!
echo Output: %DIST%\burp-mcp-full.jar
echo.
echo Install: Burp Suite -^> Extensions -^> Add -^> Java -^> Select %DIST%\burp-mcp-full.jar
echo.
echo MCP config (any client):
echo   { "command": "node", "args": ["%~dp0mcp-bridge.js"] }
