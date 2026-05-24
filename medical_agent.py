import re
import os
import google.generativeai as genai

# A structured, educational knowledge base of common symptoms for local mode.
LOCAL_KNOWLEDGE_BASE = {
    "fever": {
        "title": "Fever (Elevated Body Temperature)",
        "overview": "A fever is a temporary increase in your body temperature, often due to an illness. It is a sign that your body's immune system is fighting off an infection.",
        "causes": [
            "Viral infections (e.g., cold, flu, gastroenteritis)",
            "Bacterial infections (e.g., strep throat, urinary tract infection)",
            "Inflammatory conditions",
            "Heat exhaustion"
        ],
        "self_care": [
            "Drink plenty of fluids (water, clear broths, herbal teas) to stay hydrated.",
            "Get plenty of rest to help your body recover.",
            "Use over-the-counter fever reducers (like acetaminophen or ibuprofen) as directed on the packaging, if suitable for you.",
            "Dress in lightweight clothing and use a light blanket."
        ],
        "red_flags": [
            "Temperature above 103°F (39.4°C) that doesn't respond to medication.",
            "Fever lasting more than 3 consecutive days.",
            "Accompanied by a stiff neck, severe headache, confusion, or difficulty breathing.",
            "In infants under 3 months old with any elevated temperature (above 100.4°F/38°C)."
        ]
    },
    "headache": {
        "title": "Headache",
        "overview": "Headaches are a common source of discomfort, ranging from a dull ache to a sharp, throbbing pain. The most common types are tension headaches, migraines, and sinus headaches.",
        "causes": [
            "Dehydration or hunger",
            "Stress, anxiety, or lack of sleep",
            "Eye strain or muscle tension in the neck/shoulders",
            "Sinus congestion"
        ],
        "self_care": [
            "Drink a large glass of water immediately; dehydration is a major headache trigger.",
            "Rest in a quiet, dark, or dimly lit room.",
            "Apply a cool compress (cold damp cloth or ice pack wrapped in a towel) to your forehead or temples.",
            "Practice gentle neck and shoulder stretches if tension-related."
        ],
        "red_flags": [
            "Sudden, extremely severe headache (often described as the 'worst headache of your life').",
            "Headache accompanied by fever, stiff neck, confusion, double vision, or numbness/weakness on one side of the body.",
            "Headache following a head injury.",
            "A headache that worsens progressively over days or weeks."
        ]
    },
    "cough": {
        "title": "Cough",
        "overview": "A cough is your body's natural reflex to clear your airways of irritants, mucus, or foreign particles. It can be dry (unproductive) or wet (producing phlegm).",
        "causes": [
            "Viral infections (common cold, flu, bronchitis)",
            "Environmental irritants (smoke, dust, pollen, chemical fumes)",
            "Allergies or asthma flare-ups",
            "Acid reflux (GERD)"
        ],
        "self_care": [
            "Stay hydrated by drinking warm fluids (tea with honey, warm water). *Note: Do not give honey to children under 1 year old.*",
            "Use a cool-mist humidifier or take a steamy shower to soothe dry airways.",
            "Suck on throat lozenges or hard candies to ease throat tickle.",
            "Avoid exposure to tobacco smoke and other inhaled irritants."
        ],
        "red_flags": [
            "Coughing up blood or pink-tinged mucus.",
            "Difficulty breathing, shortness of breath, or wheezing.",
            "Cough accompanied by high fever or chest pain.",
            "A persistent cough lasting more than 3-4 weeks."
        ]
    },
    "stomach ache": {
        "title": "Stomach Ache (Abdominal Pain)",
        "overview": "Abdominal pain or discomfort can range from mild indigestion to sharp pain. It is important to monitor its location, duration, and intensity.",
        "causes": [
            "Indigestion, gas, or bloating",
            "Constipation or mild food intolerance",
            "Gastroenteritis (stomach flu)",
            "Stress or anxiety affecting gut motility"
        ],
        "self_care": [
            "Sip clear fluids like water, broth, or diluted juices.",
            "Eat bland foods (BRAT diet: Bananas, Rice, Applesauce, Toast) when ready to eat.",
            "Avoid triggers like fatty, spicy, greasy, or acidic foods, dairy, and caffeine.",
            "Apply a warm heating pad to your abdomen to soothe muscle cramps."
        ],
        "red_flags": [
            "Severe, sudden, or sharp pain, especially if localized in the lower right abdomen (potential appendicitis).",
            "Abdominal pain accompanied by persistent vomiting, blood in stool, or high fever.",
            "Abdomen is rigid, hard, or highly sensitive to touch.",
            "Pain radiating to the chest, neck, or shoulder."
        ]
    },
    "sore throat": {
        "title": "Sore Throat (Pharyngitis)",
        "overview": "A sore throat is pain, itchiness, or irritation in the throat that often worsens when you swallow. It is most frequently caused by a viral infection.",
        "causes": [
            "Viral infections (common cold, flu, mononucleosis)",
            "Bacterial infections (e.g., Strep throat)",
            "Allergies (post-nasal drip)",
            "Dry indoor air or shouting/voice strain"
        ],
        "self_care": [
            "Gargle with warm salt water (1/2 teaspoon of salt in a glass of warm water) several times a day.",
            "Drink warm liquids or eat cool treats like popsicles to numb the area.",
            "Rest your throat and voice.",
            "Use throat lozenges or numbing sprays."
        ],
        "red_flags": [
            "Difficulty breathing or swallowing.",
            "Inability to open your mouth fully (trismus).",
            "Sore throat accompanied by joint pain, earache, or a new rash.",
            "Presence of blood in saliva or phlegm."
        ]
    }
}


class MedicalAgent:
    """
    Main reasoning engine for the Medical Chatbot.
    Acts in two modes:
    1. Local Mode: Uses a rule-based dictionary for basic symptoms to guide beginners safely.
    2. Gemini AI Mode: Integrates with Google Gemini API to handle complex medical queries dynamically.
    """
    def __init__(self, api_key: str = None, model_name: str = "gemini-2.5-flash"):
        self.api_key = api_key
        self.use_gemini = False
        
        # Configure Gemini if an API key is provided
        if api_key:
            try:
                genai.configure(api_key=api_key)
                
                self.model = genai.GenerativeModel(
                    model_name=model_name,
                    system_instruction=(
                        "You are an empathetic, professional AI Medical Assistant designed to provide clear, "
                        "easy-to-understand educational information about health, wellness, and common symptoms. "
                        "RULES:\n"
                        "1. ALWAYS include a clear medical disclaimer stating that this is for educational purposes only "
                        "and does not replace professional medical advice.\n"
                        "2. Structurize responses using bullet points, tables, or bold text for readability.\n"
                        "3. If severe or life-threatening symptoms are mentioned (e.g., chest pain, breathing difficulties, "
                        "severe bleeding, confusion), urge the user to seek immediate emergency medical care (911 or local emergency).\n"
                        "4. Never prescribe specific dosages or make definitive diagnoses. Offer common possibilities and practical "
                        "general wellness tips."
                    )
                )
                self.use_gemini = True
            except Exception as e:
                # Log error or print to terminal; fallback to local mode
                print(f"Failed to configure Gemini: {e}")
                self.use_gemini = False

    def query(self, user_message: str) -> str:
        """
        Processes a user query and returns a structured response.
        """
        user_message_clean = user_message.lower().strip()
        
        if self.use_gemini:
            return self._query_gemini(user_message)
        else:
            return self._query_local(user_message_clean)

    def _query_local(self, message: str) -> str:
        """
        Finds matching symptoms in local database or returns a helpful fallback guide.
        """
        # Look for matching symptoms in the user message
        matched_symptom = None
        for symptom_key in LOCAL_KNOWLEDGE_BASE.keys():
            if re.search(r'\b' + re.escape(symptom_key) + r'\b', message):
                matched_symptom = symptom_key
                break
                
        if matched_symptom:
            data = LOCAL_KNOWLEDGE_BASE[matched_symptom]
            return self._format_local_response(data)
        
        # Check for greetings
        if any(greet in message for greet in ["hello", "hi", "hey", "greetings"]):
            return (
                "👋 Hello! I am your AI Medical Assistant. I can help provide educational health information.\n\n"
                "**Local Mode Symptoms** you can type to test me right now:\n"
                "- 🤒 **Fever** (e.g., 'I have a fever')\n"
                "- 💆 **Headache** (e.g., 'My head hurts')\n"
                "- 💨 **Cough** (e.g., 'I have a dry cough')\n"
                "- 🤢 **Stomach ache** (e.g., 'My stomach hurts')\n"
                "- 🗣️ **Sore throat** (e.g., 'I have a sore throat')\n\n"
                "*Tip: You can enter your Gemini API Key in the sidebar to ask me any medical question!*"
            )
            
        # Default Fallback
        return (
            "I noticed you're asking a question outside of my pre-configured local symptoms.\n\n"
            "Currently, I am operating in **Local Mode**. In this mode, I can provide detailed guidance for these topics:\n"
            "👉 **Fever**, **Headache**, **Cough**, **Stomach Ache**, or **Sore Throat**.\n\n"
            "--- \n"
            "### 🚀 How to ask any health question:\n"
            "To unlock full medical answers using AI, enter your **Gemini API Key** in the sidebar. "
            "This will connect me to Google's Gemini models, allowing me to understand and guide you on a wide range of medical inquiries."
        )

    def _format_local_response(self, data: dict) -> str:
        """
        Formats local medical information cleanly using markdown.
        """
        causes_list = "\n".join([f"- {item}" for item in data['causes']])
        self_care_list = "\n".join([f"- {item}" for item in data['self_care']])
        red_flags_list = "\n".join([f"- ⚠️ **{item}**" for item in data['red_flags']])
        
        response = (
            f"## 🩺 Guide for {data['title']}\n\n"
            f"{data['overview']}\n\n"
            "### 🔍 Potential Common Causes\n"
            f"{causes_list}\n\n"
            "### 🩹 Self-Care & Relief Tips\n"
            f"{self_care_list}\n\n"
            "### 🚨 Red Flags - When to see a doctor immediately\n"
            f"{red_flags_list}\n\n"
            "--- \n"
            "*Disclaimer: This response is compiled from educational guidelines and does not constitute official medical advice.*"
        )
        return response

    def _query_gemini(self, message: str) -> str:
        """
        Sends query to the configured Gemini model.
        """
        try:
            response = self.model.generate_content(message)
            return response.text
        except Exception as e:
            return (
                f"❌ **API Error:** Failed to get a response from Gemini.\n\n"
                f"Details: `{str(e)}`\n\n"
                "Please verify that your API key is correct or try again in a few moments. "
                "I have temporarily reverted to Local Mode."
            )
