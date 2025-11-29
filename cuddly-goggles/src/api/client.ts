import axios from 'axios';
import { Platform } from 'react-native';

// Default to Android emulator localhost if not specified
const DEFAULT_URL = Platform.OS === 'android' ? 'http://10.0.2.2:8000' : 'http://localhost:8000';
const BACKEND_URL = process.env.BACKEND_URL || DEFAULT_URL;

const client = axios.create({
  baseURL: BACKEND_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
});

export default client;
