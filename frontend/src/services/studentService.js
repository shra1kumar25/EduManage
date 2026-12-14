
import axios from "axios";

const API_URL = "http://127.0.0.1:8000";

export const getStudents = async () => {
    const response = await axios.get(`${API_URL}/students`);
    return response.data;
};
