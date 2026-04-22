const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Auth endpoints
export const authAPI = {
  login: async (username, password) => {
    const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });
    return response.json();
  },

  signup: async (username, email, password) => {
    const response = await fetch(`${API_BASE_URL}/api/auth/signup`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, email, password })
    });
    return response.json();
  }
};

// Chat endpoints
export const chatAPI = {
  sendMessage: async (message, userId, history) => {
    const response = await fetch(`${API_BASE_URL}/api/chat/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, user_id: userId, history })
    });
    return response.json();
  }
};

// Booking endpoints
export const bookingsAPI = {
  createBooking: async (hotelId, hotelName, userId, checkIn, checkOut, totalPrice) => {
    const response = await fetch(`${API_BASE_URL}/api/bookings/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        hotel_id: hotelId,
        hotel_name: hotelName,
        user_id: userId,
        check_in: checkIn,
        check_out: checkOut,
        total_price: totalPrice
      })
    });
    return response.json();
  },

  getBookings: async (userId) => {
    const response = await fetch(`${API_BASE_URL}/api/bookings/${userId}`);
    return response.json();
  }
};
