# System Architecture

## 1. Purpose

This document defines the initial architecture for ProjectRobot2: Using Agile with micro:bit Robot - Face Recognition.

The architecture is a planning document. The implementation will be added to `src/` after the hardware platform is confirmed.

## 2. System Overview

The project contains the following elements:

| Element | Responsibility | Status |
| --- | --- | --- |
| micro:bit robot platform | Provide the physical robot and the LED matrix. | To be implemented |
| Vision input | Capture face images or face data. | To be selected |
| Face recognition | Identify a face and return a face identifier or face feature data. | To be implemented |
| Face-to-number mapping | Link a recognized face to a specific number. | To be implemented |
| LED display | Show the mapped number on the LED matrix. | To be implemented |
| Face data protection | Hash recognized face data before storage. | To be implemented |
| Python program | Coordinate the components and control the overall flow. | To be implemented |

The exact vision module and the location of face recognition are still to be decided. Recognition may run on a vision module or on a connected computer, depending on the available hardware.

## 3. High-Level Data Flow

```mermaid
flowchart LR
    A[Camera / Vision Input] --> B[Face Recognition]
    B --> C[Face ID / Face Feature]
    C --> D[Face-to-Number Mapping]
    D --> E[LED Matrix Display]
    C --> F[SHA-256 Hashing]
    F --> G[(Hashed Face Data)]
```

The main output of the system is the number displayed on the micro:bit LED matrix. The recognized face data is hashed before it is stored.

## 4. Face Data Protection

- The system will hash recognized face data before storage.
- The original face image or original face feature data will not be stored in plain text.
- A cryptographic hash function, currently planned as SHA-256, will be used.
- The stored data will be used only for the project demonstration.

## 5. Planned Software Modules

| File | Responsibility |
| --- | --- |
| `src/main.py` | Coordinate the overall program flow. |
| `src/config.py` | Store configuration values, face-to-number mappings, and hardware settings. |
| `src/led_display.py` | Display numbers 1, 2, and 3 on the LED matrix. |
| `src/face_recognition.py` | Capture face input and return a face identifier or face feature data. |
| `src/face_hash.py` | Hash recognized face data before storage. |

The module names may be adjusted after the hardware platform and vision module are confirmed.

## 6. Planned Interfaces

The following interfaces are planned:

```text
recognize_face() -> face_id or None
get_number_for_face(face_id) -> number
show_number(number) -> None
hash_face_data(face_id) -> hash_value
```

These interfaces describe the intended responsibilities of the modules. The final implementation will depend on the selected hardware and programming environment.

## 7. Planned Repository Structure

```text
ProjectRobot2_2026/
├── docs/
│   ├── agile/
│   │   ├── product-backlog.md
│   │   ├── user-stories.md
│   │   ├── sprint-plan.md
│   │   ├── burndown.xlsx
│   │   └── burndown-chart.png
│   └── architecture.md
├── src/
│   ├── main.py
│   ├── config.py
│   ├── led_display.py
│   ├── face_recognition.py
│   └── face_hash.py
└── assets/
    └── screenshots/
```

## 8. Open Technical Decisions

The following decisions must be finalized before the source code is implemented:

1. Which vision module or camera will be used?
2. Will face recognition run on the robot, on a separate vision module, or on a computer?
3. How will the micro:bit communicate with the vision system?
4. What motor driver and power supply will be used?
5. What face data will be hashed?
6. How will the face-to-number mapping be stored and loaded?

## 9. Current Status

The repository contains the project planning documents and this architecture. The source code implementation has not been added yet.
