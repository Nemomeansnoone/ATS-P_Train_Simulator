import pygame
import os
from bisect import bisect_right
from scipy.io import wavfile
import numpy as np
import sounddevice as sd
import assets.sounds.E233.motordata as motordata

basedir = os.path.dirname(os.path.abspath(__file__))

pygame.init()
pygame.mixer.init()
width, height = 1920, 1080
uiheight = 450
mainframeheight = height - uiheight
trackheight = mainframeheight - 67
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("ATS-P Train Simulator")
clock = pygame.time.Clock()
fps = 60

reallyfreakinlargefont = pygame.font.SysFont("helvetica", 75, bold=True)
verylargefont = pygame.font.SysFont("helvetica", 52, bold=True)
largefont = pygame.font.SysFont("helvetica", 32, bold=True)
medfont = pygame.font.SysFont("helvetica", 22, bold=True)
smallfont = pygame.font.SysFont("helvetica", 15, bold=True)

timsspeedometerfont = pygame.font.SysFont("segoeui", 32, bold=True)
timslargefont = pygame.font.SysFont("segoeui", 32, bold=False)
timsmedfont = pygame.font.SysFont("segoeui", 22, bold=False)
timssmallfont = pygame.font.SysFont("segoeui", 14, bold=False)
timstinyfont = pygame.font.SysFont("segoeui", 9, bold=False)

skyblue = (135, 185, 235)
bg = (22, 25, 30)
miscclr = (85, 92, 105)
panelgray = (35, 39, 48)
bordergray = (85, 92, 105)
lavender = (191, 148, 248)

def loadsprite(path, size):
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.smoothscale(img, size)

e233img = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "train.png"), (570, 472))
stationimg = loadsprite(os.path.join(basedir, "assets", "sprites", "station.png"), (27090, 580))

# e233 tims
e233timspos = (0, 630, 1920, 450)
e233timsimg = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "TIMS.png"), (1920, 450))
e233timsrightnormal = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "RightTIMSNormal.png"), (1920, 450))
e233timsrightdoorsopen = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "DoorIndicatorOpen.png"), (1920, 450))
e233timsrightdoorsclosed = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "DoorIndicatorClosed.png"), (1920, 450))
e233timsrightmotoridle = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "MotorIndicatorIdle.png"), (1920, 450))
e233timsrightmotorpower = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "MotorIndicatorPower.png"), (1920, 450))
e233timsrightmotorbrake = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "MotorIndicatorBrake.png"), (1920, 450))
e233timsb0 = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "Brake0.png"), (1920, 450))
e233timsb1 = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "Brake1.png"), (1920, 450))
e233timsb2 = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "Brake2.png"), (1920, 450))
e233timsb3 = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "Brake3.png"), (1920, 450))
e233timsb4 = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "Brake4.png"), (1920, 450))
e233timsb5 = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "Brake5.png"), (1920, 450))
e233timsb6 = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "Brake6.png"), (1920, 450))
e233timsb7 = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "Brake7.png"), (1920, 450))
e233timsb8 = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "Brake8.png"), (1920, 450))
e233timseb = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "BrakeEB.png"), (1920, 450))
e233atsactivate = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "ATS-PActivateIndicator.png"), (1920, 450))
e233atsapproachingpattern = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "ApproachingPatternIndicator.png"), (1920, 450))
e233atsservicebrake = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "ServiceBrakeIndicator.png"), (1920, 450))
e233atsemergencybrake = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "EmergencyBrakeIndicator.png"), (1920, 450))
e233timsspeedometerneedle = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "SpeedometerNeedle.png"), (13, 81))
e233timsspeedometerneedleimg = e233timsspeedometerneedle.subsurface(e233timsspeedometerneedle.get_bounding_rect()).copy()
e233timsrightwanman = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "RightTIMSNormal.png"), (1920, 450))
e233wanmandoorsopen = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "DoorIndicatorOpen.png"), (1920, 450))
e233wanmandoorsclosed = loadsprite(os.path.join(basedir, "assets", "sprites", "E233", "DoorIndicatorClosed.png"), (1920, 450))
needlew, needleh = e233timsspeedometerneedleimg.get_size()

e233rect = e233img.get_rect(bottomleft=(0, trackheight))
e233frontx = e233rect.right

# misc sound
e233dooropen = pygame.mixer.Sound(os.path.join(basedir, "assets", "sounds", "E233", "dooropen.wav"))
e233doorclose = pygame.mixer.Sound(os.path.join(basedir, "assets", "sounds", "E233", "doorclose.wav"))
departure = pygame.mixer.Sound(os.path.join(basedir, "assets", "sounds", "misc", "departure.wav"))
atsding = pygame.mixer.Sound(os.path.join(basedir, "assets", "sounds", "misc", "ding.wav"))

gamemodes = [
    {
        "id": "keiyomini",
        "title": "Keiyo Line Local Service (Mini)",
        "desc": "Keiyo Line Local Service 931Y, Soga bound, Tokyo-Shiomi",
        "active": True,
    },
    {
        "id": "keiyofutsu",
        "title": "Keiyo Line Local Service",
        "desc": "Keiyo Line Local Service 931Y, Soga bound, Tokyo-Soga",
        "active": False,
    },
    {
        "id": "keiyowanman",
        "title": "Keiyo Line Local Service (One-man operation)",
        "desc": "Keiyo Line Local Service 1007Y (Conductorless), Soga bound, Tokyo-Soga",
        "active": False,
    },
    {
        "id": "tokkyuwakashio",
        "title": "Limited Express Wakashio",
        "desc": "Limited Express Wakashio No. 3 1053M, Awa-Komagawa bound, Tokyo-Soga",
        "active": False,
    },
]

def formatclock(totsecs):
    totsecs = int(max(0, totsecs)) % 86400
    hrs, rem = divmod(totsecs, 3600)
    mins, secs = divmod(rem, 60)
    return f"{hrs:02d}:{mins:02d}:{secs:02d}"

def tosec(h, m, s=0):
    return h * 3600 + m * 60 + s

starttime931y = tosec(9, 9, 30)
starttime1007y = tosec(10, 10, 30)

route931ymini = [
    {
        "name": "Tokyo",
        "stopposinm": 0.0,
        "arrive": tosec(9, 9, 30),
        "depart": tosec(9, 10, 0),
        "sprite": stationimg,
        "extralength": 645,
    },
    {
        "name": "Hatchobori",
        "stopposinm": 1200.0,
        "arrive": tosec(9, 11, 30),
        "depart": tosec(9, 12, 0),
        "sprite": stationimg,
        "extralength": 645,
    },
    {
        "name": "Etchujima",
        "stopposinm": 2800.0,
        "arrive": tosec(9, 14, 30),
        "depart": tosec(9, 15, 0),
        "sprite": stationimg,
        "extralength": 645,
    },
    {
        "name": "Shiomi",
        "stopposinm": 5400.0,
        "arrive": tosec(9, 17, 0),
        "depart": tosec(9, 18, 0),
        "sprite": stationimg,
        "extralength": 645,
    },
]

route1007y =[
    {
        "name": "Tokyo",
        "stopposinm": 0.0,
        "arrive": tosec(10, 10, 30),
        "depart": tosec(10, 11, 0),
        "sprite": stationimg,
        "extralength": 645
    },
    {
        "name": "Tokyo",
        "stopposinm": 1200.0,
        "arrive": tosec(10, 12, 30),
        "depart": tosec(10, 13, 00),
        "sprite": stationimg,
        "extralength": 645
    },
    {
        "name": "Etchujima",
        "stopposinm": 2800.0,
        "arrive": tosec(10, 14, 30),
        "depart": tosec(10, 15, 00),
        "sprite": stationimg,
        "extralength": 645
    },
    {
        "name": "Shiomi",
        "stopposinm": 5400.0,
        "arrive": tosec(10, 17, 30),
        "depart": tosec(10, 18, 00),
        "sprite": stationimg,
        "extralength": 645
    }
]

atscheckpoints931ymini = [
    {
        "posinm": 995.0,
        "speedlimit": 75.0
    },
    {
        "posinm": 2595.0,
        "speedlimit": 75.0
    },
    {
        "posinm": 5195.0,
        "speedlimit": 75.0
    }
]

notchaccel = {
    5: 3.0,
    4: 2.4,
    3: 1.8,
    2: 1.2,
    1: 0.6,
    0: 0,
    -1: -0.625,
    -2: -1.25,
    -3: -1.875,
    -4: -2.5,
    -5: -3.125,
    -6: -3.75,
    -7: -4.375,
    -8: -5.0,
    -9: -5.2
}

gamestate = "startmenu"
selectedmode = 1

notchpos = -6
dir = 1
speedinkmh = 0.0
speedlimit = 75
distanceinm = 0.0
sleeperspacing = 0.0
currenttime = 0.0
doorsopen = False
wanmanpanelopen = False
currentstopindex = 0
currentatscheckpointindex = 0
juststopped = False
dooropentime = None
doorclosetime = None
departuresoundplayed = None
atsapproachingpattern = False
atsservicebrakeapplied = False
atsemergencybrakeapplied = False
atsdingplayed = False
atscooldown = 0

maxspeed = 120.0
dragcoefficient = 0.12
ppm = 129.0

def getthrottledisplay(notchpos):
    if notchpos == 0:
        return "N", (240, 240, 240)
    elif notchpos == -9:
        return "EB", (235, 60, 60)
    elif notchpos > 0:
        return f'P{notchpos}', (70, 220, 120)
    elif notchpos < 0:
        return f'B{-notchpos}', (245, 175, 50)

def getremdistdisplay(remdist):
    if remdist < 1 and remdist > -1:
        return f'{remdist:.1f}m', (70, 220, 120)
    elif remdist < 5 and remdist > -5:
        return f'{remdist:.1f}m', (245, 175, 50)
    elif remdist < 205 or remdist < -5:
        return f'{remdist:.1f}m', (235, 60, 60)
    else:
        return f'{remdist:.1f}m', (240, 240, 240)

def buildcolumncurves(table, defaultvalue):
    speeds = sorted(table.keys())
    maxcolumns = max(len(row) for row in table.values())
    curves = []
    for column in range(maxcolumns):
        columnspeeds = []
        columnvalues = []
        for s in speeds:
            row = table[s]
            if column < len(row) and row[column] is not None:
                columnspeeds.append(s)
                columnvalues.append(row[column])
        if not columnspeeds:
            columnspeeds = [0.0]
            columnvalues = [defaultvalue]
        curves.append((columnspeeds, columnvalues))
    return curves

_curves = {
    "power_vol": buildcolumncurves(motordata.POWER_VOL, 0.0),
    "power_freq": buildcolumncurves(motordata.POWER_FREQ, 1.0),
    "brake_vol": buildcolumncurves(motordata.BRAKE_VOL, 0.0),
    "brake_freq": buildcolumncurves(motordata.BRAKE_FREQ, 1.0)
}

def evaluatecurves(speedinkmh, curves):
    results = []
    for speeds, values in curves:
        if speedinkmh <= speeds[0]:
            results.append(values[0])
        elif speedinkmh >= speeds[-1]:
            results.append(values[-1])
        else:
            index = bisect_right(speeds, speedinkmh) - 1
            s0, s1 = speeds[index], speeds[index + 1]
            v0, v1 = values[index], values[index + 1]
            t = (speedinkmh - s0) / (s1 - s0)
            results.append(v0 + t * (v1 - v0))
    return results

def getmotorstate(speed_kmh, notch, max_power=5, max_service_brake=8):
    if notch > 0:
        ratio = min(1.0, notch / float(max_power))
        gain = 0.65 + 0.35 * ratio
        vols = [v * gain for v in evaluatecurves(speed_kmh, _curves["power_vol"])]
        freqs = evaluatecurves(speed_kmh, _curves["power_freq"])
    elif -max_service_brake <= notch < 0 and speed_kmh > 0.1:
        ratio = min(1.0, abs(notch) / float(max_service_brake))
        gain = 0.65 + 0.35 * ratio
        vols = [v * gain for v in evaluatecurves(speed_kmh, _curves["brake_vol"])]
        freqs = evaluatecurves(speed_kmh, _curves["brake_freq"])
    else:
        track_count = len(_curves["power_vol"])
        vols = [0.0] * track_count
        freqs = [1.0] * track_count
    return vols, freqs

def loadmotorsounds(path, targetsamplerate):
    samplerate, data = wavfile.read(path)
    if data.dtype == np.int16:
        data = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        data = data.astype(np.float32) / 2147483648.0
    elif data.dtype == np.uint8:
        data = (data.astype(np.float32) - 128.0) / 128.0
    if data.ndim > 1:
        data = data.mean(axis=1)
    return data, (samplerate / targetsamplerate)

class motorsynthesizer:
    def __init__(self, wavfilelist, runsoundfile=None, runsoundrefspeed=70.0, runsoundgain=0.35, samplerate=44100):
        self.samplerate = samplerate
        self.tracks = {}
        self.phases = {}
        self.speedinkmh = 0.0
        self.notch = 0
        for index, path in wavfilelist.items():
            if os.path.exists(path):
                self.tracks[index] = loadmotorsounds(path, self.samplerate)
                self.phases[index] = 0.0

        self.runtrack = loadmotorsounds(runsoundfile, self.samplerate) if (runsoundfile and os.path.exists(runsoundfile)) else None
        self.runphase = 0.0
        self.runrefspeed = max(1.0, float(runsoundrefspeed))
        self.rungain = float(runsoundgain)

        self.stream = sd.OutputStream(samplerate=self.samplerate, channels=1, dtype="float32", callback=self.audiocallback)

    def start(self):
        self.stream.start()

    def stop(self):
        self.stream.stop()
        self.stream.close()

    def update(self, speedinkmh, notch):
        self.speedinkmh = max(0.0, float(speedinkmh))
        self.notch = notch

    def sampleloop(self, audiodata, phase, step, frames, stepindices):
        nsamples = len(audiodata)
        positions = (phase + stepindices * step) % nsamples
        newphase = (phase + frames * step) % nsamples
        i0 = positions.astype(np.int32)
        i1 = (i0 + 1) % nsamples
        frac = positions - i0
        return audiodata[i0] * (1.0 - frac) + audiodata[i1] * frac, newphase

    def audiocallback(self, outdata, frames, timeinfo, status):
        vols, freqs = getmotorstate(self.speedinkmh, self.notch)
        mix = np.zeros(frames, dtype=np.float32)
        stepindices = np.arange(frames, dtype=np.float32)

        for index, (audiodata, rateratio) in self.tracks.items():
            if index >= len(vols):
                continue
            vol = vols[index]
            if vol <= 0.001:
                continue
            pitch = max(0.05, freqs[index])
            resampled, self.phases[index] = self.sampleloop(audiodata, self.phases[index], pitch * rateratio, frames, stepindices)
            mix += resampled * vol
        if self.runtrack is not None and self.speedinkmh > 0.1:
            audiodata, rateratio = self.runtrack
            runpitch = max(0.1, self.speedinkmh / self.runrefspeed)
            runvol = min(1.0, self.speedinkmh / 30.0) * self.rungain
            resampled, self.runphase = self.sampleloop(audiodata, self.runphase, runpitch * rateratio, frames, stepindices)
            mix += resampled * runvol
        outdata[:, 0] = np.tanh(mix * 4.0)


motorsoundfiles = {
    0: os.path.join(basedir, "assets", "sounds", "E233", "MotorU.wav"),
    1: os.path.join(basedir, "assets", "sounds", "E233", "MotorV.wav"),
    2: os.path.join(basedir, "assets", "sounds", "E233", "MotorW.wav"),
    3: os.path.join(basedir, "assets", "sounds", "E233", "MotorX.wav"),
    4: os.path.join(basedir, "assets", "sounds", "E233", "MotorY.wav"),
    5: os.path.join(basedir, "assets", "sounds", "E233", "MotorZ.wav"),
    6: os.path.join(basedir, "assets", "sounds", "E233", "Motor5B.wav"),
    7: os.path.join(basedir, "assets", "sounds", "E233", "Motor6B.wav"),
    8: os.path.join(basedir, "assets", "sounds", "E233", "Motor7.wav"),
    9: os.path.join(basedir, "assets", "sounds", "E233", "Motor8.wav"),
    10: os.path.join(basedir, "assets", "sounds", "E233", "Motor9.wav"),
    11: os.path.join(basedir, "assets", "sounds", "E233", "Motor10.wav"),
    12: os.path.join(basedir, "assets", "sounds", "E233", "Motor0.wav"),
    13: os.path.join(basedir, "assets", "sounds", "E233", "Motor1.wav"),
    14: os.path.join(basedir, "assets", "sounds", "E233", "Motor2.wav"),
    15: os.path.join(basedir, "assets", "sounds", "E233", "Motor3.wav"),
    16: os.path.join(basedir, "assets", "sounds", "E233", "Motor4.wav"),
    17: os.path.join(basedir, "assets", "sounds", "E233", "Motor450.wav"),
    18: os.path.join(basedir, "assets", "sounds", "E233", "Motor11.wav")
}

motor = motorsynthesizer(motorsoundfiles, runsoundfile=os.path.join(basedir, "assets", "sounds", "E233", "run.wav"), runsoundrefspeed=70.0, runsoundgain=0.5)
motor.start()

def resetscenario931ymini():
    global notchpos
    global dir
    global speedinkmh
    global distanceinm
    global currenttime
    global doorsopen
    global currentstopindex
    notchpos = -6
    dir = 1
    speedinkmh = 0.0
    speedlimit = 75
    distanceinm = 0.0
    currenttime = float(starttime931y)
    doorsopen = False
    currentstopindex = 0

def resetscenario1007y():
    global notchpos
    global dir
    global speedinkmh
    global distanceinm
    global currenttime
    global doorsopen
    global currentstopindex
    notchpos = -6
    dir = 1
    speedinkmh = 0.0
    speedlimit = 75
    currenttime = float(starttime1007y)
    doorsopen = False
    currentstopindex = 0


def startmenu():
    screen.fill(bg)
    title = verylargefont.render("ATS-P Train Simulator", True, lavender)
    ins = medfont.render("Select gamemode (arrow keys to select, return/enter to confirm)", True, miscclr)
    screen.blit(title, (width // 2 - title.get_width() // 2, 165))
    screen.blit(ins, (width // 2 - ins.get_width() // 2, 270))
    currsel = selectedmode
    bgcolour1 = (136, 136, 204) if currsel == 1 else panelgray
    bordercolour1 = (49, 49, 74) if currsel == 1 else bordergray
    pygame.draw.rect(screen, bgcolour1, (360, 390, 1200, 142), border_radius=10)
    pygame.draw.rect(screen, bordercolour1, (360, 390, 1200, 142), 3 if currsel == 1 else 1, border_radius=10)
    screen.blit(medfont.render("Keiyo Line Local Service (Mini),", True, (240, 240, 240)), (397, 417))
    screen.blit(smallfont.render("Keiyo Line Local Service 931Y, Soga bound, Tokyo-Shiomi", True, (240, 240, 240)), (397, 472))
    bgcolour2 = (136, 136, 204) if currsel == 2 else panelgray
    bordercolour2 = (49, 49, 74) if currsel == 2 else bordergray
    pygame.draw.rect(screen, bgcolour2, (360, 562.5, 1200, 142), border_radius=10)
    pygame.draw.rect(screen, bordercolour2, (360, 562.5, 1200, 142), 3 if currsel == 2 else 1, border_radius=10)
    screen.blit(medfont.render("Keiyo Line Local Service (Coming Soon)", True, bordergray), (397, 589))
    screen.blit(smallfont.render("Keiyo Line Local Service 931Y, Soga bound, Tokyo-Soga", True, bordergray), (397, 645))
    bgcolour3 = (136, 136, 204) if currsel == 3 else panelgray
    bordercolour3 = (49, 49, 74) if currsel == 3 else bordergray
    pygame.draw.rect(screen, bgcolour3, (360, 735, 1200, 142), border_radius=10)
    pygame.draw.rect(screen, bordercolour3, (360, 735, 1200, 142), 3 if currsel == 3 else 1, border_radius=10)
    screen.blit(medfont.render("Keiyo Line Local Service (One-man operation) (Work in Progress, accessible)", True, (240, 240, 240)), (397, 762))
    screen.blit(smallfont.render("Keiyo Line Local Service 1007Y (Conductorless), Soga bound, Tokyo-Shiomi", True, (240, 240, 240)), (397, 817))
    bgcolour4 = (136, 136, 204) if currsel == 4 else panelgray
    bordercolour4 = (49, 49, 74) if currsel == 4 else bordergray
    pygame.draw.rect(screen, bgcolour4, (360, 907, 1200, 142), border_radius=10)
    pygame.draw.rect(screen, bordercolour4, (360, 907, 1200, 142), 3 if currsel == 4 else 1, border_radius=10)
    screen.blit(medfont.render("Limited Express Wakashio (Coming Soon)", True, bordergray), (397, 934))
    screen.blit(smallfont.render("Limited Express Wakashio No. 3 1053M, Awa-Komagawa bound, Tokyo-Soga", True, bordergray), (397, 990))

def game1007yrealistic(nextstop, nextnextstop, remdist):
    screen.fill(skyblue)
    # stations
    for st in route1007y:
        disttonext = st["stopposinm"] - distanceinm
        stopmarkerposx = e233frontx + (disttonext * ppm)
        station = st["sprite"].get_rect(bottomright=((disttonext * ppm) + st["extralength"] + e233frontx + e233frontx, trackheight))
        if station.right > 0 and station.left < width:
            screen.blit(st["sprite"], station)
            pygame.draw.rect(screen, (235, 60, 60), (stopmarkerposx - 24, trackheight - 195, 48, 48))
            screen.blit(smallfont.render("Stop", True, bg), (stopmarkerposx - 27, trackheight - 225))
    # train
    screen.blit(e233img, e233rect)
    # tims
    pygame.draw.rect(screen, bg, (0, 630, 1920, 450))
    screen.blit(e233timsimg, e233timspos)
    if notchpos == -9:
        screen.blit(e233timseb, e233timspos)
    elif notchpos == -8:
        screen.blit(e233timsb8, e233timspos)
    elif notchpos == -7:
        screen.blit(e233timsb7, e233timspos)
    elif notchpos == -6:
        screen.blit(e233timsb6, e233timspos)
    elif notchpos == -5:
        screen.blit(e233timsb5, e233timspos)
    elif notchpos == -4:
        screen.blit(e233timsb4, e233timspos)
    elif notchpos == -3:
        screen.blit(e233timsb3, e233timspos)
    elif notchpos == -2:
        screen.blit(e233timsb2, e233timspos)
    elif notchpos == -1:
        screen.blit(e233timsb1, e233timspos)
    else:
        screen.blit(e233timsb0, e233timspos)
    if atsapproachingpattern == True:
        screen.blit(e233atsapproachingpattern, e233timspos)
        screen.blit(e233atsactivate, e233timspos)
    if atsservicebrakeapplied == True:
        screen.blit(e233atsservicebrake, e233timspos)
        screen.blit(e233atsapproachingpattern, e233timspos)
        screen.blit(e233atsactivate, e233timspos)
    if atsemergencybrakeapplied == True:
        screen.blit(e233atsemergencybrake, e233timspos)
        screen.blit(e233atsactivate, e233timspos)
    speedratio = round(speedinkmh) / 160
    currentangle = 120 - speedratio * 240
    rotatedoffset = pygame.math.Vector2(0, needleh * (0.5 - 0.1290322581)).rotate(-currentangle)
    rotatedneedle = pygame.transform.rotozoom(e233timsspeedometerneedle, currentangle, 1.0)
    needlerect = rotatedneedle.get_rect(center=(445, 910)-rotatedoffset)
    screen.blit(rotatedneedle, needlerect)
    speedometertext = timsspeedometerfont.render(f'{round(speedinkmh)}', True, (240, 240, 240))
    speedometertextrect = speedometertext.get_rect(topright=(470, 940))
    screen.blit(speedometertext, speedometertextrect)
    screen.blit(timstinyfont.render(f'{formatclock(currenttime)}', True, (240, 240, 240)), (1140, 710, 200, 30))
    speedtext = timstinyfont.render(f'{speedinkmh:.1f}', True, (240, 240, 240))
    speedtextrect = speedtext.get_rect(topright=(1162, 720))
    screen.blit(speedtext, speedtextrect)
    if wanmanpanelopen == True:
        screen.blit(e233timsrightwanman, e233timspos)
        if doorsopen == True:
            screen.blit(e233wanmandoorsopen, e233timspos)
        elif doorsopen == False:
            screen.blit(e233wanmandoorsclosed, e233timspos)
    elif wanmanpanelopen == False:
        screen.blit(e233timsrightnormal, e233timspos)
        if doorsopen == True:
            screen.blit(e233timsrightdoorsopen, e233timspos)
        else:
            screen.blit(e233timsrightdoorsclosed, e233timspos)
        if actualaccel > 0:
            screen.blit(e233timsrightmotorpower, e233timspos)
        elif actualaccel < -0.12 and speedinkmh > 0:
            screen.blit(e233timsrightmotorbrake, e233timspos)
        else:
            screen.blit(e233timsrightmotoridle, e233timspos)
        try:
            nextstationtext = timssmallfont.render(f'{nextstop["name"]}', True, (240, 240, 240))
            nextstationtextrect = nextstationtext.get_rect(center=(1064, 792))
            screen.blit(nextstationtext, nextstationtextrect)
            nextarrive = timssmallfont.render(f'{formatclock(nextstop["arrive"])}', True, (240, 240, 240))
            nextarriverect = nextarrive.get_rect(center=(1156, 792))
            screen.blit(nextarrive, nextarriverect)
            nextdepart = timssmallfont.render(f'{formatclock(nextstop["depart"])}', True, (240, 240, 240))
            nextdepartrect = nextdepart.get_rect(center=(1268, 792))
            screen.blit(nextdepart, nextdepartrect)
            nextnextstationtext = timssmallfont.render(f'{nextnextstop["name"]}', True, (240, 240, 240))
            nextnextstationtextrect = nextnextstationtext.get_rect(center=(1064, 819))
            screen.blit(nextnextstationtext, nextnextstationtextrect)
            nextnextarrive = timssmallfont.render(f'{formatclock(nextnextstop["arrive"])}', True, (240, 240, 240))
            nextnextarriverect = nextnextarrive.get_rect(center=(1156, 819))
            screen.blit(nextnextarrive, nextnextarriverect)
            nextnextdepart = timssmallfont.render(f'{formatclock(nextnextstop["depart"])}', True, (240, 240, 240))
            nextnextdepartrect = nextnextdepart.get_rect(center=(1268, 819))
            screen.blit(nextnextdepart, nextnextdepartrect)
        except TypeError:
            nextstationtext = timssmallfont.render(f'{nextstop["name"]}', True, (240, 240, 240))
            nextstationtextrect = nextstationtext.get_rect(center=(1064, 792))
            screen.blit(nextstationtext, nextstationtextrect)
            nextarrive = timssmallfont.render(f'{formatclock(nextstop["arrive"])}', True, (240, 240, 240))
            nextarriverect = nextarrive.get_rect(center=(1156, 792))
            screen.blit(nextarrive, nextarriverect)
            nextdepart = timssmallfont.render(f'{formatclock(nextstop["depart"])}', True, (240, 240, 240))
            nextdepartrect = nextdepart.get_rect(center=(1268, 792))
            screen.blit(nextdepart, nextdepartrect)
    # environment
    pygame.draw.rect(screen, (65, 135, 75), (0, trackheight + 24, width, mainframeheight - trackheight))
    pygame.draw.rect(screen, (110, 105, 110), (0, trackheight, width, 24))
    for sx in range(int(sleeperspacing) - 52, width, 52):
        pygame.draw.rect(screen, (75, 55, 40), (sx, trackheight + 4, 33, 15))
    pygame.draw.line(screen, (200, 205, 215), (0, trackheight), (width, trackheight), 4)
    

def game931yminirealistic(nextstop, nextnextstop, remdist):
    screen.fill(skyblue)
    # stations
    for st in route931ymini:
        disttonext = st["stopposinm"] - distanceinm
        stopmarkerposx = e233frontx + (disttonext * ppm)
        station = st["sprite"].get_rect(bottomright=((disttonext * ppm) + st["extralength"] + e233frontx + e233frontx, trackheight))
        if station.right > 0 and station.left < width:
            screen.blit(st["sprite"], station)
            pygame.draw.rect(screen, (235, 60, 60), (stopmarkerposx - 24, trackheight - 195, 48, 48))
            screen.blit(smallfont.render("Stop", True, bg), (stopmarkerposx - 27, trackheight - 225))
    # train
    screen.blit(e233img, e233rect)
    # tims
    pygame.draw.rect(screen, bg, (0, 630, 1920, 450))
    screen.blit(e233timsimg, e233timspos)
    if notchpos == -9:
        screen.blit(e233timseb, e233timspos)
    elif notchpos == -8:
        screen.blit(e233timsb8, e233timspos)
    elif notchpos == -7:
        screen.blit(e233timsb7, e233timspos)
    elif notchpos == -6:
        screen.blit(e233timsb6, e233timspos)
    elif notchpos == -5:
        screen.blit(e233timsb5, e233timspos)
    elif notchpos == -4:
        screen.blit(e233timsb4, e233timspos)
    elif notchpos == -3:
        screen.blit(e233timsb3, e233timspos)
    elif notchpos == -2:
        screen.blit(e233timsb2, e233timspos)
    elif notchpos == -1:
        screen.blit(e233timsb1, e233timspos)
    else:
        screen.blit(e233timsb0, e233timspos)
    if atsapproachingpattern == True:
        screen.blit(e233atsapproachingpattern, e233timspos)
        screen.blit(e233atsactivate, e233timspos)
    if atsservicebrakeapplied == True:
        screen.blit(e233atsservicebrake, e233timspos)
        screen.blit(e233atsapproachingpattern, e233timspos)
        screen.blit(e233atsactivate, e233timspos)
    if atsemergencybrakeapplied == True:
        screen.blit(e233atsemergencybrake, e233timspos)
        screen.blit(e233atsactivate, e233timspos)
    speedratio = round(speedinkmh) / 160
    currentangle = 120 - speedratio * 240
    rotatedoffset = pygame.math.Vector2(0, needleh * (0.5 - 0.1290322581)).rotate(-currentangle)
    rotatedneedle = pygame.transform.rotozoom(e233timsspeedometerneedle, currentangle, 1.0)
    needlerect = rotatedneedle.get_rect(center=(445, 910)-rotatedoffset)
    screen.blit(rotatedneedle, needlerect)
    speedometertext = timsspeedometerfont.render(f'{round(speedinkmh)}', True, (240, 240, 240))
    speedometertextrect = speedometertext.get_rect(topright=(470, 940))
    screen.blit(speedometertext, speedometertextrect)
    screen.blit(timstinyfont.render(f'{formatclock(currenttime)}', True, (240, 240, 240)), (1140, 710, 200, 30))
    speedtext = timstinyfont.render(f'{speedinkmh:.1f}', True, (240, 240, 240))
    speedtextrect = speedtext.get_rect(topright=(1162, 720))
    screen.blit(speedtext,speedtextrect)
    screen.blit(e233timsrightnormal, e233timspos)
    if doorsopen == True:
        screen.blit(e233timsrightdoorsopen, e233timspos)
    else:
        screen.blit(e233timsrightdoorsclosed, e233timspos)
    if actualaccel > 0:
        screen.blit(e233timsrightmotorpower, e233timspos)
    elif actualaccel < -0.12 and speedinkmh > 0:
        screen.blit(e233timsrightmotorbrake, e233timspos)
    else:
        screen.blit(e233timsrightmotoridle, e233timspos)
    try:
        nextstationtext = timssmallfont.render(f'{nextstop["name"]}', True, (240, 240, 240))
        nextstationtextrect = nextstationtext.get_rect(center=(1064, 792))
        screen.blit(nextstationtext, nextstationtextrect)
        nextarrive = timssmallfont.render(f'{formatclock(nextstop["arrive"])}', True, (240, 240, 240))
        nextarriverect = nextarrive.get_rect(center=(1156, 792))
        screen.blit(nextarrive, nextarriverect)
        nextdepart = timssmallfont.render(f'{formatclock(nextstop["depart"])}', True, (240, 240, 240))
        nextdepartrect = nextdepart.get_rect(center=(1268, 792))
        screen.blit(nextdepart, nextdepartrect)
        nextnextstationtext = timssmallfont.render(f'{nextnextstop["name"]}', True, (240, 240, 240))
        nextnextstationtextrect = nextnextstationtext.get_rect(center=(1064, 819))
        screen.blit(nextnextstationtext, nextnextstationtextrect)
        nextnextarrive = timssmallfont.render(f'{formatclock(nextnextstop["arrive"])}', True, (240, 240, 240))
        nextnextarriverect = nextnextarrive.get_rect(center=(1156, 819))
        screen.blit(nextnextarrive, nextnextarriverect)
        nextnextdepart = timssmallfont.render(f'{formatclock(nextnextstop["depart"])}', True, (240, 240, 240))
        nextnextdepartrect = nextnextdepart.get_rect(center=(1268, 819))
        screen.blit(nextnextdepart, nextnextdepartrect)
    except TypeError:
        nextstationtext = timssmallfont.render(f'{nextstop["name"]}', True, (240, 240, 240))
        nextstationtextrect = nextstationtext.get_rect(center=(1064, 792))
        screen.blit(nextstationtext, nextstationtextrect)
        nextarrive = timssmallfont.render(f'{formatclock(nextstop["arrive"])}', True, (240, 240, 240))
        nextarriverect = nextarrive.get_rect(center=(1156, 792))
        screen.blit(nextarrive, nextarriverect)
        nextdepart = timssmallfont.render(f'{formatclock(nextstop["depart"])}', True, (240, 240, 240))
        nextdepartrect = nextdepart.get_rect(center=(1268, 792))
        screen.blit(nextdepart, nextdepartrect)
    # environment
    pygame.draw.rect(screen, (65, 135, 75), (0, trackheight + 24, width, mainframeheight - trackheight))
    pygame.draw.rect(screen, (110, 105, 110), (0, trackheight, width, 24))
    for sx in range(int(sleeperspacing) - 52, width, 52):
        pygame.draw.rect(screen, (75, 55, 40), (sx, trackheight + 4, 33, 15))
    pygame.draw.line(screen, (200, 205, 215), (0, trackheight), (width, trackheight), 4)

def game931ymini(nextstop, remdist):
    screen.fill(skyblue)
    # stations
    for st in route931ymini:
        disttonext = st["stopposinm"] - distanceinm
        stopmarkerposx =  e233frontx + (disttonext * ppm)
        station = st["sprite"].get_rect(bottomright=((disttonext * ppm) + st["extralength"] + e233frontx + e233frontx, trackheight))
        if station.right > 0 and station.left < width:
            screen.blit(st["sprite"], station)
            pygame.draw.rect(screen, (235, 60, 60), (stopmarkerposx - 24, trackheight - 195, 48, 48))
            screen.blit(smallfont.render("Stop", True, bg), (stopmarkerposx - 27, trackheight - 225))

    # train
    screen.blit(e233img, e233rect)

    # ui
    pygame.draw.rect(screen, bg, (0, 630, 1920, 450))
    pygame.draw.rect(screen, panelgray, (75, 675, 405, 360))
    screen.blit(smallfont.render("Speed", True, (240, 240, 240)), (105, 705, 90, 45))
    screen.blit(largefont.render(f'{speedinkmh:.1f}', True, (240, 240, 240)), (105, 750, 165, 60))
    screen.blit(smallfont.render("km/h", True, (240, 240, 240)), (202, 810, 50, 30))
    screen.blit(smallfont.render("Limit", True, (240, 240, 240)), (285, 705, 60, 45))
    screen.blit(largefont.render(f'{speedlimit}', True, (240, 240, 240)), (315, 750, 105, 60))
    screen.blit(smallfont.render("km/h", True, (240, 240, 240)), (375, 810, 75, 45))
    pygame.draw.line(screen, (240, 240, 240), (277, 675), (277, 840), 5)
    pygame.draw.line(screen, (240, 240, 240), (112, 840), (480, 840), 5)
    pygame.draw.line(screen, (240, 240, 240), (232, 840), (232, 1035), 5)
    screen.blit(smallfont.render("Throttle", True, (240, 240, 240)), (97, 855, 105, 45))
    throttletext, throttletextcolour = getthrottledisplay(notchpos)
    screen.blit(largefont.render(throttletext, True, throttletextcolour), (135, 930, 80, 60))
    screen.blit(smallfont.render("Direction", True, (240, 240, 240)), (255, 855, 105, 45))
    screen.blit(largefont.render("INOP", True, (235, 60, 60)), (285, 930, 150, 60)) # (375, 930, 45, 60)
    pygame.draw.rect(screen, panelgray, (525, 675, 405, 360))
    screen.blit(smallfont.render("Doors", True, (240, 240, 240)), (555, 705, 75, 45))
    if doorsopen == True:
        doortext = "Open"
        doortextcolour = (235, 60, 60)
    elif doorsopen == False:
        doortext = "Closed"
        doortextcolour = (70, 220, 120)
    screen.blit(largefont.render(doortext, True, doortextcolour), (630, 825, 195, 75))
    pygame.draw.rect(screen, panelgray, (990, 675, 405, 360))
    screen.blit(smallfont.render("Next station", True, (240, 240, 240)), (1020, 705, 180, 60))
    screen.blit(largefont.render(f'{nextstop["name"]}', True, (240, 240, 240)), (1050, 750, 255, 60))
    remdisttext, remdisttextcolour = getremdistdisplay(remdist)
    screen.blit(smallfont.render("Distance", True, (240, 240, 240)), (1020, 810, 120, 60))
    screen.blit(smallfont.render(remdisttext, True, remdisttextcolour), (1140, 810, 225, 45))
    screen.blit(smallfont.render("Arrive", True, (240, 240, 240)), (1020, 855, 120, 45))
    screen.blit(smallfont.render(f'{formatclock(nextstop["arrive"])}', True, (240, 240, 240)), (1140, 885, 225, 45))
    screen.blit(smallfont.render("Depart", True, (240, 240, 240)), (1020, 930, 120, 45))
    screen.blit(smallfont.render(f'{formatclock(nextstop["depart"])}', True, (240, 240, 240)), (1140, 930, 225, 45))
    screen.blit(smallfont.render("Current", True, (240, 240, 240)), (1020, 975, 120, 45))
    screen.blit(smallfont.render(f'{formatclock(currenttime)}', True, (240, 240, 240)), (1140, 975, 225, 45))
    pygame.draw.rect(screen, panelgray, (1455, 675, 405, 360))
    pygame.draw.rect(screen, (50, 60, 66), (1470, 697, 90, 315))
    pygame.draw.rect(screen, (50, 60, 66), (1567, 697, 90, 315))
    pygame.draw.rect(screen, (50, 60, 60), (1665, 697, 90, 315))
    pygame.draw.rect(screen, (50, 60, 66), (1762, 697, 90, 315))
    screen.blit(largefont.render("ATS-P INOP", True, (235, 60, 60)), (1500, 817, 360, 22))

    # environment
    pygame.draw.rect(screen, (65, 135, 75), (0, trackheight + 24, width, mainframeheight - trackheight))
    pygame.draw.rect(screen, (110, 105, 110), (0, trackheight, width, 24))
    for sx in range(int(sleeperspacing) - 52, width, 52):
        pygame.draw.rect(screen, (75, 55, 40), (sx, trackheight + 4, 33, 15))
    pygame.draw.line(screen, (200, 205, 215), (0, trackheight), (width, trackheight), 4)

startticks = pygame.time.get_ticks()
running = True

while running:
    dt = clock.tick(fps) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if gamestate == "startmenu":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selectedmode = max(1, selectedmode - 1)
                elif event.key == pygame.K_DOWN:
                    selectedmode = min(4, selectedmode + 1)
                elif event.key == pygame.K_RETURN:
                    if selectedmode == 1:
                        resetscenario931ymini()
                        gamestate = "playing931ymini"
                    elif selectedmode == 3:
                        resetscenario1007y()
                        gamestate = "playing1007y"
        elif gamestate == "playing931ymini":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_z:
                    notchpos = min(5, notchpos + 1)
                elif event.key == pygame.K_q:
                    notchpos = max(-8, notchpos - 1)
                elif event.key == pygame.K_a:
                    if notchpos > 0:
                        notchpos = max(-8, notchpos - 1)
                    elif notchpos < 0:
                        notchpos = min(5, notchpos + 1)
                    else:
                        notchpos = 0
                elif event.key == pygame.K_s:
                    notchpos = 0
                elif event.key == pygame.K_1:
                    notchpos = -9
        elif gamestate == "playing1007y":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_z:
                    notchpos = min(5, notchpos + 1)
                elif event.key == pygame.K_q:
                    notchpos = max(-8, notchpos - 1)
                elif event.key == pygame.K_a:
                    if notchpos > 0:
                        notchpos = max(-8, notchpos - 1)
                    elif notchpos < 0:
                        notchpos = min(5, notchpos + 1)
                    else:
                        notchpos = 0
                elif event.key == pygame.K_s:
                    notchpos = 0
                elif event.key == pygame.K_1:
                    notchpos = -9
                elif event.key == pygame.K_4:
                    if wanmanpanelopen == True:
                        wanmanpanelopen = False
                    elif wanmanpanelopen == False:
                        wanmanpanelopen = True
                elif event.key == pygame.K_e:
                    if wanmanpanelopen == True:
                        doorsopen = True
                        juststopped = True
                        departuresoundplayed = None
                        doorclosetime = None
                        e233dooropen.play()
                elif event.key == pygame.K_r:
                    if wanmanpanelopen == True:
                        doorclosetime = currenttime
                        e233doorclose.play()
                elif event.key == pygame.K_t:
                    if wanmanpanelopen == True:
                        departure.play()

    if gamestate == "startmenu":
        startmenu()
    elif gamestate == "playing931ymini":
        currenttime += dt
        nextstop = route931ymini[currentstopindex]
        nextnextstop = route931ymini[currentstopindex + 1] if currentstopindex < len(route931ymini) - 1 else None
        remdist = nextstop["stopposinm"] - distanceinm
        if doorsopen == True and notchpos > 0:
            actualaccel = 0.0
        elif atsservicebrakeapplied == False and atsemergencybrakeapplied == False:
            actualaccel = notchaccel[notchpos]
        elif atsservicebrakeapplied == True:
            actualaccel = -5.0
        elif atsemergencybrakeapplied == True:
            actualaccel = -5.2
        else:
            actualaccel = notchaccel[notchpos]
        if speedinkmh > 0:
            actualaccel -= 0.12
        speedinkmh = max(0.0, min(120.0, speedinkmh + actualaccel * dt))
        distmoved = (speedinkmh / 3.6) * dt
        distanceinm += distmoved
        sleeperspacing = (sleeperspacing - (distmoved * ppm)) % 52

        # conductor
        if remdist < 5 and remdist > -5 and doorsopen == False and speedinkmh == 0 and juststopped == False:
            doorsopen = True
            juststopped = True
            departuresoundplayed = None
            doorclosetime = None
            e233dooropen.play()
            dooropentime = currenttime
        elif (departuresoundplayed == None and doorclosetime == None and currenttime >= (dooropentime + 7) and currenttime > nextstop["depart"] - 21):
            departure.play()
            departuresoundplayed = currenttime
        elif doorsopen == True and departuresoundplayed != None and currenttime >= (departuresoundplayed + 20):
            doorclosetime = currenttime
            departuresoundplayed = None
            e233doorclose.play()
        elif doorsopen == True and doorclosetime != None and currenttime >= (doorclosetime + 4):
            doorsopen = False

        
        if (doorsopen == False and remdist < -25.0 and currentstopindex < len(route931ymini) - 1 and juststopped == False):
            currentstopindex += 1
        if (doorsopen == False and remdist < -25.0 and currentstopindex < len(route931ymini) - 1 and juststopped == True):
            currentstopindex += 1
            juststopped = False

        # ats
        nextcheckpoint = atscheckpoints931ymini[currentatscheckpointindex]
        disttonextcheckpoint = nextcheckpoint["posinm"] - distanceinm
        if (speedinkmh / 3.6) > (nextcheckpoint["speedlimit"] / 3.6):
            brakingdist = (speedinkmh / 3.6)**2 / (2 * 1.39)
        else:
            brakingdist = 0.0
        if disttonextcheckpoint < 0 and currentatscheckpointindex < len(atscheckpoints931ymini) - 1:
            currentatscheckpointindex += 1
            atsapproachingpattern = False
            atsservicebrakeapplied = False
            atsbrakedingplayed = False
        elif speedinkmh <= nextcheckpoint["speedlimit"]:
            if atsservicebrakeapplied:
                atscooldown = currenttime + 10
            atsservicebrakeapplied = False
            atsapproachingpattern = False
            atsbrakedingplayed = False
        elif currenttime >= atscooldown:
            if disttonextcheckpoint <= brakingdist:
                atsservicebrakeapplied = True
                if atsbrakedingplayed == False:
                    atsding.play()
                    atsbrakedingplayed = True
        elif disttonextcheckpoint <= brakingdist + 75:
            if not atsapproachingpattern:
                atsapproachingpattern = True
                atsding.play()

        game931yminirealistic(nextstop, nextnextstop, remdist)
        motor.update(speedinkmh, notchpos)

    elif gamestate == "playing1007y":
        currenttime += dt
        nextstop = route1007y[currentstopindex]
        nextnextstop = route1007y[currentstopindex + 1] if currentstopindex < len(route1007y) - 1 else None
        remdist = nextstop["stopposinm"] - distanceinm
        if doorsopen == True and notchpos > 0:
            actualaccel = 0.0
        elif atsservicebrakeapplied == False and atsemergencybrakeapplied == False:
            actualaccel = notchaccel[notchpos]
        elif atsservicebrakeapplied == True:
            actualaccel = -5.0
        elif atsemergencybrakeapplied == True:
            actualaccel = -5.2
        else:
            actualaccel = notchaccel[notchpos]
        if speedinkmh > 0:
            actualaccel -= 0.12
        speedinkmh = max(0.0, min(120.0, speedinkmh + actualaccel * dt))
        distmoved = (speedinkmh / 3.6) * dt
        distanceinm += distmoved
        sleeperspacing = (sleeperspacing - (distmoved * ppm)) % 52
        # misc behaviour
        if doorsopen == True and doorclosetime != None and currenttime >= (doorclosetime + 4):
            doorsopen = False
        if (doorsopen == False and remdist < -25.0 and currentstopindex < len(route931ymini) - 1 and juststopped == False):
            currentstopindex += 1
        if (doorsopen == False and remdist < -25.0 and currentstopindex < len(route931ymini) - 1 and juststopped == True):
            currentstopindex += 1
            juststopped = False
        if speedinkmh > 0:
            wanmanpanelopen = False
        # ats
        nextcheckpoint = atscheckpoints931ymini[currentatscheckpointindex]
        disttonextcheckpoint = nextcheckpoint["posinm"] - distanceinm
        if (speedinkmh / 3.6) > (nextcheckpoint["speedlimit"] / 3.6):
            brakingdist = (speedinkmh / 3.6)**2 / (2 * 1.39)
        else:
            brakingdist = 0.0
        if disttonextcheckpoint < 0 and currentatscheckpointindex < len(atscheckpoints931ymini) - 1:
            currentatscheckpointindex += 1
            atsapproachingpattern = False
            atsservicebrakeapplied = False
            atsbrakedingplayed = False
        elif speedinkmh <= nextcheckpoint["speedlimit"]:
            if atsservicebrakeapplied:
                atscooldown = currenttime + 10
            atsservicebrakeapplied = False
            atsapproachingpattern = False
            atsbrakedingplayed = False
        elif currenttime >= atscooldown:
            if disttonextcheckpoint <= brakingdist:
                atsservicebrakeapplied = True
                if atsbrakedingplayed == False:
                    atsding.play()
                    atsbrakedingplayed = True
        elif disttonextcheckpoint <= brakingdist + 75:
            if not atsapproachingpattern:
                atsapproachingpattern = True
                atsding.play()

        game1007yrealistic(nextstop, nextnextstop, remdist)
        motor.update(speedinkmh, notchpos)

    pygame.display.flip()

motor.stop()
pygame.quit()
