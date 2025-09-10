import network
import time
from microdot import Microdot, send_file
import random
from machine import Pin, I2C, ADC
from bme_module import BME280Module
from utime import sleep

pinADC = ADC(Pin(35))
sda = Pin(21, Pin.IN)
scl = Pin(22, Pin.IN)
bz = Pin(14, Pin.OUT)

bme_module = BME280Module(0, scl, sda)

# Setup GPIO untuk lampu (sesuaikan pin sesuai hardware Anda)
lamp1_pin = Pin(2, Pin.OUT)  # Contoh menggunakan GPIO2
lamp2_pin = Pin(4, Pin.OUT)  # Contoh menggunakan GPIO4
lamp3_pin = Pin(5, Pin.OUT)  # Contoh menggunakan GPIO5


# Setup koneksi Wi-Fi
SSID = "BOE-"
PASSWORD = ""

def connect_wifi(ssid, password):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(ssid, password)
    
    print("Menghubungkan ke Wi-Fi...")
    while not wlan.isconnected():
        time.sleep(1)
        print("Masih mencoba...")
    
    print("Wi-Fi Terhubung!")
    print("Alamat IP:", wlan.ifconfig()[0])
    return wlan.ifconfig()[0]

# Hubungkan ke Wi-Fi
ip_address = connect_wifi(SSID, PASSWORD)

# Inisialisasi Microdot
app = Microdot()

# Rute utama
@app.route('/')
def index(request):
    return send_file('/index.html')

# Rute untuk file CSS
@app.route('/static/<filename>')
def static_files(request, filename):
    return send_file(f'static/{filename}')

# Rute API data suhu dan kelembaban
@app.route('/api/data')
def data_api(request):
    temp, pressure,humdt, altitude = bme_module.get_sensor_readings()
    # Data simulasi
    #suhu = round(random.uniform(20,35),2)
    suhu = temp
    
    if suhu>29:
        bz.on()
        sleep(1)
        bz.off()
        sleep(0.5)
        bz.on()
        sleep(1)
    else:
        bz.off()
        
    ldr = int((pinADC.read_u16()/65535)*100)
        
    humi = altitude
    data = {
        "temperature": suhu,
        "humidity": altitude,
        "ldr": ldr,
    }
    return data

# Route untuk mengontrol lampu
@app.route('/api/light-control')
def control_light(request):
    lamp = request.args.get('lamp')
    state = request.args.get('state')
    
    if lamp not in ['1', '2', '3'] or state not in ['on', 'off']:
        return {'status': 'error', 'message': 'Parameter tidak valid'}, 400
    
    # Tentukan pin berdasarkan lampu yang diminta
    pin = None
    if lamp == '1':
        pin = lamp1_pin
    elif lamp == '2':
        pin = lamp2_pin
    elif lamp == '3':
        pin = lamp3_pin
    
    # Kontrol lampu
    if state == 'on':
        pin.on()
        status = True
    else:
        pin.off()
        status = False
        
    return {
        'status': 'success',
        'lamp': f'lamp{lamp}',
        'state': state,
        'current_state': 'on' if status else 'off'
    }

#led state
@app.route('/api/light-status')
def control_light(request):    
    dataLed1 = lamp1_pin.value()
    dataLed2 = lamp2_pin.value()
    dataLed3 = lamp3_pin.value()

    return {
        'dataLed1':dataLed1,
        'dataLed2':dataLed2,
        'dataLed3':dataLed3
        }

# Mulai server
if __name__ == '__main__':
    lamp1_pin.off()
    lamp2_pin.off()
    lamp3_pin.off()
    print(ip_address)
    app.run(host=ip_address, port=5000, debug=True)
