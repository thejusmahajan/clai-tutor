import google.generativeai as genai
import os

# Use .get() for safer access to environment variables
genai.configure(api_key=os.environ.get("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-2.0-flash')

def get_lesson_plan():
    """Fetches a list of beginner Python topics."""
    prompt = "Generate a numbered list of 12 essential beginner topics for a command-line tutorial. Include core Python concepts first, then add introductory topics for NumPy and Pandas. For example: Variables, Lists, ... , NumPy Arrays, Pandas DataFrames. Just the list, no intro."
    response = model.generate_content(prompt)
    return response.text.strip().split('\n')

def get_lesson(topic):
    """Generates a lesson for a specific topic."""
    prompt = f"""
    Act as a friendly Python tutor.
    Provide a simple, clear explanation of the following topic for a complete beginner: {topic}.
    Use a simple code example. Keep it concise and under 150 words.
    """
    response = model.generate_content(prompt)
    return response.text

def get_challenge(topic):
    """Generates a coding challenge and its expected output."""
    prompt = f"""
    Create a very simple Python coding challenge for the topic: "{topic}".
    The challenge must be solvable by a beginner and require no user input.
    The output must be a string that can be checked for an exact match.

    **CRITICAL Instructions for Pandas/NumPy:**
    Your goal is to create a challenge where the output is simple and completely predictable.
    1.  **For Pandas Series:** The challenge MUST instruct the user to print the result using `.to_string(index=False)`. The EXPECTED_OUTPUT must exactly match this.
    2.  **For Pandas DataFrames:** The challenge MUST instruct the user to print the result using `.to_string(index=False)`. The EXPECTED_OUTPUT must exactly match this.
    3.  **Clarity is Key:** The challenge description MUST explicitly state the required print method. For example: "Create a DataFrame and print it as a string without the index using the .to_string(index=False) method."

    Format your response as a single block:
    CHALLENGE: [The text of the challenge, including the exact print instructions]
    EXPECTED_OUTPUT: [The exact string produced by the required print method]
    """
    response = model.generate_content(prompt)
    # Basic parsing
    try:
        parts = response.text.split("EXPECTED_OUTPUT:")
        challenge = parts[0].replace("CHALLENGE:", "").strip()
        expected_output = parts[1].strip()
        return challenge, expected_output
    except IndexError:
        return "Error generating challenge. Please try again.", ""


def get_feedback(challenge, user_code, error_or_output):
    """Generates personalized feedback for an incorrect solution."""
    prompt = f"""
    Act as an encouraging Python tutor. A student was given this challenge:
    '{challenge}'

    They wrote this code:
    ```python
    {user_code}
    ```

    It produced this result (which is incorrect):
    '{error_or_output}'

    Explain their mistake in a simple, friendly way. Do not give them the correct code.
    Instead, give them one small, guiding hint to help them find the solution themselves.
    Additionally, if you notice any parts of their code that could be improved with better coding practices (like variable naming or style), please add a friendly tip about it after the main hint.
    """
    response = model.generate_content(prompt)
    return response.text

def get_specific_hint(challenge, user_code, user_doubt):
    """Generates a specific hint based on a user's question."""
    prompt = f'''
    Act as an expert Python programming tutor. A student is working on the following challenge:
    ---
    Challenge: {challenge}
    ---
    
    This is their current code:
    ---
    {user_code}
    ---
    
    They are stuck and have asked a specific question: "{user_doubt}"

    Provide a direct, helpful hint that answers their question without giving away the final code. 
    If they ask for an example, provide a small, related code snippet that illustrates the concept they are struggling with, but which does not solve the main challenge directly.
    Keep the tone encouraging and helpful. Your response should be just the hint itself.
    '''
    response = model.generate_content(prompt)
    return response.text

def get_solution(challenge):
    """Generates a model solution for a given challenge."""
    prompt = f"""
    Act as an expert Python teacher. Provide a simple, correct, and well-commented Python solution 
    for the following programming challenge. The code should be easy for a beginner to understand.
    Only provide the Python code block, nothing else.

    Challenge: "{challenge}"
    """
    response = model.generate_content(prompt)
    # Clean up the response to get just the code
    clean_response = response.text.replace("```python", "").replace("```", "").strip()
    return clean_response

def get_detailed_feedback(challenge, user_code, error_or_output):
    """Generates a line-by-line explanation of the user's incorrect code."""
    prompt = f"""
    Act as an expert, friendly Python code reviewer. A student was given this challenge:
    ---
    Challenge: {challenge}
    ---

    They submitted this incorrect code:
    ---
    {user_code}
    ---

    It produced this result: '{error_or_output}'

    Your task is to provide a detailed, line-by-line explanation of the mistakes in their code.
    If a line is correct, briefly say so. If a line has an error, explain exactly what is wrong with it and why.
    Also, please include suggestions for good coding practices. For example, if a variable name could be clearer or if there's a more "Pythonic" way to write a line, mention it constructively.
    Be encouraging. Do not provide the fully corrected code. Your goal is to help them understand their specific errors so they can fix the code themselves.
    """
    response = model.generate_content(prompt)
    return response.text


