
import Navbar from "./components/Navbar";
import StudentList from "./components/StudentList";
import "./App.css";

function App() {
    return (
        <div>
            <Navbar />
            <main className="main-content">
                <StudentList />
            </main>
        </div>
    );
}

export default App;
