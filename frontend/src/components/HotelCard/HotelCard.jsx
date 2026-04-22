import React from 'react';
import './HotelCard.css';
import { bookingsAPI } from '../../services/api';
import { calculateTotalPrice } from '../../utils/helpers';

function HotelCard({ hotel, user, dates }) {
  const handleBook = async () => {
    const totalPrice = calculateTotalPrice(hotel, dates.check_in, dates.check_out);

    try {
      const data = await bookingsAPI.createBooking(
        hotel.id || hotel.name,
        hotel.name,
        user.user_id,
        dates.check_in,
        dates.check_out,
        totalPrice
      );

      if (data.status === 'success' && data.checkout_url) {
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
import React from 'react';
import './HotelCard.css';
import { bookingsAPI } from '../../services/api';
import { calculateTotalPrice } from '../../utils/helpers';

function HotelCard({ hotel, user, dates }) {
  const handleBook = async () => {
    const totalPrice = calculateTotalPrice(hotel, dates.check_in, dates.check_out);

    try {
      const data = await bookingsAPI.createBooking(
        hotel.id || hotel.name,
        hotel.name,
        user.user_id,
        dates.check_in,
        dates.check_out,
        totalPrice
      );

      if (data.status === 'success' && data.checkout_url) {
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
