# AI Assistant 🎋

Bambo is a smart digital receptionist built on the Flask framework and integrated with RAG (Retrieval-Augmented Generation) technology. The system allows for accurate banking information retrieval from internal documents and supports voice interaction.

## 🌟 Key Features

- **RAG AI Chat**: Provides answers based on banking data using Gemini (Flash Lite) or Ollama (Qwen).
- **Voice Interaction (TTS)**: Natural text-to-speech conversion via gTTS.
- **Auto Data Export**: Automatically exports transaction data and appointments to Excel/JSON periodically.
- **Slide Show**: Displays media (images/videos) that automatically update from the system directory.
- **Docker Ready**: Quick deployment using Docker and Docker Compose.

## 🏗️ System Architecture

- **Backend**: Flask (Python 3.10)
- **AI Engine**: LangChain, Google Gemini API, Ollama (Local LLM)
- **Vector Database**: ChromaDB (Stores document embeddings)
- **Storage**: SQLite (Stores chat history, evaluations, and appointments)
- **Logging**: Centralized logging system for activity tracking and debugging.

## 🚀 Installation Guide

### 1. Install Ollama (Local LLM Support)

Run Ollama via Docker to support models like Qwen:

```bash
docker run -d -p 11434:11434 --name ollama ollama/ollama:latest
docker exec -it ollama ollama pull qwen3:1.7b
```

### 2. Environment Configuration

Copy the template file and fill in the necessary information:

```bash
cp .env.example .env
```

Important parameters in `.env`:

- `GEMINI_API_KEYS`: List of Gemini keys (separated by commas).
- `EMAIL_SENDER/PASSWORD`: Credentials for sending notification emails.

### 3. Deployment with Docker Compose

```bash
docker-compose up -d --build
```

The system will run at: `http://localhost:5000`

### 4. Manual Installation (For Developers)

```bash
# Create a virtual environment
python -m venv venv
source venv/bin/activate  # Or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

## 📂 Directory Structure

- `/static`: Contains slideshow images, audio files (TTS cache), and assets.
- `/templates`: User interface (HTML).
- `/routes`: Definition of API endpoints (Blueprints).
- `/services`: Business logic processing (RAG, Gemini, TTS, Email).
- `/database`: Contains SQLite files and data export logic.
- `/utils`: Helper functions for time and logging.

## 🛠️ API Diagnostics

Bambo provides several endpoints to check system status:

- `GET /api/config`: Check the current configuration.
- `GET /api/slideshow`: List of currently displayed images.
- `GET /debug-config`: Detailed information for debugging purposes.

## 📝 License

Copyright belongs to Co-opBank. Please do not copy or distribute without permission.
