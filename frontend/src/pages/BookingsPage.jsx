import React, { useState, useEffect } from 'react';
import '../components/Bookings/BookingsPage.css';
import { bookingsAPI } from '../services/api';

function BookingsPage({ user, onBack }) {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchBookings = async () => {
      try {
        const data = await bookingsAPI.getBookings(user.user_id);
        setBookings(data);
      } catch (err) {
        console.error('Error fetching bookings:', err);
      } finally {
        setLoading(false);
      }
    };
    
    fetchBookings();
  }, [user.user_id]);

  return (
    <div className="bookings-page animate-fade-in">
      <div className="bookings-header">
        <button className="back-btn" onClick={onBack}>← Back to Chat</button>
        <h1>My Bookings</h1>
      </div>

      {loading ? (
        <div className="loading">Loading your bookings...</div>
      ) : bookings.length === 0 ? (
        <div className="no-bookings">
          <p>You haven't made any bookings yet.</p>
        </div>
      ) : (
        <div className="bookings-list">
          {bookings.map((booking, index) => (
            <div key={index} className="booking-card glass-morphism">
              <div className="booking-details">
                <h3>{booking.hotel_name || booking.hotel_id}</h3>
                <div className="booking-meta">
                  <span>📅 {booking.check_in} to {booking.check_out}</span>
                  <span>💰 Total: ₹{booking.total_price}</span>
                </div>
                <div className="booking-status">Status: <strong>{booking.status}</strong></div>
              </div>
              <div className="booking-id">ID: {booking._id || booking.timestamp}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default BookingsPage;
