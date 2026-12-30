# Puppet Voice Studio: STARTER (Codingal AI Expert, Module 6 Lesson 5 assignment)
# Put this file in your Noise-Cancelling Mic folder, next to puppet_line.wav (the models folder is reused if it is there).
# Run: python puppet_voices.py  (microphone)  or  python puppet_voices.py --file puppet_line.wav  (add --test: no sound, no questions)
# Lines marked (given) are done for you. Your job is PART 1 to PART 3. Do them in order and run with --test after each.
# Stop: type q and press Enter (or press Ctrl+C). Errors appear in this terminal.
import os, subprocess, sys, urllib.request, zipfile

# (given) A. Installs and loads the packages (no Whisper today: only the cleaner).
PACKAGES = ["numpy", "sherpa-onnx", "soundfile", "sounddevice"]
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", *PACKAGES])

import numpy as np, sherpa_onnx, soundfile         # installed by the line above

# (given) B. Settings: the shared model pack, 16,000 numbers a second, 5 seconds of recording, --file and --test.
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_URL = {"dpdfnet": "https://codingal.s3.ap-south-1.amazonaws.com/media/blackops/lesson-plan-assets/M6_model_dpdfnet-a0f2.zip", "whisper-base-int8": "https://codingal.s3.ap-south-1.amazonaws.com/media/blackops/lesson-plan-assets/M6_model_whisper-base-int8-c7f5.zip"}       # the same shared model pack as Noise-Cancelling Mic
MODELS = os.environ.get("M6_MODELS", os.path.join(HERE, "models"))
RATE, SECONDS = 16000, 5                            # 16,000 numbers a second; the microphone records 5 seconds
FILE = sys.argv[sys.argv.index("--file") + 1] if "--file" in sys.argv else None
TEST = "--test" in sys.argv


# (given) C. Gets the DPDFNet2 model (downloads it the first time) and loads it with the 12 dB limit.
def model(name):                                    # the model's folder; the first run downloads and unzips it
    if not os.path.isdir(os.path.join(MODELS, name)):
        print("First run: downloading the %s model (only once)..." % name)
        zipfile.ZipFile(urllib.request.urlretrieve(MODEL_URL[name])[0]).extractall(MODELS)
    return os.path.join(MODELS, name)


denoiser = sherpa_onnx.OfflineSpeechDenoiserDpdfNetModelConfig(model=os.path.join(model("dpdfnet"), "dpdfnet2.onnx"), attenuation_limit_db=12.0)
cleaner = sherpa_onnx.OfflineSpeechDenoiser(sherpa_onnx.OfflineSpeechDenoiserConfig(
    model=sherpa_onnx.OfflineSpeechDenoiserModelConfig(dpdfnet=denoiser, num_threads=max(1, (os.cpu_count() or 2) // 2))))


def clean(voice):                                   # PART 1 (AI): DPDFNet2 removes the classroom noise, at most 12 dB
    # PART 1: Return the voice cleaned by the AI, exactly as you did in TODO 1 of Noise-Cancelling Mic.
    #   cleaner.run() needs the sound and RATE; the cleaned sound is in .samples; return it as a float32 numpy array.
    #   Check: with --test, "Noise turned down by" changes from 0.0 dB to 12.0 dB.
    cleaned = cleaner.run(voice, RATE)
    return np.asarray(cleaned.samples, dtype=np.float32)


def speed(voice, factor):                           # PART 2 (maths, not AI): play faster (factor > 1) or slower (factor < 1)
    # PART 2: Return the voice played factor times faster. This is maths, not AI.
    #   Make spots: the positions to read, from 0 up to len(voice) - 1, in steps of factor (np.arange does this).
    #   Then read the voice at those spots with np.interp, the same tool load() uses in class to change the sample rate.
    #   Its three inputs: the new positions (spots), the old positions (0, 1, 2 ... up to len(voice) - 1) and the old
    #   numbers (voice). Return the result as float32.
    #   Check: with --test, chipmunk lasts 3.9 s and giant 7.7 s (the clean line lasts 5.8 s).
    spots = np.arange(0, len(voice), factor)
    old_positions = np.arange(len(voice), dtype=np.float32)
    return np.interp(spots, old_positions, voice).astype(np.float32)


def robot(voice):                                   # PART 3 (maths, not AI): multiply by a 50 Hz wave, add a short echo
    wave = np.sin(2 * np.pi * 50 * np.arange(len(voice)) / RATE)   # (given) a 50 Hz wave: up and down 50 times a second
    # PART 3: Return a robot voice. This is maths, not AI. Three steps:
    #   buzzy: multiply voice by wave (numpy multiplies the two lists number by number), so the voice buzzes 50 times a second.
    #   echo: the same buzzy sound, starting 0.03 s later. Join int(0.03 * RATE) zeros (np.zeros) in front of buzzy with
    #   np.concatenate, then cut it back to the length of buzzy with [:len(buzzy)].
    #   Return buzzy plus half of echo, as float32 (.astype(np.float32)).
    #   Check: with --test, robot shows about 1714 wiggles a second instead of the same number as clean.
    buzzy = voice * wave
    echo = np.concatenate([np.zeros(int(0.03 * RATE), dtype=np.float32), buzzy])[:len(buzzy)]
    return (buzzy + 0.5 * echo).astype(np.float32)


# (given) D. Helpers: a comfortable volume, wiggles a second (higher = squeakier), and dB of noise removed.
def loud(voice):                                    # a comfortable volume: the loudest point at 0.9
    return (0.9 * voice / (np.abs(voice).max() or 1)).astype(np.float32)


def wiggles(voice):                                 # how often the wave crosses zero each second: higher sounds squeakier
    return int(np.sum(np.abs(np.diff(np.sign(voice))) > 0) / (len(voice) / RATE))


def turned_down(before, after):                     # how many dB quieter the first 0.25 s (only noise, before the voice) got
    quiet = int(0.25 * RATE)
    return 20 * np.log10(np.sqrt(np.mean(before[:quiet] ** 2)) / max(np.sqrt(np.mean(after[:quiet] ** 2)), 1e-9))


# (given) E. Makes every voice from the cleaned line (PART 1, then PART 2 and PART 3), prints them and saves the WAV files.
def make_voices(original):                          # every puppet voice, made from the AI-cleaned line, saved as WAV files
    voices = {"original": original, "clean": clean(original)}
    voices.update(robot=robot(voices["clean"]), chipmunk=speed(voices["clean"], 1.5), giant=speed(voices["clean"], 0.75))
    print("Noise turned down by %.1f dB (AI: DPDFNet2)" % turned_down(original, voices["clean"]))
    for name, voice in voices.items():
        print("%-9s: %.1f s, %5d wiggles a second  %s" % (name, len(voice) / RATE, wiggles(voice), "(AI)" if name == "clean" else "" if name == "original" else "(maths, not AI)"))
        if name != "original":
            soundfile.write(os.path.join(HERE, "puppet_%s.wav" % name), loud(voice), RATE)
    return voices


# (given) F. Reads --file (or records with r), then lets you play each voice.
if FILE:
    sound, rate = soundfile.read(FILE, dtype="float32", always_2d=True)
    voices = make_voices(np.interp(np.arange(0, len(sound), rate / RATE), np.arange(len(sound)), sound.mean(1)).astype(np.float32))
    if TEST:
        sys.exit()
import sounddevice
voices = voices if FILE else {}
while True:
    key = input("\n[r] record  [o] original  [c] AI clean  [1] robot  [2] chipmunk  [3] giant  [q] quit > ").strip().lower()
    if key == "q":
        break
    if key == "r":
        print("Recording for %d seconds... say your puppet line!" % SECONDS)
        recording = sounddevice.rec(SECONDS * RATE, samplerate=RATE, channels=1, dtype="float32")
        sounddevice.wait()                          # wait until the 5 seconds are recorded
        voices = make_voices(recording[:, 0])
        continue
    pick = {"o": "original", "c": "clean", "1": "robot", "2": "chipmunk", "3": "giant"}.get(key)
    if pick in voices:
        sounddevice.play(loud(voices[pick]), RATE)
        sounddevice.wait()
    elif pick:
        print("Press r to record first.")
print("Bye! Your puppet voices are saved next to this program.")
