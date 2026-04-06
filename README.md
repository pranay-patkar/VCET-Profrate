# 🎓 VCET Profrate

**VCET Profrate** is a retro-futuristic, brutalist-styled web application built for students to discover, rate, and review their college professors. Designed with a striking "Tomorrow Remembered" aesthetic, the platform features role-based access control, interactive data visualization, and dynamic theming.

## ✨ Key Features

* **Role-Based Authentication:**
  * **Students:** Have full access to add new professors, submit ratings, and write reviews.
  * **Faculty:** Are granted "View-Only" access to maintain the integrity of the rating system.
* **Retro-Futuristic UI:** A unique brutalist design using stark borders, warm beige tones, and vivid red accents, fully responsive across all devices.
* **Interactive Analytics:** Real-time horizontal bar charts (powered by Chart.js) showing the distribution of 1 to 5-star ratings for each professor.
* **Dark/Light Mode:** Seamlessly toggle between light mode and a deep, high-contrast dark mode. The charts dynamically update their colors to match the active theme.
* **Smart Search:** Instantly filter the directory of professors by name.
* **Zero-Config Database:** Uses an embedded SQLite database that automatically creates tables and seeds itself with initial mock data (VCET faculty) on its first run.

## 🛠️ Technology Stack

* **Backend:** Python, Flask
* **Database:** SQLite3 (Built-in)
* **Frontend:** HTML5, Tailwind CSS (via CDN)
* **Data Visualization:** Chart.js (via CDN)
* **Fonts:** Google Fonts (Inter)

## 🔐 Demo Credentials

When logging into the application, use the following credentials to experience the different access levels:

* **Student Account (Full Access):** `student@vcet.edu.in`
* **Faculty Account (View-Only):** `faculty@vcet.edu.in`

---

## 🚀 Detailed Installation Guide

Because this is a Python web server application, it requires a local Python environment to run. Follow these steps carefully to set it up on any Windows or Mac computer.

### Prerequisites

You must have Python installed on your computer.

1. Go to [python.org/downloads](https://www.python.org/downloads/) and download the latest version.
2. **CRITICAL STEP (Windows users):** During the installation setup, check the box at the very bottom that says **"Add python.exe to PATH"** before clicking "Install Now".

### Step-by-Step Instructions

**Step 1: Save the Project File**
1. Create a new folder on your computer (e.g., name it `VCET_Profrate`).
2. Save the provided Python code inside this folder as a file exactly named `app.py`.

**Step 2: Open your Terminal or Command Prompt**
* **Windows:** Press the `Start` button, type `cmd`, and press `Enter`.
* **Mac:** Press `Command + Space`, type `Terminal`, and press `Enter`.

**Step 3: Navigate to your Project Folder**
Use the `cd` (change directory) command to navigate to the folder where you saved `app.py`.
```bash
# Example if saved on your Desktop:
cd Desktop/VCET_Profrate
