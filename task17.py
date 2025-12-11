import csv
import json
import os

# ---------- FILE NAMES ----------
PATIENTS_CSV = "patients.csv"
PATIENTS_JSON = "patients_backup.json"
APPT_JSON = "appointments_backup.json"
AUDIT_LOG = "audit.log"

# ---------- DATA ----------
patients = {}          # {id: {...}}
appointments = []      # [(date, time, doctor, patient_id)]


# ---------- CREATE CSV IF NOT EXISTS ----------
def create_csv_if_missing():
    if not os.path.exists(PATIENTS_CSV):
        with open(PATIENTS_CSV, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "name", "diagnosis", "medications"])  # header
            writer.writerow([1, "Rahul", "Flu", "Paracetamol"])
            writer.writerow([2, "Anita", "Diabetes", "Metformin"])
            writer.writerow([3, "Imran", "Asthma", "Inhaler"])
        print("patients.csv created with sample data.")


# ---------- AUDIT LOG ----------
def log(action):
    with open(AUDIT_LOG, "a") as f:
        f.write(action + "\n")


# ---------- LOAD PATIENTS ----------
def load_patients():
    if not os.path.exists(PATIENTS_CSV):
        print("CSV not found.")
        return

    with open(PATIENTS_CSV, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            pid = int(row["id"])
            patients[pid] = {
                "name": row["name"],
                "diagnosis": row["diagnosis"],
                "medications": row["medications"],
            }


# ---------- LIST PATIENTS ----------
def list_patients():
    if not patients:
        print("No patients found.")
        return

    print("\n------------------ PATIENT LIST ------------------")
    for pid, info in patients.items():
        print(f"ID: {pid}, Name: {info['name']}, "
              f"Diagnosis: {info['diagnosis']}, Medications: {info['medications']}")
    print("--------------------------------------------------")


# ---------- ADD PATIENT ----------
def add_patient():
    pid = int(input("Enter patient ID: "))
    if pid in patients:
        print("This ID already exists.")
        return

    name = input("Name: ")
    diag = input("Diagnosis: ")
    meds = input("Medications: ")

    patients[pid] = {"name": name, "diagnosis": diag, "medications": meds}
    log(f"Added patient {pid}")
    print("Patient added.")


# ---------- SCHEDULE APPOINTMENT ----------
def schedule():
    date = input("Date (e.g. 2025-12-10): ")
    time = input("Time (e.g. 10:00): ")
    doctor = input("Doctor: ")
    pid = int(input("Patient ID: "))

    if pid not in patients:
        print("Patient not found.")
        return

    for a in appointments:
        if a[0] == date and a[1] == time and a[2] == doctor:
            print("Doctor busy at this time.")
            return

    appt = (date, time, doctor, pid)
    appointments.append(appt)
    log(f"Scheduled {appt}")
    print("Appointment scheduled.")


# ---------- CANCEL APPOINTMENT ----------
def cancel():
    date = input("Date (e.g. 2025-12-10): ")
    time = input("Time (e.g. 10:00): ")
    doctor = input("Doctor: ")
    pid = int(input("Patient ID: "))

    appt = (date, time, doctor, pid)

    if appt in appointments:
        appointments.remove(appt)
        log(f"Canceled {appt}")
        print("Appointment canceled.")
    else:
        print("Appointment not found.")


# ---------- REPORT (BY DIAGNOSIS) ----------
def report():
    if not patients:
        print("No patients for report.")
        return

    groups = {}   # {"Flu": [1, 5], ...}

    for pid, info in patients.items():
        d = info["diagnosis"]
        groups.setdefault(d, []).append(pid)

    print("\n-------------- DIAGNOSIS REPORT --------------")
    for d, plist in groups.items():
        print(f"Diagnosis: {d} -> Patient IDs: {plist}")
    print("----------------------------------------------")


# ---------- BACKUP ----------
def backup():
    json.dump(patients, open(PATIENTS_JSON, "w"))
    json.dump(appointments, open(APPT_JSON, "w"))
    log("Backup created")
    print("Backup saved.")


# ---------- RESTORE ----------
def restore():
    try:
        data1 = json.load(open(PATIENTS_JSON, "r"))
        data2 = json.load(open(APPT_JSON, "r"))

        patients.clear()
        patients.update(data1)

        appointments.clear()
        for a in data2:
            appointments.append(tuple(a))

        print("Data restored.")
    except:
        print("Restore failed (maybe backup files missing or corrupted).")


# ---------- ROLLBACK LAST 3 ----------
def rollback():
    if not os.path.exists(AUDIT_LOG):
        print("No log file found.")
        return

    with open(AUDIT_LOG, "r") as f:
        lines = f.readlines()

    if len(lines) == 0:
        print("No actions to rollback.")
        return

    last3 = lines[-3:]

    print("\n----------- ROLLBACK (LAST 3 ACTIONS) -----------")
    for l in last3:
        print("Undo:", l.strip())
    print("-------------------------------------------------")

    with open(AUDIT_LOG, "w") as f:
        f.writelines(lines[:-3])


# ---------- LIST APPOINTMENTS ----------
def list_appointments():
    if not appointments:
        print("No appointments.")
        return

    print("\n---------------- APPOINTMENTS ----------------")
    for date, time, doctor, pid in appointments:
        name = patients.get(pid, {}).get("name", "Unknown")
        print(f"Date: {date}, Time: {time}, Doctor: {doctor}, "
              f"Patient ID: {pid}, Name: {name}")
    print("---------------------------------------------")


# ---------- MENU ----------
def menu():
    print("""
================== HOSPITAL MANAGEMENT SYSTEM ==================

1. List all patients
2. Add new patient
3. Schedule appointment
4. Cancel appointment
5. Show diagnosis-wise report
6. Backup data
7. Restore data
8. Rollback last 3 actions
9. List all appointments
0. Exit program

================================================================
""")


# ---------- MAIN ----------
create_csv_if_missing()
load_patients()

while True:
    menu()
    c = input("Enter your choice: ")

    if c == "1":
        list_patients()
    elif c == "2":
        add_patient()
    elif c == "3":
        schedule()
    elif c == "4":
        cancel()
    elif c == "5":
        report()
    elif c == "6":
        backup()
    elif c == "7":
        restore()
    elif c == "8":
        rollback()
    elif c == "9":
        list_appointments()
    elif c == "0":
        print("Exiting program...")
        break
    else:
        print("Invalid choice. Please try again.")
