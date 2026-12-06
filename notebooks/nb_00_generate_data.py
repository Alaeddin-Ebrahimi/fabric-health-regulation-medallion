# nb_00_generate_data
# Synthetic health regulation dataset generator for a Fabric lakehouse.
# Readable version of the notebook cell (the Fabric copy holds the same code compressed into one exec line).
# Run it in a Fabric notebook with the lakehouse attached as default.

import csv
import json
import random
from pathlib import Path
from datetime import datetime, timedelta

# ============================================================
# CONFIGURATION
# ============================================================

random.seed(42)

BASE_FOLDER = Path("/lakehouse/default/Files/health_regulation_data")

NUM_PRACTITIONERS = 10000
NUM_NOTIFICATIONS = 30000
NUM_INCREMENTAL_DAYS = 30

START_DATE = datetime(2018, 1, 1)
INCREMENTAL_START = datetime(2026, 1, 1)

# ============================================================
# REFERENCE DATA
# ============================================================

FIRST_NAMES = [
    "Emma", "Olivia", "Charlotte", "Amelia", "Mia",
    "Sophia", "Isabella", "Grace", "Ella", "Ava",
    "Liam", "Noah", "Oliver", "Jack", "William",
    "Henry", "Lucas", "James", "Thomas", "Ethan",
    "Sarah", "Michael", "Emily", "David", "Jessica",
    "Daniel", "Rebecca", "Andrew", "Laura", "Matthew"
]

LAST_NAMES = [
    "Smith", "Jones", "Williams", "Brown", "Wilson",
    "Taylor", "Johnson", "White", "Martin", "Anderson",
    "Thompson", "Walker", "Harris", "Lee", "Ryan",
    "Roberts", "Green", "Hall", "King", "Wright",
    "Young", "Evans", "Scott", "Turner", "Hill"
]

PROFESSIONS = [
    "Medical Practitioner",
    "Nurse",
    "Midwife",
    "Pharmacist",
    "Psychologist",
    "Physiotherapist",
    "Dentist",
    "Occupational Therapist",
    "Paramedic",
    "Optometrist"
]

STATES = [
    "VIC",
    "NSW",
    "QLD",
    "WA",
    "SA",
    "TAS",
    "ACT",
    "NT"
]

REGISTRATION_TYPES = [
    "General",
    "Specialist",
    "Limited",
    "Provisional",
    "Non-Practising"
]

REGISTRATION_STATUSES = [
    "Active",
    "Active",
    "Active",
    "Active",
    "Suspended",
    "Expired",
    "Cancelled",
    "Conditions"
]

NOTIFICATION_CATEGORIES = [
    "Clinical Practice",
    "Professional Conduct",
    "Medication Management",
    "Documentation",
    "Advertising",
    "Boundary Violation",
    "Impairment",
    "Communication",
    "Privacy",
    "Record Keeping"
]

SEVERITIES = [
    "Low",
    "Medium",
    "High",
    "Critical"
]

NOTIFICATION_STATUSES = [
    "Open",
    "Under Assessment",
    "Under Investigation",
    "Closed"
]

INVESTIGATION_OUTCOMES = [
    "No Further Action",
    "Warning",
    "Conditions Imposed",
    "Suspension",
    "Cancellation",
    "Ongoing"
]

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def random_date(start, end):
    """Return a random datetime between two dates."""
    delta = end - start
    return start + timedelta(
        days=random.randint(0, max(delta.days, 1))
    )


def date_string(dt):
    return dt.strftime("%Y-%m-%d")


def ensure_folder(path):
    Path(path).mkdir(parents=True, exist_ok=True)


def write_csv(path, rows, fieldnames):
    ensure_folder(Path(path).parent)

    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )
        writer.writeheader()
        writer.writerows(rows)


# ============================================================
# GENERATE PRACTITIONERS
# ============================================================

print("Generating practitioners...")

practitioners = []

for i in range(1, NUM_PRACTITIONERS + 1):

    practitioner_id = f"P{i:07d}"

    registration_date = random_date(
        START_DATE,
        datetime(2025, 12, 31)
    )

    practitioners.append({
        "PractitionerID": practitioner_id,
        "FirstName": random.choice(FIRST_NAMES),
        "LastName": random.choice(LAST_NAMES),
        "Profession": random.choice(PROFESSIONS),
        "State": random.choice(STATES),
        "RegistrationStatus": random.choice(
            REGISTRATION_STATUSES
        ),
        "RegistrationDate": date_string(registration_date),
        "LastUpdated": date_string(
            random_date(
                registration_date,
                datetime(2025, 12, 31)
            )
        )
    })


# ============================================================
# GENERATE REGISTRATIONS
# ============================================================

print("Generating registrations...")

registrations = []

for i, practitioner in enumerate(practitioners, start=1):

    start_date = datetime.strptime(
        practitioner["RegistrationDate"],
        "%Y-%m-%d"
    )

    expiry_date = start_date + timedelta(
        days=random.choice([365, 730, 1095])
    )

    registrations.append({
        "RegistrationID": f"R{i:08d}",
        "PractitionerID": practitioner["PractitionerID"],
        "Profession": practitioner["Profession"],
        "RegistrationType": random.choice(
            REGISTRATION_TYPES
        ),
        "StartDate": date_string(start_date),
        "ExpiryDate": date_string(expiry_date),
        "Status": practitioner["RegistrationStatus"],
        "LastUpdated": date_string(
            random_date(
                start_date,
                datetime(2025, 12, 31)
            )
        )
    })


# Add extra historical registrations
for i in range(1, 5001):

    practitioner = random.choice(practitioners)

    start_date = random_date(
        datetime(2018, 1, 1),
        datetime(2023, 12, 31)
    )

    expiry_date = start_date + timedelta(days=730)

    registrations.append({
        "RegistrationID": f"RH{i:08d}",
        "PractitionerID": practitioner["PractitionerID"],
        "Profession": practitioner["Profession"],
        "RegistrationType": random.choice(
            REGISTRATION_TYPES
        ),
        "StartDate": date_string(start_date),
        "ExpiryDate": date_string(expiry_date),
        "Status": random.choice(
            ["Expired", "Cancelled", "Active"]
        ),
        "LastUpdated": date_string(expiry_date)
    })


# ============================================================
# GENERATE NOTIFICATIONS
# ============================================================

print("Generating notifications...")

notifications = []

for i in range(1, NUM_NOTIFICATIONS + 1):

    practitioner = random.choice(practitioners)

    notification_date = random_date(
        datetime(2020, 1, 1),
        datetime(2025, 12, 31)
    )

    severity = random.choices(
        SEVERITIES,
        weights=[40, 35, 20, 5],
        k=1
    )[0]

    status = random.choices(
        NOTIFICATION_STATUSES,
        weights=[15, 15, 25, 45],
        k=1
    )[0]

    notifications.append({
        "NotificationID": f"N{i:08d}",
        "PractitionerID": practitioner["PractitionerID"],
        "NotificationDate": date_string(notification_date),
        "Category": random.choice(
            NOTIFICATION_CATEGORIES
        ),
        "Severity": severity,
        "Status": status,
        "State": practitioner["State"],
        "Profession": practitioner["Profession"],
        "LastUpdated": date_string(
            random_date(
                notification_date,
                datetime(2025, 12, 31)
            )
        )
    })


# ============================================================
# GENERATE INVESTIGATIONS
# ============================================================

print("Generating investigations...")

investigations = []

investigation_notifications = [
    n for n in notifications
    if n["Status"] in [
        "Under Investigation",
        "Closed"
    ]
]

for i, notification in enumerate(
    investigation_notifications[:20000],
    start=1
):

    start_date = datetime.strptime(
        notification["NotificationDate"],
        "%Y-%m-%d"
    ) + timedelta(
        days=random.randint(1, 30)
    )

    if notification["Status"] == "Under Investigation":

        end_date = ""
        outcome = "Ongoing"

    else:

        duration = random.randint(10, 365)

        end_dt = start_date + timedelta(
            days=duration
        )

        end_date = date_string(end_dt)

        outcome = random.choice(
            INVESTIGATION_OUTCOMES[:-1]
        )

    action_map = {
        "No Further Action": "None",
        "Warning": "Formal Warning",
        "Conditions Imposed": "Conditions Added",
        "Suspension": "Registration Suspended",
        "Cancellation": "Registration Cancelled",
        "Ongoing": "Pending"
    }

    investigations.append({
        "InvestigationID": f"I{i:08d}",
        "NotificationID": notification["NotificationID"],
        "PractitionerID": notification["PractitionerID"],
        "StartDate": date_string(start_date),
        "EndDate": end_date,
        "Outcome": outcome,
        "ActionTaken": action_map[outcome],
        "LastUpdated": (
            end_date
            if end_date
            else "2025-12-31"
        )
    })


# ============================================================
# ADD DELIBERATELY BAD DATA
# BRONZE/SILVER PRACTICE
# ============================================================

print("Adding data quality problems...")

# Duplicate practitioner
practitioners.append(practitioners[0].copy())

# Null / blank profession
bad_record = practitioners[10].copy()
bad_record["PractitionerID"] = "P_BAD_001"
bad_record["Profession"] = ""
practitioners.append(bad_record)

# Inconsistent state
bad_record = practitioners[20].copy()
bad_record["PractitionerID"] = "P_BAD_002"
bad_record["State"] = "Victoria"
practitioners.append(bad_record)

# Inconsistent status
bad_record = practitioners[30].copy()
bad_record["PractitionerID"] = "P_BAD_003"
bad_record["RegistrationStatus"] = "active"
practitioners.append(bad_record)

# Future notification date
bad_notification = notifications[0].copy()
bad_notification["NotificationID"] = "N_BAD_FUTURE"
bad_notification["NotificationDate"] = "2030-01-01"
notifications.append(bad_notification)

# ============================================================
# WRITE INITIAL CSV FILES
# ============================================================

print("Writing initial load files...")

initial_folder = BASE_FOLDER / "initial_load"

write_csv(
    initial_folder / "practitioners.csv",
    practitioners,
    [
        "PractitionerID",
        "FirstName",
        "LastName",
        "Profession",
        "State",
        "RegistrationStatus",
        "RegistrationDate",
        "LastUpdated"
    ]
)

write_csv(
    initial_folder / "registrations.csv",
    registrations,
    [
        "RegistrationID",
        "PractitionerID",
        "Profession",
        "RegistrationType",
        "StartDate",
        "ExpiryDate",
        "Status",
        "LastUpdated"
    ]
)

write_csv(
    initial_folder / "notifications.csv",
    notifications,
    [
        "NotificationID",
        "PractitionerID",
        "NotificationDate",
        "Category",
        "Severity",
        "Status",
        "State",
        "Profession",
        "LastUpdated"
    ]
)

write_csv(
    initial_folder / "investigations.csv",
    investigations,
    [
        "InvestigationID",
        "NotificationID",
        "PractitionerID",
        "StartDate",
        "EndDate",
        "Outcome",
        "ActionTaken",
        "LastUpdated"
    ]
)


# ============================================================
# GENERATE INCREMENTAL DAILY LOADS
# ============================================================

print("Generating incremental loads...")

incremental_folder = BASE_FOLDER / "incremental"

for day_number in range(NUM_INCREMENTAL_DAYS):

    current_date = (
        INCREMENTAL_START +
        timedelta(days=day_number)
    )

    day_folder = (
        incremental_folder /
        current_date.strftime("%Y-%m-%d")
    )

    ensure_folder(day_folder)

    # -----------------------------------------
    # New / changed notifications
    # -----------------------------------------

    daily_notifications = []

    for i in range(1, random.randint(50, 151)):

        practitioner = random.choice(practitioners[:NUM_PRACTITIONERS])

        severity = random.choices(
            SEVERITIES,
            weights=[40, 35, 20, 5],
            k=1
        )[0]

        daily_notifications.append({
            "NotificationID":
                f"INC_N_{current_date.strftime('%Y%m%d')}_{i:04d}",
            "PractitionerID":
                practitioner["PractitionerID"],
            "NotificationDate":
                date_string(current_date),
            "Category":
                random.choice(
                    NOTIFICATION_CATEGORIES
                ),
            "Severity": severity,
            "Status": "Open",
            "State": practitioner["State"],
            "Profession": practitioner["Profession"],
            "LastUpdated":
                date_string(current_date),
            "Operation": "INSERT"
        })

    write_csv(
        day_folder / "notifications.csv",
        daily_notifications,
        [
            "NotificationID",
            "PractitionerID",
            "NotificationDate",
            "Category",
            "Severity",
            "Status",
            "State",
            "Profession",
            "LastUpdated",
            "Operation"
        ]
    )

    # -----------------------------------------
    # Practitioner changes
    # -----------------------------------------

    practitioner_changes = []

    for i in range(1, 21):

        practitioner = random.choice(
            practitioners[:NUM_PRACTITIONERS]
        ).copy()

        practitioner_changes.append({
            "PractitionerID":
                practitioner["PractitionerID"],
            "FirstName":
                practitioner["FirstName"],
            "LastName":
                practitioner["LastName"],
            "Profession":
                practitioner["Profession"],
            "State":
                practitioner["State"],
            "RegistrationStatus":
                random.choice(
                    [
                        "Active",
                        "Conditions",
                        "Suspended"
                    ]
                ),
            "RegistrationDate":
                practitioner["RegistrationDate"],
            "LastUpdated":
                date_string(current_date),
            "Operation": "UPDATE"
        })

    write_csv(
        day_folder / "practitioners_changes.csv",
        practitioner_changes,
        [
            "PractitionerID",
            "FirstName",
            "LastName",
            "Profession",
            "State",
            "RegistrationStatus",
            "RegistrationDate",
            "LastUpdated",
            "Operation"
        ]
    )

    # -----------------------------------------
    # Registration changes
    # -----------------------------------------

    registration_changes = []

    for i in range(1, 31):

        practitioner = random.choice(
            practitioners[:NUM_PRACTITIONERS]
        )

        registration_changes.append({
            "RegistrationID":
                f"INC_R_{current_date.strftime('%Y%m%d')}_{i:04d}",
            "PractitionerID":
                practitioner["PractitionerID"],
            "Profession":
                practitioner["Profession"],
            "RegistrationType":
                random.choice(
                    REGISTRATION_TYPES
                ),
            "StartDate":
                date_string(current_date),
            "ExpiryDate":
                date_string(
                    current_date +
                    timedelta(days=365)
                ),
            "Status":
                "Active",
            "LastUpdated":
                date_string(current_date),
            "Operation":
                "INSERT"
        })

    write_csv(
        day_folder / "registration_changes.csv",
        registration_changes,
        [
            "RegistrationID",
            "PractitionerID",
            "Profession",
            "RegistrationType",
            "StartDate",
            "ExpiryDate",
            "Status",
            "LastUpdated",
            "Operation"
        ]
    )


# ============================================================
# GENERATE API-STYLE JSON
# ============================================================

print("Generating API JSON...")

api_folder = BASE_FOLDER / "api"
ensure_folder(api_folder)

api_notifications = notifications[:500]

with open(
    api_folder / "notifications_api.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        {
            "source": "Synthetic Health Regulation API",
            "generated_at":
                datetime.now().isoformat(),
            "total_records":
                len(api_notifications),
            "data":
                api_notifications
        },
        file,
        indent=2
    )


api_practitioners = practitioners[:500]

with open(
    api_folder / "practitioners_api.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        {
            "page": 1,
            "page_size": 500,
            "total_records":
                len(practitioners),
            "data":
                api_practitioners
        },
        file,
        indent=2
    )


# ============================================================
# CREATE DATA MANIFEST
# ============================================================

metadata_folder = BASE_FOLDER / "metadata"
ensure_folder(metadata_folder)

manifest = {
    "dataset_name":
        "Synthetic Health Regulation Practice Dataset",
    "practitioners":
        len(practitioners),
    "registrations":
        len(registrations),
    "notifications":
        len(notifications),
    "investigations":
        len(investigations),
    "incremental_days":
        NUM_INCREMENTAL_DAYS,
    "generated_at":
        datetime.now().isoformat()
}

with open(
    metadata_folder / "data_manifest.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        manifest,
        file,
        indent=2
    )

print()
print("=" * 60)
print("DATA GENERATION COMPLETE")
print("=" * 60)
print(f"Folder: {BASE_FOLDER.absolute()}")
print(f"Practitioners: {len(practitioners):,}")
print(f"Registrations: {len(registrations):,}")
print(f"Notifications: {len(notifications):,}")
print(f"Investigations: {len(investigations):,}")
print(f"Incremental days: {NUM_INCREMENTAL_DAYS}")
print("=" * 60)