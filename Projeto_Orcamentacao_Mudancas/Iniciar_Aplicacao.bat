@echo off
cd /d "%~dp0"
echo A preparar o ambiente do projeto...
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  if errorlevel 1 goto erro
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto erro
echo.
echo A iniciar a aplicacao. O browser abre automaticamente.
echo Para parar, volte a esta janela e prima Ctrl+C.
echo.
".venv\Scripts\python.exe" run.py
goto fim
:erro
echo.
echo O arranque falhou. Leia a mensagem acima.
:fim
pause
