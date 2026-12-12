# Live Captions: STARTER (Codingal AI Expert, Module 6 Lesson 3)
# How to run: keep this file in its folder, next to the "test_clips" folder. Then, in a terminal in that folder:
#     python live_captions.py                                        captions what you say into the microphone
#     python live_captions.py --file test_clips/long_pauses.wav      captions a recording instead (no microphone needed)
#     add more clips after --file to caption several; add --test to leave out the timing
# The first run installs the packages and downloads the Whisper model (64 MB) into a "models" folder. After that, no internet.
# Lines marked (given) are done for you. Your job is TODO 1 to TODO 3, inside caption(). Do them in order.
# The starter runs before you write anything: every clip says "(no words heard: nothing to caption)".
# Stop: type q and press Enter (or press Ctrl+C). Errors appear in this terminal.
import os, subprocess, sys

# (given) A. Installs every package this program needs, then loads them. Needs internet only the first time.
PACKAGES = ["numpy", "sounddevice", "faster-whisper"]
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", *PACKAGES])

import time, urllib.request, zipfile
import numpy as np
from faster_whisper import WhisperModel, decode_audio

# (given) B. Settings: where the model comes from and lives, 16,000 numbers a second, the VAD switch, --file and --test.
MODEL_ZIP = "https://codingal.s3.ap-south-1.amazonaws.com/media/blackops/lesson-plan-assets/M6_model_whisper-base-int8-c7f5.zip"   # <<< S3 LINK: the ONE model download (64 MB), from Codingal
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "models", "whisper-base-int8")       # OpenAI Whisper base (MIT licence), int8: 80 MB on disk
RATE = 16000                                        # Whisper listens at 16,000 numbers a second
USE_VAD = True                                      # Silero VAD (the Smart Recorder lesson) cuts out non-speech first
CAPTIONS = os.path.join(HERE, "captions.txt")
FILES = [a for a in sys.argv[sys.argv.index("--file") + 1:] if not a.startswith("--")] if "--file" in sys.argv else []
TEST = "--test" in sys.argv                         # --test: no timing, so every run prints exactly the same

# (given) C. Downloads the model the first time only, then loads Whisper base. The AI uses half the computer's cores.
if not os.path.isdir(MODEL):                        # first run only: download the model once, then work offline
    print("First run: downloading the Whisper model (64 MB). This happens only once...")
    urllib.request.urlretrieve(MODEL_ZIP, os.path.join(HERE, "model.zip"))
    with zipfile.ZipFile(os.path.join(HERE, "model.zip")) as pack:
        pack.extractall(os.path.join(HERE, "models"))
    os.remove(os.path.join(HERE, "model.zip"))
whisper = WhisperModel(MODEL, device="cpu", compute_type="int8", cpu_threads=max(1, (os.cpu_count() or 2) // 2))
USE_VAD=True

# (given) D. Gives one recording at a time: each --file clip, or the microphone (Enter to start, Enter to stop).
#def recordings():                                   # the --file clips, or the microphone until you type q
#    for path in FILES:
#       print("\nFile:", os.path.basename(path))
#        yield decode_audio(path, sampling_rate=RATE)
#    while not FILES and input("\nPress Enter and start talking (or type q and Enter to stop): ").strip().lower() != "q":
#        import sounddevice
#        chunks = []
#        with sounddevice.InputStream(samplerate=RATE, channels=1, dtype="float32", callback=lambda data, *rest: chunks.append(data[:, 0].copy())):
#           input("Listening... press Enter when you finish.")
#       yield np.concatenate(chunks) if chunks else np.zeros(RATE, np.float32)
def recordings():

    import sounddevice as sd

    while not FILES:
        command = input("\nPress Enter to start recording or type q to quit: ").strip().lower()

        if command == "q":

            print("Stopping Live Captions...")

            break

        chunks = []

        def audio_callback(indata, frames, time_info, status):

            if status:

                print("Microphone status:", status)

            chunks.append(indata[:, 0].copy())

        print("Listening... Speak now.")

        print("Press Enter when you finish speaking.")

        try:

            with sd.InputStream(samplerate=RATE,channels=1,dtype="float32",callback=audio_callback):

                input()

            if chunks:

                audio = np.concatenate(chunks)

                print("Audio captured:", len(audio) / RATE, "seconds")

                print("Audio volume:", np.max(np.abs(audio)))

                yield audio

            else:

                print("No audio captured. Check your microphone.")

        except Exception as e:
            print("Microphone error:", e)
            break

def caption(audio):                                 # the AI part: sound in, caption lines out
    segments, info = whisper.transcribe(audio,language="en",beam_size=1)
    segments=list(segments)
    lines=["[%5.1f - %5.1f] %s" % (s.start, s.end, s.text) for s in segments]
    note = "Whisper heard %.1f seconds after VAD out of %.1f seconds of audio." % (info.duration_after_vad,info.duration)
    return segments, lines, note


# (given) E. Prints the captions under each other, then the number of segments and the note, and saves it all in captions.txt.
def show(segments, lines, note, seconds):           # print the captions and save them in captions.txt
    print("=" * 72)
    print("\n".join(lines) or "(no words heard: nothing to caption)")
    print("-" * 72)
    print("%d segment(s) | %s" % (len(segments), note) + ("" if TEST else " | written in %.1f s" % seconds))
    print("=" * 72)
    with open(CAPTIONS, "a", encoding="utf-8") as file:
        file.write(time.strftime("%H:%M:%S  ") + note + "\n" + "".join(line + "\n" for line in lines) + "\n")


# (given) F. For every recording: write the captions (your caption() function), then show and save them.
print("LIVE CAPTIONS: you talk, the computer writes. Every caption is also saved in captions.txt")
for audio in recordings():
    start = time.time()
    segments, lines, note = caption(audio)
    show(segments, lines, note, time.time() - start)
input("Press Enter to exit: ")
print("Bye! Your captions are in captions.txt")