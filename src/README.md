# ProjectRobot2 Python Source

This is the final Python source set for the car.

## K210

`src/k210/main.py`

- Runs on the Yahboom K210 vision module.
- Uses the original course face models from the SD card.
- Enrols faces with the BOOT key.
- Recognises faces and sends the ID to the micro:bit.
- Computes a SHA-256 hash of the face feature.
- Stores face feature vectors and hashes in `/sd/faces.json`.
- Does not save raw face images.
- Shows the ID, confidence score and a short hash on the K210 LCD.

## micro:bit

`src/microbit/main.py`

- Runs on the micro:bit with MicroPython.
- Receives serial data from the K210 on P2.
- Shows 1, 2 and 3 on the LED matrix at startup.
- Displays the recognised face ID.
- Prints `FACE <id>` to the micro:bit serial console.
- Clears the display after 4 seconds without a message.

## Wiring

```text
K210 IO8 TX -> micro:bit P2 RX
K210 IO6 RX -> micro:bit P1 TX
K210 GND    -> micro:bit GND
```

Baud rate: 115200.

## How to use

1. Back up the SD card and the old micro:bit program.
2. Copy `src/k210/main.py` to the SD card root as `main.py`.
3. Keep the original `/sd/KPU/...` model files.
4. Flash `src/microbit/main.py` to the micro:bit with MicroPython.
5. Power on both boards.
6. Press the K210 BOOT key once for ID 1 and once for ID 2.
7. Use the K210 LCD and the micro:bit LED for the demonstration.

The micro:bit serial print can be seen in Mu REPL when the board is connected to the PC. The car can still run standalone without the PC.

## Data

`/sd/faces.json` contains:

```json
{"faces": [...], "hashes": [...]}
```

The 196-value feature vectors are still required for face matching. The raw face images are not saved. The hash is SHA-256 of the JSON representation of the feature vector.

Add `faces.json` to `.gitignore`; do not commit the face database.

## Limitations

- The micro:bit program does not include motor control.
- The K210 program requires the original SD-card models.
- The SHA-256 code uses `hashlib`, with `uhashlib` as a fallback.
