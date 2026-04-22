import React, { useState, useEffect, useRef } from 'react';
import ChatWindow from './components/ChatWindow/ChatWindow';
import HotelCard from './components/HotelCard/HotelCard';
import BookingsPage from './components/Bookings/BookingsPage';
import AuthPage from './components/Auth/AuthPage';
import { chatAPI } from './services/api';
import './App.css';

function App() {
  // Load user from localStorage on startup
  const [user, setUser] = useState(() => {
    const savedUser = localStorage.getItem('staySmartUser');
    return savedUser ? JSON.parse(savedUser) : null;
  });

  const [view, setView] = useState('chat'); // 'chat' or 'bookings'
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'Hello! I am your AI Hotel Assistant. Where would you like to go today?' }
  ]);
  const [hotels, setHotels] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [searchParams, setSearchParams] = useState({ check_in: null, check_out: null });
  const [loading, setLoading] = useState(false);

  const handleSendMessage = async (text) => {
    const newMessages = [...messages, { role: 'user', text }];
    setMessages(newMessages);
    setLoading(true);

    try {
      const data = await chatAPI.sendMessage(text, user.user_id, newMessages);

      setMessages([...newMessages, { role: 'assistant', text: data.reply }]);
      setHotels(data.results || []);
      setRecommendations(data.recommendations || []);
      
      // Store the real dates extracted by the AI
      if (data.intent.check_in && data.intent.check_out) {
        setSearchParams({
          check_in: data.intent.check_in,
          check_out: data.intent.check_out
        });
      }
    } catch (error) {
      console.error('Error:', error);
      setMessages([...newMessages, { role: 'assistant', text: 'Sorry, I am having trouble connecting to the server.' }]);
    } finally {
      setLoading(false);
    }
  };

  const handleLoginSuccess = (userData) => {
    setUser(userData);
    localStorage.setItem('staySmartUser', JSON.stringify(userData));
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.removeItem('staySmartUser');
    setView('chat');
  };

  if (!user) {
    return (
      <div className="app-container">
        <header className="app-header glass-morphism">
          <div className="logo">Stay<span>Smart</span> AI</div>
        </header>
        <AuthPage onLoginSuccess={handleLoginSuccess} />
      </div>
    );
  }

  return (
    <div className="app-container">
      <header className="app-header glass-morphism">
        <div className="logo">Stay<span>Smart</span> AI</div>
        <nav className="header-nav">
          <button
            className={`nav-item ${view === 'chat' ? 'active' : ''}`}
            onClick={() => setView('chat')}
          >
            Chat Agent
          </button>
          <button
            className={`nav-item ${view === 'bookings' ? 'active' : ''}`}
            onClick={() => setView('bookings')}
          >
            My Bookings
          </button>
          <button className="nav-item logout-btn" onClick={handleLogout}>
            Logout {user.username}
          </button>
        </nav>
      </header>

      <main className="app-main">
        {view === 'chat' ? (
          <div className="content-grid animate-fade-in">
            <section className="chat-section">
              <ChatWindow
                messages={messages}
                onSendMessage={handleSendMessage}
                loading={loading}
              />
            </section>

            <section className="results-section">
              {recommendations.length > 0 && (
                <div className="recommendations-container">
                  <h3>Smart Recommendations</h3>
                  <div className="rec-grid">
                    {recommendations.map((rec, index) => (
                      <div key={index} className="rec-card glass-morphism animate-fade-in">
                        <span className="rec-badge">{rec.type}</span>
                        <h4>{rec.hotel.name}</h4>
                        <p>₹{rec.hotel.price} / night</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="hotels-header">
                <h3>{hotels.length > 0 ? `Available Hotels (${hotels.length})` : 'Search for hotels to see results'}</h3>
              </div>

              <div className="hotels-grid">
                {hotels.map((hotel) => (
                  <HotelCard 
                    key={hotel.id} 
                    hotel={hotel} 
                    user={user} 
                    dates={searchParams}
                  />
                ))}
              </div>
            </section>
          </div>
        ) : (
          <BookingsPage user={user} onBack={() => setView('chat')} />
        )}
      </main>
    </div>
  );
}

export default App;
