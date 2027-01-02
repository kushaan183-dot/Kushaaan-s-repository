from groq import generate_response

def reinforcemnt_learning_activity():
    print("\n=== Reinforcement Learning Activity ===\n")
    prompt=input("Enter your prompt for the reinforcement learning activity: ")
    if not prompt:
        print("Please enter a valid prompt.")
        return
    initial_response = generate_response(prompt,temperature=0.3,max_tokens=1024)
    print(f"\mAI's initial response:{initial_response}")

    try:
        rating=int(input("\nRate the AI's response on a scale of 1 to 5 (1 being poor, 5 being excellent): "))
        if rating < 1 or rating > 5:
            print("Please enter a valid rating between 1 and 5.")
            rating=3
    except ValueError:
        print("Invalid input. Defaulting rating to 3.")
        rating=3

    feedback=input("Provide feedback for the AI's response: ").strip()
    improvement_prompt=f"{initial_response} is improved based on the feedback: {feedback}."
    print(f"imporved response:{improvement_prompt}")

    print("\nReflection:")
    print("1. How did the model improve based on your feedback?")
    print("2. How does reinforcement learning help in improving AI responses over time?")

def role_based_prompt_activity():
    print("\n=== Role-Based Prompt Activity ===\n")
    category=input("Enter a category for the role-based prompt (e.g., 'Customer Support', 'Medical Advice', 'Educational Content'): ").strip()
    item=input("Enter a specific item or scenario within that category: ").strip()
    if not category or not item:
        print("Please enter valid category and item.")
        return

    teacher_prompt=f"You are a teacher. Provide an educational explanation about {item} in the context of {category}."
    expert_prompt=f"You are an expert in {category}. Provide a detailed analysis and insights about {item}."
    teacher_response=generate_response(teacher_prompt,temperature=0.3,max_tokens=1024)
    expert_response=generate_response(expert_prompt,temperature=0.3,max_tokens=1024)

    print(f"\nTeacher's response:\n{teacher_response}")
    print(f"\nExpert's response:\n{expert_response}")

    print("\nReflection:")
    print("1. How did the responses differ based on the roles assigned?")
    print("2. How can role-based prompts enhance the quality and relevance of AI-generated content")

def run_activity():
    print("\n--- AI learning Activity ---")
    print("Choose an activity:")
    print("1. Reinforcement Learning Activity")
    print("2. Role-Based Prompt Activity")
    choice=input("> ").strip()
    if choice=="1":
        reinforcemnt_learning_activity()
    elif choice=="2":
        role_based_prompt_activity()
    else:
        print("Invalid choice. Please select 1 or 2.")

if __name__=="__main__":
    run_activity()