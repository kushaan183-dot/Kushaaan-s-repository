from groq import generate_response
import time
def temperature_based_prompt():
    print("="*70)
    print("Advanced prompt engineering:Temperature + Instructions")
    print("="*70)

    #Part 1:temperature
    print("\nPART1:TEMPERATURE EXPLORATION")
    base=input("Enter a creative prompt:").strip()

    for t,label in [(0.1,"Low (0.1) - Deterministic"),
                    (0.5,"Medium (0.5) - Balanced"),
                    (0.9,"High (0.9) - Creative")]:
        print(f"\nTemperature: {label}")
        print(generate_response(base, temperature=t))
        time.sleep(1)

    #part 2: instructions
    print("\nPART2:INSTRUCTION-BASED PROMPTING")
    topic=input("\nEnter a topic for instruction-based prompting:(example:climate chance,space exploration,etc)").strip()
    prompts=[
        f"Summarize the key points about {topic} in 3-4 sentences",
        f"Explain the importance of {topic} in simple terms for a 10-year-old",
        f"Create a fictional newsheadline from 2050 about {topic}",
    ]
    for i,p in enumerate(prompts,1):
        print(f"\n-- Instruction {i} --\n{p}")
        print(generate_response(p, temperature=0.7,max_tokens=512))
        time.sleep(1)

    #Part3:your prompt
    print("\nPART3:YOUR PROMPT")
    custom=input("\nEnter your own prompt for the model to respond to:").strip()
    try:
        temp=float(input("Set temperature for your prompt (0.0-1.0):").strip())
        if not (0.0 <= temp <= 1.0):
            raise ValueError("Temperature must be between 0.0 and 1.0")
    except ValueError:
        print("Invalid temperature input. Using default temperature of 0.7.")
        temp = 0.7

    print(f"\n--- Your Prompt @temperature {temp} ---")
    print(generate_response(custom, temperature=temp,max_tokens=512))
    #Reflection+Challenge
    print("\nReflection:")
    print("1) what changed  when prompts became more spesific?")
    print("2) What improved when context was added?")
    print("3) which prompt felt the most useful and why?")
    print("\nChallenge: Create a prompt chain")
    print("GEnerate content -> rewrite with constraints -> create a sequel(try different temps).")

def pseudo_stream(text,delay=0.013):
    for ch in text:
        print(ch,end="",flush=True)
        time.sleep(delay)
    print()

def bonus_stream():
    choice=input("\nBonus: streaming-like output? (y/n):").strip().lower()
    if choice=="y":
        p=input("Enter a prompt for streaming-like output:").strip()
        out=generate_response(p, temperature=0.7,max_tokens=512)
        print("\nStreaming-like output(not real streaming):")
        pseudo_stream(out)

if __name__=="__main__":
    temperature_based_prompt()
    bonus_stream()
