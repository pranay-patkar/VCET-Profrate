🎓 VCET Profrate

VCET Profrate is a retro-futuristic, brutalist-styled web application built for students to discover, rate, and review their college professors. Designed with a striking "Tomorrow Remembered" aesthetic, the platform features role-based access control, interactive data visualization, and dynamic theming.

✨ Key Features

Role-Based Authentication: - Students have full access to add new professors, submit ratings, and write reviews.

Faculty are granted "View-Only" access to maintain the integrity of the rating system.

Retro-Futuristic UI: A unique brutalist design using stark borders, warm beige tones, and vivid red accents, fully responsive across all devices.

Interactive Analytics: Real-time horizontal bar charts (powered by Chart.js) showing the distribution of 1 to 5-star ratings for each professor.

Dark/Light Mode: Seamlessly toggle between light mode and a deep, high-contrast dark mode. The charts dynamically update their colors to match the active theme.

Smart Search: Instantly filter the directory of professors by name.

Zero-Config Database: Uses an embedded SQLite database that automatically creates tables and seeds itself with initial mock data (VCET faculty) on its first run.

🛠️ Technology Stack

Backend: Python, Flask

Database: SQLite3 (Built-in)

Frontend: HTML5, Tailwind CSS (via CDN)

Data Visualization: Chart.js (via CDN)

Fonts: Google Fonts (Inter)

🔐 Demo Credentials

When logging into the application, use the following credentials to experience the different access levels:

Student Account (Full Access): student@vcet.edu.in

Faculty Account (View-Only): faculty@vcet.edu.in

🚀 How to Run the Application

Because this is a Python web server application, it requires a local Python environment to run. Follow these steps carefully:

Prerequisites

You must have Python installed on your computer.

Go to python.org/downloads and download the latest version.

CRITICAL STEP (Windows users): During the installation setup, check the box at the very bottom that says "Add python.exe to PATH" before clicking "Install Now".

Step-by-Step Instructions

Step 1: Save the project file
Create a new folder on your computer (e.g., VCET_Profrate). Save the provided Python code inside this folder as a file named app.py.

Step 2: Open your Terminal / Command Prompt

Windows: Press the Start button, type cmd, and press Enter.

Mac: Press Command + Space, type Terminal, and press Enter.

Step 3: Navigate to your project folder
Use the cd (change directory) command to navigate to the folder where you saved app.py.

# Example:
cd Desktop/VCET_Profrate


Step 4: Install Flask
The application requires the Flask web framework. Install it by running the following command:

pip install flask


(Note: Mac users might need to type pip3 install flask)

Step 5: Start the Server
Once Flask is installed, run the application using Python:

python app.py


(Mac users: python3 app.py)

You should see output in your terminal indicating that the server is running and that the database is being seeded with mock professors.

Step 6: View the Website
Leave the terminal window open and running. Open any web browser (Chrome, Edge, Safari) and navigate to the local server address:

[http://127.0.0.1:5000](http://127.0.0.1:5000)


🔄 Resetting the Database

If you ever want to wipe all custom data and reset the app back to the default list of VCET professors and mock reviews:

Stop the server in your terminal (press Ctrl + C).

Delete the professors.db file located in your project folder.

Run python app.py again. The application will detect the missing database, recreate it, and inject the original mock data.
