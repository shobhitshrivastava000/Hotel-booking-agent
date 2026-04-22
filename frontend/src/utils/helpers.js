// Helper function to calculate total price
export const calculateTotalPrice = (hotel, checkIn, checkOut) => {
  if (!checkIn || !checkOut) return hotel.price;
  const start = new Date(checkIn);
  const end = new Date(checkOut);
  const diffTime = Math.abs(end - start);
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
  return hotel.price * (diffDays || 1);
};

// Format date for display
export const formatDate = (dateString) => {
  const options = { year: 'numeric', month: 'short', day: 'numeric' };
  return new Date(dateString).toLocaleDateString('en-IN', options);
};
