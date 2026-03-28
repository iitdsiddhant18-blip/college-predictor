import os
import json
import re
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

app = Flask(__name__)
# Enable CORS for frontend integration
CORS(app)

# Configure Groq API
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def clean_json_response(text):
    """Strip markdown formatting from response to return valid JSON string."""
    text = text.strip()
    text = re.sub(r'^```[jJ]son\s*', '', text)
    text = re.sub(r'^```\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return text.strip()

@app.route('/')
def index():
    """Serve the frontend index.html."""
    return render_template('index.html')

@app.route('/api/recommend', methods=['POST'])
def recommend():
    try:
        data = request.json or {}
        branch = data.get('branch', 'CSE')
        city = data.get('city', 'Bangalore')
        priority = data.get('priority', 'placements')
        budget = data.get('budget', '2')
        area = data.get('area', 'central')
        top_n = data.get('top_n', '5')
        
        prompt = f"""You are an expert college admission advisor for India.
Find {top_n} best colleges in {city} for {branch}.
Preferences: Priority: {priority}, Budget: {budget} lakh/year, Location: {area}.
Include entrance exam required (KCET, COMEDK, JEE, Management Quota, etc.)
Include approximate cutoff rank/score based on 2025 data.
If exact cutoff not known, give realistic estimate.
Return ONLY valid JSON, no markdown, no extra text.
Format:
{{
  "recommendations": [
    {{
      "name": "College Name",
      "exam_required": "Exam name",
      "cutoff_2025": "Rank/score",
      "average_package": "X LPA",
      "placement_rating": "8/10",
      "fees_range": "X - Y lakh/year",
      "location_advantage": "short reason",
      "top_recruiters": ["Company1", "Company2", "Company3"],
      "score": "8.5/10",
      "accreditation": "NAAC A++ / NBA",
      "established": "year",
      "nirf_ranking": "45",
      "total_students": "5000",
      "campus_size": "30 acres",
      "hostel_available": "Yes/No",
      "hostel_fees": "X lakh/year",
      "placement_percentage": "92%",
      "highest_package": "X LPA",
      "median_package": "X LPA",
      "companies_visited": "150+",
      "notable_alumni": ["Name 1", "Name 2"],
      "courses_offered": ["B.E CSE", "M.Tech", "PhD"],
      "student_faculty_ratio": "1:15",
      "research_papers": "200+ per year",
      "international_collaborations": "MIT, Stanford etc or None",
      "sports_facilities": "Yes/No",
      "library_size": "50,000+ books",
      "labs_and_infrastructure": "short description",
      "industry_tie_ups": ["Company1", "Company2"],
      "loan_facility": "Yes/No",
      "scholarship_available": "Yes/No",
      "college_type": "Private / Government / Deemed",
      "affiliated_to": "VTU / Autonomous etc",
      "website": "www.collegename.ac.in"
    }}
  ]
}}"""
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=2000,
            messages=[
                {"role": "system", "content": "You are an expert college admission advisor for India. Always return valid JSON only, no markdown, no extra text."},
                {"role": "user", "content": prompt}
            ]
        )
        cleaned_text = clean_json_response(response.choices[0].message.content)
        
        return jsonify(json.loads(cleaned_text))
    
    except Exception as e:
        print(f"Error in /api/recommend: {e}")
        return jsonify({"error": "Failed to generate recommendations. Please try again or refine search criteria."}), 500

@app.route('/api/compare', methods=['POST'])
def compare():
    try:
        data = request.json or {}
        college1 = data.get('college1')
        college2 = data.get('college2')
        
        if not college1 or not college2:
            return jsonify({"error": "Both colleges are required for comparison."}), 400
            
        prompt = f"""You are an expert college admission advisor for India.
Compare {college1} and {college2} on placements, fees, location, exam difficulty, and cutoff trends.
Return ONLY valid JSON, no markdown, no extra text.
Format:
{{
  "comparison": {{
    "{college1}": {{"pros": ["pro1", "pro2"], "cons": ["con1", "con2"], "placement_avg": "X LPA", "fees": "X lakh"}},
    "{college2}": {{"pros": ["pro1", "pro2"], "cons": ["con1", "con2"], "placement_avg": "X LPA", "fees": "X lakh"}},
    "winner": "College Name",
    "winner_reason": "short reason"
  }}
}}"""
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=2000,
            messages=[
                {"role": "system", "content": "You are an expert college admission advisor for India. Always return valid JSON only, no markdown, no extra text."},
                {"role": "user", "content": prompt}
            ]
        )
        cleaned_text = clean_json_response(response.choices[0].message.content)
        
        return jsonify(json.loads(cleaned_text))
        
    except Exception as e:
        print(f"Error in /api/compare: {e}")
        return jsonify({"error": "Failed to compare colleges. Please check the college names and try again."}), 500

@app.route('/api/search-college', methods=['POST'])
def search_college():
    try:
        data = request.json or {}
        college_name = data.get('college_name')
        
        if not college_name:
            return jsonify({"error": "College name is required."}), 400
            
        prompt = f"""You are an expert college advisor for India.
Give complete detailed information about {college_name}.
Return ONLY valid JSON, no markdown, no extra text.
Format:
{{
  "name": "Full College Name",
  "exam_required": "JEE Advanced, GATE etc",
  "cutoff_2025": "Rank/score estimate",
  "average_package": "X LPA",
  "placement_rating": "X/10",
  "fees_range": "X - Y lakh/year",
  "location_advantage": "short reason",
  "top_recruiters": ["Company1", "Company2", "Company3"],
  "score": "X/10",
  "accreditation": "NAAC grade / NBA",
  "established": "year",
  "nirf_ranking": "rank number",
  "total_students": "number",
  "campus_size": "X acres",
  "hostel_available": "Yes or No",
  "hostel_fees": "X lakh/year",
  "placement_percentage": "X%",
  "highest_package": "X LPA",
  "median_package": "X LPA",
  "companies_visited": "number+",
  "notable_alumni": ["Name1", "Name2"],
  "courses_offered": ["Course1", "Course2"],
  "student_faculty_ratio": "1:X",
  "research_papers": "X+ per year",
  "international_collaborations": "list or None",
  "sports_facilities": "Yes or No",
  "library_size": "X books",
  "labs_and_infrastructure": "short description",
  "industry_tie_ups": ["Company1", "Company2"],
  "loan_facility": "Yes or No",
  "scholarship_available": "Yes or No",
  "college_type": "Private or Government or Deemed",
  "affiliated_to": "University or Autonomous",
  "website": "www.college.ac.in"
}}"""
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=2000,
            messages=[
                {"role": "system", "content": "You are an expert college admission advisor for India. Always return valid JSON only, no markdown, no extra text."},
                {"role": "user", "content": prompt}
            ]
        )
        cleaned_text = clean_json_response(response.choices[0].message.content)
        parsed_data = json.loads(cleaned_text)
        
        # Verify if a real college was found
        if not parsed_data.get('name') or "not found" in str(parsed_data.get('name')).lower():
             return jsonify({"error": "College not found"}), 404
             
        return jsonify(parsed_data)
        
    except Exception as e:
        print(f"Error in /api/search-college: {e}")
        return jsonify({"error": "College not found"}), 404

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json or {}
        message = data.get('message')
        history_data = data.get('history', [])
        
        if not message:
            return jsonify({"error": "Message is required."}), 400
        
        # Build messages list with history
        messages = [
            {"role": "system", "content": "You are a professional, friendly, and expert college admission advisor for India. Help students with college recommendations, entrance exams, cutoffs, placements, and admission guidance."}
        ]

        for msg in history_data:
            role = "user" if msg.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": msg.get("content", "")})
        
        # Add current message
        messages.append({"role": "user", "content": message})

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=1000,
            messages=messages
        )
        
        return jsonify({"reply": response.choices[0].message.content})
        
    except Exception as e:
        print(f"Error in /api/chat: {e}")
        return jsonify({"error": "Failed to generate chat response."}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)