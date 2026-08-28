
import os

from groq import Groq
from dotenv import load_dotenv

load_dotenv()

my_api = os.getenv("GROQ_API_KEY")

if not my_api:
    raise ValueError("API key is not available")

client = Groq(api_key=my_api)

model = "openai/gpt-oss-20b"

from pydantic import BaseModel
class Resume(BaseModel):
    name : str
    phone : str
    email : str
    skills:list[str]
    experince : str
    projects : list[str]

schema = Resume.model_json_schema()
response_format = {
    "type":"json_object"
}
system_prompt = f"""
You are resume information extraction system . 
Extract information from the resume stricktly according to this schema 
{schema}
Rules : 
-Return only valid json . 
- if experince is not mentioned , write fresher , 
- Extract all technical skills . 
- Extract all projects . 
- Do not invent information.
"""
message_system = {
    "role":"system",
    "content":system_prompt
}

text = """
Name: Aryan Raj

Education:
B.Tech in Computer Science Engineering
TIT Excellence, Bhopal
2nd Year

12th:
BSEB, Bihar

Location:
Bhopal, Madhya Pradesh

Email:
ar3221576@gmail.com

Phone:
6206971583

Skills:
C++, Java, Python, SQL, HTML, CSS, JavaScript, React.js, MySQL, Git, GitHub

Projects:

1. AI Smart File Organizer
- Java Swing desktop application
- MySQL database integration
- Automatically organizes files into categories

2. CareerAI
- AI-based career assistance project
- Built using Python and Flask

Coding:
- CodeChef
- LeetCode
- Data Structures and Algorithms

Strengths:
- Quick Learner
- Problem Solving
- Teamwork
- Hardworking

Interests:
- Cricket
- Music
- Technology
"""

prompt = f"""
Here is resume : Extract personal information and experinces means (working before one year of any company) , skill ,project
{text}
"""

role = "user"

message = {
    "role": role,
    "content": prompt
}

messages = [message_system , message]

response = client.chat.completions.create(
    model=model,
    messages=messages, 
    response_format= response_format
)

answer = response.choices[0].message.content

print(answer)

import json 
raw_json = answer 
data_file = json.loads(raw_json)
resume = Resume(**data_file)

class MatchResult(BaseModel):
    name : str
    job_role:str
    match_percentage : int
    matched_skills: list[str]
    missing_skills: list [str]
    rating : str
    reason : str

match_schema = MatchResult.model_json_schema()
hr_text = """
Job Role: Python Developer Intern

Required Skills:
Python, SQL, Flask, Git

Experience:
Fresher can apply

Projects:
Python or Flask project preferred

"""
match_prompt = f"""
You are an Hr resume matching system 
Resume : 
{resume.model_dump_json()}

Hr job requirment :
{hr_text}

Compare the resume with the job requirment.
Calculate match percentage based on mainly on required skills . 

Rules : 
- Give 100% if all required skills are matched . 
- Give lower percentege when skills are missing ., 
- Do not invent skills .
-Match %
=
matched skills / required skills × 100

- Mention matched skills . 
- Give rating as Strong match , Good match or week match . 
- Return only JSON according to this schema. 
{match_schema}
"""

match_response = client.chat.completions.create(
    model=model, 
    messages=[
        {
            "role":"user",
            "content":match_prompt
        }
    ],
    response_format={
        "type":"json_object"
    }
)
match_answer = match_response.choices[0].message.content
# print(match_answer)


match_data = json.loads(match_answer)
result = MatchResult(**match_data)
print("\nHR MATCH RESULT ")
print("--------------------")
print("Name : " , result.name)
print("Job_role : " , result.job_role)
print("Matched_skills: "  ,result.matched_skills)
print("Rating: " , result.rating)
print("Reason : " , result.reason)
print("Missing Skills : " , result.missing_skills)




