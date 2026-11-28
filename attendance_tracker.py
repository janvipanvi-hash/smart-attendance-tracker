
"""
Smart Attendance Tracker and Planner
Course: Computational Thinking and Programming (2026CSAE100)

Records attendance for many subjects, saves it in attendance.csv,
and tells the student how many classes to attend (or can safely miss)
to stay at the target percentage.
"""

import csv
import math
from datetime import datetime

import os
FILE_NAME = os.path.join(os.path.expanduser("~"), "attendance.csv")
REPORT_NAME = "report.txt"
TARGET = 75  # minimum attendance percentage


# ---------- File handling ----------

def load_records():
    """Read all records from the CSV file into a list of dictionaries."""
    records = []
    if not os.path.exists(FILE_NAME):
        return records
    try:
        with open(FILE_NAME, "r", newline="") as f:
            for row in csv.DictReader(f):
                records.append({"subject": row["subject"],
                                "date": row["date"],
                                "status": row["status"]})
    except (OSError, KeyError):
        print("Could not read the file properly. Starting with empty data.")
        return []
    return records


def save_records(records):
    """Write all records to the CSV file."""
    with open(FILE_NAME, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["subject", "date", "status"])
        writer.writeheader()
        writer.writerows(records)


# ---------- Input with validation ----------

def get_subject():
    while True:
        name = input("Subject name: ").strip().title()
        if name:
            return name
        print("Subject name cannot be empty.")


def get_date():
    while True:
        text = input("Date (DD-MM-YYYY): ").strip()
        try:
            datetime.strptime(text, "%d-%m-%Y")
            return text
        except ValueError:
            print("Invalid date. Example of a valid date: 25-11-2026")


def get_status():
    while True:
        s = input("Status - P (present) or A (absent): ").strip().upper()
        if s in ("P", "A"):
            return s
        print("Please type only P or A.")


# ---------- Calculation ----------

def calculate(subject, records):
    """Return (total, attended, percentage) for one subject."""
    total = 0
    attended = 0
    for r in records:
        if r["subject"] == subject:
            total += 1
            if r["status"] == "P":
                attended += 1
    percentage = 0 if total == 0 else attended * 100 / total
    return total, attended, percentage


def classify(percentage):
    if percentage >= TARGET + 10:
        return "SAFE"
    elif percentage >= TARGET:
        return "WARNING"
    return "DANGER"


def planner(attended, total):
    """Return advice text on classes needed / classes that can be missed."""
    percentage = 0 if total == 0 else attended * 100 / total
    if percentage >= TARGET:
        can_miss = math.floor((100 * attended - TARGET * total) / TARGET)
        return f"You can safely miss {can_miss} more class(es)."
    if TARGET == 100:
        return "The target can no longer be reached."
    needed = math.ceil((TARGET * total - 100 * attended) / (100 - TARGET))
    return f"Attend the next {needed} class(es) in a row."


def rank_subjects(records):
    """Return (list of results sorted by risk, overall percentage)."""
    subjects = []
    for r in records:
        if r["subject"] not in subjects:
            subjects.append(r["subject"])

    results = []
    for sub in subjects:
        total, attended, pct = calculate(sub, records)
        results.append({"subject": sub, "total": total, "attended": attended,
                        "percentage": pct, "status": classify(pct)})

    results.sort(key=lambda x: x["percentage"])  # lowest first = most at risk

    all_total = sum(x["total"] for x in results)
    all_attended = sum(x["attended"] for x in results)
    overall = 0 if all_total == 0 else all_attended * 100 / all_total
    return results, overall


# ---------- Menu options ----------

def add_record(records):
    print("\n--- Add Class Record ---")
    subject = get_subject()
    date = get_date()
    status = get_status()
    records.append({"subject": subject, "date": date, "status": status})
    save_records(records)
    print("Record added and saved.")


def view_summary(records):
    print("\n--- Attendance Summary ---")
    if not records:
        print("No records yet. Add some first.")
        return
    results, overall = rank_subjects(records)
    print(f"{'Subject':<20}{'Attended':<10}{'Total':<8}{'Percent':<10}Status")
    print("-" * 56)
    for x in results:
        print(f"{x['subject']:<20}{x['attended']:<10}{x['total']:<8}"
              f"{x['percentage']:<10.1f}{x['status']}")
    print("-" * 56)
    print(f"Overall attendance: {overall:.1f}%  (target {TARGET}%)")


def view_planner(records):
    print("\n--- Subject Planner ---")
    if not records:
        print("No records yet. Add some first.")
        return
    results, _ = rank_subjects(records)
    for x in results:
        print(f"{x['subject']} ({x['percentage']:.1f}%): "
              f"{planner(x['attended'], x['total'])}")


def generate_report(records):
    print("\n--- Generate Report ---")
    if not records:
        print("No records yet. Add some first.")
        return
    results, overall = rank_subjects(records)
    danger = []
    with open(REPORT_NAME, "w") as f:
        f.write("ATTENDANCE REPORT\n")
        f.write(f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}\n")
        f.write(f"Overall attendance: {overall:.1f}% (target {TARGET}%)\n")
        f.write("=" * 45 + "\n")
        for x in results:
            f.write(f"Subject : {x['subject']}\n")
            f.write(f"Attended: {x['attended']} / {x['total']} "
                    f"({x['percentage']:.1f}%)\n")
            f.write(f"Status  : {x['status']}\n")
            f.write(f"Advice  : {planner(x['attended'], x['total'])}\n")
            f.write("-" * 45 + "\n")
            if x["status"] == "DANGER":
                danger.append(x["subject"])
        if danger:
            f.write("Subjects in DANGER: " + ", ".join(danger) + "\n")
        else:
            f.write("No subjects in DANGER. Keep it up!\n")
    print(f"Report saved to {REPORT_NAME}")


# ---------- Main program ----------

def main():
    records = load_records()
    while True:
        print("\n===== SMART ATTENDANCE TRACKER =====")
        print("1. Add class record")
        print("2. View attendance summary")
        print("3. View subject planner")
        print("4. Generate report")
        print("5. Exit")
        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            add_record(records)
        elif choice == "2":
            view_summary(records)
        elif choice == "3":
            view_planner(records)
        elif choice == "4":
            generate_report(records)
        elif choice == "5":
            save_records(records)
            print("Data saved. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()