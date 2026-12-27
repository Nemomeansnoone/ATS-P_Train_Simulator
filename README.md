# ATS-P Train Simulator
A simple train simulator built using PyGame that simulates JR's ATS-P train protection system


Inspired by "Electrical Train Simulator 2" by Zbx1425 on scratch


<img width="1283" height="754" alt="Screenshot 2026-12-26 at 6 00 19 PM" src="https://github.com/user-attachments/assets/25c4cea6-02f0-4bf2-aa6d-9add28c27ce9" />



made using visual studio code and python


## Run instructions
a macos executable is provided, or you can choose to run the python file yourself

run the following commands to run the executable on macos

```chmod +x /path/to/executable``` (makes file executable)

```xattr -d com.apple.quarantine /path/to/executable``` (makes gatekeeper not freak out when file is run, or you can run the file, close the gatekeeper popup and clear the file in system settings>privacy and security>scroll to bottom and click "open anyway")

```/path/to/executable``` (runs executable)

### Required Dependencies: pygame-ce

windows:
install python, then cd to the directory where budget silly wisher is and run

```python ATS-P_Train_Simulator.py```

macos:
cd to the directory where budget silly wisher is and run

```python3 ATS-P_Train_Simulator.py```

linux:
cd to the directory where budget silly wisher is and run

```python3 ATS-P_Train_Simulator.py```

## Game controls

- Q: Increase brake
- A: Decrease brake/throttle (if braking, brake level will decrease by one notch and if accelerating, acceleration level will decrease by one notch)
- S: Reset throttle to neutral
- Z: Increase acceleration
- 1 (non-numpad): Emergency brake
