# ProjectRobot2_2026

Project Semester 5 (IoT) - Project Robot2: Using Agile with micro:bit Robot - Face Recognition

Student: Zhou Yuwei

## Overview

This is a small car-mounted face recognition system. The K210 vision module handles the camera and face models. The micro:bit receives the face ID over UART and shows the number on its LED matrix. The K210 also creates a SHA-256 hash of the face feature and stores it with the local face record.

The demo runs on the car. No PC is needed during the demonstration.

## Demo

Demo video: https://www.bilibili.com/video/BV1jTUHzZEqQ/

The face recognition clip was recorded earlier on the same car.

## Repository layout

```text
docs/
  agile/
    product-backlog.md
    user-stories.md
    sprint-plan.md
    burndown.xlsx
    burndown-chart.png
  CV.pdf
src/
  k210/main.py
  microbit/main.py
  README.md
README.md
```

## How it works

- K210: camera input, face detection, five-point alignment, 196-value feature extraction, matching, SHA-256 hashing, LCD and UART output.
- micro:bit: UART receiver, LED matrix, startup numbers 1, 2 and 3, serial print.
- UART: 115200 baud. K210 IO8 TX to micro:bit P2 RX; K210 IO6 RX to micro:bit P1 TX; common ground.

The current face database already contains earlier entries. The two faces used in the recorded demo are IDs 9 and 10. If the database is cleared, enrollment starts again at ID 1.

## How to run

1. Copy `src/k210/main.py` to the SD card root as `main.py`.
2. Keep the course face models on the SD card:
   ```text
   /sd/KPU/yolo_face_detect/face_detect_320x240.kmodel
   /sd/KPU/face_recognization/ld5.kmodel
   /sd/KPU/face_recognization/feature_extraction.kmodel
   ```
3. Flash `src/microbit/main.py` to the micro:bit with MicroPython.
4. Connect the two boards as described above.
5. Power on the car. Press the K210 BOOT key to enroll a face.

The micro:bit program handles the UART receiver and LED output. Motor control is separate.

## Face data

`/sd/faces.json` contains the 196-value feature vectors and their SHA-256 hashes. Raw face images are not stored. The file is generated at runtime and is not part of this repository.

## Agile documents

The product backlog, user stories, sprint plan and burndown chart are in `docs/agile/`.

## Reports

The Technical Report, Socio-Technical Analysis Report, Career Development Plan and presentation are separate submissions. The CV is available at `docs/CV.pdf`.
