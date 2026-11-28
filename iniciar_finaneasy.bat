@echo off
title FinanEasy - Servidor Local UNICEPLAC
echo ============================================================
echo           INICIANDO SERVIDOR DO FINANEASY (UNICEPLAC)
echo ============================================================
echo.
echo 1. Navegando para o diretorio do projeto...
cd /d "C:\Users\maria\.gemini\antigravity\scratch\finaneasy\backend"
echo.
echo 2. Abrindo o navegador em http://localhost:8000 ...
start http://localhost:8000
echo.
echo 3. Servidor ativo!
echo    - Para desligar o site, basta fechar esta janela preta.
echo    - Mantenha esta janela aberta enquanto estiver navegando.
echo ============================================================
echo.
"C:\Users\maria\AppData\Local\Programs\Python\Python312\python.exe" -m uvicorn app.main:app --reload --port 8000
pause
