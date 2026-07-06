@echo off
chcp 65001 > nul
title Terry - Gemma 4 12B Setup

echo ========================================
echo Terry 0.2 - Gemma 4 12B 준비
echo ========================================
echo.

where ollama >nul 2>nul
if errorlevel 1 (
    echo [오류] Ollama를 찾을 수 없습니다.
    echo Ollama를 먼저 설치한 뒤 이 파일을 다시 실행하세요.
    pause
    exit /b 1
)

echo [1/2] Ollama 확인 완료
echo [2/2] gemma4:12b 다운로드를 시작합니다.
echo 모델 파일이 크므로 저장 공간을 확인하세요.
echo.

ollama pull gemma4:12b
if errorlevel 1 (
    echo.
    echo [오류] 모델 다운로드에 실패했습니다.
    pause
    exit /b 1
)

echo.
echo 완료: gemma4:12b가 준비되었습니다.
pause
