# Smart Recorder: STARTER (Codingal AI Expert, Module 6 Lesson 2)
# How to run: keep this file in its folder, next to test_talk.wav. Then, in a terminal in that folder:
#     python smart_recorder.py                         listens to your microphone
#     python smart_recorder.py --file test_talk.wav    plays the test recording instead (no microphone needed)
#     add --test to either one: no window, it prints what the AI hears about every half second
# The first run installs the packages and downloads the Silero VAD model (1.9 MB) into a "models" folder: internet once.
# Lines marked (given) are done for you. Your job is TODO 1 to TODO 4. Do them in order.
# The starter runs before you write anything: the window says "Waiting for a voice" and nothing is kept.
# Stop: press q in the window (or close it); it saves smart_recording.wav first. Errors appear in this terminal.
import os, subprocess, sys

# (given) A. Installs every package this program needs, then loads them. Needs internet only the first time.
PACKAGES = ["numpy", "onnxruntime", "opencv-python", "soundfile", "sounddevice"]
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", *PACKAGES])
import collections, queue, threading, time, urllib.request, zipfile
import cv2, numpy as np, onnxruntime, soundfile

# (given) B. Downloads the Silero VAD model once (into models/ next to this file), then the settings:
#    16,000 numbers a second, frames of 512 numbers (32 ms), the START and STOP thresholds, the HOLD time, --file/--test.
MODEL_URL = "https://codingal.s3.ap-south-1.amazonaws.com/media/blackops/lesson-plan-assets/M6_model_silero_vad-3183.zip"   # the shared Module 6 model download (1.9 MB), set once it is on S3
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "models", "silero_vad", "silero_vad.onnx")
if not os.path.exists(MODEL):                       # first run only: download the model once, then work offline
    zipfile.ZipFile(urllib.request.urlretrieve(MODEL_URL)[0]).extractall(os.path.join(HERE, "models"))
RATE, FRAME = 16000, 512                            # 16,000 numbers a second; one frame = 512 numbers = 32 ms
START, STOP, HOLD = 0.5, 0.35, 6                    # speech starts above 50%, stops below 35%, held for 6 frames (0.2 s)
FILE = sys.argv[sys.argv.index("--file") + 1] if "--file" in sys.argv else None
TEST = "--test" in sys.argv

# (given) C. Loads the model on one core, and the shared notes: the model's memory, the last 64 numbers of the
#    frame before, speaking or not, the hold counter, the kept frames, pieces, frames heard and the last 150 chances.
options = onnxruntime.SessionOptions()
options.intra_op_num_threads = 1                    # the model is tiny: one core is plenty
vad = onnxruntime.InferenceSession(MODEL, options)
state = {"memory": np.zeros((2, 1, 128), np.float32), "before": np.zeros(64, np.float32), "speaking": False, "hold": 0,
         "kept": [], "pieces": 0, "frames": 0, "chances": collections.deque([0.0] * 150, maxlen=150), "saved": "", "running": True}


# (given) D. Gives the sound one frame (512 numbers, 32 ms) at a time, from the microphone or from a recording.
def sounds(path):                                   # the microphone, or a recording (--file): one frame at a time
    if path:
        audio, rate = soundfile.read(path, dtype="float32", always_2d=True)
        audio = np.interp(np.arange(0, len(audio), rate / RATE), np.arange(len(audio)), audio.mean(1)).astype(np.float32)
        for i in range(0, len(audio) - FRAME + 1, FRAME):
            yield audio[i:i + FRAME]
            time.sleep(0 if TEST else FRAME / RATE)
        return
    import sounddevice
    heard = queue.Queue()
    with sounddevice.InputStream(samplerate=RATE, channels=1, blocksize=FRAME, callback=lambda data, *rest: heard.put(data[:, 0].copy())):
        while state["running"]:
            yield heard.get()                       # the next 32 ms from the microphone (one arrives every 32 ms)


def speech_chance(frame):                           # the AI part: 32 ms of sound in, the chance that it is speech out
    x = np.concatenate([state["before"], frame])[None]   # (given) the model also sees the last 64 numbers of the frame before
    state["before"] = frame[-64:]                   # (given) keep this frame's last 64 numbers for next time
    chance,state["memory"]=vad.run(None, {"input":x,"state":state["memory"],"sr":np.array(RATE,np.int64)})
    return float(chance[0][0])   # (given) the model returns the chance and its new memory

def decide(chance, was_speaking):                   # turns the chance into a yes or no for this frame
    voice=chance>START or (was_speaking and chance>STOP)
    state["hold"]=HOLD if voice else state["hold"]-1
    return state["hold"]>0

def listen():                                       # runs in the background: keeps only the frames with speech
    just_before = collections.deque(maxlen=HOLD)    # the last 0.2 s, so the first sound of a word is not cut off
    try:
        for frame in sounds(FILE):
            was_speaking, chance = state["speaking"], speech_chance(frame)
            state["speaking"] = decide(chance, was_speaking)
            if state["speaking"]:
                state["kept"]+=([] if was_speaking else list(just_before))+[frame]
            state['pieces']+=state["speaking"] and not was_speaking
            just_before.append(frame)
            state["chances"].append(chance)
            state["frames"] += 1
            if TEST and state["frames"]%16 ==0:
                print("%5.1f s chance %.2f %-9s  keep %4.1f s"%(state["frames"]*FRAME / RATE,max(list(state["chances"])[-16:])),"RECORDING" if state["speaking"] else "waiting",len(state["kept"])*FRAME / RATE)
    finally:
        state["running"]=False



# (given) F. The report: seconds heard, kept and removed. write=True also saves the kept frames as smart_recording.wav.
def report(write=False):                            # how much was heard, kept and removed; write=True also saves the file
    if write and state["kept"]:
        soundfile.write(os.path.join(HERE, "smart_recording.wav"), np.concatenate(state["kept"]), RATE)
        state["saved"] = "Saved smart_recording.wav"
    listened, kept = state["frames"] * FRAME / RATE, len(state["kept"]) * FRAME / RATE
    return "Listened %.1f s   kept %.1f s in %d pieces   removed %.1f s of silence" % (listened, kept, state["pieces"], listened - kept)


# (given) G. --test runs the listener, prints the report and stops. Otherwise the listener starts in the background
#    and the window is redrawn about 30 times a second: the red dot, the speech-chance line with START and STOP, the report.
if TEST:
    listen()
    print(report(write=True), state["saved"])
    sys.exit()
worker = threading.Thread(target=listen, daemon=True)
worker.start()
FONT, WHITE = cv2.FONT_HERSHEY_SIMPLEX, (255, 255, 255)
while state["running"]:
    view = np.full((420, 760, 3), 30, np.uint8)
    cv2.circle(view, (55, 100), 28, (40, 40, 220) if state["speaking"] else (90, 90, 90), -1)
    cv2.putText(view, "Recording..." if state["speaking"] else "Waiting for a voice", (100, 112), FONT, 1.0, WHITE, 2)
    for level, colour in ((START, (60, 60, 230)), (STOP, (0, 165, 255))):
        cv2.line(view, (20, 320 - int(160 * level)), (740, 320 - int(160 * level)), colour, 1)
    points = np.array([(20 + i * 720 // 150, 320 - int(160 * c)) for i, c in enumerate(state["chances"])], np.int32)
    cv2.polylines(view, [points], False, (0, 220, 0), 2)
    cv2.putText(view, "Speech chance, last 4.8 s (red line START, orange line STOP)      s save   q save and quit", (20, 150), FONT, 0.5, WHITE, 1)
    cv2.putText(view, report(), (20, 365), FONT, 0.55, WHITE, 1)
    cv2.putText(view, state["saved"], (20, 400), FONT, 0.6, (0, 255, 255), 1)
    cv2.imshow("Smart Recorder", view)
    key = cv2.waitKey(33) & 255
    if key == ord("s"):
        report(write=True)
    if key in (ord("q"), 27) or cv2.getWindowProperty("Smart Recorder", cv2.WND_PROP_VISIBLE) < 1:
        break
state["running"] = False
worker.join(timeout=2)
print(report(write=True), state["saved"])
cv2.destroyAllWindows()
