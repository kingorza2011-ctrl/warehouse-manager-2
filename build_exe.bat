@echo off
chcp 65001 >nul
echo === Warehouse Manager 2 - Windows EXE Oluşturucu ===
echo.

where python >nul 2>&1
if errorlevel 1 (
    echo [HATA] Python bulunamadı!
    echo Lütfen python.org adresinden Python 3 kurun (kurarken "Add Python to PATH" kutusunu işaretleyin).
    pause
    exit /b 1
)

echo [1/3] Gerekli paketler kuruluyor (pywebview, pyinstaller)...
python -m pip install --upgrade pip
python -m pip install pywebview pyinstaller
if errorlevel 1 (
    echo [HATA] Paket kurulumu başarısız oldu. İnternet bağlantınızı kontrol edin.
    pause
    exit /b 1
)

echo.
echo [2/3] WarehouseManager2.exe derleniyor...
python -m PyInstaller --noconfirm --onefile --noconsole --name "WarehouseManager2" --add-data "warehouse.html;." app.py
if errorlevel 1 (
    echo [HATA] EXE oluşturulamadı.
    pause
    exit /b 1
)

echo.
echo [3/3] Tamamlandı!
echo EXE dosyanız burada: dist\WarehouseManager2.exe
echo.
pause
