<p align="center">
  <b>한국어</b>
  |
  <a href="https://github.com/NatsuFlatWhite/Raycipy-Emulator/blob/main/Eng.md">English</a>
</p>

# Raycipy-Emulator

레이시티 v1.325 (2007년 2월 8일 릴리즈) 클라이언트를 구동하기 위한 Python 기반 서버 에뮬레이터입니다.<br>
완성된 게임 서버가 아니며, 일부 패킷을 구현하여 **상업적 목적이 아닌 필드 구경과 추억 재현**을 목적으로 합니다.<br>
아직 버그가 다수 존재하며, 작동하지 않는 시스템이 많습니다.

## 소개

<p align="center">
  <img src="./Raycity_20260523_1408_001.png" alt="스크린샷" width="100%">
  <br>
  <sup>개편 전 도곡동 마을</sup>
</p>

v1.325는 게임 서비스 약 2달이 지난 시점의 클라이언트입니다.  
현재와는 다른 시스템이 많으며, 사양 최적화 패치(필드 텍스처 저화질, 디테일 감소)가 적용되기 전 마지막 버전입니다.

이때의 레이시티를 추억하거나 체험해 보기 위해 제작한 에뮬레이터입니다.

오래된 클라이언트 특성상 최신 Windows 환경에서는 일부 호환성 문제가 발생할 수 있습니다.  
현재 확인된 문제로는 엔진 사운드 활성화 시 사운드가 깨지거나 지직거리는 현상이 있습니다.

## 실행 방법

현재 저장소를 복제한 뒤 Windows에서 테스트하려면 [Windows 테스트 가이드](docs/windows-testing.md)를 참고하세요.

[클라이언트 다운로드](https://drive.google.com/file/d/1ZnlqomkJ58C7djYhDAkFgFsNB7RA_zRK/view?usp=sharing)

### 1. 데이터베이스 실행 (Docker)
MariaDB 컨테이너를 실행합니다:
```bash
# Docker DB 실행 (백그라운드)
start_db_docker.bat
# 또는
docker compose up -d db
```
*(Docker가 없거나 실행하지 않으면 자동으로 로컬 JSON 파일 `data/Raycity_db.json`을 사용합니다.)*

### 2. 서버 실행
```bash
# Python 서버 실행 (관리자 권한 권장)
start_server.bat
# 또는
python main.py

# 또는 Docker로 DB와 서버를 모두 한번에 실행:
start_all_docker.bat
```

### 3. 클라이언트 실행
- `stock.jmd` 파일을 클라이언트 폴더에 복사합니다 (상점 전체 아이템/차량 개방).
- `Raycity.exe`를 **Windows XP (Service Pack 3) 호환성 모드** 및 **관리자 권한**으로 실행합니다.
- 로그인 창에서 원하는 ID와 비밀번호를 입력하면 계정이 자동 생성됩니다.

## 설정 (.env)
`.env` 파일을 통해 서버 IP 및 포트, DB 연결을 자유롭게 변경할 수 있습니다:
- `RAYCITY_SERVER_IP`: 클라이언트가 접속할 IP (기본: `127.0.0.1`)
- `RAYCITY_DB_ENGINE`: `auto` (기본값 - Docker MySQL 우선, 실패 시 JSON), `mysql`, `json`
- `RAYCITY_DB_HOST`: `127.0.0.1` (Docker: `3306`)
- `RAYCITY_DB_USER`: `raycity` / `RAYCITY_DB_PASSWORD`: `raycity123`

## 기능
- HTTP
  - `serverlist.xml`을 전달합니다.
- Login
  - 로그인 처리
  - 캐릭터 생성/삭제/선택
  - 차량 목록/차량 정보 조회
  - 인벤토리 조회
  - 상점 아이템 구매 처리
  - 인벤토리 아이템 이동/장착 처리 일부
- Game
  - Agent 처리
  - 필드 입장/이동 처리 일부
  - 인벤토리/상점/아이템 처리 일부
  - TimeSync / KeepAlive
  - 계정 상태 갱신
- UDP
  - UDP Echo
  - 필드 입장 관련 응답
  - TimeSync 일부
- DB
  - 기본 저장 위치: `data/Raycity_db.json`
  - 캐릭터, 차량, 인벤토리, 아이템 등 저장
