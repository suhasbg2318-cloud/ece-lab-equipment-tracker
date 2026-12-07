ECE LAB TRACKER
===============

A beginner-friendly Python Flask project for managing ECE laboratory equipment
and maintenance history using CSV files.

FEATURES
--------
1. Dashboard with equipment counts.
2. Add equipment with a unique serial number.
3. View and search equipment.
4. Update equipment working status.
5. Add maintenance records linked to equipment.
6. View maintenance history.
7. CSV file-based storage (no SQL database required).

REQUIREMENTS
------------
- Python 3.9 or newer
- Flask
- A web browser

HOW TO RUN (WINDOWS)
--------------------
1. Extract the ZIP file.
2. Open the extracted ECE_Lab_Tracker folder.
3. Click the folder address bar, type cmd, and press Enter.
4. Run:

   python -m pip install -r requirements.txt

5. Then run:

   python app.py

6. Open this address in your browser:

   http://127.0.0.1:5000

IMPORTANT
---------
Keep the Command Prompt window open while using the website.
Press Ctrl + C in Command Prompt to stop the server.

DATA FILES
----------
equipment.csv     Stores equipment information.
maintenance.csv   Stores maintenance and repair history.

The CSV files are created automatically the first time the app runs.
Do not delete them if you want to keep your saved records.

DEMO SUGGESTION
---------------
Add a few sample items such as:
- ECE-PC-001 / Desktop Computer / Computer / Lab 1 / Working
- ECE-DK-002 / Digital Trainer Kit / Hardware Kit / Lab 2 / Under Maintenance
- ECE-CRO-003 / CRO / Measuring Instrument / Lab 1 / Not Working

Then add a maintenance record for one of the registered serial numbers.
