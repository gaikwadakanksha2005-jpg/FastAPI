from fastapi import FastAPI, HTTPException
import mysql.connector
from pydantic import BaseModel

app = FastAPI()

class Student(BaseModel):
    name:str
    email:str
    course:str

class StudentUpdate(BaseModel):
    name:str| None=None
    email:str| None=None
    course:str|None=None

def get_db_connection():
    connection =mysql.connector.connect(
        host="localhost",
        user="root",
        password="Sonu@1234",
        database="student_db"
        )
    return connection

@app.get("/")
def Message():
    return{
        "msg":"Welcome to FastAPI"
    }

@app.get("/health")
def health():
    try:
        connection=get_db_connection()

        if connection.is_connected():
            connection.close()
        return{
            "status":"success",
             "msg":"Mysql conncted successfully"
        }
    except mysql.connector.Error as error:
        return{
            "status":"error",
            "msg":str(error)
        }
@app.post("/students",status_code=201)
def create_student(student:Student):

    connection=get_db_connection()
    cursor=connection.cursor()

    query = """
           INSERT INTO students(name,email,course)
           VALUES(%s,%s,%s)
    """ 
    values = (
            student.name,
            student.email,
            student.course
    )
    cursor.execute(query,values)
    connection.commit()

    
    student_id=cursor.lastrowid

    cursor.close()
    connection.close()

    return{
        "msg":"Student added successfully",
        "student_id":student_id
    }

@app.get("/students")
def get_student():

    connection=get_db_connection()
    cursor=connection.cursor(dictionary=True)

    query="SELECT * FROM students"

    cursor.execute(query)
    students=cursor.fetchall()

    cursor.close()
    connection.close()

    return{
        "student":students
    }

#for specific student
@app.get("/students/{student_id}")
def get_student(student_id:int):

    connection=get_db_connection()
    cursor=connection.cursor(dictionary=True)

    query="SELECT * FROM students WHERE id=%s"

    cursor.execute(query,(student_id,))
    students=cursor.fetchone()

    cursor.close()
    connection.close()

    # if students is None:
    #     raise 

    

    return{
        "student":students
    } 

@app.put("/students/{student_id}")
def put_student(student_id:int,student:Student):
    connection=get_db_connection()
    cursor=connection.cursor(dictionary=True)
    
    query="UPDATE students SET name=%s,email=%s,course=%s WHERE id=%s"
    values = (
                student.name,
                student.email,
                student.course,
                student_id
        )
    cursor.execute(query,values)
    connection.commit()

    updated_row=cursor.rowcount
    
    cursor.close()
    connection.close()

    if updated_row==0:
        return{
            "Student not found"
        }
    else:
        return{
            "Student udated successfully"
        }
           
            



@app.patch("/students/{student_id}")
def patch_student(student_id:int,student:StudentUpdate):

    connection=get_db_connection()
    cursor=connection.cursor()          

    cursor.execute("SELECT * FROM students WHERE id=%s",(student_id,))
    existing_student=cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    if student.name is not None:
        cursor.execute(
            "UPDATE students SET name=%s WHERE id=%s",
            (student.name,student_id)
        )

    if student.email is not None:
            cursor.execute(
                "UPDATE students SET email=%s WHERE id=%s",
                (student.email,student_id)
            )    

    if student.course is not None:
            cursor.execute(
                "UPDATE students SET course=%s WHERE id=%s",
                (student.course,student_id)
            )        
    connection.commit()
    cursor.close()
    connection.close()

    return{
        "message":"Student details updated successfully"
    }

@app.delete("/students/{student_id}")
def delete_student(student_id:int):
    connection=get_db_connection()
    cursor=connection.cursor()

    cursor.execute("DELETE FROM students WHERE id=%s",(student_id,))
    connection.commit()

    delete_row=cursor.rowcount
  
    cursor.close()
    connection.close()

    if delete_row==0:
        raise HTTPException(
            status_code=404,
            detail="student not found"
        )
    return {
        "msg":"student is deleted "
    }