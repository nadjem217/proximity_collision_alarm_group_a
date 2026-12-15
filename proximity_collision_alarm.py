import time
try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    from mock import GPIO
from proximity_collision_alarm_error import ProximityCollisionAlarmError



class ProximityCollisionAlarm:
    TRIGGER_PIN=7
    ECHO_PIN=11
    BUZZER_PIN=15
    pushbutton_PIN=16
    def __init__(self):
            GPIO.setmode(GPIO.BOARD)

            GPIO.setup(self.TRIGGER_PIN, GPIO.OUT)
            GPIO.output(self.TRIGGER_PIN, GPIO.LOW)

            GPIO.setup(self.ECHO_PIN, GPIO.IN)

            GPIO.setup(self.BUZZER_PIN, GPIO.OUT)
            GPIO.output(self.BUZZER_PIN, GPIO.LOW)
            self.alarm_on = False

            GPIO.setup(self.pushbutton_PIN, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)


    def get_distance(self) -> float:
            GPIO.output(self.TRIGGER_PIN, GPIO.LOW)
            time.sleep(0.06)

            GPIO.output(self.TRIGGER_PIN, GPIO.HIGH)
            time.sleep(0.00001)
            GPIO.output(self.TRIGGER_PIN, GPIO.LOW)

            deadline = time.time() + 0.05

            while GPIO.input(self.ECHO_PIN) == GPIO.LOW:
                if time.time() >= deadline:
                    raise ProximityCollisionAlarmError(
                        "Echo rising edge timeout"
                    )

            pulse_start = time.time()

            deadline = time.time() + 0.05

            while GPIO.input(self.ECHO_PIN) == GPIO.HIGH:
                if time.time() >= deadline:
                    raise ProximityCollisionAlarmError(
                        "Echo falling edge timeout"
                    )

            pulse_end = time.time()

            pulse_duration = pulse_end - pulse_start

            distance = round(pulse_duration * 34300 / 2, 2)

            if not 2.0 <= distance <= 400.0:
                raise ProximityCollisionAlarmError(
                    "Distance out of range"
                )

            return distance

    def set_buzzer(self, state: bool) -> None:
            if not isinstance(state, bool):
                raise ProximityCollisionAlarmError("State must be a boolean")

            if state==True:
                GPIO.output(self.BUZZER_PIN, GPIO.HIGH)
            else:
                GPIO.output(self.BUZZER_PIN, GPIO.LOW)

            self.alarm_on = state

    def update_alarm(self) -> None:
        distance=self.get_distance()
        if distance<20:
            self.set_buzzer(True)
        else:
            self.set_buzzer(False)

    def stop_alarm(self) -> None:
        if GPIO.input(self.pushbutton_PIN) == GPIO.HIGH:
            self.set_buzzer(False)

    def cleanup(self) -> None:
        GPIO.output(self.BUZZER_PIN, GPIO.LOW)
        GPIO.cleanup()

