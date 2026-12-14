import { useEffect, useState } from "react";
import {
    getStudents,
    createStudent,
    updateStudent,
    deleteStudent,
    createStudentAccount
} from "../services/studentService";

function StudentList({ user }) {
    const [students, setStudents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [message, setMessage] = useState("");
    const [showForm, setShowForm] = useState(false);
    const [editingId, setEditingId] = useState(null);
    const [accountStudent, setAccountStudent] = useState(null);
    const [password, setPassword] = useState("");

    const isAdmin = user?.role === "admin";

    const emptyForm = {
        name: "",
        email: "",
        age: "",
        course: ""
    };

    const [form, setForm] = useState(emptyForm);

    const fetchStudents = async () => {
        try {
            const data = await getStudents();
            setStudents(data);
            setError("");
        } catch (err) {
            setError(err.response?.data?.detail || "Unable to load students.");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        let cancelled = false;

        const loadStudents = async () => {
            try {
                const data = await getStudents();

                if (!cancelled) {
                    setStudents(data);
                    setError("");
                }
            } catch (err) {
                if (!cancelled) {
                    setError(
                        err.response?.data?.detail ||
                        "Unable to load students."
                    );
                }
            } finally {
                if (!cancelled) {
                    setLoading(false);
                }
            }
        };

        loadStudents();

        return () => {
            cancelled = true;
        };
    }, []);

    const handleChange = (e) => {
        setForm({ ...form, [e.target.name]: e.target.value });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError("");
        setMessage("");

        const studentData = {
            ...form,
            age: Number(form.age)
        };

        try {
            if (editingId) {
                await updateStudent(editingId, studentData);
                setMessage("Student updated successfully.");
            } else {
                await createStudent(studentData);
                setMessage("Student created successfully.");
            }

            setForm(emptyForm);
            setEditingId(null);
            setShowForm(false);
            await fetchStudents();
        } catch (err) {
            setError(err.response?.data?.detail || "Unable to save student.");
        }
    };

    const handleEdit = (student) => {
        setForm({
            name: student.name,
            email: student.email,
            age: student.age,
            course: student.course
        });
        setEditingId(student._id);
        setShowForm(true);
        setError("");
        setMessage("");
    };

    const handleDelete = async (studentId) => {
        if (!window.confirm("Delete this student?")) return;

        try {
            await deleteStudent(studentId);
            setMessage("Student deleted successfully.");
            await fetchStudents();
        } catch (err) {
            setError(err.response?.data?.detail || "Unable to delete student.");
        }
    };

    const handleAccount = async (e) => {
        e.preventDefault();

        try {
            await createStudentAccount(accountStudent._id, password);
            setMessage("Student account created successfully.");
            setAccountStudent(null);
            setPassword("");
            setError("");
        } catch (err) {
            setError(err.response?.data?.detail || "Unable to create account.");
        }
    };

    const cancelForm = () => {
        setForm(emptyForm);
        setEditingId(null);
        setShowForm(false);
    };

    if (loading) return <p>Loading students...</p>;

    return (
        <div className="student-container">
            <h2>{isAdmin ? "Admin Dashboard" : "Professor Dashboard"}</h2>

            <p>
                {isAdmin
                    ? "Manage student records and accounts."
                    : "View student records (read-only)."}
            </p>

            {message && <p className="success-message">{message}</p>}
            {error && <p className="error-message">{error}</p>}

            {isAdmin && (
                <button onClick={() => {
                    cancelForm();
                    setShowForm(true);
                    setMessage("");
                }}>
                    Add Student
                </button>
            )}

            {isAdmin && showForm && (
                <form className="student-form" onSubmit={handleSubmit}>
                    <h3>{editingId ? "Edit Student" : "Add Student"}</h3>

                    <input
                        name="name"
                        placeholder="Name"
                        value={form.name}
                        onChange={handleChange}
                        required
                    />

                    <input
                        name="email"
                        type="email"
                        placeholder="Email"
                        value={form.email}
                        onChange={handleChange}
                        required
                    />

                    <input
                        name="age"
                        type="number"
                        placeholder="Age"
                        value={form.age}
                        onChange={handleChange}
                        required
                    />

                    <input
                        name="course"
                        placeholder="Course"
                        value={form.course}
                        onChange={handleChange}
                        required
                    />

                    <button type="submit">
                        {editingId ? "Update Student" : "Create Student"}
                    </button>

                    <button type="button" onClick={cancelForm}>
                        Cancel
                    </button>
                </form>
            )}

            {isAdmin && accountStudent && (
                <form className="student-form" onSubmit={handleAccount}>
                    <h3>Create Account: {accountStudent.name}</h3>

                    <input
                        type="password"
                        placeholder="Password (minimum 8 characters)"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        minLength={8}
                        maxLength={128}
                        required
                    />

                    <button type="submit">Create Account</button>

                    <button
                        type="button"
                        onClick={() => {
                            setAccountStudent(null);
                            setPassword("");
                        }}
                    >
                        Cancel
                    </button>
                </form>
            )}

            {students.length === 0 ? (
                <p>No students found.</p>
            ) : (
                <table>
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Email</th>
                            <th>Age</th>
                            <th>Course</th>
                            <th>Status</th>
                            {isAdmin && <th>Actions</th>}
                        </tr>
                    </thead>

                    <tbody>
                        {students.map((student) => (
                            <tr key={student._id}>
                                <td>{student.name}</td>
                                <td>{student.email}</td>
                                <td>{student.age}</td>
                                <td>{student.course}</td>
                                <td>
                                    {student.is_active ? "Active" : "Inactive"}
                                </td>

                                {isAdmin && (
                                    <td>
                                        <button onClick={() => handleEdit(student)}>
                                            Edit
                                        </button>

                                        <button onClick={() => handleDelete(student._id)}>
                                            Delete
                                        </button>

                                        <button onClick={() => {
                                            setAccountStudent(student);
                                            setMessage("");
                                            setError("");
                                        }}>
                                            Create Account
                                        </button>
                                    </td>
                                )}
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </div>
    );
}

export default StudentList;