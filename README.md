# 약속 💊 — 복약 확인 약통

어르신이 약통에 다가가면 안내하고, 뚜껑·무게·물컵으로 **복용 추정 / 꺼내기만 함 / 미복용**을 판정해
중복 복용·과다 복용·미복용을 보호자에게 알려 주는 라즈베리파이 + Flask 서비스입니다.

- 김규민 — 임베디드, 프론트엔드
- 김리원 — 백엔드, 디자인

---

## 1. 바로 실행해 보기 (센서 없이, 노트북에서)

VS Code에서 `medicine` 폴더를 열고 터미널(`Ctrl + \``)에서:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install flask
python3 app.py --demo
```

| 화면 | 주소 | 누가 |
| --- | --- | --- |
| 스테이션 | http://localhost:5000/ | 어르신 (약통 옆 모니터·태블릿) |
| 보호자 | http://localhost:5000/guardian | 보호자 (휴대폰) |
| 처방·설정 | http://localhost:5000/register | 보호자 |
| 주간 리포트 | http://localhost:5000/report | 보호자·의사 |
| **시연 화면** | http://localhost:5000/demo | 발표자 (프로젝터) — 센서 실시간 값, 센서 → 안내 → 보호자 알림 흐름, 시연 버튼 |

- `--demo`는 **지금이 약 먹을 시간**이 되도록 시연용 처방을 넣습니다 (복약 시각은 10~15분 뒤로 잡아서, 켜자마자 정시 안내가 나가지 않음). 다가옴 안내 쉬는 시간도 1분으로 줄입니다.
- 시연 화면의 **시연 초기화** 버튼은 오늘 기록·알림을 지우고 처방 시간을 다시 잡습니다. 리허설할 때마다 누르세요.
- 스테이션 화면에서 **"음성 안내 켜기"** 를 한 번 눌러야 소리가 납니다 (브라우저 정책).
- 보호자 화면 맨 아래 **"시연용 가짜 센서"** 버튼으로 다가옴·뚜껑 열림·2알 꺼냄·물컵을 흉내 낼 수 있습니다.

## 2. 라즈베리파이에서 실제 센서로 실행

```bash
git clone <우리 저장소 주소> && cd medicine
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements.txt
sudo raspi-config      # Interface Options → I2C → Enable (자이로용), 재부팅
```

센서를 하나씩 확인한 뒤 서버를 켭니다.

```bash
python3 test_ultrasonic.py     # 손을 50cm 안으로 → "다가옴!" 출력
python3 test_gyro.py           # 뚜껑 열기/닫기 → 기울기·열림 출력
python3 test_fsr.py            # 컵 올리기/내리기
python3 test_loadcell.py       # 4단계 무게 보정 → DB에 저장
sudo env TZ=Asia/Seoul .venv/bin/python app.py --hardware --demo --port 5050   # 실제 센서로 서버 실행
```

> 파이 시계가 UTC(영국 시간)이면 복약 시간이 9시간 어긋납니다. `TZ=Asia/Seoul`로 앱만 한국 시간으로 돌립니다.
> 시연 화면의 **자이로 기준 잡기**: 자이로(뚜껑)를 닫힌 자세로 두고 누르면 그 자세를 '닫힘' 기준으로 다시 잡습니다.

휴대폰은 **라즈베리파이와 같은 와이파이(핫스팟)** 에 연결하고 `http://<파이 IP>:5000/guardian` 으로 접속합니다.
파이 IP는 `hostname -I` 로 확인합니다.

### 배선 (config.py와 같아야 함)

| 센서 | 핀 | 라즈베리파이 (BCM) |
| --- | --- | --- |
| 초음파 HC-SR04P | VCC / GND / TRIG / ECHO | 3.3V / GND / GPIO23 / GPIO24 |
| 자이로 MPU-6050 | VCC / GND / SDA / SCL | 3.3V / GND / GPIO2 / GPIO3 |
| 압력 FSR (물컵) | 한쪽 → 3.3V, 다른 쪽 → GPIO17 + 10kΩ → GND | GPIO17 |
| 로드셀 HX711 | VCC / GND / DT / SCK | 3.3V / GND / GPIO5 / GPIO6 |

> HC-SR04P는 3.3V로 쓰면 ECHO를 그대로 연결해도 됩니다. 5V짜리 HC-SR04라면 ECHO에 분압 저항이 꼭 필요합니다.

## 3. 휴대폰·태블릿에 앱으로 설치

화면을 **앱(PWA)** 으로 설치할 수 있어요. 홈 화면에 💊 아이콘이 생기고 주소창 없이 열립니다.

| 기기 | 설치 방법 |
| --- | --- |
| 아이폰·아이패드 | 사파리로 `http://<파이 IP>:5000/guardian` 접속 → 아래 공유 버튼(□↑) → **홈 화면에 추가** |
| 안드로이드 | 크롬 주소창에 `chrome://flags/#unsafely-treat-insecure-origin-as-secure` → `http://<파이 IP>:5000` 입력 후 **Enabled** → 크롬 재시작 → 보호자 화면 위의 **앱 설치** 버튼 |
| 노트북 (크롬·엣지) | `http://localhost:5000/guardian` 접속 → 위쪽 **앱 설치** 버튼 또는 주소창 오른쪽 설치 아이콘 |

- **보호자 앱**(`/guardian`에서 설치): 세로 화면. 아이콘을 길게 누르면 처방·설정, 리포트로 바로 갑니다.
- **스테이션 앱**(`/`에서 설치): 가로 전체 화면. 약통 옆 태블릿에 켜 둡니다.
- 약통(라즈베리파이)이 꺼져 있거나 다른 와이파이에 있으면 앱이 **"약통 기기에 연결할 수 없어요"** 화면을 보여 주고, 연결이 돌아오면 자동으로 원래 화면으로 돌아갑니다.
- 안드로이드에서 크롬 설정을 바꾸는 이유: 앱 설치는 원래 `https` 주소에서만 됩니다. 집 와이파이 안에서 쓰는 `http://192.168…` 주소를 안전한 주소로 취급하게 하는 설정입니다.

## 4. 텔레그램 알림 (선택)

```bash
export MEDICINE_TELEGRAM_TOKEN="봇 토큰"
export MEDICINE_TELEGRAM_CHAT_ID="채팅 ID"
python3 app.py --hardware
```

그다음 처방·설정 화면에서 **"텔레그램으로 휴대폰 알림 받기"** 를 켭니다. 토큰이 없으면 보호자 웹 화면 알림만 동작합니다.

## 5. 테스트

```bash
python3 test_fake_sensor.py
```

센서 없이 시각을 직접 넣어 판정 로직과 API 23가지를 확인합니다. **코드를 고친 뒤에는 꼭 돌려 주세요.**

---

## 파일 구조

```
medicine/
├── app.py                 Flask 서버: 화면 4개 + API 15개 + 실시간 안내(SSE) + 시연용 /api/sim
├── config.py              핀 번호, 판정 기준값, 기본 설정
├── requirements.txt
├── model/
│   ├── database.py        SQLite 테이블·연결 (노션 구조에 추가한 파일)
│   ├── schedule.py        처방 검증·저장, 지금 어느 시간대인지 계산
│   ├── detector.py        ★ 판정의 중심: 다가옴·뚜껑·무게·물컵 이벤트 → 안내/알림
│   ├── alerts.py          알림 저장·중복 방지, 안부 확인(기상·무활동·밤 배회), 센서 고장
│   ├── report.py          오늘 상태, 주간 리포트, 남은 약, 활동 그래프
│   ├── notifier.py        텔레그램 전송
│   └── live.py            실시간 상태: 센서 값, 지금 행동, 센서→안내→알림 기록 (/api/live)
├── sensor/
│   ├── __init__.py        센서 4개를 묶어 0.1초마다 읽고 detector에 전달 (노션 구조에 추가한 파일)
│   ├── ultrasonic.py      초음파: 50cm 안으로 들어온 순간 감지
│   ├── gyro.py            자이로: 뚜껑 기울기 30° 이상 = 열림, 2초 멈추면 닫힘
│   ├── loadcell.py        로드셀: HX711 읽기, 무게 → 알약 개수
│   └── cup.py             압력(FSR): 물컵 들었다 놓음
├── templates/             index(스테이션) · guardian · register · report · demo(시연 화면)
│   └── _app_head.html     앱 설치용 공통 head (아이콘·manifest 연결)
├── static/
│   ├── css/style.css
│   ├── js/live.js         화면 4개 스크립트 (스테이션은 SSE로 실시간 안내 + 음성) + 앱 설치 버튼
│   ├── js/sw.js           서비스 워커: 앱 설치, 기기 꺼짐 화면 (/sw.js 주소로 제공)
│   ├── manifest-guardian.json   보호자 앱 정보 (이름·아이콘·세로)
│   ├── manifest-station.json    스테이션 앱 정보 (가로·전체 화면)
│   ├── offline.html       약통에 연결 안 될 때 보여 주는 화면
│   ├── icons/             앱 아이콘
│   └── sounds/            chime.wav(안내), alert.wav(경고)
├── db/                    medicine.db가 여기에 생김 (git에는 안 올라감)
├── test_fake_sensor.py    센서 없이 전체 로직 테스트
└── test_ultrasonic.py · test_gyro.py · test_fsr.py · test_loadcell.py   센서 단독 테스트
```

## 판정 흐름 한눈에

1. **초음파** 50cm 안 → 복약 시간인데 아직 안 먹었으면 15초 기다림
2. 15초 안에 **자이로**가 뚜껑 열림을 잡으면 "점심 약 2알 꺼내세요", 안 열면 "약 드실 시간이에요"
3. 뚜껑을 닫고 2초 멈추면 **로드셀**로 무게 측정 → 꺼낸 알약 개수
   - 맞게 꺼냄 → 기록 / 적게 → 더 꺼내라고 안내(합산) / 많이 → 과다 경고 / 이미 먹음 → 🔴 중복 복용 긴급 알림
4. 2분 안에 **압력 센서** 위 컵을 들었다 놓으면 "물과 함께 복용 추정", 아니면 보호자에게 확인 요청
5. 복약 시간 0분·15분에 안내, 30분 지나면 보호자에게 미복용 알림
