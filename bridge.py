import serial
import pyautogui
import time

# Փոխիր 'COM3'-ը քո Arduino-ի իրական պորտի անունով (օրինակ՝ 'COM4' կամ Mac-ում '/dev/cu.usbmodem...')
arduino_port = 'COM3' 
baud_rate = 9600

try:
    ser = serial.Serial(arduino_port, baud_rate, timeout=1)
    print("Կապը հաստատված է: Բացիր վեբ էջը և խաղա:")
    time.sleep(2) # Սպասում ենք կապի կայունացմանը

    while True:
        if ser.in_waiting > 0:
            line = ser.readline().decode('utf-8').strip()
            
            if line == "LEFT":
                pyautogui.press('left')
            elif line == "RIGHT":
                pyautogui.press('right')
            elif line == "UP":
                pyautogui.press('up')
            elif line == "DOWN":
                pyautogui.press('down')
                
except KeyboardInterrupt:
    print("\nԾրագիրն ավարտվեց:")
except Exception as e:
    print(f"Սխալ տեղի ունեցավ: {e}")