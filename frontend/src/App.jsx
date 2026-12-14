
import { useEffect, useState } from "react";
import Navbar from "./components/Navbar";
import Login from "./components/Login";
import StudentList from "./components/StudentList";
import StudentDashboard from "./components/StudentDashboard";
import ProfessorDashboard from "./components/ProfessorDashboard";
import { getCurrentUser, logout } from "./services/authService";
import "./App.css";

function App() {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const checkSession = async () => {
            try {
                const currentUser = await getCurrentUser();
                setUser(currentUser);
            } catch {
                setUser(null);
            } finally {
                setLoading(false);
            }
        };

        checkSession();
    }, []);

    const handleLogout = async () => {
        try {
            await logout();
            setUser(null);
        } catch (error) {
            console.error("Logout failed:", error);
        }
    };

    if (loading) {
        return <p>Checking authentication...</p>;
    }

    return (
        <div>
            <Navbar />

            <main className="main-content">
                {!user ? (
                    <Login onLogin={setUser} />
                ) : (
                    <>
                        <div className="dashboard-header">
                            <div>
                                <h2>Welcome, {user.name}</h2>
                                <p>Role: {user.role}</p>
                            </div>

                            <button onClick={handleLogout}>
                                Logout
                            </button>
                        </div>

                        {user.role === "admin" && (
                            <StudentList user={user} />
                        )}

                        {user.role === "professor" && (
                            <ProfessorDashboard />
                        )}

                        {user.role === "student" && (
                            <StudentDashboard />
                        )}
                    </>
                )}
            </main>
        </div>
    );
}

export default App;
