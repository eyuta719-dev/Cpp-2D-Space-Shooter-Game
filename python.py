import json
import os

# ==========================================
# STUDENT GRADE MANAGEMENT SYSTEM
# ==========================================

DATA_FILE = "academic_records.json"

GRADE_SCALE = {
    "A+": 4.0,
    "A": 4.0,
    "A-": 3.75,
    "B+": 3.5,
    "B": 3.0,
    "B-": 2.75,
    "C+": 2.5,
    "C": 2.0,
    "D": 1.0,
    "F": 0.0
}


# ==========================================
# GRADE CALCULATION FUNCTIONS
# ==========================================

def score_to_letter(score):
    if score >= 90:
        return "A+"
    elif score >= 85:
        return "A"
    elif score >= 80:
        return "A-"
    elif score >= 75:
        return "B+"
    elif score >= 70:
        return "B"
    elif score >= 65:
        return "B-"
    elif score >= 60:
        return "C+"
    elif score >= 50:
        return "C"
    elif score >= 40:
        return "D"
    return "F"


def letter_to_point(letter):
    return GRADE_SCALE.get(letter, 0.0)


def calculate_average(scores):
    if not scores:
        return 0.0

    return sum(scores) / len(scores)


def calculate_total(scores):
    return sum(scores)


# ==========================================
# INPUT VALIDATION
# ==========================================

def get_non_empty_string(prompt):
    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("Input cannot be empty. Try again.")


def get_valid_int(prompt, minimum, maximum):
    while True:
        try:
            value = int(input(prompt))

            if minimum <= value <= maximum:
                return value

            print(f"Enter a number between {minimum} and {maximum}.")

        except ValueError:
            print("Invalid input. Enter an integer.")


def get_valid_float(prompt, minimum, maximum):
    while True:
        try:
            value = float(input(prompt))

            if minimum <= value <= maximum:
                return value

            print(f"Enter a number between {minimum} and {maximum}.")

        except ValueError:
            print("Invalid input. Enter a valid number.")


# ==========================================
# STUDENT CLASS
# ==========================================

class Student:

    def __init__(self, student_id, full_name, department):

        self.student_id = student_id.strip().upper()
        self.full_name = full_name.strip().title()
        self.department = department.strip().upper()

        self.courses = {}

    def add_or_update_course(self, code, title, credits, score):

        code = code.strip().upper()

        grade = score_to_letter(score)

        self.courses[code] = {
            "title": title.strip().title(),
            "credits": credits,
            "score": score,
            "grade": grade
        }

        return grade

    def calculate_gpa(self):

        if not self.courses:
            return 0.0

        total_points = 0.0
        total_credits = 0

        for course in self.courses.values():

            points = letter_to_point(course["grade"])

            credits = course["credits"]

            total_points += points * credits
            total_credits += credits

        if total_credits == 0:
            return 0.0

        return round(total_points / total_credits, 2)

    def calculate_total(self):

        return sum(
            course["score"]
            for course in self.courses.values()
        )

    def calculate_average(self):

        if not self.courses:
            return 0.0

        return round(
            self.calculate_total() / len(self.courses), 2
        )

    def get_result(self):

        if not self.courses:
            return "NO GRADES"

        return "PASS" if all(
            course["score"] >= 50
            for course in self.courses.values()
        ) else "FAIL"

    def to_dict(self):

        return {
            "student_id": self.student_id,
            "full_name": self.full_name,
            "department": self.department,
            "courses": self.courses
        }

    @classmethod
    def from_dict(cls, data):
student = cls(
            data["student_id"],
            data["full_name"],
            data["department"]
        )

        student.courses = data.get("courses", {})

        return student


# ==========================================
# ACADEMIC RECORD SYSTEM
# ==========================================

class AcademicRecordSystem:

    def __init__(self, filepath=DATA_FILE):

        self.filepath = filepath

        self.students = {}

        self.registered_departments = set()

        self.load_records()

    # Load saved records

    def load_records(self):

        if not os.path.exists(self.filepath):
            return

        try:

            with open(self.filepath, "r", encoding="utf-8") as file:

                data = json.load(file)

                for sid, sdata in data.items():

                    student = Student.from_dict(sdata)

                    self.students[sid] = student

                    self.registered_departments.add(
                        student.department
                    )

        except (json.JSONDecodeError, KeyError, IOError, TypeError) as error:

            print("Warning: Could not load records:", error)

    # Save records

    def save_records(self):

        try:

            with open(self.filepath, "w", encoding="utf-8") as file:

                data = {
                    sid: student.to_dict()
                    for sid, student in self.students.items()
                }

                json.dump(data, file, indent=4)

        except IOError as error:

            print("Error saving records:", error)

    # Register student

    def register_student(self, student_id, name, department):

        student_id = student_id.strip().upper()

        if student_id in self.students:
            return False

        student = Student(
            student_id,
            name,
            department
        )

        self.students[student_id] = student

        self.registered_departments.add(
            student.department
        )

        self.save_records()

        return True

    # Get student

    def get_student(self, student_id):

        return self.students.get(
            student_id.strip().upper()
        )

    # Delete student

    def delete_student(self, student_id):

        student_id = student_id.strip().upper()

        if student_id not in self.students:
            return False

        del self.students[student_id]

        self.registered_departments = {
            student.department
            for student in self.students.values()
        }

        self.save_records()

        return True

    # Rank students

    def get_top_students(self):

        rankings = [
            (
                student.student_id,
                student.full_name,
                student.calculate_gpa()
            )
            for student in self.students.values()
        ]

        rankings.sort(
            key=lambda item: item[2],
            reverse=True
        )

        return rankings


# ==========================================
# STUDENT TRANSCRIPT
# ==========================================

def print_transcript(student):

    print("\n" + "=" * 75)

    print("              STUDENT ACADEMIC TRANSCRIPT")

    print("=" * 75)

    print("Student ID:", student.student_id)
    print("Student Name:", student.full_name)
    print("Department:", student.department)

    print("-" * 75)


    if not student.courses:

        print("No courses recorded.")

    else:

        print(
            f"{'Code':<10} {'Course':<22} "
            f"{'Credit':<8} {'Score':<8} {'Grade':<8}"
        )

        print("-" * 75)

        for code, course in student.courses.items():

            print(
                f"{code:<10} "
                f"{course['title']:<22} "
                f"{course['credits']:<8} "
                f"{course['score']:<8.1f} "
                f"{course['grade']:<8}            )

        print("-" * 75)

        print("Total Marks:", student.calculate_total())

        print("Average:", student.calculate_average())

print("GPA:", student.calculate_gpa(), "/ 4.00")

        print("Result:", student.get_result())

    print("=" * 75)


# ==========================================
# SIMPLE STUDENT GRADE REPORT
# ==========================================

def simple_grade_report():

    print("\n" + "=" * 66)

    print("                 STUDENT GRADE CALCULATOR")

    print("=" * 66)

    name = get_non_empty_string("Enter Student Name: ").title()

    num_subjects = get_valid_int(
        "How many courses/subjects do you want to enter? (1-20): ",
        1,
        20
    )

    subjects = []
    scores = []
    grades = []
    statuses = []

    for i in range(1, num_subjects + 1):

        subject = get_non_empty_string(
            f"Enter Course/Subject {i} Name: "
        ).title()

        score = get_valid_float(
            f"Enter {subject} Mark (0-100): ",
            0,
            100
        )

        grade = score_to_letter(score)
        status = "PASS" if score >= 50 else "FAIL"

        subjects.append(subject)
        scores.append(score)
        grades.append(grade)
        statuses.append(status)

    print("\n" + "-" * 66)

    print("           INDIVIDUAL COURSE / SUBJECT GRADES")

    print("-" * 66)

    for index, (subject, score, grade, status) in enumerate(
        zip(subjects, scores, grades, statuses), start=1
    ):

        points = letter_to_point(grade)

        print(
            f"{index}. {subject:<20} | Mark: {score:>5.1f} | "
            f"Grade: {grade:<2} | Points: {points:.2f} | {status}"
        )

    print("-" * 66)

    total = calculate_total(scores)

    average = calculate_average(scores)

    overall_grade = score_to_letter(average)

    result = "PASS" if average >= 50 else "FAIL"

    max_marks = len(subjects) * 100

    print("\n" + "=" * 66)

    print("                   STUDENT SUMMARY REPORT")

    print("=" * 66)

    print("Student Name:", name)

    print("-" * 66)

    print(f"Total Marks: {total:.1f} / {max_marks}")

    print("Average:", round(average, 2))

    print("Overall Grade:", overall_grade)

    print("Result:", result)

    print("=" * 66)


# ==========================================
# MAIN MENU
# ==========================================

def main():

    system = AcademicRecordSystem()

    while True:

        print("\n")
        print("=" * 55)

        print("       STUDENT GRADE MANAGEMENT SYSTEM")

        print("=" * 55)

        print("1. Register New Student")
        print("2. Add / Update Course Grade")
        print("3. View Student Transcript and GPA")
        print("4. View Class Rankings")
        print("5. Delete Student Record")
        print("6. Simple Student Grade Calculator")
        print("7. View Registered Departments")
        print("8. Exit")

        print("=" * 55)

        choice = input("Select an option (1-8): ").strip()

        # OPTION 1: REGISTER STUDENT

        if choice == "1":

            print("\n--- STUDENT REGISTRATION ---")

            sid = get_non_empty_string("Enter Student ID: ")

            name = get_non_empty_string("Enter Full Name: ")

            department = get_non_empty_string(
                "Enter Department: "
            )

            if system.register_student(sid, name, department):

                print("\nStudent registered successfully!")

            else:

                print("\nError: Student ID already exists.")

        # OPTION 2: ADD COURSE

        elif choice == "2":

            print("\n--- ADD COURSE GRADE ---")

            sid = get_non_empty_string("Enter Student ID: ")

            student = system.get_student(sid)

            if not student:

                print("Student not found.")

                continue

            code = get_non_empty_string("Enter Course Code: ")

            title = get_non_empty_string("Enter Course Title: ")

            credits = get_valid_int(
                "Enter Credit Hours (1-6): ",
                1,
                6
            )

            score = get_valid_float(
                "Enter Numeric Score (0-100): ",0,
                100
            )

            grade = student.add_or_update_course(
                code,
                title,
                credits,
                score
            )

            system.save_records()

            print("\nCourse recorded successfully!")

            print("Letter Grade:", grade)

        # OPTION 3: TRANSCRIPT

        elif choice == "3":

            sid = get_non_empty_string("Enter Student ID: ")

            student = system.get_student(sid)

            if student:

                print_transcript(student)

            else:

                print("Student not found.")

        # OPTION 4: CLASS RANKINGS

        elif choice == "4":

            rankings = system.get_top_students()

            if not rankings:
                print("No student records found.")

            else:

                print("\n--- STUDENT GPA RANKINGS ---")

                for rank, (sid, name, gpa) in enumerate(
                    rankings, start=1
                ):

                    print(
                        f"{rank}. {name} ({sid}) - GPA: {gpa:.2f}"
                    )

        # OPTION 5: DELETE STUDENT

        elif choice == "5":

            sid = get_non_empty_string(
                "Enter Student ID to delete: "
            )

            if system.delete_student(sid):

                print("Student deleted successfully.")

            else:

                print("Student ID not found.")

        # OPTION 6: SIMPLE GRADE CALCULATOR

        elif choice == "6":

            simple_grade_report()

        # OPTION 7: DEPARTMENTS

        elif choice == "7":

            if system.registered_departments:

                print("\n--- REGISTERED DEPARTMENTS ---")

                for department in sorted(
                    system.registered_departments
                ):

                    print("-", department)

            else:

                print("No departments registered.")

        # OPTION 8: EXIT

        elif choice == "8":

            system.save_records()

            print("\nRecords saved successfully.")

            print("Thank you for using the system!")

            break

        else:

            print("Invalid choice. Please select 1-8.")


# ==========================================
# PROGRAM START
# ==========================================

if __name__ == "__main__":

    main()

