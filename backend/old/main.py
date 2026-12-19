import os 
from dotenv import load_dotenv 
from google import genai

# Load env variables 
load_dotenv ()

# Get API Key
api_key = os.getenv("GEMINI_API_KEY")

# Create Gemini Client
client = genai.Client(api_key = api_key)

# List avialable models
# for model in client.models.list():
#     print(model.name)

# python tool
def find_missing_skill(req_skill : list , user_skill : list)->list:
    """
    Find skills required for th jobthat the user does not have
    Args : 
        req_skill : Skill requered for the job.
        user_skill : Skills that the user is already knows.
        
    Returns:
        List of missing skills.
    """
    missing = []

    for skill in req_skill:
        if skill.lower() not in[
            s.lower() for s in user_skill
        ]:
            missing.append(skill)

    return missing

def cal_skill_match(req_skill : list , user_skill : list)->float:
    """
    Cal the persentage of req skill of the user has
    
    """
    if not req_skill:
        return 0 
    
    user_skill_lower=[
        skill.lower() for skill in user_skill
    ]

    matched = [
        skill for skill in req_skill
        if skill.lower() in user_skill_lower
    ]

    per = (len(matched)/len(req_skill))*100
    return round(per,2)

def find_matching_skill(req_skill : list , user_skill : list)->list:
    """Find the skill which match with the user"""

    user_skill_lower=[
        skill.lower() for skill in user_skill
    ]

    matched = [
        skill for skill in req_skill
        if skill.lower() in user_skill_lower
    ]

    return matched

# job_description = input("paste the job description here : ")
job_list = []

total_job = int(input("How may job do you want to analysis : "))

for i in range(total_job):
    print(f"\n Enter job {i+1} details")
    title = input("Job title : ")
    description = input("Job description : ")

    job_list.append({
        "title" : title,
        "description" : description
    })

print("\nAvalable jobs : \n")

for job in job_list:
    print("-",job["title"])
user_input = input("Enter your skills (comma seprated) : ")

your_skill = [
    skill.strip()
    for skill in user_input.split(",")
]

print("Your skills : ",your_skill)

# Send a request to gemini
chat = client.chats.create(
    model = "gemini-3.5-flash",
    # config = {"tools":[find_missing_skill,cal_skill_match]}

)
try:

    # store all the job
    job_results = []

    # Analyse every job
    for job in job_list:
        print("\n Analyse : ",job["title"])
        
        # Gemini extracts required skills

        res = chat.send_message(
        f"""
            You are an AI job research Agent.
            job description:{job["description"]}

            
            Extract only the technical skills required.

            return the skill in one comma-seprated line.
            do not include explations or bullet points

        """,
        )
        # Gemini extracts the req skill
        req_skill = [
            skill.strip()
            for skill in res.text.split(",")
            if skill.strip()
        ]

        # python performs all calculation
        matched_skill = find_matching_skill(req_skill,your_skill)
        missing_skill = find_missing_skill(req_skill,your_skill)
        match_per = cal_skill_match(req_skill,your_skill)

        # Store each job result
        job_results.append({
            "title" : job["title"],
            "match" : match_per,
            "matched" : matched_skill,
            "missing" : missing_skill
        })

    # Rank job by match persentage
    job_results.sort(
        key = lambda job: job["match"],
        reverse = True
    )

    # Display rank job
    print("\n===== JOB MATCH RANKING =====\n")

    for rank, job in enumerate(job_results, start = 1):
        print(f"Rank: {rank}")
        print("Job:", job["title"])
        print("Match:", job["match"], "%")
        print("Matched skills:", job["matched"])
        print("Missing skills:", job["missing"])
        print("----------------------------")
    
    # Save job ranking report
    with open("job_report.txt","w",encoding="utf-8")as file:
        file.write("\n-------AI job match report-------\n")

        for rank,job in enumerate(job_results,start = 1):
            file.write(f"Rank : {rank}\n")
            file.write(f"Job: {job['title']}\n")
            file.write(f"Match: {job['match']}%\n")
            file.write(f"Matched skills: {job['matched']}\n")
            file.write(f"Missing skills: {job['missing']}\n")
            file.write("----------------------------\n")
    print("\nJob report saved successfully!")


    # Genrate a learning road map
    if job_results:
        best_job = job_results[0]
        
        if best_job["missing"]:
            road_map = chat.send_message(
                f"""
                You are a beginner friendly  programing mentor.

                the user is applying for {best_job["title"]}

                Missing skills : {best_job["missing"]}

                Create a singe learning road map.

                Includes:
                1.Priority order
                2.What to learn in each skill
                3.One beginner project for each skill
                4.Free learning reasources

                Keep the explanation simple.
                """
            )
            print("\nPersonalized learning road map\n")
            print("Recommended job:", best_job["title"])
            print(road_map.text)
        
        else:
            print("\nCongratulations! You have all the required skills!")
    else:
        print("\nNo jobs available for analysis.")

except Exception as e:
    print("Something went wrong",e)


# Junior Python Developer

# We are looking for a Junior Python Developer with knowledge of Python programming, SQL databases, REST APIs, Django, Git and AWS.

# Candidates should understand object-oriented programming, database management and basic cloud computing concepts.

# Requirements:
# - Python
# - SQL
# - Django
# - REST API
# - Git
# - AWS

# Python, React, JavaScript, HTML, CSS