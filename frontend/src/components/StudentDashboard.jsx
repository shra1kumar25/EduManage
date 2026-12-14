import { useEffect, useState } from "react";
import axios from "axios";

const API_URL = "http://localhost:8000";

function StudentDashboard() {
    const [student, setStudent] = useState(null);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchProfile = async () => {
            try {
                const response = await axios.get(
                    `${API_URL}/students/me`,
                    { withCredentials: true }
                );
                setStudent(response.data);
            } catch (err) {
                setError(err.response?.data?.detail || "Unable to load profile.");
            } finally {
                setLoading(false);
            }
        };

        fetchProfile();
    }, []);

    if (loading) return <p>Loading your profile...</p>;
    if (error) return <p>{error}</p>;

    return (
        <div className="student-container">
            <h2>My Student Dashboard</h2>

            {student && (
                <div className="profile-card">
                    <h3>{student.name}</h3>
                    <p><strong>Email:</strong> {student.email}</p>
                    <p><strong>Age:</strong> {student.age}</p>
                    <p><strong>Course:</strong> {student.course}</p>
                    <p><strong>Status:</strong> {student.is_active ? "Active" : "Inactive"}</p>
                </div>
            )}
        </div>
    );
}

export default StudentDashboard;
