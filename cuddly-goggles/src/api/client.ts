import axios from 'axios';

const BACKEND_URL = process.env.BACKEND_URL || 'https://api.example.com';

const client = axios.create({
  baseURL: BACKEND_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
});

export default client;
