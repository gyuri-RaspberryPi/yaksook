"""실시간 상태 (시연 화면과 보호자 안부용)

- 센서별 지금 값: 초음파 거리, 자이로 기울기·뚜껑, 물컵 놓임, 로드셀
- 지금 어르신이 하고 있는 행동 (약통 앞 / 뚜껑 열림 / 물컵 들고 있음 / 자리 비움)
- 최근 기록: 센서 이벤트 -> 스테이션 안내 -> 보호자 알림 순서 그대로
- 스테이션 안내마다 번호(id)를 붙여서, 화면이 SSE를 놓쳐도 /api/live로 다시 받아 갈 수 있게 함
"""

import threading
from collections import deque
from datetime import datetime, timedelta

from .database import iso

NEAR_HOLD_SEC = 30  # 시연 버튼 '약통 앞에 옴'을 눌렀을 때 '앞에 있음'으로 보여 줄 시간


class Live:
    def __init__(self, mode: str):
        self.mode = mode  # "hardware" 또는 "simulation"
        self.lock = threading.Lock()
        self.seq = 0
        self.log = deque(maxlen=60)
        self.last_guidance = None
        self.last_seen = None
        self.sim_near_until = None
        self.state = None
        self.state_since = None
        self.sensors = self._empty_sensors()

    @staticmethod
    def _empty_sensors():
        return {
            "ultrasonic": {"distanceCm": None, "near": False},
            "gyro": {"tiltDeg": None, "lidOpen": False},
            "cup": {"placed": None},
            "loadcell": {"connected": False, "pillsLeft": None},
        }

    # ------------------------------------------------------------ 값 넣기
    def set(self, sensor: str, **values):
        with self.lock:
            self.sensors[sensor].update(values)

    def add(self, kind: str, text: str, level: str = "info", plain: str = None, now: datetime = None):
        """kind: sensor(센서 이벤트) / say(스테이션 안내) / alert(보호자 알림)
        plain: 보호자 화면 '최근 행동'에 보여 줄 쉬운 말 (센서 이벤트만)"""
        now = now or datetime.now()
        with self.lock:
            self.seq += 1
            item = {"id": self.seq, "at": iso(now), "kind": kind, "level": level, "text": text, "plain": plain}
            self.log.append(item)
            if kind == "sensor":
                self.last_seen = now
            return item

    def guidance(self, g: dict) -> dict:
        """스테이션 안내에 번호를 붙여 기록하고, 번호 붙은 안내를 돌려줌"""
        with self.lock:
            self.seq += 1
            g = {**g, "id": self.seq}
            self.last_guidance = g
            self.log.append({"id": self.seq, "at": g.get("at") or iso(datetime.now()), "kind": "say",
                             "level": g.get("level", "info"), "text": g["text"], "plain": None})
            return g

    def sim_near(self, now: datetime):
        with self.lock:
            self.sim_near_until = now + timedelta(seconds=NEAR_HOLD_SEC)

    def clear(self):
        with self.lock:
            self.log.clear()
            self.last_guidance = None
            self.last_seen = None
            self.sim_near_until = None
            self.state = self.state_since = None
            if self.mode != "hardware":
                self.sensors = self._empty_sensors()

    # ------------------------------------------------------------ 읽기
    def _activity(self, now: datetime):
        s = self.sensors
        near = s["ultrasonic"]["near"] or (self.sim_near_until is not None and now <= self.sim_near_until)
        if s["gyro"]["lidOpen"]:
            return "lid", "약통 뚜껑을 여셨어요"
        if s["cup"]["placed"] is False:
            return "cup", "물컵을 들고 계세요"
        if near:
            return "near", "약통 앞에 계세요"
        return "away", "약통 앞에 안 계세요"

    def snapshot(self, now: datetime, limit: int = 40) -> dict:
        with self.lock:
            state, text = self._activity(now)
            if state != self.state:
                self.state, self.state_since = state, now
            return {
                "serverTime": iso(now),
                "mode": self.mode,
                "sensors": {k: dict(v) for k, v in self.sensors.items()},
                "activity": {"state": state, "text": text, "since": iso(self.state_since),
                             "lastSeenAt": iso(self.last_seen) if self.last_seen else None},
                "lastGuidance": self.last_guidance,
                "log": list(self.log)[-limit:][::-1],  # 최신이 위
            }
