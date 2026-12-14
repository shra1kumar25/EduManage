
import axios from "axios";

const API_URL = "http://localhost:8000";

export const getStudents = async () => {
    const response = await axios.get(`${API_URL}/students`, {
        withCredentials: true
    });

    return response.data;
};
