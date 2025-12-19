from platform import machine
from machine import Pin,ADC,PWM,UART # type: ignore
import utime,time # type: ignore

from hx711 import HX711 # type: ignore
from utime import sleep_us # type: ignore

class Scales(HX711):
    def __init__(self, d_out, pd_sck):
        super(Scales, self).__init__(d_out, pd_sck)
        self.offset = 0

    def reset(self):
        self.power_off()
        self.power_on()

    def tare(self):
        self.offset = self.read()

    def raw_value(self):
        return self.read() - self.offset

    def stable_value(self, reads=10, delay_us=500):
        values = []
        for _ in range(reads):
            values.append(self.raw_value())
            sleep_us(delay_us)
        return self._stabilizer(values)

    @staticmethod
    def _stabilizer(values, deviation=10):
        weights = []
        for prev in values:
            weights.append(sum([1 for current in values if abs(prev - current) / (prev / 100) <= deviation]))
        return sorted(zip(values, weights), key=lambda x: x[1]).pop()[0]

rs = machine.Pin(10,machine.Pin.OUT)
e = machine.Pin(11,machine.Pin.OUT)
d4 = machine.Pin(12,machine.Pin.OUT)
d5 = machine.Pin(13,machine.Pin.OUT)
d6 = machine.Pin(14,machine.Pin.OUT)
d7 = machine.Pin(15,machine.Pin.OUT)
 
def pulseE():
    e.value(1)
    utime.sleep_us(40)
    e.value(0)
    utime.sleep_us(40)
def send2LCD4(BinNum):
    d4.value((BinNum & 0b00000001) >>0)
    d5.value((BinNum & 0b00000010) >>1)
    d6.value((BinNum & 0b00000100) >>2)
    d7.value((BinNum & 0b00001000) >>3)
    pulseE()
def send2LCD8(BinNum):
    d4.value((BinNum & 0b00010000) >>4)
    d5.value((BinNum & 0b00100000) >>5)
    d6.value((BinNum & 0b01000000) >>6)
    d7.value((BinNum & 0b10000000) >>7)
    pulseE()
    d4.value((BinNum & 0b00000001) >>0)
    d5.value((BinNum & 0b00000010) >>1)
    d6.value((BinNum & 0b00000100) >>2)
    d7.value((BinNum & 0b00001000) >>3)
    pulseE()
def setUpLCD():
    rs.value(0)
    send2LCD4(0b0011)#8 bit
    send2LCD4(0b0011)#8 bit
    send2LCD4(0b0011)#8 bit
    send2LCD4(0b0010)#4 bit
    send2LCD8(0b00101000)#4 bit,2 lines?,5*8 bots
    send2LCD8(0b00001100)#lcd on, blink off, cursor off.
    send2LCD8(0b00000110)#increment cursor, no display shift
    send2LCD8(0b00000001)#clear screen
    utime.sleep_ms(2)#clear screen needs a long delay
 
setUpLCD()
rs.value(1)
for x in '  WELCOME':
    send2LCD8(ord(x))



gs=ADC(26)


motor=Pin(9,Pin.OUT)
buz=Pin(8,Pin.OUT)
fs=Pin(21,Pin.IN)
motor.value(1)
buz.value(1)
wifi = machine.UART(1, baudrate=9600)
#print(uart0)
second=0

scales = Scales(d_out=5, pd_sck=6)
scales.tare()
time.sleep(10)
wifi.write("232042,HALQE0S0EIIUC3TI,0,0,thoraj,@123thoraj,"+str(0)+","+str(0)+","+str(0)+",\n")
while True:
    
       try:
           
           weight = int((scales.stable_value())/200)
           if(weight<5):
               weight=0
       except:
            weight=120
       
      
       gval=int(gs.read_u16()/100)
       fval=1-fs.value()
       
       print("G_WGT:" + str(weight) + "  FIRE:" + str(fval)+ "  GAS:" + str(gval))
       utime.sleep(1)
       lstr1="W:" + str(weight) +" Gms"
       lstr2="F:" + str(fval) + " G:" + str(gval)
       setUpLCD()
       rs.value(1)
       for x in lstr1:
            send2LCD8(ord(x))
            
       rs.value(0)
       time.sleep(0.02)
       send2LCD8(0b11000000)#
       time.sleep(0.02)    
       rs.value(1)
       for x in lstr2:
            send2LCD8(ord(x))
            
            
       if(weight<100 or fval==1 or gval>50):
           buz.value(0)
           time.sleep(0.3)
           buz.value(1)
   
       if(gval>50):
           motor.value(0)
       second=second+1
       if(second>10):
           second=0
           wifi.write("232042,HALQE0S0EIIUC3TI,0,0,thoraj,@123thoraj,"+str(weight)+","+str(gval)+","+str(fval)+",\n")
            

    
