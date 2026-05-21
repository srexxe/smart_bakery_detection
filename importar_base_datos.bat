@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

if not exist ".env" (
    echo No se encontro el archivo .env
    echo Crea .env antes de importar la base de datos.
    pause
    exit /b 1
)

if not exist "database_init.sql" (
    echo No se encontro database_init.sql
    pause
    exit /b 1
)

for /f "usebackq tokens=1,* delims==" %%A in (".env") do (
    if not "%%A"=="" (
        if /i not "%%A"=="#" (
            set "%%A=%%B"
        )
    )
)

if "%MYSQL_HOST%"=="" set "MYSQL_HOST=localhost"
if "%MYSQL_PORT%"=="" set "MYSQL_PORT=3306"
if "%MYSQL_USER%"=="" set "MYSQL_USER=root"

echo.
echo Se importara database_init.sql usando:
echo Host: %MYSQL_HOST%
echo Puerto: %MYSQL_PORT%
echo Usuario: %MYSQL_USER%
echo.
echo MySQL pedira la contrasena si aplica.
echo.
mysql -h %MYSQL_HOST% -P %MYSQL_PORT% -u %MYSQL_USER% -p < database_init.sql
if errorlevel 1 goto :error

echo.
echo Base de datos importada correctamente.
pause
exit /b 0

:error
echo.
echo Ocurrio un error al importar la base de datos.
echo Verifica que MySQL este instalado y disponible en PATH.
pause
exit /b 1
