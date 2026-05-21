@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creando entorno virtual...
    py -m venv .venv
    if errorlevel 1 goto :error
)

echo Activando entorno virtual...
call ".venv\Scripts\activate.bat"
if errorlevel 1 goto :error

if not exist ".env" (
    echo Creando archivo .env desde .env.example...
    copy /Y ".env.example" ".env" >nul
)

echo Instalando dependencias...
python -m pip install --upgrade pip
if errorlevel 1 goto :error
python -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo.
echo Verifica antes de continuar:
echo 1. Que MySQL este encendido.
echo 2. Que ya importaste database_init.sql en MySQL.
echo 3. Que exista la carpeta yolov5 o configuraste YOLOV5_PATH en .env.
echo 4. Que exista models\best.pt o configuraste YOLO_MODEL_PATH en .env.
echo.
echo Iniciando Smart Bakery...
python app.py
goto :end

:error
echo.
echo Ocurrio un error durante la configuracion o ejecucion.
pause
exit /b 1

:end
echo.
pause
endlocal
