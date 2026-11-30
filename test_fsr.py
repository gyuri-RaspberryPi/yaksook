"""압력 센서(물컵) 단독 테스트

실행: sudo .venv/bin/python test_fsr.py   (종료: Ctrl+C)
FSR 상태가 바뀔 때마다 바로 표시하고, 컵을 들었다 놓을 때마다 물 마심 횟수를 1씩 올립니다.
"""

import time

import config
from gpiozero import Button

btn = Button(config.FSR_PIN, pull_up=None, active_state=True, bounce_time=0.05)
count = 0
lifted_at = None
last = btn.is_pressed

print("지금 상태:", "눌림 (컵 있음)" if last else "안 눌림 (컵 없음)")
print("FSR을 눌렀다 떼 보세요. 상태가 바뀔 때마다 표시됩니다. (종료: Ctrl+C)\n")

try:
    while True:
        now = btn.is_pressed
        if now != last:
            if now:
                if lifted_at is not None:
                    count += 1
                    print(f"컵 놓임 ({time.time() - lifted_at:.1f}초 들었음) -> 물 마심 {count}회")
                else:
                    print("컵 놓임")
            else:
                lifted_at = time.time()
                print("컵 들림")
            last = now
        time.sleep(0.05)
except KeyboardInterrupt:
    print(f"\n총 물 마심 {count}회")
