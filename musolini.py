import RPi.GPIO as GPIO
import time
import pyrebase
import glob
from datetime import datetime
import serial
import threading
from queue import Queue

# ================== Firebase Configuration ==================
firebaseConfig = {
    "apiKey": "AIzaSyBWjTvfBI-ZisLCKKbcQpoESKAo_XMOcbg",
    "authDomain": "aquarium-99168.firebaseapp.com",
    "databaseURL": "https://aquarium-99168-default-rtdb.firebaseio.com",
    "projectId": "aquarium-99168",
    "storageBucket": "aquarium-99168.firebasestorage.app",
    "messagingSenderId": "1095574558604",
    "appId": "1:1095574558604:web:e766ceb84aa6f7f94928a9",
    "measurementId": "G-L5NP0HBVYK"
}

fire = pyrebase.initialize_app(firebaseConfig)
db = fire.database()

# ================== GPIO Setup ==================
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

AIR_PUMP_PIN = 17
FILTER_PUMP_PIN = 27
HEATER_PIN = 22
LIGHT_RELAY_PIN = 18  # Relay controlling light

GPIO.setup(AIR_PUMP_PIN, GPIO.OUT)
GPIO.setup(FILTER_PUMP_PIN, GPIO.OUT)
GPIO.setup(HEATER_PIN, GPIO.OUT)
GPIO.setup(LIGHT_RELAY_PIN, GPIO.OUT)

GPIO.output(AIR_PUMP_PIN, GPIO.LOW)
GPIO.output(FILTER_PUMP_PIN, GPIO.LOW)
GPIO.output(HEATER_PIN, GPIO.LOW)
GPIO.output(LIGHT_RELAY_PIN, GPIO.LOW)  # light initially off

# ================== Temperature Sensor ==================
base_dir = '/sys/bus/w1/devices/'
device_folder = None
device_file = None
try:
    device_folder = glob.glob(base_dir + '28*')[0]
    device_file = device_folder + "/w1_slave"
except:
    device_file = None

def read_temp_raw():
    if not device_file:
        return ["NO\n","t=0"]
    with open(device_file, "r") as f:
        lines = f.readlines()
    return lines

def read_temp():
    if not device_file:
        return 0.0
    lines = read_temp_raw()
    attempts = 0
    while lines[0].strip()[-3:] != "YES" and attempts < 5:
        time.sleep(0.2)
        lines = read_temp_raw()
        attempts += 1
    try:
        temp_str = lines[1].split("t=")[-1]
        return float(temp_str)/1000.0
    except:
        return 0.0

# ================== Device States ==================
heater_state = False
filter_state = False
air_state = False
light_state = False
isFeedOn = False

# ================== Arduino Reconnect (feeding, TDS) ==================
arduino = None
command_queue = Queue()
serial_lock = threading.Lock()

def connect_arduino():
    global arduino
    while True:
        try:
            arduino = serial.Serial('/dev/ttyACM0', 9600, timeout=1)
            time.sleep(2)
            print("✅ Arduino connected (/dev/arduino)")
            return
        except Exception as e:
            print("⚠️ Failed to open /dev/arduino:", e)
            time.sleep(0.5)

def safe_write(cmd):
    global arduino
    try:
        with serial_lock:
            if not arduino or not arduino.is_open:
                raise serial.SerialException("Serial not open")
            arduino.write(cmd.encode())
            arduino.flush()
        return True
    except:
        command_queue.put(cmd)
        try:
            with serial_lock:
                if arduino:
                    arduino.close()
        except: pass
        arduino = None
        return False

def serial_worker():
    global arduino
    while True:
        if not arduino or not getattr(arduino, 'is_open', False):
            connect_arduino()
        try:
            if arduino and getattr(arduino, 'is_open', False):
                try:
                    waiting = arduino.in_waiting
                except (OSError, PermissionError):
#                    print("⚠️ Arduino disconnected / permission denied. Reconnecting...")
                    with serial_lock:
                        try: arduino.close()
                        except: pass
                    arduino = None
                    continue
                if waiting:
                    line = arduino.readline().decode(errors='ignore').strip()
                    if line.startswith("CLEAN:"):
                        try:
                            value = int(line.replace("CLEAN:","").replace("%","").strip())
                            db.child("pi").child("purity").set(value)
                        except: pass
            if not command_queue.empty():
                cmd = command_queue.get()
                safe_write(cmd)
        except (serial.SerialException, PermissionError):
#            print("⚠️ Lost connection / permission denied. Reconnecting...")
            with serial_lock:
                try: arduino.close()
                except: pass
            arduino = None
        time.sleep(0.1)

threading.Thread(target=serial_worker, daemon=True).start()

# ================== Device Control Functions ==================
def heaterOn():
    global heater_state
    if not heater_state:
        GPIO.output(HEATER_PIN, GPIO.HIGH)
        heater_state = True
        db.child("app").child("heater").set(True)
        print("🔥 Heater ON")

def heaterOff():
    global heater_state
    if heater_state:
        GPIO.output(HEATER_PIN, GPIO.LOW)
        heater_state = False
        db.child("app").child("heater").set(False)
        print("❄️ Heater OFF")

def airOn():
    global air_state
    if not air_state:
        GPIO.output(AIR_PUMP_PIN, GPIO.HIGH)
        air_state = True
        db.child("app").child("air").set(True)
        print("💨 Air ON")

def airOff():
    global air_state
    if air_state:
        GPIO.output(AIR_PUMP_PIN, GPIO.LOW)
        air_state = False
        db.child("app").child("air").set(False)
        print("💨 Air OFF")

def filterOn():
    global filter_state
    if not filter_state:
        GPIO.output(FILTER_PUMP_PIN, GPIO.HIGH)
        filter_state = True
        db.child("app").child("filter").set(True)
        print("💧 Filter ON")

def filterOff():
    global filter_state
    if filter_state:
        GPIO.output(FILTER_PUMP_PIN, GPIO.LOW)
        filter_state = False
        db.child("app").child("filter").set(False)
        print("💧 Filter OFF")

def lightOn():
    global light_state
    if not light_state:
        GPIO.output(LIGHT_RELAY_PIN, GPIO.HIGH)
        light_state = True
        db.child("app").child("light").set(True)
        print("💡 Light ON (Relay)")

def lightOff():
    global light_state
    if light_state:
        GPIO.output(LIGHT_RELAY_PIN, GPIO.LOW)
        light_state = False
        db.child("app").child("light").set(False)
        print("💡 Light OFF (Relay)")

def feedOn():
    global isFeedOn
    if isFeedOn:
        return
    print("🍽️ Feeding started")
    isFeedOn = True
    db.child("app").child("feed").set(True)
    try:
        while db.child("app").child("feed").get().val():
            command_queue.put("ON 512\n")
            time.sleep(0.5)
    finally:
        print("🍽️ Feeding finished")
        isFeedOn = False
        db.child("app").child("feed").set(False)

# ================== Auto Mode ==================
feed_hours = [9,14,19]
filter_hour = 10
filter_minute = 30
filter_last_on = None
air_interval_m = 20
air_last_on = None

def auto_mode_loop(fishCount):
    global filter_last_on, air_last_on
    now = datetime.now()
    if 8 <= now.hour < 20:
        lightOn()
    else:
        lightOff()
    if now.hour in feed_hours and now.minute == 0 and not isFeedOn:
        feedOn()
    if air_last_on is None or (datetime.now()-air_last_on).total_seconds() >= air_interval_m*60:
        airOn()
        time.sleep(fishCount*30)
        airOff()
        air_last_on = datetime.now()
    if now.hour == filter_hour and now.minute == filter_minute:
        if filter_last_on != now.date():
            filterOn()
            time.sleep(fishCount*25*60)
            filterOff()
            filter_last_on = now.date()

# ================== Firebase Stream ==================
def stream_handler(message):
    global isFeedOn
    auto_mode = db.child("app").child("autoMode").get().val()
    if not auto_mode:
        feed_val = db.child("app").child("feed").get().val()
        if feed_val and not isFeedOn:
            feedOn()
        elif not feed_val and isFeedOn:
            isFeedOn = False
        light_val = db.child("app").child("light").get().val()
        if light_val:
            lightOn()
        else:
            lightOff()
        if db.child("app").child("air").get().val(): airOn()
        else: airOff()
        if db.child("app").child("filter").get().val(): filterOn()
        else: filterOff()
        if db.child("app").child("heater").get().val(): heaterOn()
        else: heaterOff()
    else:
        fishCount = db.child("app").child("fishCount").get().val()
        auto_mode_loop(fishCount if fishCount else 1)

my_stream = db.child("app").stream(stream_handler)

# ================== Main Loop ==================
try:
    while True:
        temperature = read_temp()
        db.child("pi").child("temperature").set(round(temperature,2))
        auto_mode = db.child("app").child("autoMode").get().val()
        if auto_mode:
            if temperature < 24.0:
                heaterOn()
            elif temperature >= 26.0:
                heaterOff()
        time.sleep(2)
except KeyboardInterrupt:
    print("Cleaning up...")
    try:
        with serial_lock:
            if arduino and arduino.is_open:
                arduino.close()
    except: pass
    GPIO.cleanup()