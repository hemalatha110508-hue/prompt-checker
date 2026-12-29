# Prompt Checker – AI-Powered Prompt Analysis Application

## About the Project

Prompt Checker is an AI-powered web application developed using Python and Streamlit. It helps users evaluate and improve the quality of their prompts using Google's Gemini AI.

The application analyzes a given prompt and provides a quality score, strengths, weaknesses, suggestions for improvement, and an improved version of the prompt.

## Live Demo
[Open Prompt Checker]https://prompt-checker-erjkoupq5wst8ekq5e6tja.streamlit.app

## Features

- **User Registration:** Create a new account.
- **User Login:** Secure login with password verification.
- **Prompt Analysis:** Analyze the quality of individual prompts.
- **Multiple Prompt Analysis:** Check multiple prompts.
- **Prompt Comparison:** Compare two prompts (A vs B).
- **AI Feedback:** Get strengths, weaknesses, and improvement suggestions.
- **Improved Prompts:** Generate better versions of existing prompts.
- **Prompt History:** View previously analyzed prompts.
- **User Profile:** View user account details.
- **Settings:** Manage account settings.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application interface |
| Google Gemini API | AI-powered prompt analysis |
| SQLite | Database management |
| HTML & CSS | Application styling |
| Python-dotenv | Environment variable management |
| Hashlib | Password hashing |

## Project Structure

```text
Prompt-Checker/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env
└── prompt_checker_v2.db
```

*Note: Replace `app.py` with your actual Python filename if it is different. The `.env` and database files should not be uploaded to GitHub.*

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/Prompt-Checker.git
```

### 2. Open the Project Folder

```bash
cd Prompt-Checker
```

### 3. Install Required Packages

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the Gemini API Key

Create a `.env` file in the project folder and add:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key.

### 5. Run the Application

```bash
streamlit run app.py
```

If your Python file has a different name, use that filename in the command.

## How It Works

1. The user creates an account or logs in.
2. The user enters a prompt.
3. The application sends the prompt along with evaluation instructions to the Gemini API.
4. Gemini analyzes the prompt.
5. The application displays the analysis results.
6. The analysis is saved in the SQLite database for future reference.

## Future Enhancements

- Add more detailed prompt evaluation metrics.
- Improve the user interface.
- Add prompt categories and templates.
- Support additional AI models.
- Provide more advanced prompt optimization features.

## Author

Developed as an internship project using Python, Streamlit, SQLite, and Google Gemini API.

## License

This project is intended for educational and learning purposes.
