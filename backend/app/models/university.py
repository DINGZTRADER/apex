from sqlalchemy import Column, Integer, String, Boolean, Date, ForeignKey, DECIMAL, Text
from sqlalchemy.orm import relationship
from app.core.database import Base

class UniversityProfile(Base):
    __tablename__ = "university_profile"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), default='Apex International University')
    motto = Column(String(255), default='In God We Trust')
    nche_registration_no = Column(String(100))
    main_campus_address = Column(Text)
    annex_address = Column(Text)

class Faculty(Base):
    __tablename__ = "faculties"

    faculty_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))

    programs = relationship("Program", back_populates="faculty")

class Program(Base):
    __tablename__ = "programs"

    program_id = Column(Integer, primary_key=True, index=True)
    faculty_id = Column(Integer, ForeignKey("faculties.faculty_id"))
    name = Column(String(255))
    duration_years = Column(Integer)
    is_practical = Column(Boolean, default=True)

    faculty = relationship("Faculty", back_populates="programs")
    students = relationship("Student", back_populates="enrolled_program_rel")

class Student(Base):
    __tablename__ = "students"

    student_id = Column(Integer, primary_key=True, index=True)
    student_number = Column(String(50), unique=True)
    full_name = Column(String(255))
    dob = Column(Date)
    enrolled_program = Column(Integer, ForeignKey("programs.program_id"))
    intake_period = Column(String(20))

    enrolled_program_rel = relationship("Program", back_populates="students")
    submissions = relationship("AssessmentSubmission", back_populates="student")
    invoices = relationship("Invoice")

class AssessmentSubmission(Base):
    __tablename__ = "assessment_submissions"

    submission_id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.student_id"))
    ai_percentage = Column(DECIMAL(5,2))
    similarity_score = Column(DECIMAL(5,2))
    status = Column(String(20))

    student = relationship("Student", back_populates="submissions")
