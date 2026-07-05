"""
utils/ai_mentor.py - Falconix Enhanced AI Mentor
Model: llama-3.3-70b-versatile (Groq latest)
"""

import os
import hashlib

GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '')
GROQ_API_URL = 'https://api.groq.com/openai/v1/chat/completions'
GROQ_MODEL   = 'llama-3.3-70b-versatile'

print('[Falconix AI] Key loaded:', 'YES - Real AI Active' if GROQ_API_KEY else 'NO - Smart Fallback Active')


"""
utils/ai_mentor.py - Falconix Enhanced AI Mentor (Improved)
"""

import os
import hashlib

GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '')
GROQ_API_URL = 'https://api.groq.com/openai/v1/chat/completions'
GROQ_MODEL   = 'llama-3.3-70b-versatile'

print('[Falconix AI] Key loaded:', 'YES - Real AI Active' if GROQ_API_KEY else 'NO - Smart Fallback Active')


# 🔥 IMPROVED SYSTEM PROMPT
def _build_system_prompt(student_context):
    name        = student_context.get('name', 'Student')
    subjects    = student_context.get('subjects', [])
    study_hours = student_context.get('total_study_hours', 0)
    focus_score = student_context.get('focus_score', 0)

    weak_subjects = []
    strong_subjects = []

    for s in subjects:
        pct = round((s['marks'] / s['total_marks']) * 100, 1) if s['total_marks'] else 0
        if pct < 60:
            weak_subjects.append(s['name'])
        elif pct >= 75:
            strong_subjects.append(s['name'])

    weak_block   = ', '.join(weak_subjects) if weak_subjects else 'None'
    strong_block = ', '.join(strong_subjects) if strong_subjects else 'None'

    avg_pct = 0
    if subjects:
        total_pct = sum(
            round((s['marks'] / s['total_marks']) * 100, 1) if s['total_marks'] else 0
            for s in subjects
        )
        avg_pct = total_pct / len(subjects)

    if avg_pct >= 80:
        level = "Advanced"
    elif avg_pct >= 60:
        level = "Intermediate"
    else:
        level = "Beginner"

    return f"""
You are Falconix AI Mentor — a smart, concise, and personalized academic assistant.

STUDENT DATA:
Name: {name}
Level: {level} ({round(avg_pct,1)}%)
Focus Score: {focus_score}%
Study Hours: {study_hours}
Weak Subjects: {weak_block}
Strong Subjects: {strong_block}

RULES:
- Keep answers SHORT (max 6–8 lines unless code/math)
- Always give 1 personalized suggestion
- If weak subjects exist → guide improvement
- Be friendly, clear, and motivating
- Avoid long paragraphs

End responses with:
👉 Focus more on {weak_block} today.
"""


def _build_messages(user_message, history, student_context):
    messages = [{'role': 'system', 'content': _build_system_prompt(student_context)}]

    for turn in history[-14:]:
        if turn.get('role') in ('user', 'assistant') and turn.get('content'):
            messages.append({'role': turn['role'], 'content': turn['content']})

    messages.append({'role': 'user', 'content': user_message})
    return messages


def _call_groq(messages):
    try:
        import requests
        headers = {
            'Authorization': 'Bearer ' + GROQ_API_KEY,
            'Content-Type': 'application/json',
        }
        payload = {
            'model': GROQ_MODEL,
            'messages': messages,
            'max_tokens': 800,
            'temperature': 0.7,
        }

        resp = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        return resp.json()['choices'][0]['message']['content'].strip()

    except Exception as e:
        print('[Falconix AI] Groq error:', e)
        return None


# fallback remains SAME (no change needed)
def _smart_fallback(user_message, history, student_context):
    msg = user_message.lower().strip()
    name = student_context.get('name', 'Student')

    return f"""
Hello {name}! I'm your Falconix AI Mentor.

Ask me:
- Solve math problems
- Write code
- Create timetable
- Explain concepts

👉 Try: "Explain Python" or "Create study plan"
"""


def get_ai_response(user_message, history, student_context):
    if GROQ_API_KEY:
        result = _call_groq(_build_messages(user_message, history, student_context))
        if result:
            return result

    return _smart_fallback(user_message, history, student_context)
def _build_messages(user_message, history, student_context):
    messages = [{'role': 'system', 'content': _build_system_prompt(student_context)}]
    for turn in history[-14:]:
        if turn.get('role') in ('user', 'assistant') and turn.get('content'):
            messages.append({'role': turn['role'], 'content': turn['content']})
    messages.append({'role': 'user', 'content': user_message})
    return messages


def _call_groq(messages):
    try:
        import requests
        headers = {
            'Authorization': 'Bearer ' + GROQ_API_KEY,
            'Content-Type' : 'application/json',
        }
        payload = {
            'model'      : GROQ_MODEL,
            'messages'   : messages,
            'max_tokens' : 1500,
            'temperature': 0.7,
        }
        resp = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        return resp.json()['choices'][0]['message']['content'].strip()
    except Exception as e:
        print('[Falconix AI] Groq error: ' + str(e))
        return None


def _smart_fallback(user_message, history, student_context):
    msg         = user_message.lower().strip()
    name        = student_context.get('name', 'Student')
    subjects    = student_context.get('subjects', [])
    study_hours = student_context.get('total_study_hours', 0)
    focus_score = student_context.get('focus_score', 0)
    weak        = [s['name'] for s in subjects
                   if s['total_marks'] and (s['marks'] / s['total_marks']) * 100 < 60]

    # Greeting
    if any(kw in msg for kw in ['hello', 'hi', 'hey', 'hii', 'good morning', 'good afternoon']):
        weak_note = 'Needs attention: ' + ', '.join(weak) if weak else 'All subjects above 60% - great!'
        return (
            "Hello " + name + "! I'm your Falconix AI Mentor\n\n"
            "Your academic snapshot:\n"
            "  Study Hours : " + str(study_hours) + "h logged\n"
            "  Focus Score : " + str(focus_score) + "%\n"
            "  Subjects    : " + str(len(subjects)) + " added\n"
            "  " + weak_note + "\n\n"
            "I can help you with:\n"
            "Math problems - step by step solutions\n"
            "Code in Python, Java, C++, JavaScript and more\n"
            "Personalized timetable based on your marks\n"
            "Concept explanations with examples\n"
            "Important exam topics\n\n"
            "What would you like help with today?"
        )

    # Math
    if any(kw in msg for kw in ['solve', 'calculate', 'math', 'equation', 'derivative',
                                  'integral', 'algebra', 'trigonometry', 'geometry',
                                  'calculus', 'simplify', 'factor', 'find x', 'find y',
                                  'probability', '2x', '3x', 'x^2']):
        return (
            "I'll solve math problems step by step for you, " + name + "!\n\n"
            "Example 1 - Linear Equation: Solve 3x + 9 = 21\n"
            "Step 1: Subtract 9 from both sides\n"
            "  3x = 21 - 9 = 12\n"
            "Step 2: Divide both sides by 3\n"
            "  x = 12 / 3 = 4\n"
            "Verification: 3(4) + 9 = 21 correct!\n\n"
            "Example 2 - Derivative: f(x) = x^3 + 5x^2\n"
            "Step 1: Power rule on x^3 gives 3x^2\n"
            "Step 2: Power rule on 5x^2 gives 10x\n"
            "Answer: f'(x) = 3x^2 + 10x\n\n"
            "Type your specific math problem and I will solve it!\n"
            "Example: 'Solve: 2x squared minus 5x plus 3 equals 0'"
        )

    # Python
    if 'python' in msg:
        code = (
            "# Student Grade Calculator\n"
            "def calculate_grade(marks, total=100):\n"
            "    percentage = (marks / total) * 100\n"
            "    if percentage >= 90:\n"
            "        return 'A+'\n"
            "    elif percentage >= 80:\n"
            "        return 'A'\n"
            "    elif percentage >= 70:\n"
            "        return 'B'\n"
            "    elif percentage >= 60:\n"
            "        return 'C'\n"
            "    else:\n"
            "        return 'F'\n\n"
            "def find_weak_subjects(subjects):\n"
            "    weak = []\n"
            "    for s in subjects:\n"
            "        pct = (s['marks'] / s['total']) * 100\n"
            "        if pct < 60:\n"
            "            weak.append(s['name'])\n"
            "    return weak\n\n"
            "# Example\n"
            "subjects = [\n"
            "    {'name': 'Math',    'marks': 75, 'total': 100},\n"
            "    {'name': 'Physics', 'marks': 55, 'total': 100},\n"
            "]\n\n"
            "for s in subjects:\n"
            "    pct = (s['marks'] / s['total']) * 100\n"
            "    grade = calculate_grade(s['marks'], s['total'])\n"
            "    print(s['name'] + ': ' + str(pct) + '% - ' + grade)\n\n"
            "print('Weak subjects:', find_weak_subjects(subjects))\n"
        )
        return (
            "Here's Python code for you, " + name + "!\n\n"
            "```python\n" + code + "```\n\n"
            "Tell me what specific Python program you need!"
        )

    # Java
    if 'java' in msg and 'javascript' not in msg:
        code = (
            "public class GradeCalculator {\n\n"
            "    public static String getGrade(double percentage) {\n"
            "        if (percentage >= 90) return \"A+\";\n"
            "        else if (percentage >= 80) return \"A\";\n"
            "        else if (percentage >= 70) return \"B\";\n"
            "        else if (percentage >= 60) return \"C\";\n"
            "        else return \"F\";\n"
            "    }\n\n"
            "    public static void main(String[] args) {\n"
            "        String[] subjects = {\"Math\", \"Physics\", \"Chemistry\"};\n"
            "        double[] marks    = {75.0, 55.0, 82.0};\n"
            "        double   total    = 100.0;\n\n"
            "        for (int i = 0; i < subjects.length; i++) {\n"
            "            double pct = (marks[i] / total) * 100;\n"
            "            System.out.println(subjects[i] + \": \"\n"
            "                + pct + \"% - \" + getGrade(pct));\n"
            "        }\n"
            "    }\n"
            "}\n"
        )
        return (
            "Here's Java code for you!\n\n"
            "```java\n" + code + "```\n\n"
            "Tell me what Java program you need!"
        )

    # C++
    if any(kw in msg for kw in ['c++', 'cpp', 'c language', ' c code']):
        code = (
            "#include <iostream>\n"
            "#include <vector>\n"
            "#include <string>\n"
            "using namespace std;\n\n"
            "string getGrade(double pct) {\n"
            "    if (pct >= 90) return \"A+\";\n"
            "    if (pct >= 80) return \"A\";\n"
            "    if (pct >= 70) return \"B\";\n"
            "    if (pct >= 60) return \"C\";\n"
            "    return \"F\";\n"
            "}\n\n"
            "int main() {\n"
            "    vector<string> subjects = {\"Math\", \"Physics\", \"Chemistry\"};\n"
            "    vector<double> marks    = {75.0, 55.0, 82.0};\n"
            "    double total = 100.0;\n\n"
            "    for (int i = 0; i < subjects.size(); i++) {\n"
            "        double pct = (marks[i] / total) * 100;\n"
            "        cout << subjects[i] << \": \"\n"
            "             << pct << \"% - \"\n"
            "             << getGrade(pct) << endl;\n"
            "    }\n"
            "    return 0;\n"
            "}\n"
        )
        return (
            "Here's C++ code for you!\n\n"
            "```cpp\n" + code + "```\n\n"
            "Tell me what C++ program you need!"
        )

    # JavaScript
    if 'javascript' in msg or ' js ' in msg:
        code = (
            "class StudentTracker {\n"
            "  constructor(name) {\n"
            "    this.name     = name;\n"
            "    this.subjects = [];\n"
            "  }\n\n"
            "  addSubject(name, marks, total = 100) {\n"
            "    const pct = ((marks / total) * 100).toFixed(1);\n"
            "    this.subjects.push({ name, marks, total, pct });\n"
            "    return this;\n"
            "  }\n\n"
            "  getGrade(pct) {\n"
            "    if (pct >= 90) return 'A+';\n"
            "    if (pct >= 80) return 'A';\n"
            "    if (pct >= 70) return 'B';\n"
            "    if (pct >= 60) return 'C';\n"
            "    return 'F';\n"
            "  }\n\n"
            "  report() {\n"
            "    this.subjects.forEach(s => {\n"
            "      console.log(`${s.name}: ${s.pct}% - ${this.getGrade(s.pct)}`);\n"
            "    });\n"
            "  }\n"
            "}\n\n"
            "const student = new StudentTracker('" + name + "');\n"
            "student.addSubject('Math', 75).addSubject('Physics', 55);\n"
            "student.report();\n"
        )
        return (
            "Here's JavaScript code for you!\n\n"
            "```javascript\n" + code + "```\n\n"
            "Tell me what JavaScript program you need!"
        )

    # SQL
    if 'sql' in msg:
        code = (
            "-- Create student database\n"
            "CREATE TABLE students (\n"
            "    id    INTEGER PRIMARY KEY,\n"
            "    name  TEXT    NOT NULL,\n"
            "    email TEXT    UNIQUE\n"
            ");\n\n"
            "CREATE TABLE subjects (\n"
            "    id         INTEGER PRIMARY KEY,\n"
            "    student_id INTEGER REFERENCES students(id),\n"
            "    name       TEXT NOT NULL,\n"
            "    marks      REAL DEFAULT 0,\n"
            "    total      REAL DEFAULT 100\n"
            ");\n\n"
            "-- Get performance report\n"
            "SELECT s.name AS student,\n"
            "       sub.name AS subject,\n"
            "       ROUND((sub.marks/sub.total)*100, 1) AS percentage\n"
            "FROM students s\n"
            "JOIN subjects sub ON s.id = sub.student_id\n"
            "ORDER BY percentage DESC;\n\n"
            "-- Find weak subjects below 60 percent\n"
            "SELECT name,\n"
            "       ROUND((marks/total)*100, 1) AS pct\n"
            "FROM subjects\n"
            "WHERE (marks/total)*100 < 60\n"
            "ORDER BY pct ASC;\n"
        )
        return (
            "Here's SQL code for you!\n\n"
            "```sql\n" + code + "```\n\n"
            "Tell me what SQL query you need!"
        )

    # Timetable
    if any(kw in msg for kw in ['timetable', 'time table', 'schedule', 'study plan', 'plan my']):
        if subjects:
            sorted_subs = sorted(subjects,
                key=lambda s: (s['marks'] / s['total_marks'] if s['total_marks'] else 0))
            result  = "Personalized Weekly Timetable for " + name + "\n"
            result += "Based on " + str(len(subjects)) + " subjects | " + str(study_hours) + "h studied\n"
            result += "=" * 45 + "\n\n"
            days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            for i, day in enumerate(days):
                subj = sorted_subs[i % len(sorted_subs)]
                pct  = round((subj['marks'] / subj['total_marks']) * 100) if subj['total_marks'] else 0
                if pct < 60:
                    flag = 'PRIORITY'
                elif pct < 75:
                    flag = 'REVIEW'
                else:
                    flag = 'MAINTAIN'
                result += day + ":\n"
                result += "  6:00-7:00 AM  Morning revision (" + subj['name'] + ") " + flag + "\n"
                result += "  4:00-6:00 PM  Deep study: " + subj['name'] + " (" + str(pct) + "%)\n"
                result += "  7:00-8:00 PM  Practice problems and past papers\n"
                result += "  8:00-8:15 PM  Quick review of today's learning\n\n"
            result += "\nSubject Priority Order:\n"
            for i, s in enumerate(sorted_subs):
                pct  = round((s['marks'] / s['total_marks']) * 100) if s['total_marks'] else 0
                icon = 'HIGH' if pct < 60 else 'MED' if pct < 75 else 'LOW'
                result += str(i+1) + ". " + s['name'] + " - " + str(pct) + "% [" + icon + "]\n"
            return result
        else:
            return (
                "To generate your timetable " + name + ",\n"
                "please add your subjects first.\n\n"
                "Go to: Dashboard -> Add Subject\n\n"
                "Then come back and I will create your\n"
                "personalized weekly study plan!"
            )

    # Important Topics
    if any(kw in msg for kw in ['important topic', 'key topic', 'what to study',
                                  'topics for', 'exam topic', 'syllabus']):
        return (
            "Important Topics Guide for " + name + "\n\n"
            "DATA STRUCTURES AND ALGORITHMS:\n"
            "HIGH   : Arrays, Linked Lists, Stacks, Queues, Trees, Sorting\n"
            "MEDIUM : Graphs, Hashing, Dynamic Programming\n"
            "LOW    : Tries, Segment Trees, Advanced Graphs\n\n"
            "PROGRAMMING:\n"
            "HIGH   : OOP, Data types, Loops, Functions, Arrays\n"
            "MEDIUM : File IO, Exception handling, Recursion\n"
            "LOW    : Design patterns, Multithreading\n\n"
            "MATHEMATICS:\n"
            "HIGH   : Algebra, Differentiation, Integration, Probability\n"
            "MEDIUM : Matrices, Series, Complex numbers\n"
            "LOW    : Number theory, Advanced integration\n\n"
            "DATABASE:\n"
            "HIGH   : SELECT, JOIN, WHERE, GROUP BY, Normalization\n"
            "MEDIUM : Subqueries, Indexes, Transactions\n"
            "LOW    : Stored procedures, Triggers\n\n"
            "Tell me your specific subject for targeted topics!"
        )

    # Study Tips
    if any(kw in msg for kw in ['how to study', 'study tip', 'improve marks',
                                  'score better', 'study technique']):
        weak_tip = "\nFor " + ', '.join(weak) + ": spend the first 2 hours daily on these." if weak else ""
        return (
            "Top Study Strategies for " + name + "\n\n"
            "1. Active Recall\n"
            "   Close book. Write everything you remember.\n"
            "   2x more effective than re-reading.\n\n"
            "2. Spaced Repetition\n"
            "   Review: 1 day then 3 days then 1 week then 2 weeks\n\n"
            "3. Pomodoro Technique\n"
            "   25 min study + 5 min break.\n"
            "   Use the Falconix study timer!\n\n"
            "4. Past Papers\n"
            "   Solve last 5 years exam papers.\n\n"
            "5. Feynman Technique\n"
            "   Explain topic as if teaching a child.\n\n"
            "Your stats: " + str(study_hours) + "h studied, " + str(focus_score) + "% focus."
            + weak_tip
        )

    # Motivation
    if any(kw in msg for kw in ['motivat', 'tired', 'stress', 'give up',
                                  'cannot', "can't", 'difficult', 'hard', 'fail']):
        return (
            "I hear you " + name + ". Every top student felt this way.\n\n"
            "Your progress:\n"
            "  " + str(study_hours) + " hours studied\n"
            "  " + str(focus_score) + "% focus score\n"
            "  " + str(len(subjects)) + " subjects tracked\n\n"
            "Remember:\n"
            "  1% better daily = 37x better in a year\n"
            "  Your brain grows stronger when you struggle\n"
            "  Every expert was once a beginner\n\n"
            "Right now:\n"
            "  1. Take a 10 min walk\n"
            "  2. Drink water\n"
            "  3. Come back and solve just ONE problem\n\n"
            "The falcon does not give up. Neither do you."
        )

    # Default - varies based on message hash
    msg_hash = int(hashlib.md5(user_message.encode()).hexdigest(), 16) % 3

    if msg_hash == 0:
        weak_note = 'Weak areas: ' + ', '.join(weak) if weak else 'All subjects above 60%!'
        return (
            "I'm here to help " + name + "! Be specific for the best answer:\n\n"
            "Math   -> 'Solve: 2x squared + 5x - 3 = 0'\n"
            "Code   -> 'Write Python binary search'\n"
            "Plan   -> 'Generate my study timetable'\n"
            "Learn  -> 'Explain recursion with example'\n"
            "Topics -> 'Important topics for my exam'\n\n"
            + weak_note + "\n"
            "Study hours logged: " + str(study_hours) + "h"
        )
    elif msg_hash == 1:
        return (
            "Great to hear from you " + name + "!\n\n"
            "To give you the perfect answer, try asking:\n"
            "  'Explain recursion in Python'\n"
            "  'Solve: integrate x squared + 3x'\n"
            "  'Write Java linked list program'\n"
            "  'What topics should I study for exams?'\n\n"
            "I know your marks and subjects so every\n"
            "answer will be personalised just for you!"
        )
    else:
        focus_note = 'Focus on ' + ', '.join(weak) + ' first - these need attention!' if weak else 'You are doing well - keep it up!'
        return (
            "Ready to help you study smarter " + name + "!\n\n"
            "Quick options:\n"
            "1. Type a math problem -> step by step solution\n"
            "2. Ask for code -> complete working program\n"
            "3. Say timetable -> your weekly study plan\n"
            "4. Name any topic -> clear explanation\n\n"
            + focus_note
        )


def get_ai_response(user_message, history, student_context):
    if GROQ_API_KEY:
        result = _call_groq(_build_messages(user_message, history, student_context))
        if result:
            return result
    return _smart_fallback(user_message, history, student_context)