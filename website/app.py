from flask import Flask, render_template, request, redirect, url_for, flash
import csv
from pathlib import Path
from datetime import date, datetime
import uuid

app = Flask(__name__)
app.secret_key = "ece-lab-tracker-change-this-key"

BASE_DIR = Path(__file__).resolve().parent
EQUIPMENT_FILE = BASE_DIR / "equipment.csv"
MAINTENANCE_FILE = BASE_DIR / "maintenance.csv"

EQUIPMENT_FIELDS = [
    "serial_number", "equipment_name", "category", "location",
    "status", "date_added", "notes"
]
MAINTENANCE_FIELDS = [
    "record_id", "serial_number", "maintenance_date",
    "issue", "action_taken", "technician"
]
VALID_STATUSES = ["Working", "Under Maintenance", "Not Working"]


def ensure_files():
    """Create the CSV files with headers if they do not exist."""
    for path, fields in [
        (EQUIPMENT_FILE, EQUIPMENT_FIELDS),
        (MAINTENANCE_FILE, MAINTENANCE_FIELDS),
    ]:
        if not path.exists():
            with path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writeheader()


def read_csv(path):
    with path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def find_equipment(serial_number):
    return next(
        (item for item in read_csv(EQUIPMENT_FILE)
         if item["serial_number"].lower() == serial_number.lower()),
        None
    )


@app.route("/")
def dashboard():
    equipment = read_csv(EQUIPMENT_FILE)
    maintenance = read_csv(MAINTENANCE_FILE)
    counts = {
        "total": len(equipment),
        "working": sum(item["status"] == "Working" for item in equipment),
        "maintenance": sum(item["status"] == "Under Maintenance" for item in equipment),
        "not_working": sum(item["status"] == "Not Working" for item in equipment),
    }
    recent = sorted(
        maintenance,
        key=lambda item: item.get("maintenance_date", ""),
        reverse=True
    )[:5]
    return render_template(
        "index.html", counts=counts, recent=recent,
        equipment=equipment[:5]
    )


@app.route("/equipment")
def equipment_list():
    search = request.args.get("search", "").strip().lower()
    equipment = read_csv(EQUIPMENT_FILE)
    if search:
        equipment = [
            item for item in equipment
            if search in item["serial_number"].lower()
            or search in item["equipment_name"].lower()
            or search in item["category"].lower()
        ]
    return render_template("equipment.html", equipment=equipment, search=search)


@app.route("/equipment/add", methods=["GET", "POST"])
def add_equipment():
    if request.method == "POST":
        serial = request.form.get("serial_number", "").strip()
        name = request.form.get("equipment_name", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        status = request.form.get("status", "")
        notes = request.form.get("notes", "").strip()

        if not all([serial, name, category, location, status]):
            flash("Please complete all required fields.", "error")
        elif status not in VALID_STATUSES:
            flash("Please choose a valid working status.", "error")
        elif find_equipment(serial):
            flash("That serial number is already registered.", "error")
        else:
            rows = read_csv(EQUIPMENT_FILE)
            rows.append({
                "serial_number": serial,
                "equipment_name": name,
                "category": category,
                "location": location,
                "status": status,
                "date_added": date.today().isoformat(),
                "notes": notes,
            })
            write_csv(EQUIPMENT_FILE, EQUIPMENT_FIELDS, rows)
            flash("Equipment added successfully.", "success")
            return redirect(url_for("equipment_list"))

    return render_template("add_equipment.html", statuses=VALID_STATUSES)


@app.route("/equipment/<serial_number>/status", methods=["POST"])
def update_status(serial_number):
    new_status = request.form.get("status", "")
    if new_status not in VALID_STATUSES:
        flash("Invalid status selected.", "error")
        return redirect(url_for("equipment_list"))

    rows = read_csv(EQUIPMENT_FILE)
    found = False
    for item in rows:
        if item["serial_number"].lower() == serial_number.lower():
            item["status"] = new_status
            found = True
            break

    if found:
        write_csv(EQUIPMENT_FILE, EQUIPMENT_FIELDS, rows)
        flash("Equipment status updated.", "success")
    else:
        flash("Equipment was not found.", "error")
    return redirect(url_for("equipment_list"))


@app.route("/maintenance")
def maintenance_list():
    records = sorted(
        read_csv(MAINTENANCE_FILE),
        key=lambda item: item.get("maintenance_date", ""),
        reverse=True
    )
    return render_template("maintenance.html", records=records)


@app.route("/maintenance/add", methods=["GET", "POST"])
def add_maintenance():
    equipment = read_csv(EQUIPMENT_FILE)
    if request.method == "POST":
        serial = request.form.get("serial_number", "").strip()
        maintenance_date = request.form.get("maintenance_date", "").strip()
        issue = request.form.get("issue", "").strip()
        action = request.form.get("action_taken", "").strip()
        technician = request.form.get("technician", "").strip()

        if not all([serial, maintenance_date, issue, action, technician]):
            flash("Please complete all maintenance fields.", "error")
        elif not find_equipment(serial):
            flash("Select a serial number that exists in the equipment list.", "error")
        else:
            records = read_csv(MAINTENANCE_FILE)
            records.append({
                "record_id": str(uuid.uuid4())[:8].upper(),
                "serial_number": serial,
                "maintenance_date": maintenance_date,
                "issue": issue,
                "action_taken": action,
                "technician": technician,
            })
            write_csv(MAINTENANCE_FILE, MAINTENANCE_FIELDS, records)
            flash("Maintenance record saved.", "success")
            return redirect(url_for("maintenance_list"))

    return render_template(
        "add_maintenance.html",
        equipment=equipment,
        today=date.today().isoformat()
    )


if __name__ == "__main__":
    ensure_files()
    app.run(debug=True)
