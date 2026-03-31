# Online Examination System - CPU Scheduler Simulator

This is a web-based educational tool built with **Flask (Python)** and **Vanilla JavaScript** that simulates and compares different Operating System CPU Scheduling Algorithms. It allows users to visualize how different scheduling strategies manage processes and allocate CPU time.

## 🚀 Features

- **Algorithm Simulation:** Simulates FCFS (First Come First Serve), SJF (Shortest Job First), and Round Robin algorithms.
- **Dynamic Gantt Charts:** Automatically generates visual Gantt charts for each algorithm's execution sequence.
- **Performance Comparisons:** Offers a unified comparison dashboard showing Average Waiting Time, Turnaround Time, Throughput, and CPU Utilization.
- **Dark/Light Mode:** Full UI theme toggling for accessibility.
- **PDF Report Generation:** One-click export of a highly detailed comparative report using ReportLab.
- **Secure Authentication:** Basic session management to keep process states isolated per user.

## 🛠️ Technology Stack

- **Backend:** Python + Flask
- **Frontend:** HTML5, CSS3 (Modern Glassmorphism Design), Vanilla JavaScript
- **PDF Generation:** Python `reportlab` library

## 📋 Installation and Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Sahithi1346/exam_simulator_sim.git
   ```

2. **Navigate into the project directory:**
   ```bash
   cd exam_scheduler_sim
   ```

3. **Install the required dependencies:**
   Make sure you have Python installed. Then run:
   ```bash
   pip install flask reportlab
   ```

4. **Run the Application:**
   ```bash
   python app.py
   ```

5. **Open your browser:**
   Navigate to `http://127.0.0.1:5000`

### 🔑 Default Login Credentials
- **Username:** `Aurora`
- **Password:** `123456`

## 🖥️ Usage Guide

1. **Add Students (Processes):** You can manually enter a student's name, their arrival time, and burst time. Alternatively, click the **Random Data** button to quickly generate a test scenario.
2. **Configure Round Robin:** Set the Time Quantum for the Round Robin algorithm using the provided input box (e.g., `2`).
3. **Simulate:** Click **Simulate** to generate the charts and dashboards.
4. **Compare:** You can click the individual algorithmic tabs to view specific details or stay on the Comparison tab for the summary graph.
5. **Download:** Click **Export PDF** to download the professional report directly to your desktop.
