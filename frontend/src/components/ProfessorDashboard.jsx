
import { useEffect, useState } from "react";
import { getStudents } from "../services/studentService";

function ProfessorDashboard() {
    const [students, setStudents] = useState([]);
    const [filteredStudents, setFilteredStudents] = useState([]);
    const [search, setSearch] = useState("");
    const [courseFilter, setCourseFilter] = useState("");
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [selectedStudent, setSelectedStudent] = useState(null);

    useEffect(() => {
        const fetchStudents = async () => {
            try {
                const data = await getStudents();
                setStudents(data);
                setFilteredStudents(data);
            } catch (err) {
                setError(
                    err.response?.data?.detail ||
                    "Unable to load student records."
                );
            } finally {
                setLoading(false);
            }
        };

        fetchStudents();
    }, []);

    useEffect(() => {
        const results = students.filter((student) => {
            const matchesSearch =
                student.name.toLowerCase().includes(search.toLowerCase()) ||
                student.email.toLowerCase().includes(search.toLowerCase());

            const matchesCourse =
                !courseFilter || student.course === courseFilter;

            return matchesSearch && matchesCourse;
        });

        setFilteredStudents(results);
    }, [search, courseFilter, students]);

    const courses = [...new Set(students.map((student) => student.course))];

    if (loading) return <p>Loading professor dashboard...</p>;

    return (
        <div className="student-container">
            <h2>Professor Dashboard</h2>
            <p>View and search student records. Read-only access.</p>

            <div className="professor-summary">
                <h3>Total Students: {students.length}</h3>
                <h3>Available Courses: {courses.length}</h3>
            </div>

            {error && <p className="error-message">{error}</p>}

            <div className="professor-filters">
                <input
                    type="text"
                    placeholder="Search by name or email"
                    value={search}
                    onChange={(e) => setSearch(e.target.value)}
                />

                <select
                    value={courseFilter}
                    onChange={(e) => setCourseFilter(e.target.value)}
                >
                    <option value="">All Courses</option>
                    {courses.map((course) => (
                        <option key={course} value={course}>
                            {course}
                        </option>
                    ))}
                </select>
            </div>

            {filteredStudents.length === 0 ? (
                <p>No matching students found.</p>
            ) : (
                <table>
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Email</th>
                            <th>Age</th>
                            <th>Course</th>
                            <th>Status</th>
                            <th>Details</th>
                        </tr>
                    </thead>

                    <tbody>
                        {filteredStudents.map((student) => (
                            <tr key={student._id}>
                                <td>{student.name}</td>
                                <td>{student.email}</td>
                                <td>{student.age}</td>
                                <td>{student.course}</td>
                                <td>
                                    {student.is_active ? "Active" : "Inactive"}
                                </td>
                                <td>
                                    <button
                                        onClick={() =>
                                            setSelectedStudent(student)
                                        }
                                    >
                                        View
                                    </button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}

            {selectedStudent && (
                <div className="student-details">
                    <h3>Student Details</h3>
                    <p><strong>Name:</strong> {selectedStudent.name}</p>
                    <p><strong>Email:</strong> {selectedStudent.email}</p>
                    <p><strong>Age:</strong> {selectedStudent.age}</p>
                    <p><strong>Course:</strong> {selectedStudent.course}</p>
                    <p>
                        <strong>Status:</strong>{" "}
                        {selectedStudent.is_active ? "Active" : "Inactive"}
                    </p>

                    <button onClick={() => setSelectedStudent(null)}>
                        Close
                    </button>
                </div>
            )}
        </div>
    );
}

export default ProfessorDashboard;
