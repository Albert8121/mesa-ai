@echo off
where ollama >nul 2>nul || (echo Instala Ollama desde https://ollama.com/download/windows y vuelve a ejecutar este archivo. & pause & exit /b 1)
ollama pull qwen2.5:3b
pause
