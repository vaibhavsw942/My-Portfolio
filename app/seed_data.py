"""Starting data. Loaded into MongoDB automatically the first time the site runs.
After that, manage everything from /admin (this file is only the first copy and the offline fallback)."""

PROJECTS = [
    {
        "id": "dplac",
        "Title": "DPLAC - IT Job Preparation Platform",
        "Description": "A full-stack web platform that helps students prepare for IT jobs: role-wise learning roadmaps, timed mock tests, an ATS resume checker, job description matching and a complete admin panel. Live on the web with a MongoDB Atlas database.",
        "Img": "/static/img/project-dplac.jpg",
        "Link": "https://dplac.vercel.app",
        "Github": "https://github.com/vaibhavsw942/dplac",
        "TechStack": ["Python", "Flask", "MongoDB", "Jinja2", "JavaScript", "Vercel"],
        "Features": [
            "20 job roles with 18-topic roadmaps each, plus video lessons for every topic",
            "Timed mock tests from a bank of 36,000 MCQs with score analysis and weak-area tracking",
            "ATS resume checker and resume vs job description match (PDF and DOCX supported)",
            "E-mail OTP registration and password reset using SMTP, with login lockout protection",
            "Admin panel to manage roles, content, users, reports and JSON backups",
            "SEO ready with sitemap, robots.txt, structured data and Google Search Console",
        ],
    },
]

CERTIFICATES = [
    {"Title": "Full Stack Data Science and AI Program (Gold, 83.75%)", "Issuer": "NASSCOM FutureSkills Prime", "Date": "Mar 2026", "Img": "/static/certificates/full-stack-data-science-ai.jpg", "File": "/static/certificates/full-stack-data-science-ai.pdf"},
    {"Title": "Google Analytics Certification", "Issuer": "Google", "Date": "Sep 2026", "Img": "/static/certificates/google-analytics.jpg", "File": "/static/certificates/google-analytics.pdf"},
    {"Title": "Google Data Analysis with Python Specialization", "Issuer": "Google, Coursera", "Date": "Oct 2026", "Img": "/static/certificates/google-data-analysis-python.jpg", "File": "/static/certificates/google-data-analysis-python.pdf"},
    {"Title": "Databases and SQL for Data Science with Python", "Issuer": "IBM, Coursera", "Date": "Oct 2026", "Img": "/static/certificates/databases-sql-python.jpg", "File": "/static/certificates/databases-sql-python.pdf"},
    {"Title": "Business Analytics with Excel", "Issuer": "Microsoft", "Date": "Oct 2026", "Img": "/static/certificates/business-analytics-excel.jpg", "File": "/static/certificates/business-analytics-excel.pdf"},
    {"Title": "GenAI Powered Data Analytics Job Simulation", "Issuer": "Forage", "Date": "Nov 2026", "Img": "/static/certificates/genai-data-analytics-simulation.jpg", "File": "/static/certificates/genai-data-analytics-simulation.pdf"},
    {"Title": "Hello, Python!", "Issuer": "Google, Coursera", "Date": "Oct 2026", "Img": "/static/certificates/hello-python.jpg", "File": "/static/certificates/hello-python.pdf"},
    {"Title": "Functions and Conditional Statements", "Issuer": "Google, Coursera", "Date": "Oct 2026", "Img": "/static/certificates/functions-conditionals.jpg", "File": "/static/certificates/functions-conditionals.pdf"},
    {"Title": "Loops and Strings", "Issuer": "Google, Coursera", "Date": "Oct 2026", "Img": "/static/certificates/loops-strings.jpg", "File": "/static/certificates/loops-strings.pdf"},
    {"Title": "Data Structures in Python", "Issuer": "Google, Coursera", "Date": "Oct 2026", "Img": "/static/certificates/data-structures-python.jpg", "File": "/static/certificates/data-structures-python.pdf"},
    {"Title": "Explore Raw Data", "Issuer": "Google, Coursera", "Date": "Oct 2026", "Img": "/static/certificates/explore-raw-data.jpg", "File": "/static/certificates/explore-raw-data.pdf"},
    {"Title": "Clean Your Data", "Issuer": "Google, Coursera", "Date": "Oct 2026", "Img": "/static/certificates/clean-your-data.jpg", "File": "/static/certificates/clean-your-data.pdf"},
    {"Title": "Introduction to Android Mobile Application Development", "Issuer": "Meta, Coursera", "Date": "Sep 2026", "Img": "/static/certificates/android-app-development.jpg", "File": "/static/certificates/android-app-development.pdf"},
    {"Title": "Programming Fundamentals in Kotlin", "Issuer": "Meta, Coursera", "Date": "Oct 2026", "Img": "/static/certificates/kotlin-fundamentals.jpg", "File": "/static/certificates/kotlin-fundamentals.pdf"},
    {"Title": "Version Control", "Issuer": "Meta, Coursera", "Date": "Sep 2026", "Img": "/static/certificates/version-control.jpg", "File": "/static/certificates/version-control.pdf"},
    {"Title": "Artificial Intelligence Fundamentals", "Issuer": "IBM SkillsBuild", "Date": "Feb 2026", "Img": "/static/certificates/ai-fundamentals.jpg", "File": "/static/certificates/ai-fundamentals.pdf"},
    {"Title": "Project Management Fundamentals", "Issuer": "IBM SkillsBuild", "Date": "Feb 2026", "Img": "/static/certificates/project-management-fundamentals.jpg", "File": "/static/certificates/project-management-fundamentals.pdf"},
    {"Title": "Job Application Essentials", "Issuer": "IBM SkillsBuild", "Date": "Feb 2026", "Img": "/static/certificates/job-application-essentials.jpg", "File": "/static/certificates/job-application-essentials.pdf"},
]

TECH_STACK = [
    ("Java", "#f89820"), ("Python", "#3776ab"), ("Kotlin", "#7f52ff"), ("Android", "#3ddc84"),
    ("SQL", "#00a3d9"), ("MySQL", "#4479a1"), ("MongoDB", "#47a248"), ("Git", "#f05032"),
    ("GitHub", "#ffffff"), ("pandas", "#d4d4d4"), ("NumPy", "#4dabcf"), ("Jupyter", "#f37626"),
    ("Excel", "#21a366"), ("Google Analytics", "#f9ab00"), ("Flask", "#e5e5e5"),
]
