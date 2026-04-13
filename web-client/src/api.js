import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'multipart/form-data',
    },
});

// Upload CSV file
export const uploadCSV = async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/upload/', formData);
    return response.data;
};

// Get upload history
export const getHistory = async () => {
    const response = await api.get('/history/');
    return response.data;
};

// Get specific upload details
export const getHistoryDetail = async (id) => {
    const response = await api.get(`/history/${id}/`);
    return response.data;
};

// Download PDF report
export const downloadReport = async (id) => {
    const response = await api.get(`/report/${id}/`, {
        responseType: 'blob',
    });

    // Create download link
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `report_${id}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
};

export default api;
