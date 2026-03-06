from fastapi import APIRouter
from database import get_connection
from schemas import Project

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("/")
def fetch_projects():

    connection = get_connection()
    cur = connection.cursor()

    query = """
        SELECT p.id, p.project_id, p.name, p.description, p.status, e.name
        FROM projects p
        LEFT JOIN project_employees pe ON p.id = pe.project_id
        LEFT JOIN employees e ON pe.employee_id = e.id
    """

    cur.execute(query)
    records = cur.fetchall()

    project_map = {}

    for record in records:

        project_key = str(record[0])

        if project_key not in project_map:

            project_map[project_key] = {
                "id": project_key,
                "projectId": record[1],
                "name": record[2],
                "description": record[3],
                "status": record[4],
                "employees": []
            }

        employee_name = record[5]

        if employee_name:
            project_map[project_key]["employees"].append(employee_name)

    connection.close()

    return list(project_map.values())


@router.post("/")
def add_project(project: Project):

    connection = get_connection()
    cur = connection.cursor()

    insert_project_query = """
        INSERT INTO projects (project_id, name, description, status)
        VALUES (?,?,?,?)
    """

    cur.execute(
        insert_project_query,
        project.projectId,
        project.name,
        project.description,
        project.status
    )

    cur.execute("SELECT id FROM projects WHERE project_id=?", project.projectId)
    new_project_id = cur.fetchone()[0]

    for employee_name in project.employees:

        cur.execute("SELECT id FROM employees WHERE name=?", employee_name)
        employee_record = cur.fetchone()

        if employee_record:
            cur.execute(
                "INSERT INTO project_employees (project_id, employee_id) VALUES (?,?)",
                new_project_id,
                employee_record[0]
            )

    connection.commit()
    connection.close()

    return {"message": "Project created"}

@router.put("/{id}")
def update_project(id: str, project: Project):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE projects
        SET project_id=?,
            name=?,
            description=?,
            status=?
        WHERE id=?
    """,
        project.projectId,
        project.name,
        project.description,
        project.status,
        id
    )

    # remove old assignments
    cursor.execute("DELETE FROM project_employees WHERE project_id=?", id)

    # add new assignments
    for emp_name in project.employees:

        cursor.execute("SELECT id FROM employees WHERE name=?", emp_name)
        emp = cursor.fetchone()

        if emp:
            cursor.execute(
                "INSERT INTO project_employees (project_id,employee_id) VALUES (?,?)",
                id,
                emp[0]
            )

    conn.commit()
    conn.close()

    return {"message": "Project updated"}

@router.delete("/{id}")
def delete_project(id: str):

    connection = get_connection()
    cur = connection.cursor()

    cur.execute("DELETE FROM projects WHERE id=?", id)

    connection.commit()
    connection.close()

    return {"message": "Project deleted"}