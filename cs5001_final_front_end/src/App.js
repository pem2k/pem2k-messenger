import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import LoginPage from './components/LoginPage';
import InboxPage from './components/InboxPage';
import ChatPage from './components/ChatPage';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<LoginPage />} />
        <Route path="/inbox" element={<InboxPage />} />
        <Route path="/chat/:username" element={<ChatPage />} />
      </Routes>
    </Router>
  );
}

export default App;