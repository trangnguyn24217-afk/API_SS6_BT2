from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Student Management API")

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18},
]


class StudentCreate(BaseModel):
    code: str
    name: str
    email: str
    age: int


class StudentUpdate(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None


def get_next_id():
    return max((s["id"] for s in students), default=0) + 1


def validate_student(code: str, name: str, email: str, age: int, exclude_id: Optional[int] = None):
    if not name or not name.strip():
        raise HTTPException(status_code=400, detail="name không được rỗng")
    if not email or not email.strip():
        raise HTTPException(status_code=400, detail="email không được rỗng")
    if age <= 0:
        raise HTTPException(status_code=400, detail="age phải lớn hơn 0")
    for s in students:
        if s["code"] == code and s["id"] != exclude_id:
            raise HTTPException(status_code=400, detail="code không được trùng")


@app.post("/students")
def create_student(student: StudentCreate):
    validate_student(student.code, student.name, student.email, student.age)
    new_student = {
        "id": get_next_id(),
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age,
    }
    students.append(new_student)
    return new_student


@app.get("/students")
def get_students(
    keyword: Optional[str] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None,
):
    result = students
    if keyword:
        kw = keyword.lower()
        result = [
            s for s in result
            if kw in s["name"].lower() or kw in s["code"].lower() or kw in s["email"].lower()
        ]
    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]
    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]
    return result


@app.get("/students/{student_id}")
def get_student(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return s
    raise HTTPException(status_code=404, detail="Student not found")


@app.put("/students/{student_id}")
def update_student(student_id: int, student: StudentUpdate):
    for s in students:
        if s["id"] == student_id:
            new_code = student.code if student.code is not None else s["code"]
            new_name = student.name if student.name is not None else s["name"]
            new_email = student.email if student.email is not None else s["email"]
            new_age = student.age if student.age is not None else s["age"]
            validate_student(new_code, new_name, new_email, new_age, exclude_id=student_id)
            s["code"] = new_code
            s["name"] = new_name
            s["email"] = new_email
            s["age"] = new_age
            return s
    raise HTTPException(status_code=404, detail="Student not found")


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for i, s in enumerate(students):
        if s["id"] == student_id:
            deleted = students.pop(i)
            return {"message": "Deleted", "student": deleted}
    raise HTTPException(status_code=404, detail="Student not found")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)