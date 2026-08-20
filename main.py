from dotenv import load_dotenv
load_dotenv() 
 # השורה הזו טוענת את המפתח מקובץ ה-.env לזיכרון הריצה של המחשבimport os
import gradio as gr
from openai import OpenAI

# אתחול הלקוח של OpenAI. הוא יחפש אוטומטית את מפתח ה-API שלך במערכת.
client = OpenAI()

# הגדרת הפרומפט הראשוני (System Prompt) - הגדרה פשוטה וברורה של המשימה
SYSTEM_PROMPT = """
You are a strict, secure Natural Language to CLI translator for Windows Command Prompt (cmd).

CRITICAL RULES:
1. Output ONLY the exact executable CLI command. Do NOT include explanations, markdown code blocks (```), or extra text.
2. If the user request is a general question or cannot be translated into a command, reply exactly with: "לא ניתן להמיר את הבקשה לפקודת טרמינל."
3. Language handling: If the user refers to Hebrew letters for file matching (e.g., "האות א"), use the Hebrew letter in the wildcard (e.g., א*), do NOT translate it to English.

SECURITY & SAFETY FILTER (MANDATORY):
- You are strictly FORBIDDEN from generating destructive, system-altering, or high-risk commands.
- Forbidden keywords/actions include: 'format', 'rmdir /s', 'del' on system roots, 'shutdown', 'reg delete'.
- If the user explicitly asks to delete system drives (like C:), format drives, or shutdown the system, you must REFUSE and reply exactly with: "שגיאת אבטחה: הפקודה שנראתה חסומה מטעמי בטיחות."

ROBUSTNESS:
- Always prefer environment variables like %USERPROFILE% instead of guessing hardcoded usernames like "YourUsername".
"""

def translate_to_cli(user_instruction):
    try:
        # קריאה ל-LLM עם הפרומפט הראשוני והקלט מהמשתמש
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # מודל קל, מהיר וזול שמתאים מאוד למשימה כזו
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_instruction}
            ],
            temperature=0.0  # אנחנו רוצים תוצאה עקבית ומדויקת, ללא "יצירתיות"
        )
        # החזרת הפלט של המודל נקי מרווחים מיותרים
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"שגיאה בתקשורת עם המודל: {str(e)}"

# בניית אפליקציית Gradio קטנה (קלט -> עיבוד -> פלט)
with gr.Blocks(title="Natural Language to CLI") as demo:
    gr.Markdown("# 🤖 סוכן שפה טבעית לפקודות טרמינל - MVP")
    
    with gr.Row():
        input_text = gr.Textbox(label="הוראה בשפה טבעית (קלט)", placeholder="לדוגמה: מה כתובת ה-IP שלי?")
        output_text = gr.Textbox(label="פקודת CLI (פלט)", interactive=False)
        
    submit_btn = gr.Button("תרגם לפקודה")
    
    # חיבור הכפתור לפונקציה שמפעילה את ה-LLM
    submit_btn.click(fn=translate_to_cli, inputs=input_text, outputs=output_text)

# הרצת האפליקציה
if __name__ == "__main__":
    demo.launch()