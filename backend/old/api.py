import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai
from google.genai import errors

# load env variable
load_dotenv()

apikey = os.getenv("GEMINI_API_KEY")

if not apikey:
    raise ValueError("Gemini API key not found. Check your .env file.")

# create gemini client
client = genai.Client(api_key = apikey)

# Create fast api application
app = FastAPI()

# Define the data we expect from the frontend
class JobRequest(BaseModel):
    title : str
    description : str
    skills : list[str]

class multiple_job_req(BaseModel):
    jobs : list[JobRequest]
    

    


# find matching skill
def find_matching_skill(req_skill,user_skill):
    user_skill_lower = [s.lower() for s in user_skill]

    return [
        skill for skill in req_skill
        if skill.lower() in user_skill_lower
    ]

# find missing skill
def find_missing_skill(req_skill,user_skill):
    user_skill_lower = [s.lower() for s in user_skill]

    return[
        skill for skill in req_skill
        if skill.lower() not in user_skill_lower
    ]

# calculate match percentage
def cal_skill_match(req_skill,user_skill):
    if not req_skill:
        return 0

    matched = find_matching_skill(req_skill,user_skill)
    percentage = (len(matched) / len(req_skill)) * 100
    return round(percentage,2)

# first api route
@app.get("/")
def home():
    return {
        "message" : "Welcome to AI Job Research Agent!",
        "Status" : "Running successfully"
    }

# Post api
@app.post("/analyze")
def analyze_job(data:multiple_job_req):
    # total_job = int(input("How may job do you want to analysis : "))
    total_job = len(data.jobs)
    results = []
    for job in data.jobs:
        
        # Before first Gemini request
        print("Step 1: Sending job description to Gemini...")
        try:
            # Ask Gemini to extract required skills
            chat = client.chats.create(
                model = "gemini-3.5-flash"
            )
            

            res = chat.send_message(
                f"""
                Extract only the technical skills required for this job.

                Job title :{job.title}
                job description : {job.description}

                Return skills in one comma-separated line.
                Do not include explanations or bullet points.
                """
            )

            print("Step 2: Gemini extracted required skills!")

            # Convert Gemini response into a Python list
            req_skill = [
                skill.strip()
                for skill in res.text.split(",")
                if skill.strip()
            ]

            # compare skill using python
            matched = find_matching_skill(req_skill,job.skills)
            missing = find_missing_skill(req_skill,job.skills)
            percentage = cal_skill_match(req_skill,job.skills)

            # Generate learning roadmap
            roadmap = "Congratulations! You have all required skills."

            if missing:
                print("Step 3: Generating learning roadmap...")
                roadmap_chat = client.chats.create(
                    model = "gemini-3.5-flash"
                )

                roadmap_res = roadmap_chat.send_message(
                    f"""
                    Your are a beginner-friendly programming mentor.

                    Job role : {job.title}
                    Missing skills : {missing}

                    Create a personalized road map.

                    Including:
                    1.Priority order
                    2.What to learn in each skill
                    3.One beginner project for each skill
                    4.Free learning resources

                    Keep the explanation simple and practical.
                    """
                )
                roadmap = roadmap_res.text



                print("Step 4: Learning roadmap generated!")

            

            
            # Return analysis report
            results.append({
                "status": "success",
                "job_title" : job.title,
                "req_skill" : req_skill,
                "your_skills" : job.skills,
                "matched_skill" : matched,
                "missing_skill" : missing,
                "match_percentage" : percentage,
                "learning roadmap" : roadmap,
            })
        except errors.ServerError:
            results.append({
                "job_title":job.title,
                "Status":"failed",
                "error": "Gemini is temporarily unavailable"
            }
    
            )
    results.sort(
            key = lambda x:x.get("match_percentage", -1),
            reverse = True
        )
    
    successful_job = [
        job for job in results
        if "match_percentage" in job
    ]

    if successful_job:
        best_match = max(
            successful_job,
            key = lambda x:x["match_percentage"]
        )
    else:
        best_match = None
    
    for rank , job in  enumerate(successsful_jobs, start=1):
        if "match_percentage" in job:
            job["rank"] = rank
        
    
    print(results)

  
    
    return{
        "total_jobs" : total_job,
        "results" : results,
        "best_match" : best_match
    }
    
# {
#   "jobs": [
#     {
#       "title": "Junior React Developer",
#       "description": "Looking for React, JavaScript, HTML, CSS, REST API, Git and Tailwind CSS.",
#       "skills": [
#         "React", "JavaScript", "HTML", "CSS", "Tailwind CSS"
#       ]
#     }
#   ]
# }