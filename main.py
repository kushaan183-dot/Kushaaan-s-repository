from groq import generate_response

def run_activity():
    print("Zero-Shot, One-Shot & Few-Shot Learning activity")

    catagory=input("Enter a catagory (e.g.:animal,food,city):")
    item=input(f"enter a specific {catagory} to classify:").strip()

    if not catagory or not item:
        print("Please fill both fields to run the activity")
        return

    #Zero shot example:
    zero_shot=f"is {item} a {catagory} answer yes or no"
    print("\n--- Zero shot learning ---")
    print(f"Response: {generate_response(zero_shot,temperature=0.3,max_tokens=1024)}")

    #one-shot examplr:
    one_shot=f"""Example:
                catagory:fruit
                item:apple
                Answer:Yes,apple is a fruit
                
                Now you try:
                Catagory:{catagory}
                Item:{item}
                Answer:"""
    print("\n--- One-Shot learning ---")
    print(f"responce:{generate_response(one_shot,temperature=0.3,max_tokens=1024)}")

    #few shot example:
    few_shot=f"""Example1:
                Catagory:fruit
                Item:apple
                Answer:Yes,apple is a fruit
                
                Now you try:
                Catagory:{catagory}
                Item:{item}
                Answer:"""
    print("\n--- Few shot learning ---")
    print(f"responce: {generate_response(few_shot,temperature=0.3,max_tokens=1024)}")
    #Creative task:
    creative_task=f"""Write one sentence story about the given word
    Example1:word-Moon
    Story:THe moon lit up the night sky as a little astronaut begain exiting space adventure.
    
    Word{item}
    Story:"""
    print("\n--- Creative few shotexample ---")
    print(f"Responce:{generate_response(creative_task,temperature=0.7,max_tokens=1024)}")

    #reflection questions:
    print("\n--- Reflection questions ---")
    print("1.How did the responces differ between zero shot,one shot and few shot?")
    print("2.Which approach gave the most useful answer?")
    print("3.How did examples influence the model's output?")

if __name__=="__main__":
    run_activity()