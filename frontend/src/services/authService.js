import axios from "axios";

const API_URL = "http://localhost:8000";

export const login = async (email, password) => {
    const response = await axios.post(
        `${API_URL}/auth/login`,
        { email, password },
        { withCredentials: true }
    );
    return response.data;
};

export const getCurrentUser = async () => {
    const response = await axios.get(
        `${API_URL}/auth/me`,
        { withCredentials: true }
    );
    return response.data.user;
};

export const logout = async () => {
    const response = await axios.post(
        `${API_URL}/auth/logout`,
        {},
        { withCredentials: true }
    );
    return response.data;
};
