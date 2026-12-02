# 🦷 Dental AI Assistant & Appointment Management System

An intelligent clinical assistant prototype designed to streamline patient consultations, automate appointment scheduling, and structure lead capture for dental practices.

## 🚀 Key Features

- **Dual-Interface Support:**
  - **Streamlit Web Dashboard:** Interactive clinic management panel for real-time AI consultations, manual appointment creation, and lead tracking.
  - **Telegram Bot Integration:** Conversational assistant for patients offering dental guidance, working-hours lookup, and seamless booking.
- **AI-Powered Lead Extraction:** Leverages **Google Gemini** with structured output (`Pydantic`) to extract patient details (name, phone, required treatment, preferred date) from natural conversations.
- **Calendar Automation:** Direct integration with **Google Calendar API** to inspect available clinic slots (excluding holidays/Fridays) and prevent overlapping reservations.
- **Local Data Persistence:** Automated storage and export of incoming leads into structured Excel spreadsheets (`openpyxl`).

## 🛠️ Tech Stack & Libraries

- **Language & Frameworks:** Python 3.10+, Streamlit, Python-Telegram-Bot
- **LLM & Agentic AI:** Google Gemini API (`google-genai`), Pydantic
- **APIs & Tools:** Google Calendar API, OpenPyXL, HTTPX, python-dotenv

## ⚙️ Quick Start

1. **Clone the repository:**
```bash
   git clone https://github.com/raha-haidary/dental-ai-assistant.git
   cd dental-ai-assistant
   
