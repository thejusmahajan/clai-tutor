import os
import subprocess
import time
import tempfile
from . import gemini_client
from . import code_runner

# A simple cache to store fetched content and reduce API calls.
TUTORIAL_CACHE = {}
# Max length of code output/error to send to the API to prevent token exhaustion.
MAX_OUTPUT_LENGTH = 1000

def main():
    print("Welcome to the Command Line AI Python Tutor! 🐍")

    # Fetch the lesson plan (and cache it)
    print("Fetching lesson plan...")
    if "lesson_plan" in TUTORIAL_CACHE:
        topics = TUTORIAL_CACHE["lesson_plan"]
    else:
        topics = gemini_client.get_lesson_plan()
        TUTORIAL_CACHE["lesson_plan"] = topics


    while True:
        print("\n--- MAIN MENU ---")
        for i, topic in enumerate(topics):
            topic_text = topic.split('. ', 1)[-1]
            print(f"{i+1}. {topic_text}")
        print("Type 'q' to quit.")

        choice = input("> ")
        if choice.lower() == 'q':
            break

        try:
            topic_index = int(choice) - 1
            if 0 <= topic_index < len(topics):
                chosen_topic = topics[topic_index].split('. ', 1)[-1]
                run_lesson(chosen_topic)
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter a number.")

def run_lesson(topic):
    if topic in TUTORIAL_CACHE:
        print("\n(Loading lesson from cache...)")
        lesson_text, challenge, expected_output = TUTORIAL_CACHE[topic]
    else:
        print(f"\n--- Lesson: {topic} ---")
        lesson_text = gemini_client.get_lesson(topic)
        print(f"\n--- Challenge: {topic} ---")
        challenge, expected_output = gemini_client.get_challenge(topic)
        TUTORIAL_CACHE[topic] = (lesson_text, challenge, expected_output)

    print(lesson_text)
    print(challenge)

    user_code = None
    last_result = ""
    while True:
        attempted_code = get_user_code(challenge, user_code)

        if attempted_code is None:
            break

        user_code = attempted_code

        # --- NEW LOGIC FOR HANDLING SPECIAL COMMANDS ---
        # User wants the solution
        if "# solution" in user_code.lower():
            print("\n💡 You've asked for the solution. Here is one possible answer:")
            solution = gemini_client.get_solution(challenge)
            print("\n--- Model Solution ---")
            print(solution)
            print("----------------------")
            input("\nPress Enter to return to the main menu...")
            break # Exit the lesson

        # User wants a detailed explanation of their last mistake
        elif "# explain" in user_code.lower():
            if not last_result:
                print("\n[!] You need to make an incorrect attempt first before asking for an explanation.")
                input("\nPress Enter to continue...")
                continue
            
            print("\n🔬 You've asked for a detailed analysis of your code. Let's break it down...")
            time.sleep(1)
            explanation = gemini_client.get_detailed_feedback(challenge, user_code, last_result)
            print("\n--- Detailed Feedback ---")
            print(explanation)
            input("\nPress Enter to try again with this new insight...")
            continue

        # User has a specific question
        elif "# doubt" in user_code.lower():
            try:
                doubt_line = [line for line in user_code.split('\n') if "# doubt" in line.lower()][0]
                user_doubt = doubt_line.split('-', 1)[1].strip()

                if user_doubt:
                    print("\n🔍 You've asked for a specific hint. Let's see...")
                    time.sleep(1)
                    hint = gemini_client.get_specific_hint(challenge, user_code, user_doubt)
                    print("\n--- AI Tutor Hint ---")
                    print(hint)
                    input("\nPress Enter to try again with this new hint...")
                else:
                    print("\n[!] Please write your question after '# doubt -'.")
                    input("\nPress Enter to continue...")
                continue
            except (IndexError, AttributeError):
                print("\n[!] Please use the format: # doubt - your question here")
                input("\nPress Enter to continue...")
                continue

        output, error, ret_code = code_runner.run_code(user_code)

        if ret_code == 0 and output == expected_output:
            print(f"\n✅ Correct! Great job. The output was '{output}'.")
            time.sleep(2)
            break
        else:
            result = error if ret_code != 0 else output
            
            # Truncate very long output to avoid sending excessive data to the API.
            if len(result) > MAX_OUTPUT_LENGTH:
                result = result[:MAX_OUTPUT_LENGTH] + "\n\n[... Output truncated due to length ...]"

            last_result = result # Save the result for the '# explain' feature
            print(f"\n❌ Not quite. Let's see...")
            time.sleep(1)
            feedback = gemini_client.get_feedback(challenge, user_code, result)
            print("\n--- AI Tutor Feedback ---")
            print(feedback)
            print("\nStuck? Edit your code and add one of these comments:")
            print("  # explain      - for a line-by-line breakdown of your last attempt.")
            print("  # solution     - to see a correct answer.")
            input("\nPress Enter to try again...")

def get_user_code(challenge_text, previous_code=None):
    """Gets code from the user, allowing for Vim integration and re-editing."""
    print("\nEnter your code below. Type 'vim' to use the editor or 'skip' to return.")
    user_input = input(">>> ")
    if user_input.lower() == 'vim':
        with tempfile.NamedTemporaryFile(mode='w+', suffix='.py', delete=False) as tmp:
            filepath = tmp.name
            if previous_code:
                tmp.write(previous_code)
            else:
                comment_header = f'"""\nChallenge: {challenge_text}\n\nWrite your code below this line.\n"""\n\n'
                tmp.write(comment_header)
            tmp.flush()
        subprocess.run(['vim', filepath])
        with open(filepath, 'r') as f:
            code = f.read()
        os.remove(filepath)
        return code
    elif user_input.lower() == 'skip':
        return None
    else:
        return user_input

if __name__ == "__main__":
    main()


