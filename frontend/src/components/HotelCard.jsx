import React from 'react';
import './HotelCard.css';

function HotelCard({ hotel, user, dates }) {
  const handleBook = async () => {
    // Calculate total price based on duration
    const calculateTotal = () => {
      if (!dates.check_in || !dates.check_out) return hotel.price;
      const start = new Date(dates.check_in);
      const end = new Date(dates.check_out);
      const diffTime = Math.abs(end - start);
      const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
      return hotel.price * (diffDays || 1);
    };

    try {
      const response = await fetch('http://localhost:8000/book', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          hotel_id: hotel.id || hotel.name,
          hotel_name: hotel.name,
          user_id: user.user_id,
          check_in: dates.check_in,
          check_out: dates.check_out,
          total_price: calculateTotal()
        })
      });
      const data = await response.json();
      if (data.status === 'success' && data.checkout_url) {
        // Redirect to Stripe Checkout
        window.location.href = data.checkout_url;
      }
    } catch (error) {
      console.error('Booking error:', error);
      alert('Sorry, there was an error processing your booking.');
    }
  };

  return (
    <div className="hotel-card glass-morphism animate-fade-in">
      <div className="hotel-image">
        <img src={hotel.image_url} alt={hotel.name} />
        <div className="hotel-rating">★ {hotel.rating}</div>
      </div>
      <div className="hotel-info">
        <div className="hotel-location">{hotel.location}</div>
        <h4 className="hotel-name">{hotel.name}</h4>
        <p className="hotel-desc">{hotel.description}</p>
        <div className="hotel-footer">
          <div className="hotel-price">
            <span className="price-val">₹{hotel.price}</span>
            <span className="price-unit">/ night</span>
          </div>
          <button className="book-btn" onClick={handleBook}>Book Now</button>
        </div>
      </div>
    </div>
  );
}

export default HotelCard;
