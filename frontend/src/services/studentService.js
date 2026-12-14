
import axios from "axios";

const API_URL = "http://localhost:8000";

export const getStudents = async () => {
    const response = await axios.get(`${API_URL}/students`, {
        withCredentials: true
    });
    return response.data;
};

export const createStudent = async (studentData) => {
    const response = await axios.post(
        `${API_URL}/students`,
        studentData,
        { withCredentials: true }
    );
    return response.data;
};

export const updateStudent = async (studentId, studentData) => {
    const response = await axios.put(
        `${API_URL}/students/${studentId}`,
        studentData,
        { withCredentials: true }
    );
    return response.data;
};

export const deleteStudent = async (studentId) => {
    const response = await axios.delete(
        `${API_URL}/students/${studentId}`,
        { withCredentials: true }
    );
    return response.data;
};

export const createStudentAccount = async (studentId, password) => {
    const response = await axios.post(
        `${API_URL}/students/${studentId}/account`,
        { password },
        { withCredentials: true }
    );
    return response.data;
};
