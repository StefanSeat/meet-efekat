@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python nije instaliran. Instaliram ga, sacekaj...
  winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  echo.
  echo Python je instaliran. Zatvori ovaj prozor i ponovo dvaput klikni na ovaj fajl.
  pause
  exit /b
)
py -c "import cv2, mediapipe, pyvirtualcam, onnxruntime" >nul 2>nul
if errorlevel 1 (
  echo Prvo pokretanje: instaliram potrebne pakete, traje par minuta...
  py -m pip install -r requirements.txt
)
echo.
echo Pokrecem efekat. V znak = ukljuci, pesnica = iskljuci, taster Q u prozoru = izlaz.
echo U Google Meetu izaberi kameru: OBS Virtual Camera
echo.
py efekat.py --kacket kacket.png --logo logo.png --no-virtual
if errorlevel 1 pause
