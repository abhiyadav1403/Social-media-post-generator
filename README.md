# ✨ Social Media Post & Caption Generator

An AI-powered copywriting tool and strategic post generator built with Python, Google Gemini API, and SQLite.

## 🚀 Features

- **Multi-Platform Copywriting**: Customized copy for **Instagram, LinkedIn, X (Twitter), TikTok, Facebook, Threads, and Pinterest**.
- **Viral Hooks & CTAs**: Generates 3 curiosity-driven hooks and high-converting Call-to-Actions for every post.
- **Strategic Hashtags**: Categorized hashtag buckets (High Reach, Niche Specific, Trending).
- **AI Image Generation Prompts**: Provides Midjourney/Imagen prompts to accompany each social post.
- **Content Repurposer**: Automatically converts long-form articles, newsletters, or transcripts into platform-optimized social posts.
- **SQLite Library & CSV Export**: Store post history locally, search past generations, bookmark favorites, and export to CSV.
- **Live Gemini API & Demo Mode**: Works with live Gemini API key (`gemini-2.5-flash`) or in offline **Smart Demo Mode**.

---

## 🛠️ Project Architecture

```
social_media_generator/
├── app.py              # Gradio web user interface
├── server.py           # Standalone web app server (http://localhost:7860)
├── ai_engine.py        # Gemini API integration & prompt generator
├── database.py         # SQLite database management
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variables template
└── README.md           # Documentation
```

---

## 💻 Quick Start

### 1. Clone the repository
```bash
git clone <your-repository-url>
cd social_media_generator
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and add your Google Gemini API key:
```bash
cp .env.example .env
```
Edit `.env`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Launch the Web Application
```bash
python server.py
```
Open your browser and navigate to **`http://localhost:7860`**.

---

## 📜 License
MIT License
