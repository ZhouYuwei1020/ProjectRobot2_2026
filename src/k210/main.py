# K210 face recognition + SHA-256
# K210 IO8 TX -> micro:bit P2 RX
# K210 IO6 RX -> micro:bit P1 TX
# GND -> GND

import sensor
import image
import time
import lcd
import gc

from maix import KPU, GPIO
from fpioa_manager import fm
from board import board_info
from modules import ybserial

try:
    import ujson as json
except ImportError:
    import json

try:
    import hashlib
except ImportError:
    import uhashlib as hashlib

# --- Settings ---
DB_PATH = "/sd/faces.json"
THRESHOLD = 80.5
MAX_FACES = 99
USE_LCD = True

# --- Serial and LCD ---
serial = ybserial()

lcd_ok = False
if USE_LCD:
    try:
        lcd.init()
        lcd_ok = True
    except Exception as e:
        print("LCD init failed:", e)

# --- Camera ---
sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QVGA)
sensor.skip_frames(time=200)
clock = time.clock()

# --- Models ---
FACE_PIC_SIZE = 64
dst_point = [
    (int(38.2946 * FACE_PIC_SIZE / 112), int(51.6963 * FACE_PIC_SIZE / 112)),
    (int(73.5318 * FACE_PIC_SIZE / 112), int(51.5014 * FACE_PIC_SIZE / 112)),
    (int(56.0252 * FACE_PIC_SIZE / 112), int(71.7366 * FACE_PIC_SIZE / 112)),
    (int(41.5493 * FACE_PIC_SIZE / 112), int(92.3655 * FACE_PIC_SIZE / 112)),
    (int(70.7299 * FACE_PIC_SIZE / 112), int(92.2041 * FACE_PIC_SIZE / 112)),
]

anchor = (0.1075, 0.126875, 0.126875, 0.175, 0.1465625, 0.2246875,
          0.1953125, 0.25375, 0.2440625, 0.351875, 0.341875, 0.4721875,
          0.5078125, 0.6696875, 0.8984375, 1.099687, 2.129062, 2.425937)

print("Loading face models from /sd/KPU ...")
try:
    det_kpu = KPU()
    det_kpu.load_kmodel("/sd/KPU/yolo_face_detect/face_detect_320x240.kmodel")
    det_kpu.init_yolo2(anchor, anchor_num=9,
                       img_w=320, img_h=240, net_w=320, net_h=240,
                       layer_w=10, layer_h=8,
                       threshold=0.7, nms_value=0.2, classes=1)

    ld5_kpu = KPU()
    ld5_kpu.load_kmodel("/sd/KPU/face_recognization/ld5.kmodel")

    fea_kpu = KPU()
    fea_kpu.load_kmodel("/sd/KPU/face_recognization/feature_extraction.kmodel")
except Exception as e:
    print("MODEL LOAD FAILED:", e)
    raise

feature_img = image.Image(size=(FACE_PIC_SIZE, FACE_PIC_SIZE), copy_to_fb=False)
feature_img.pix_to_ai()

# --- BOOT key ---
fm.register(board_info.BOOT_KEY, fm.fpioa.GPIOHS0)
key_gpio = GPIO(GPIO.GPIOHS0, GPIO.IN)
enroll_flag = False


def on_key(*_):
    global enroll_flag
    enroll_flag = True
    time.sleep_ms(50)


key_gpio.irq(on_key, GPIO.IRQ_RISING, GPIO.WAKEUP_NOT_SUPPORT)

# --- Database ---
record_ftrs = []
record_hashes = []


def hash_feature(feature):
    return hashlib.sha256(json.dumps(feature).encode()).hexdigest()


try:
    with open(DB_PATH) as f:
        data = json.load(f)
    for item in data.get("faces", []):
        record_ftrs.append([float(v) for v in item])
    record_hashes = list(data.get("hashes", []))
    if len(record_hashes) != len(record_ftrs):
        record_hashes = [hash_feature(v) for v in record_ftrs]
    print("Loaded %d face(s) from %s" % (len(record_ftrs), DB_PATH))
except Exception as e:
    print("No saved faces (%s)" % e)


def save_db():
    try:
        with open(DB_PATH, "w") as f:
            json.dump({"faces": record_ftrs, "hashes": record_hashes}, f)
        print("Saved %d face(s) to %s" % (len(record_ftrs), DB_PATH))
    except Exception as e:
        print("Could not save the database:", e)


def extend_box(x, y, w, h, scale):
    x1 = int(x - scale * w)
    x2 = int(x + w + scale * w)
    y1 = int(y - scale * h)
    y2 = int(y + h + scale * h)
    x1 = x1 if x1 > 1 else 1
    x2 = x2 if x2 < 320 else 319
    y1 = y1 if y1 > 1 else 1
    y2 = y2 if y2 < 240 else 239
    return x1, y1, x2 - x1 + 1, y2 - y1 + 1


# --- Main loop ---
last_msg = ""
last_send_frame = 0
last_print_state = ""
frame = 0

print("Ready. Press BOOT to enrol a face.")

while True:
    gc.collect()
    clock.tick()
    frame += 1
    img = sensor.snapshot()

    det_kpu.run_with_output(img)
    dect = det_kpu.regionlayer_yolo2()

    face_seen = False
    state = ""
    current_hash = ""

    for l in (dect if dect else []):
        x1, y1, cut_w, cut_h = extend_box(l[0], l[1], l[2], l[3], 0)
        face_cut = img.cut(x1, y1, cut_w, cut_h)
        if face_cut is None:
            continue

        face_cut_128 = face_cut.resize(128, 128)
        face_cut_128.pix_to_ai()

        out = ld5_kpu.run_with_output(face_cut_128, getlist=True)
        face_key_point = []
        for j in range(5):
            px = int(KPU.sigmoid(out[2 * j]) * cut_w + x1)
            py = int(KPU.sigmoid(out[2 * j + 1]) * cut_h + y1)
            face_key_point.append((px, py))

        T = image.get_affine_transform(face_key_point, dst_point)
        image.warp_affine_ai(img, feature_img, T)
        feature = fea_kpu.run_with_output(feature_img, get_feature=True)
        feature = [float(v) for v in feature]

        del face_key_point
        del face_cut_128
        del face_cut

        if enroll_flag:
            enroll_flag = False
            if len(record_ftrs) >= MAX_FACES:
                print("Database full (max %d faces)" % MAX_FACES)
            else:
                new_hash = hash_feature(feature)
                record_ftrs.append(feature)
                record_hashes.append(new_hash)
                save_db()
                print("Enrolled ID %d SHA-256 %s" % (len(record_ftrs), new_hash))
                if lcd_ok:
                    img.draw_string(0, 200, "Enrolled ID %d" % len(record_ftrs),
                                    color=(0, 255, 0), scale=2)

        best_score = 0.0
        best_id = 0
        for i in range(len(record_ftrs)):
            score = det_kpu.feature_compare(record_ftrs[i], feature)
            if score > best_score:
                best_score = score
                best_id = i + 1

        face_seen = True
        if best_id > 0 and best_score > THRESHOLD:
            state = "Y%02d" % best_id
            current_hash = hash_feature(feature)
            img.draw_rectangle(l[0], l[1], l[2], l[3], color=(0, 255, 0))
            img.draw_string(l[0], l[1] - 24 if l[1] > 24 else 0,
                            "ID %d  %.1f" % (best_id, best_score),
                            color=(0, 255, 0), scale=2)
        else:
            state = "N"
            img.draw_rectangle(l[0], l[1], l[2], l[3], color=(255, 0, 0))
            img.draw_string(l[0], l[1] - 24 if l[1] > 24 else 0,
                            "Unknown %.1f" % best_score,
                            color=(255, 0, 0), scale=2)
        break

    if face_seen:
        if state != last_msg or frame - last_send_frame > 20:
            serial.send("$08%s,#" % state)
            if state != last_print_state:
                if state.startswith("Y"):
                    print("Recognised %s SHA-256 %s" % (state, current_hash))
                last_print_state = state
            last_msg = state
            last_send_frame = frame
    else:
        serial.send("#")
        last_msg = ""
        last_print_state = ""

    img.draw_string(0, 0, "%2.1f fps" % clock.fps(), color=(0, 60, 255), scale=1)
    if current_hash:
        img.draw_string(0, 206, "SHA " + current_hash[:8],
                        color=(0, 255, 0), scale=1)
    if len(record_ftrs) == 0:
        img.draw_string(0, 222, "Press BOOT to enrol", color=(255, 100, 0), scale=1)
    else:
        img.draw_string(0, 222, "Enrolled: %d" % len(record_ftrs),
                        color=(255, 100, 0), scale=1)
    if lcd_ok:
        lcd.display(img)
