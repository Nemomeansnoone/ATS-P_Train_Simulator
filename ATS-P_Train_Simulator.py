import pygame
import os

basedir = os.path.dirname(os.path.abspath(__file__))

pygame.init()
pygame.mixer.init()
width, height = 1280, 720
uiheight = 300
mainframeheight = height - uiheight
trackheight = mainframeheight - 45
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("ATS-P Train Simulator")
clock = pygame.time.Clock()
fps = 60

reallyfreakinlargefont = pygame.font.SysFont("helvetica", 75, bold=True)
verylargefont = pygame.font.SysFont("helvetica", 52, bold=True)
largefont = pygame.font.SysFont("helvetica", 32, bold=True)
medfont = pygame.font.SysFont("helvetica", 22, bold=True)
smallfont = pygame.font.SysFont("helvetica", 15, bold=True)

skyblue = (135, 185, 235)
bg = (22, 25, 30)
miscclr = (85, 92, 105)
panelgray = (35, 39, 48)
bordergray = (85, 92, 105)
lavender = (191, 148, 248)

def loadsprite(path, size):
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.smoothscale(img, size)

e233img = loadsprite(os.path.join(basedir, "assets", "sprites", "E233-5000.png"), (245, 315))
stationimg = loadsprite(os.path.join(basedir, "assets", "sprites", "station.png"), (18060, 387))

e233rect = e233img.get_rect(bottomleft=(0, trackheight))
e233frontx = e233rect.right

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

route931ymini = [
    {
        "name": "Tokyo",
        "stopposinm": 0.0,
        "arrive": tosec(9, 9, 30),
        "depart": tosec(9, 10, 0),
        "sprite": stationimg,
        "extralength": 430,
    },
    {
        "name": "Hatchobori",
        "stopposinm": 1200.0,
        "arrive": tosec(9, 11, 30),
        "depart": tosec(9, 12, 0),
        "sprite": stationimg,
        "extralength": 430,
    },
    {
        "name": "Etchujima",
        "stopposinm": 2800.0,
        "arrive": tosec(9, 14, 30),
        "depart": tosec(9, 15, 0),
        "sprite": stationimg,
        "extralength": 430,
    },
    {
        "name": "Shiomi",
        "stopposinm": 5400.0,
        "arrive": tosec(9, 17, 0),
        "depart": tosec(9, 18, 0),
        "sprite": stationimg,
        "extralength": 430,
    },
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
speedlimit = 120
distanceinm = 0.0
sleeperspacing = 0.0
currenttime = 0.0
doorsopen = True
currentstopindex = 0
juststopped = True


maxspeed = 120.0
dragcoefficient = 0.12
ppm = 86.0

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
    speedlimit = 120
    distanceinm = 0.0
    currenttime = float(starttime931y)
    doorsopen = True
    currentstopindex = 0

def startmenu():
    screen.fill(bg)
    title = verylargefont.render("ATS-P Train Simulator", True, lavender)
    ins = medfont.render("Select gamemode (arrow keys to select, return/enter to confirm)", True, miscclr)
    screen.blit(title, (width // 2 - title.get_width() // 2, 110))
    screen.blit(ins, (width // 2 - ins.get_width() // 2, 180))
    currsel = selectedmode
    bgcolour1 = (136, 136, 204) if currsel == 1 else panelgray
    bordercolour1 = (49, 49, 74) if currsel == 1 else bordergray
    pygame.draw.rect(screen, bgcolour1, (240, 260, 800, 95), border_radius=10)
    pygame.draw.rect(screen, bordercolour1, (240, 260, 800, 95), 3 if currsel == 1 else 1, border_radius=10)
    screen.blit(medfont.render("Keiyo Line Local Service (Mini),", True, (240, 240, 240)), (265, 278))
    screen.blit(smallfont.render("Keiyo Line Local Service 931Y, Soga bound, Tokyo-Shiomi", True, (240, 240, 240)), (265, 315))
    bgcolour2 = (136, 136, 204) if currsel == 2 else panelgray
    bordercolour2 = (49, 49, 74) if currsel == 2 else bordergray
    pygame.draw.rect(screen, bgcolour2, (240, 375, 800, 95), border_radius=10)
    pygame.draw.rect(screen, bordercolour2, (240, 375, 800, 95), 3 if currsel == 2 else 1, border_radius=10)
    screen.blit(medfont.render("Keiyo Line Local Service (Coming Soon)", True, bordergray), (265, 393))
    screen.blit(smallfont.render("Keiyo Line Local Service 931Y, Soga bound, Tokyo-Soga", True, bordergray), (265, 430))
    bgcolour3 = (136, 136, 204) if currsel == 3 else panelgray
    bordercolour3 = (49, 49, 74) if currsel == 3 else bordergray
    pygame.draw.rect(screen, bgcolour3, (240, 490, 800, 95), border_radius=10)
    pygame.draw.rect(screen, bordercolour3, (240, 490, 800, 95), 3 if currsel == 3 else 1, border_radius=10)
    screen.blit(medfont.render("Keiyo Line Local Service (One-man operation) (Coming Soon)", True, bordergray), (265, 508))
    screen.blit(smallfont.render("Keiyo Line Local Service 1007Y (Conductorless), Soga bound, Tokyo-Soga", True, bordergray), (265, 545))
    bgcolour4 = (136, 136, 204) if currsel == 4 else panelgray
    bordercolour4 = (49, 49, 74) if currsel == 4 else bordergray
    pygame.draw.rect(screen, bgcolour4, (240, 605, 800, 95), border_radius=10)
    pygame.draw.rect(screen, bordercolour4, (240, 605, 800, 95), 3 if currsel == 4 else 1, border_radius=10)
    screen.blit(medfont.render("Limited Express Wakashio (Coming Soon)", True, bordergray), (265, 623))
    screen.blit(smallfont.render("Limited Express Wakashio No. 3 1053M, Awa-Komagawa bound, Tokyo-Soga", True, bordergray), (265, 660))

def game931ymini(nextstop, remdist):
    screen.fill(skyblue)
    # stations
    for st in route931ymini:
        disttonext = st["stopposinm"] - distanceinm
        stopmarkerposx =  e233frontx + (disttonext * ppm)
        station = st["sprite"].get_rect(bottomright=((disttonext * ppm) + st["extralength"] + e233frontx + e233frontx, trackheight))
        if station.right > 0 and station.left < width:
            screen.blit(st["sprite"], station)
            pygame.draw.rect(screen, (235, 60, 60), (stopmarkerposx - 16, trackheight - 130, 32, 32))
            screen.blit(smallfont.render("Stop", True, bg), (stopmarkerposx - 18, trackheight-150))

    # train
    screen.blit(e233img, e233rect)

    # ui
    pygame.draw.rect(screen, bg, (0, 420, 1280, 300))
    pygame.draw.rect(screen, panelgray, (50, 450, 270, 240))
    screen.blit(smallfont.render("Speed", True, (240, 240, 240)), (70, 470, 60, 30))
    screen.blit(largefont.render(f'{speedinkmh:.1f}', True, (240, 240, 240)), (70, 500, 110, 40))
    screen.blit(smallfont.render("km/h", True, (240, 240, 240)), (135, 540, 50, 30))
    screen.blit(smallfont.render("Limit", True, (240, 240, 240)), (190, 470, 40, 30))
    screen.blit(largefont.render(f'{speedlimit}', True, (240, 240, 240)), (210, 500, 70, 40))
    screen.blit(smallfont.render("km/h", True, (240, 240, 240)), (250, 540, 50, 30))
    pygame.draw.line(screen, (240, 240, 240), (185, 450), (185, 560), 5)
    pygame.draw.line(screen, (240, 240, 240), (50, 560), (320, 560), 5)
    pygame.draw.line(screen, (240, 240, 240), (155, 560), (155, 690), 5)
    screen.blit(smallfont.render("Throttle", True, (240, 240, 240)), (65, 570, 70, 30))
    throttletext, throttletextcolour = getthrottledisplay(notchpos)
    screen.blit(largefont.render(throttletext, True, throttletextcolour), (90, 620, 60, 40))
    screen.blit(smallfont.render("Direction", True, (240, 240, 240)), (170, 570, 70, 30))
    screen.blit(largefont.render("INOP", True, (235, 60, 60)), (190, 620, 100, 40)) # (250, 620, 30, 40)
    pygame.draw.rect(screen, panelgray, (350, 450, 270, 240))
    screen.blit(smallfont.render("Doors", True, (240, 240, 240)), (370, 470, 50, 30))
    if doorsopen == True:
        doortext = "Open"
        doortextcolour = (235, 60, 60)
    elif doorsopen == False:
        doortext = "Closed"
        doortextcolour = (70, 220, 120)
    screen.blit(largefont.render(doortext, True, doortextcolour), (420, 550, 130, 50))
    pygame.draw.rect(screen, panelgray, (660, 450, 270, 240))
    screen.blit(smallfont.render("Next station", True, (240, 240, 240)), (680, 470, 120, 30))
    screen.blit(largefont.render(f'{nextstop["name"]}', True, (240, 240, 240)), (700, 500, 170, 30))
    remdisttext, remdisttextcolour = getremdistdisplay(remdist)
    screen.blit(smallfont.render("Distance", True, (240, 240, 240)), (680, 540, 80, 30))
    screen.blit(smallfont.render(remdisttext, True, remdisttextcolour), (760, 540, 150, 30))
    screen.blit(smallfont.render("Arrive", True, (240, 240, 240)), (680, 590, 80, 30))
    screen.blit(smallfont.render(f'{formatclock(nextstop["arrive"])}', True, (240, 240, 240)), (760, 590, 150, 30))
    screen.blit(smallfont.render("Depart", True, (240, 240, 240)), (680, 620, 80, 30))
    screen.blit(smallfont.render(f'{formatclock(nextstop["depart"])}', True, (240, 240, 240)), (760, 620, 150, 30))
    screen.blit(smallfont.render("Current", True, (240, 240, 240)), (680, 650, 80, 30))
    screen.blit(smallfont.render(f'{formatclock(currenttime)}', True, (240, 240, 240)), (760, 650, 150, 30))
    pygame.draw.rect(screen, panelgray, (970, 450, 270, 240))
    pygame.draw.rect(screen, (50, 60, 66), (980, 465, 60, 210))
    pygame.draw.rect(screen, (50, 60, 66), (1045, 465, 60, 210))
    pygame.draw.rect(screen, (50, 60, 60), (1110, 465, 60, 210))
    pygame.draw.rect(screen, (50, 60, 66), (1175, 465, 60, 210))
    screen.blit(largefont.render("ATS-P INOP", True, (235, 60, 60)), (1000, 545, 240, 15))

    # environment
    pygame.draw.rect(screen, (65, 135, 75), (0, trackheight + 12, width, mainframeheight - trackheight))
    pygame.draw.rect(screen, (110, 105, 110), (0, trackheight, width, 16))
    for sx in range(int(sleeperspacing) - 52, width, 52):
        pygame.draw.rect(screen, (75, 55, 40), (sx, trackheight + 3, 22, 10))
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
    if gamestate == "startmenu":
        startmenu()
    elif gamestate == "playing931ymini":
        currenttime += dt
        nextstop = route931ymini[currentstopindex]
        remdist = nextstop["stopposinm"] - distanceinm
        actualaccel = notchaccel[notchpos]
        if doorsopen == True and notchpos > 0:
            actualaccel = 0.0
        if speedinkmh > 0:
            actualaccel -= 0.12
        speedinkmh = max(0.0, min(120.0, speedinkmh + actualaccel * dt))
        distmoved = (speedinkmh / 3.6) * dt
        distanceinm += distmoved
        sleeperspacing = (sleeperspacing - (distmoved * ppm)) % 52
        if remdist < 5 and remdist > -5 and doorsopen == False and speedinkmh == 0:
            doorsopen = True
            juststopped = True
        if doorsopen == True and currenttime > nextstop["depart"]:
            doorsopen = False
        if (doorsopen == False and remdist < -25.0 and currentstopindex < len(route931ymini) - 1 and juststopped == False):
            currentstopindex += 1
        if (doorsopen == False and remdist < -25.0 and currentstopindex < len(route931ymini) - 1 and juststopped == True):
            currentstopindex += 1
            juststopped = False

        game931ymini(nextstop, remdist)


    pygame.display.flip()

pygame.quit()
