from datetime import date

from mock_data.school_data import (
    students,
    parents,
    attendance_records
)


# =========================================================
# STUDENT ATTENDANCE
# =========================================================

def get_student_attendance(student_id: str):

    student = students.get(student_id)

    if not student:
        return {
            "success": False,
            "error": "Student not found"
        }

    return {
        "success": True,
        "student_id": student_id,
        "student": student["name"],
        "attendance": student["attendance"]
    }


# =========================================================
# PARENT → CHILD ATTENDANCE
# =========================================================

def get_child_attendance(parent_id: str):

    parent = parents.get(parent_id)

    if not parent:
        return {
            "success": False,
            "error": "Parent not found"
        }

    children = []

    for child_id in parent["children"]:

        child = students.get(child_id)

        if child:
            children.append({
                "student_id": child_id,
                "student": child["name"],
                "attendance": child["attendance"]
            })

    return {
        "success": True,
        "parent": parent["name"],
        "children": children
    }


# =========================================================
# PRINCIPAL ANALYTICS
# =========================================================

def get_school_attendance():

    if not students:

        return {
            "success": True,
            "total_students": 0,
            "overall_attendance": 0
        }

    total = sum(
        student["attendance"]
        for student in students.values()
    )

    average = total / len(students)

    return {
        "success": True,
        "total_students": len(students),
        "overall_attendance": round(average, 2)
    }


# =========================================================
# TEACHER → MARK ATTENDANCE
# =========================================================

def mark_student_attendance(
    student_id: str,
    status: str,
    teacher_email: str
):

    student = students.get(student_id)

    if not student:

        return {
            "success": False,
            "error": "Student not found"
        }

    status = status.lower()

    if status not in ["present", "absent"]:

        return {
            "success": False,
            "error": "Invalid attendance status"
        }

    today = str(date.today())

    if student_id not in attendance_records:
        attendance_records[student_id] = []

    existing_record = None

    for record in attendance_records[student_id]:

        if record["date"] == today:

            existing_record = record
            break

    if existing_record:

        existing_record["status"] = status
        existing_record["marked_by"] = teacher_email

    else:

        attendance_records[student_id].append({
            "date": today,
            "status": status,
            "marked_by": teacher_email
        })

    return {
        "success": True,
        "student_id": student_id,
        "student": student["name"],
        "date": today,
        "status": status,
        "marked_by": teacher_email
    }