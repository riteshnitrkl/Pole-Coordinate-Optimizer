Pole Coordinate Optimizer

Internship Project (3rd Year , CSE , NIT Rourkela)
Software Engineer Intern at Nepal Telecom 

https://pole-coordinate-optimizer.onrender.com

A Streamlit-based web application for detecting and removing duplicate or near-duplicate pole coordinates from CSV or Excel files using geospatial clustering.

Overview

During field surveys, pole coordinates may be recorded multiple times due to GPS inaccuracies, repeated surveys, or data entry errors. This application automatically identifies poles that are within a configurable distance threshold and removes duplicates while preserving unique pole locations.

Features

* Upload CSV or Excel files (.csv, .xlsx)
* Detect duplicate pole coordinates using DBSCAN clustering
* Configurable duplicate distance threshold (1–100 meters)
* Interactive Streamlit user interface
* Download cleaned output as CSV
* Processing statistics and cleaning report
* Fast and scalable for large survey datasets

Technology Stack

* Python 3.11
* Streamlit
* Pandas
* NumPy
* Scikit-Learn (DBSCAN)
* GeoPy

Project Structure

Pole Optimizer App/
│
├── streamlit_app.py      # Streamlit frontend
├── optimizer.py          # Duplicate removal logic
├── app.py                # Flask API version (optional)
├── requirements.txt
├── render.yaml
├── uploads/
├── output/
└── README.md

Input Format

The uploaded file must contain the following columns:

Latitude	Longitude
26.90091	85.17712
26.90061	85.17745
26.84765	85.23834

Supported formats:

* CSV (.csv)
* Excel (.xlsx)

How It Works

1. Upload a CSV or Excel file.
2. Select a duplicate distance threshold.
3. The application converts coordinates into geographic points.
4. DBSCAN clustering groups poles within the specified radius.
5. One representative pole is retained from each cluster.
6. The cleaned dataset is generated and made available for download.

Installation

Clone the repository:

git clone <repository-url>
cd pole-coordinate-optimizer

Create and activate a virtual environment:

macOS/Linux

python3 -m venv venv
source venv/bin/activate

Windows

python -m venv venv
venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Running Locally

Start the Streamlit application:

streamlit run streamlit_app.py

Open your browser:

http://localhost:8501

Deployment on Render

Create render.yaml

services:
  - type: web
    name: pole-coordinate-optimizer
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: streamlit run streamlit_app.py --server.port=$PORT --server.address=0.0.0.0

Deploy Steps

1. Push the project to GitHub.
2. Sign in to Render.
3. Create a new Web Service.
4. Connect your GitHub repository.
5. Deploy the application.

Sample Output

{
  "original_points": 35,
  "cleaned_points": 30,
  "removed_duplicates": 5,
  "unique_clusters": 30,
  "max_distance_threshold_m": 30
}

Use Cases

* Telecom network planning
* GIS data cleaning
* Fiber route surveys
* Utility pole inventory management
* Infrastructure asset management

Future Enhancements

* Interactive map visualization
* Excel output download
* Duplicate location reporting
* Cluster visualization
* GIS shapefile support
* Batch file processing

Author

Ritesh Kumar Chaurasiya

Computer Science and Engineering
National Institute of Technology Rourkela

License

This project is released under the MIT License.
