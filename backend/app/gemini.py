# To run this code you need to install the following dependencies:
# pip install google-genai

import base64
import os
from google import genai
from google.genai import types
import re

def clean_gemini_response(raw_text):
    # Remove triple backticks with optional 'javascript' or 'js'
    text = re.sub(r'```(?:javascript|js)?\n?', '', raw_text, flags=re.IGNORECASE)

    return text.strip()


def generate(parsed_data):
    try:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is not set. Please add it to your environment or .env file.")
            
        client = genai.Client(
            api_key=api_key,
        )

        # Use the correct model name
        model = "gemini-2.0-flash"

        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text=f"""Giving you the parsed data from a resume. Review it and Return only the PROFILE object as clean JS. Just the object declaration in the following format, also enhance every info and increase content, if somewhere the infomartion isnt available just dont mention it in JS also and dont start urls with https:
const PROFILE = {{  // Basic Information
  name: "",
  title: "",
  email: "",
  phone: "",
  location: "",
  bio: "",

  // Social Links
  links: {{
    PlatformName: {{
      url: "",
    }},
  }},

  // Education History
  education: [
    {{
      degree: "",
      institution: "",
      year: "",
      location: "",
      gpapercentage: "",
    }},
  ],

  // Skills by Category
  skills: {{
    programming: [],
    frameworks: [],
    databases: [],
    tools: [],
    softSkills: [],
  }},

  // Work Experience
  workExperience: [
    {{
      title: "",
      company: "",
      duration: "",
      location: "",
      description: [],
      technologies: [],
    }},
  ],

  // Projects
  projects: [
    {{
      name: "",
      description: "",
      link: "",
      technologies: [],
      features: [],
      image: "",
    }},
  ],

  // Certifications & Achievements
  certifications: [
    {{
      name: "",
      issuer: "",
      date: "",
      link: "",
    }},
  ],
}};{parsed_data} the key shouldnt be change"""
                    ),
                ],
            ),
        ]

        # Generate content without streaming for complete response
        response = client.models.generate_content(
            model=model,
            contents=contents,
        )

        if not response.text:
            raise ValueError("No response received from Gemini API")

        return clean_gemini_response(response.text) 

    except Exception as e:
        print(f"Error in Gemini API call: {str(e)}")
        raise


# if __name__ == "__main__":
#     # Test the function
#     test_data = "Test resume data"
#     result = generate(test_data)
#     print(result)
