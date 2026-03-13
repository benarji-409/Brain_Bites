/**
 * Authentication & API utilities for Remaindz
 */

const API_BASE = 'http://localhost:5000';

// Optional: Firebase Configuration (for future Firebase integration)
const FIREBASE_CONFIG = {
    apiKey: "YOUR_API_KEY",
    authDomain: "your-project.firebaseapp.com",
    projectId: "your-project-id",
    storageBucket: "your-project.appspot.com",
    messagingSenderId: "123456789",
    appId: "1:123456789:web:abcdef123456"
};

/**
 * Get current auth token from localStorage
 */
function getAuthToken() {
    return localStorage.getItem('auth_token') || null;
}

/**
 * Store auth token in localStorage
 */
function setAuthToken(token) {
    if (token) {
        localStorage.setItem('auth_token', token);
        console.log('✅ Token stored');
    }
}

/**
 * Clear auth token (logout)
 */
function clearAuthToken() {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user_email');
    console.log('✅ Token cleared');
}

/**
 * Check if user is authenticated
 */
function isAuthenticated() {
    return getAuthToken() !== null;
}

/**
 * Redirect to login if not authenticated
 */
function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = 'login.html';
    }
}

/**
 * Redirect to home if already authenticated
 */
function requireNoAuth() {
    if (isAuthenticated()) {
        window.location.href = 'home.html';
    }
}

/**
 * Make authenticated API call
 */
async function apiCall(endpoint, options = {}) {
    const token = getAuthToken();
    const headers = {
        'Content-Type': 'application/json',
        ...(token && { 'Authorization': `Bearer ${token}` }),
        ...options.headers
    };

    const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers
    });

    const data = await response.json();

    // If unauthorized, clear token and redirect to login
    if (response.status === 401) {
        clearAuthToken();
        window.location.href = 'login.html';
    }

    return { status: response.status, data };
}

/**
 * Backend Signup - Create a new user account
 */
async function backendSignup(email, password) {
    try {
        console.log('📤 Signing up:', email);
        
        const response = await fetch(`${API_BASE}/signup`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                email: email.toLowerCase().trim(), 
                password 
            })
        });

        const data = await response.json();
        console.log('📥 Signup response:', data);

        if (!response.ok) {
            throw new Error(data.error || 'Signup failed');
        }

        // Store auth info
        setAuthToken(data.uid || 'token_' + Date.now());
        localStorage.setItem('user_email', email.toLowerCase().trim());
        localStorage.setItem('user_uid', data.uid || '');

        return { success: true, uid: data.uid, email };
    } catch (error) {
        console.error('❌ Signup error:', error);
        return { success: false, error: error.message };
    }
}

/**
 * Backend Login - Authenticate user
 */
async function backendLogin(email, password) {
    try {
        console.log('📤 Logging in:', email);
        
        const response = await fetch(`${API_BASE}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                email: email.toLowerCase().trim(), 
                password 
            })
        });

        const data = await response.json();
        console.log('📥 Login response:', data);

        if (!response.ok) {
            throw new Error(data.error || 'Login failed');
        }

        // Store auth info
        setAuthToken(data.uid || 'token_' + Date.now());
        localStorage.setItem('user_email', email.toLowerCase().trim());
        localStorage.setItem('user_uid', data.uid || '');

        return { success: true, uid: data.uid, email };
    } catch (error) {
        console.error('❌ Login error:', error);
        return { success: false, error: error.message };
    }
}

/**
 * Firebase Signup (Legacy - kept for compatibility)
 */
async function firebaseSignup(email, password) {
    return backendSignup(email, password);
}

/**
 * Firebase Login (Legacy - kept for compatibility)
 */
async function firebaseLogin(email, password) {
    return backendLogin(email, password);
}

/**
 * Logout
 */
function logout() {
    clearAuthToken();
    window.location.href = 'login.html';
}

/**
 * Display error toast notification
 */
function showError(message) {
    const toast = document.createElement('div');
    toast.className = 'fixed bottom-4 right-4 bg-red-500 text-white px-4 py-3 rounded-lg shadow-lg z-50';
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 5000);
}

/**
 * Display success toast notification
 */
function showSuccess(message) {
    const toast = document.createElement('div');
    toast.className = 'fixed bottom-4 right-4 bg-green-500 text-white px-4 py-3 rounded-lg shadow-lg z-50';
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 5000);
}

/**
 * Display loading toast notification
 */
function showLoading(message) {
    const toast = document.createElement('div');
    toast.className = 'fixed bottom-4 right-4 bg-blue-500 text-white px-4 py-3 rounded-lg shadow-lg z-50 flex items-center gap-2';
    toast.innerHTML = `<span class="animate-spin">⏳</span> ${message}`;
    toast.id = 'loading-toast';
    document.body.appendChild(toast);
    return toast;
}

/**
 * Clear loading toast
 */
function hideLoading() {
    const toast = document.getElementById('loading-toast');
    if (toast) toast.remove();
}

// Initialize on page load
// Firebase initialization not needed - using bcrypt auth instead
