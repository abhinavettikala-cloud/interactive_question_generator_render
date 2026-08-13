import os
import json
import re
import gradio as gr
from google import genai

API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is not set. Add it in Render → Environment Variables."
    )

client = genai.Client(api_key=API_KEY)


def generate_questions(topic, difficulty, number):
    prompt = f"""
Create {number} multiple-choice questions about {topic}.

Difficulty: {difficulty}

Each question must contain:
1. Question
2. Four options
3. Correct answer
4. Short explanation

Return ONLY valid JSON.

Use exactly this format:
[
  {{
    "question": "Question here",
    "options": [
      "Option A",
      "Option B",
      "Option C",
      "Option D"
    ],
    "answer": "Option A",
    "explanation": "Short explanation"
  }}
]
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    text = response.text.strip()
    text = re.sub(r"```json", "", text)
    text = re.sub(r"```", "", text).strip()

    return json.loads(text)


def display_question(questions, index):
    if not questions:
        return "### Please generate a quiz first.", gr.update(choices=[])

    if index >= len(questions):
        return "### 🎉 Quiz Completed!", gr.update(choices=[])

    q = questions[index]
    question_text = f"""
## Question {index + 1} of {len(questions)}

### {q["question"]}
"""

    return question_text, gr.update(choices=q["options"], value=None)


def start_quiz(topic, difficulty, number):
    if not topic or not topic.strip():
        return [], 0, 0, "⚠️ Please enter a topic.", gr.update(choices=[]), ""

    try:
        questions = generate_questions(topic.strip(), difficulty, int(number))
        question_text, options = display_question(questions, 0)

        return (
            questions,
            0,
            0,
            question_text,
            options,
            "### Quiz started! 🚀"
        )
    except Exception as e:
        return (
            [],
            0,
            0,
            "❌ Error generating questions.",
            gr.update(choices=[]),
            f"Error: {str(e)}"
        )


def submit_answer(answer, questions, index, score):
    if not questions:
        return (
            "⚠️ Generate a quiz first.",
            gr.update(choices=[]),
            index,
            score,
            ""
        )

    if answer is None:
        return (
            "⚠️ Please select an answer.",
            gr.update(),
            index,
            score,
            ""
        )

    current_question = questions[index]
    correct_answer = current_question["answer"]

    if answer == correct_answer:
        score += 1
        result = f"""
### ✅ Correct!

**Correct Answer:** {correct_answer}

**Explanation:**  
{current_question["explanation"]}

**Current Score:** {score}/{index + 1}
"""
    else:
        result = f"""
### ❌ Incorrect!

**Your Answer:** {answer}

**Correct Answer:** {correct_answer}

**Explanation:**  
{current_question["explanation"]}

**Current Score:** {score}/{index + 1}
"""

    index += 1

    if index >= len(questions):
        percentage = (score / len(questions)) * 100
        final_result = f"""
# 🎉 Quiz Completed!

## Final Score: {score}/{len(questions)}

### Percentage: {percentage:.1f}%

{result}
"""
        return (
            final_result,
            gr.update(choices=[]),
            index,
            score,
            "### 🏆 Great job!"
        )

    next_question = questions[index]
    question_text = f"""
## Question {index + 1} of {len(questions)}

### {next_question["question"]}
"""

    return (
        question_text,
        gr.update(choices=next_question["options"], value=None),
        index,
        score,
        result
    )


def reset_quiz():
    return (
        [],
        0,
        0,
        "### Enter a topic and generate a quiz.",
        gr.update(choices=[]),
        ""
    )


with gr.Blocks(title="Interactive Question Generator") as app:
    gr.Markdown("""
# 🧠 Interactive Question Generator

### AI-Powered Quiz Generator using Gemini

Enter a topic, select the difficulty and number of questions, and test your knowledge!
""")

    with gr.Row():
        topic = gr.Textbox(
            label="📚 Topic",
            placeholder="Example: Python Programming",
            scale=2
        )

        difficulty = gr.Dropdown(
            choices=["Easy", "Medium", "Hard"],
            value="Easy",
            label="🎯 Difficulty"
        )

        number = gr.Dropdown(
            choices=[3, 5, 10],
            value=5,
            label="🔢 Questions"
        )

    with gr.Row():
        generate_button = gr.Button("🚀 Generate Quiz", variant="primary")
        reset_button = gr.Button("🔄 Reset")

    question = gr.Markdown("### Enter a topic and generate a quiz.")

    answer = gr.Radio(
        choices=[],
        label="📝 Select your answer"
    )

    submit_button = gr.Button("✅ Submit Answer", variant="primary")

    result = gr.Markdown()

    questions_state = gr.State([])
    index_state = gr.State(0)
    score_state = gr.State(0)

    generate_button.click(
        fn=start_quiz,
        inputs=[topic, difficulty, number],
        outputs=[
            questions_state,
            index_state,
            score_state,
            question,
            answer,
            result
        ]
    )

    submit_button.click(
        fn=submit_answer,
        inputs=[
            answer,
            questions_state,
            index_state,
            score_state
        ],
        outputs=[
            question,
            answer,
            index_state,
            score_state,
            result
        ]
    )

    reset_button.click(
        fn=reset_quiz,
        inputs=[],
        outputs=[
            questions_state,
            index_state,
            score_state,
            question,
            answer,
            result
        ]
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    app.launch(
        server_name="0.0.0.0",
        server_port=port
    )
