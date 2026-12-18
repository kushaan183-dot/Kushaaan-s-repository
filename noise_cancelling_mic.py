import os, re, subprocess, sys, urllib.request, zipfile
PACKAGES = ["numpy", "sherpa-onnx", "faster-whisper", "soundfile", "sounddevice"]
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check", *PACKAGES])
import numpy as np, sherpa_onnx, soundfile         # installed by the line above
from faster_whisper import WhisperModel
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_URL = {"dpdfnet": "https://codingal.s3.ap-south-1.amazonaws.com/media/blackops/lesson-plan-assets/M6_model_dpdfnet-a0f2.zip", "whisper-base-int8": "https://codingal.s3.ap-south-1.amazonaws.com/media/blackops/lesson-plan-assets/M6_model_whisper-base-int8-c7f5.zip"}       # Codingal's shared Module 6 model packs (downloaded once, then offline)
MODELS = os.environ.get("M6_MODELS", os.path.join(HERE, "models"))
RATE, SECONDS = 16000, 6                            # 16,000 numbers a second; the microphone records 6 seconds
LIMIT_DB = 12.0                                     # remove at most 12 dB of noise (0 means no limit: full strength)
SENTENCE = "My favourite planet is Saturn because of its beautiful rings."
CLIPS = {"rain.wav": SENTENCE, "hiss.wav": SENTENCE, "chatter.wav": "Can you help me draw a happy robot on the screen?"}
FILE = sys.argv[sys.argv.index("--file") + 1] if "--file" in sys.argv else None
TEST = "--test" in sys.argv                         # --test: print only (no playing, no questions)
THREADS = max(1, (os.cpu_count() or 2) // 2)        # the AI uses half the cores

def model(name):                                    # the model's folder; the first run downloads and unzips it
    if not os.path.isdir(os.path.join(MODELS, name)):
        print("First run: downloading the %s model (only once)..." % name)
        zipfile.ZipFile(urllib.request.urlretrieve(MODEL_URL[name])[0]).extractall(MODELS)
    return os.path.join(MODELS, name)

denoiser = sherpa_onnx.OfflineSpeechDenoiserDpdfNetModelConfig(model=os.path.join(model("dpdfnet"), "dpdfnet2.onnx"), attenuation_limit_db=LIMIT_DB)
cleaner = sherpa_onnx.OfflineSpeechDenoiser(sherpa_onnx.OfflineSpeechDenoiserConfig(
    model=sherpa_onnx.OfflineSpeechDenoiserModelConfig(dpdfnet=denoiser, num_threads=THREADS)))   # DPDFNet2: the noise remover
ears = WhisperModel(model("whisper-base-int8"), device="cpu", compute_type="int8", cpu_threads=THREADS)   # Whisper: the judge

def clean(noisy):                                   # the AI part: noisy sound in, cleaner sound out
    return np.array(cleaner.run(noisy,RATE).samples,dtype=np.float32)

def listen(voice):                                  # Whisper writes down what it hears
    parts,info=ears.transcribe(voice,language="en",beam_size=1,condition_on_previous_text=False)
    return "".join(part.text.strip() for part in parts)

def words(text):                                    # lower case, no punctuation, and UK = US spelling
    return re.sub(r"[^a-z' ]", " ", text.lower().replace("favourite", "favorite")).split()

def word_errors(heard, target):                     # fewest wrong, extra and missing words (edit distance on words)
    row = list(range(len(words(target)) + 1))
    for i, word in enumerate(words(heard), 1):
        prev, row[0] = row[0], i
        for j, goal in enumerate(words(target), 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (word != goal))
    return row[-1]

def wer(heard, target):                             # word error rate, in %: lower is better
    return round(100*word_errors(heard,target)/len(words(target)))

def turned_down(noisy, cleaned):                    # how many dB quieter the first 0.25 s (only noise, before the voice) got
    quiet = int(0.25 * RATE)
    return 20 * np.log10(np.sqrt(np.mean(noisy[:quiet] ** 2)) / max(np.sqrt(np.mean(cleaned[:quiet] ** 2)), 1e-9))


def load(path):                                     # a recording, as mono sound at 16,000 numbers a second
    voice, rate = soundfile.read(path, dtype="float32", always_2d=True)
    return np.interp(np.arange(0, len(voice), rate / RATE), np.arange(len(voice)), voice.mean(1)).astype(np.float32)

if FILE:
    noisy, SENTENCE = load(FILE), CLIPS.get(os.path.basename(FILE), SENTENCE)
else:
    import sounddevice
    print("NOISE-CANCELLING MIC\nTurn on a fan or play rain sounds, then read this sentence out loud:\n\n   %s\n" % SENTENCE)
    input("Press Enter, wait one second, then read (%d seconds)..." % SECONDS)
    noisy = sounddevice.rec(SECONDS * RATE, samplerate=RATE, channels=1, dtype="float32")[:, 0]
    sounddevice.wait()
cleaned = clean(noisy)
heard_before, heard_after = listen(noisy), listen(cleaned)
before, after = wer(heard_before, SENTENCE), wer(heard_after, SENTENCE)
print("Target sentence : %s" % SENTENCE)
print("Noise turned down by %.1f dB (the quiet start, before the voice)" % turned_down(noisy, cleaned))
print("Before cleaning : %s  -> %d%% word errors" % (heard_before, before))
print("After cleaning  : %s  -> %d%% word errors" % (heard_after, after))
if after < before:
    print("The AI helped! Whisper made fewer mistakes after cleaning.")
elif after == before:
    print("Same score. Try louder, steady noise: a fan, rain or hiss.")
else:   
    print("Cleaning made it worse: the AI cleaned too hard, or the noise is other people talking.")
soundfile.write(os.path.join(HERE, "before.wav"), noisy, RATE)
soundfile.write(os.path.join(HERE, "after.wav"), cleaned, RATE)
if not TEST:
    import sounddevice
    for label, sound in (("BEFORE (noisy)", noisy), ("AFTER (AI cleaned)", cleaned)):
        input("Press Enter to hear %s..." % label)
        sounddevice.play(sound, RATE)
        sounddevice.wait()
