# Sound Bingo: STARTER (Codingal AI Expert, Module 6 Lesson 1 assignment)
# Lines marked (given) are done for you. Your job is PART 1 to PART 3. Do them in order and run with --test after each.
# Stop: press q in the window (or close it). Errors appear in this terminal.
# Put this file in your Sound Detective folder, next to the "models" folder and test_sounds.wav.
# Run: python sound_bingo.py  (microphone)  or  python sound_bingo.py --file test_sounds.wav  (add --test: no window)
import os, subprocess, sys

# (given) A. Installs and loads the packages (the same ones as Sound Detective).
PACKAGES = ["numpy", "onnxruntime", "opencv-python", "soundfile", "sounddevice"]
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", *PACKAGES])

import csv, queue, threading, time
import cv2, numpy as np, onnxruntime, soundfile

# (given) B. Settings: the model, SURE, the card (each square accepts a few AudioSet names), the 8 winning lines.
MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "yamnet")   # the same model as Sound Detective
RATE, STEP, SURE = 16000, 8000, 0.35                # half-second steps; a square is ticked when the AI is 35% sure
CARD = {"Clap": ["Clapping", "Applause"], "Knock": ["Knock", "Door"], "Whistle": ["Whistling", "Whistle"],
        "Talk": ["Speech", "Conversation"], "Ding": ["Doorbell", "Ding-dong", "Ding", "Bell"], "Meow": ["Cat", "Meow"],
        "Laugh": ["Laughter", "Giggle"], "Sing": ["Singing", "Humming"], "Snap": ["Finger snapping"]}
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]   # rows, columns, diagonals
FILE = sys.argv[sys.argv.index("--file") + 1] if "--file" in sys.argv else None
TEST = "--test" in sys.argv
yamnet = onnxruntime.InferenceSession(os.path.join(MODEL, "yamnet.onnx"))
with open(os.path.join(MODEL, "yamnet_class_map.csv")) as file:
    LABELS = [row[2] for row in csv.reader(file)][1:]
state = {"scores": {}, "best": {}, "ticked": {}, "heard": "", "running": True}


# (given) C. The sound, half a second at a time, from the microphone or a recording (as in Sound Detective).
def sounds(path):                                   # the microphone, or a recording (--file): half a second at a time
    if path:
        audio, rate = soundfile.read(path, dtype="float32", always_2d=True)
        audio = np.interp(np.arange(0, len(audio), rate / RATE), np.arange(len(audio)), audio.mean(1)).astype(np.float32)
        for i in range(0, len(audio) - STEP + 1, STEP):
            yield audio[i:i + STEP]
            time.sleep(0 if TEST else STEP / RATE)
        return
    import sounddevice
    heard = queue.Queue()
    with sounddevice.InputStream(samplerate=RATE, channels=1, blocksize=STEP, callback=lambda data, *rest: heard.put(data[:, 0].copy())):
        while state["running"]:
            try:
                yield heard.get(timeout=1)
            except queue.Empty:
                pass


def square_score(average, names):
    # PART 1: Return the square's score: the highest score among its sound names.
    #   average holds one score per sound, in the same order as LABELS. LABELS.index(name) gives a name's position.
    #   Look up the score of every name in names and return the biggest, as a plain number (float).
    #   Check: with --test, "Highest score per square" shows real numbers (Talk 99%) instead of all 0%.
    scores = []
    for name in names:
        if name in LABELS:
            scores.append(float(average[LABELS.index(name)]))
    return max(scores) if scores else 0.0


def tick(clock):
    # PART 2: Tick every square the AI is sure about.
    #   state["scores"] is a dictionary: square name -> its score now (from PART 1). Go through it.
    #   A square is ticked when its score is at least SURE and it is not in state["ticked"] yet. To tick it, store
    #   clock in state["ticked"], with the square's name as the key. In --test mode, also print the line
    #   "%5.1f s  ticked %-7s (%.0f%% sure)" with the clock, the square and the score times 100.
    #   Check: with --test and test_sounds.wav, Talk is ticked at 1.0 s and 5 squares are ticked in all.
    for square, score in state["scores"].items():
        if score >= SURE and square not in state["ticked"]:
            state["ticked"][square] = clock
            if TEST:
                print("%5.1f s  ticked %-7s (%.0f%% sure)" % (clock, square, score * 100))


def bingo_lines(ticked):
    # PART 3: Return every winning line: a list of [square, square, square] for each line in LINES
    #   whose 3 squares are all in ticked. Each line holds 3 positions (0 to 8); list(CARD) turns a position into
    #   a square's name. Return an empty list when nothing has won yet.
    #   Check: with --test and test_sounds.wav the last line is BINGO lines: [['Talk', 'Ding', 'Meow']].
    squares = list(CARD)
    return [
        [squares[pos] for pos in line]
        for line in LINES
        if all(squares[pos] in ticked for pos in line)
    ]


# (given) D. Every half second: runs YAMNet, saves what it hears, scores each square (PART 1) and ticks (PART 2).
def listen():                                       # runs in the background: the card never waits for the AI
    recent, clock = np.zeros(RATE + STEP, np.float32), 0.0
    try:
        for step in sounds(FILE):
            recent, clock = np.concatenate([recent[len(step):], step]), clock + STEP / RATE
            average = yamnet.run(None, {"waveform": recent})[0].mean(axis=0)
            best = int(np.argmax(average))
            state["heard"] = "%s %.0f%%" % (LABELS[best], average[best] * 100)
            state["scores"] = {square: square_score(average, names) for square, names in CARD.items()}
            state["best"] = {square: max(score, state["best"].get(square, 0.0)) for square, score in state["scores"].items()}
            tick(clock)
    finally:
        state["running"] = False


# (given) E. --test prints the results; otherwise the card window is drawn about 30 times a second.
if TEST:
    listen()
    print("Highest score per square:", " | ".join("%s %.0f%%" % (s, v * 100) for s, v in state["best"].items()))
    print("BINGO lines:", bingo_lines(state["ticked"]))
    sys.exit()
threading.Thread(target=listen, daemon=True).start()
FONT, WHITE, YELLOW = cv2.FONT_HERSHEY_SIMPLEX, (255, 255, 255), (0, 255, 255)
while state["running"]:
    view = np.full((640, 600, 3), 30, np.uint8)
    for i, square in enumerate(CARD):               # the 3 x 3 card: ticked squares turn green; the live score is underneath
        x, y = 30 + (i % 3) * 180, 90 + (i // 3) * 150
        cv2.rectangle(view, (x, y), (x + 170, y + 140), (60, 180, 60) if square in state["ticked"] else (70, 70, 70), -1)
        cv2.putText(view, square, (x + 20, y + 70), FONT, 1.1, WHITE, 2)
        cv2.putText(view, "%.0f%%" % (state["scores"].get(square, 0) * 100), (x + 20, y + 115), FONT, 0.7, WHITE, 1)
    lines = bingo_lines(state["ticked"])
    cv2.putText(view, "BINGO!" if lines else "Sound Bingo: make the sounds!", (30, 55), FONT, 1.4 if lines else 0.9, YELLOW, 3 if lines else 2)
    cv2.putText(view, "AI hears: %s     (q quit, r restart)" % state["heard"], (30, 600), FONT, 0.55, WHITE, 1)
    cv2.imshow("Sound Bingo", view)
    key = cv2.waitKey(33) & 255
    if key == ord("r"):
        state["ticked"] = {}
    if key in (ord("q"), 27) or cv2.getWindowProperty("Sound Bingo", cv2.WND_PROP_VISIBLE) < 1:
        break
state["running"] = False                            # the microphone loop sees this and stops
cv2.destroyAllWindows()
