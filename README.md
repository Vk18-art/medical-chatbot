# Medical Assistant Chatbot

Welcome to the **Medical Assistant Chatbot** project! This is a beginner-friendly, visually stunning chatbot built using Python and Streamlit. It uses custom styling to achieve a modern dark-mode interface with a glowing, glassmorphic layout.

## Features
- 💬 **Interactive Chat Interface**: Clean user & bot message layout.
- 🎨 **Modern Dark UI**: Handcrafted dark theme with modern typography, glowing borders, and glassmorphic designs.
- 🚨 **Medical Disclaimer**: Highly visible disclaimer ensuring ethical usage.
- 🧠 **Smart Symptom Engine**: Built-in mock symptom-matching backend for instant, structured medical guides (symptom breakdown, causes, and self-care tips).
- ♊ **Gemini AI Integration**: Option to provide a Gemini API key in the sidebar to enable fully-functional generative AI medical assistant responses!
- 📱 **Responsive Layout**: Designed to look great on desktop, tablet, and mobile screens.

## Directory Structure
- `app.py`: The Streamlit web application.
- `medical_agent.py`: The chatbot logic containing symptom processing and Gemini API calling.
- `style.css`: Custom CSS layout for premium visual styling.
- `requirements.txt`: Python package dependencies.

## Setup & Running the Application

### 1. Prerequisites
Make sure you have Python (version 3.8 or higher) installed on your system.

### 2. Install Dependencies
Open your terminal/command prompt in this folder and run:
```bash
pip install -r requirements.txt
```

### 3. Run the App
To start the Streamlit server, execute:
```bash
streamlit run app.py
```
A browser tab will automatically open at `http://localhost:8501`.

## Extending the App
To add more local symptoms to the database, modify the `LOCAL_KNOWLEDGE_BASE` dictionary inside [medical_agent.py](medical_agent.py).
To connect to the Gemini API, simply type your Gemini API key in the sidebar configuration panel of the running web application.
