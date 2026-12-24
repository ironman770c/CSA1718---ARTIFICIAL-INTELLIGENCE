student(ali).
student(sara).
teacher(mr_khan).
teacher(ms_lee).
subject(ai).
subject(database).

teaches(mr_khan, ai).
teaches(ms_lee, database).
studies(ali, ai).
studies(sara, database).

student_details(Student, Teacher, Subject) :-
    studies(Student, Subject),
    teaches(Teacher, Subject).

% Query: ?- student_details(ali, Teacher, Subject).
