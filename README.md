# AI Resume Screening System

A Streamlit web app that helps recruiters screen and rank candidate resumes against a job description using NLP-based text similarity and skill matching — with user accounts and saved screening history.

## Features

- **User authentication** — sign up and log in (passwords hashed with bcrypt, never stored in plain text)
- **Resume screening** — upload multiple resumes (`.txt` or `.pdf`) and paste in a job description
- **AI-based ranking** — combines:
  - **Text similarity** (TF-IDF + cosine similarity between job description and resume)
  - **Skill matching** (overlap between required skills and resume content)
  - An adjustable weighting slider between the two
- **Results dashboard** — ranked candidate table, top-match highlight, bar chart, downloadable CSV report
- **Screening history** — every analysis is saved per user and viewable later on the "My History" page, with the option to delete past entries

## Tech Stack

- **Frontend / App:** [Streamlit](https://streamlit.io)
- **Data processing:** Pandas, scikit-learn (TF-IDF, cosine similarity)
- **PDF parsing:** PyPDF2
- **Database:** SQLite (`resume_app.db`, created automatically on first run)
- **Auth security:** bcrypt password hashing

## Project Structure

```
├── app.py              # Main Streamlit app (UI, navigation, screening logic)
├── authentication.py   # Login/signup UI and session handling
├── database.py         # SQLite connection, user + history CRUD functions
├── schema.sql           # Database table definitions (USER, HISTORY)
├── utils.py             # Text extraction, preprocessing, skill matching, ranking logic
├── requirements.txt      # Python dependencies
└── README.md
```

## Setup & Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Venkatesh01-05/Simple_Resume_Screening.git
   cd Simple_Resume_Screening
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app**
   ```bash
   streamlit run app.py
   ```
   (If `streamlit` isn't recognized as a command, use `python -m streamlit run app.py` instead.)

4. Open the local URL Streamlit prints (usually `http://localhost:8501`) in your browser.

## Usage

1. **Sign up** for a new account (or log in if you already have one)
2. Paste a **job description** into the text box
3. **Upload one or more resumes** (`.txt` or `.pdf`)
4. Adjust the **similarity vs. skill-match weighting** in the sidebar if desired
5. Click **Analyze and Rank Candidates**
6. View ranked results, download the CSV report, or check the **My History** page anytime to see past screenings

## Database

On first run, `resume_app.db` (SQLite) is created automatically with two tables:

- **`USER`** — stores username and hashed password
- **`HISTORY`** — stores each screening result (resume name, scores, matched skills, timestamp) linked to the user who ran it

`resume_app.db` is excluded from version control via `.gitignore` since it contains user data.

## Known Limitations

- Skill matching relies on a fixed, hardcoded skill list — it may miss skills not included in that list
- Skill matching uses exact substring matching, not fuzzy matching (e.g. "ML" won't automatically match "Machine Learning")
- Login sessions are stored in Streamlit's `session_state`, so refreshing the browser will log you out

## Future Improvements

- Expand and/or make the skills list configurable
- Add fuzzy skill matching
- Add "remember me" / persistent sessions
- Admin view for reviewing all users' screening activity

## License

This project is open source and available for personal or educational use.