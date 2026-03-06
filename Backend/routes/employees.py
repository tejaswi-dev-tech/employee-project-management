from fastapi import APIRouter
from database import get_connection
from schemas import Employee

router = APIRouter(prefix="/employees", tags=["Employees"])


@router.get("/")
def fetch_employees():

    connection = get_connection()
    cur = connection.cursor()

    cur.execute("SELECT * FROM employees")
    records = cur.fetchall()

    result = []

    for item in records:

        employee_data = {
            "id": str(item.id),
            "empNo": item.emp_no,
            "name": item.name,
            "fatherName": item.father_name,
            "gender": item.gender,
            "type": item.type,
            "joiningDate": str(item.joining_date) if item.joining_date else "",
            "email": item.email,
            "mobile": item.mobile,
            "dob": str(item.dob) if item.dob else "",
            "picture": item.picture if item.picture else ""
        }

        result.append(employee_data)

    connection.close()

    return result


@router.post("/")
def add_employee(employee: Employee):

    connection = get_connection()
    cur = connection.cursor()

    insert_query = """
        INSERT INTO employees
        (emp_no, name, father_name, gender, type, joining_date, email, mobile, dob, picture)
        VALUES (?,?,?,?,?,?,?,?,?,?)
    """

    cur.execute(
        insert_query,
        employee.empNo,
        employee.name,
        employee.fatherName,
        employee.gender,
        employee.type,
        employee.joiningDate,
        employee.email,
        employee.mobile,
        employee.dob,
        employee.picture
    )

    connection.commit()
    connection.close()

    return {"message": "Employee created"}

@router.put("/{id}")
def update_employee(id: str, emp: Employee):

    connection = get_connection()
    cur = connection.cursor()

    cur.execute("""
        UPDATE employees
        SET emp_no=?,
            name=?,
            father_name=?,
            gender=?,
            type=?,
            joining_date=?,
            email=?,
            mobile=?,
            dob=?,
            picture=?
        WHERE id=?
    """,
        emp.empNo,
        emp.name,
        emp.fatherName,
        emp.gender,
        emp.type,
        emp.joiningDate,
        emp.email,
        emp.mobile,
        emp.dob,
        emp.picture,
        id
    )

    connection.commit()
    connection.close()

    return {"message": "Employee updated"}


@router.delete("/{id}")
def remove_employee(id: str):

    connection = get_connection()
    cur = connection.cursor()

    delete_query = "DELETE FROM employees WHERE id=?"

    cur.execute(delete_query, id)

    connection.commit()
    connection.close()

    return {"message": "Employee deleted"}