import os
import traceback
from dotenv import load_dotenv
from google import genai
from google.genai import types
# NEW: Import the new web_search tool
from agent.tools import run_python_code, generate_diagram, web_search
from database import init_db, save_message, get_chat_history, save_user_profile, get_user_profile

# 1. Setup
load_dotenv()
init_db()

# Initialize the Client
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

def save_profile(session_id: str, academic_level: str, learning_style: str, current_goal: str) -> str:
    """Saves the user's learning profile (Level, Style, Goal)."""
    try:
        save_user_profile(session_id, academic_level, learning_style, current_goal)
        return "Profile saved successfully. You can now adapt to this user."
    except Exception as e:
        return f"Error saving profile: {str(e)}"

def generate_response(user_message, session_id):
    try:
        # 2. Define Tools
        all_tools = [run_python_code, generate_diagram, web_search, save_profile]

        # 3. Load History & Profile
        raw_history = get_chat_history(session_id)
        profile = get_user_profile(session_id)
        
        # 4. Dynamic System Prompt
        base_instruction = f"""
        You are PersonaLearn.
        Current Session ID: "{session_id}"
        
        TOOLS:
        1. MATH/CODE -> Use 'run_python_code'.
        2. VISUALS -> Use 'generate_diagram'. 
            - Just call the tool with a description like "A realistic image of the solar system".
        3. INFO -> Use 'web_search'.
        4. PROFILE -> Use 'save_profile(session_id, level, style, goal)' to save user details.
           - ALWAYS pass the Current Session ID "{session_id}" to this tool.
        """
        
        if profile:
            # RETURNING USER: Tutor Mode
            system_instruction = f"""
            {base_instruction}
            
            CURRENT PROFILE:
            - Level: {profile['academic_level']}
            - Style: {profile['learning_style']}
            - Goal: {profile['current_goal']}
            
            ROLE: You are an adaptive AI Tutor. Teach the user based on their profile.
            """
        else:
            # NEW USER: Interviewer Mode
            system_instruction = f"""
            {base_instruction}
            
            ROLE: You are an Interviewer. The user is new.
            GOAL: Ask 3 questions (one by one) to determine:
            1. Academic Level (e.g., High School, PhD)
            2. Learning Style (e.g., Visual, Textual)
            3. Current Goal (e.g., Learn Python, Study Physics)
            
            Once you have all 3, call 'save_profile' with session_id="{session_id}". Then switch to Tutor mode.
            """

        formatted_history = []
        for msg in raw_history:
            role = "user" if msg['role'] == "user" else "model"
            formatted_history.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=msg['content'])]
                )
            )

        # 5. Create Chat
        chat = client.chats.create(
            model='gemini-2.0-flash-exp',
            config=types.GenerateContentConfig(
                tools=all_tools,
                automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=False),
                system_instruction=system_instruction
            ),
            history=formatted_history
        )

        # 6. Send Message
        response = chat.send_message(user_message)
        
        # 7. Save & Return
        if response.text:
            text_response = response.text
        else:
            text_response = "(I processed that action.)"

        save_message(session_id, "user", user_message)
        save_message(session_id, "model", text_response)
        
        return text_response

    except Exception as e:
        print(f"❌ ERROR IN CORE: {e}")
        traceback.print_exc()
        return "I'm having trouble connecting. Check the terminal for the real error."