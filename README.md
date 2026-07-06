# Terry 0.2 — Gemma 4 12B Edition

`myLittleMi_2026_ver`의 데스크톱 캐릭터 엔진을 재활용해 만든 로컬 AI 데스크톱 동반자 프로토타입입니다.

## 0.2에서 바뀐 점

- 기본 로컬 모델을 `gemma4:12b`로 변경
- 앱 시작 시 Ollama 연결과 모델 설치 여부를 백그라운드에서 확인
- 모델 미설치 시 `ollama pull gemma4:12b` 명령을 채팅창에 안내
- Gemma 4 첫 로딩을 고려해 LLM 타임아웃 확대
- 모델을 10분간 유지하도록 `keep_alive` 적용
- 최근 대화 컨텍스트 길이를 설정값으로 분리
- Gemma 4 준비용 `setup_gemma4.bat` 추가
- Terry 실행용 `run_terry.bat` 추가

## 현재 동작

- 투명 바탕화면 캐릭터
- 드래그 이동
- 걷기, 수면, 말하기, 춤, climb 등 기존 애니메이션 재활용
- 캐릭터 클릭 시 채팅창 열기
- Ollama + Gemma 4 12B로 완전 로컬 대화
- 외부 AI API 키 불필요
- LLM 호출과 모델 상태 확인을 Worker Thread에서 처리해 UI 멈춤 방지
- 최근 대화 로컬 저장 (`data/chat_history.json`)
- 시스템 트레이 상주
- 기본 스킨 폴더 구조 (`skins/default`)

## 실행 준비

### 1. Python 가상환경

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Ollama와 Gemma 4 12B 준비

Ollama를 설치한 뒤, 프로젝트 폴더의 아래 파일을 실행합니다.

```text
setup_gemma4.bat
```

또는 PowerShell에서 직접 실행합니다.

```powershell
ollama pull gemma4:12b
```

### 3. Terry 실행

```text
run_terry.bat
```

또는:

```powershell
python main.py
```

## 기본 모델 설정

`config.py`:

```python
OLLAMA_MODEL = "gemma4:12b"
OLLAMA_TIMEOUT_SEC = 600
OLLAMA_KEEP_ALIVE = "10m"
```

다른 Ollama 모델을 쓰고 싶을 때는 `OLLAMA_MODEL`만 바꾸면 됩니다.

## 성능 관련 참고

Gemma 4 12B는 4B 모델보다 무겁습니다. 특히 전용 NVIDIA GPU가 없는 PC에서는 첫 응답 전에 모델 로딩 시간이 길 수 있습니다. Terry는 모델을 한 번 사용한 뒤 10분 동안 메모리에 유지하도록 설정되어 있습니다.

현재 Terry는 프롬프트가 과도하게 커지지 않도록 최근 대화 일부만 모델에 전달합니다. 장기 기억 시스템은 이후 관련 기억만 검색해 넣는 방식으로 구현할 예정입니다.

## 현재 0.2에서 일부러 뺀 기능

- 장기 기억 및 관련 기억 검색
- 사용자 성향 자동 학습
- 성격 변화
- 스킨 선택 UI
- 화면/이미지 입력
- 일정/파일/앱 실행 도구
- 음성

다음 핵심 단계는 `기억 DB → 관련 기억 검색 → 사용자 성향 적응`입니다.
