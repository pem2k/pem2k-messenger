import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Container,
  Typography,
  Box,
  TextField,
  Button,
  Paper,
  AppBar,
  Toolbar,
  IconButton
} from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import api from '../config/axios.js';
import io from 'socket.io-client';

function ChatPage() {
  const { username } = useParams(); // Get username from URL
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();
  const messagesEndRef = useRef(null);
  const [socket, setSocket] = useState(null);

  // Scroll to bottom when new messages arrive
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  // Fetch conversation
  const fetchConversation = async () => {
    try {
      const response = await api.get(`/api/messages/conversation/${username}`, {
        withCredentials: true
      });
      setMessages(response.data.messages);
      scrollToBottom();
    } catch (error) {
      console.error('Error fetching conversation:', error);
      if (error.response?.status === 401) {
        navigate('/');
      }
    }
  };

  // Send message
  const handleSendMessage = async (e) => {
  e.preventDefault();
  if (!newMessage.trim()) return;

  setError('');

  // If first message and socket might not be ready, wait a bit
  if (messages.length === 0 && socket) {
    await new Promise(resolve => setTimeout(resolve, 1000));
  }

  if (!socket) return; // Still check after wait

  // Optimistically add message to UI
  const tempMessage = {
    id: Date.now(),
    text: newMessage,
    timestamp: new Date().toISOString(),
    is_mine: true
  };
  setMessages(prev => [...prev, tempMessage]);

  // Send via WebSocket
  socket.emit('send_message', {
    to: username,
    text: newMessage
  });

  setNewMessage('');
  scrollToBottom();
};

  // Initial fetch
  useEffect(() => {
    fetchConversation();
  }, [username]);

  // WebSocket connection
useEffect(() => {
  // Connect to your Flask server
  const newSocket = io(process.env.REACT_APP_API_URL || 'http://localhost:5000', {
    withCredentials: true
  });

  // Connection established
  newSocket.on('connect', () => {
    console.log('WebSocket connected');
  });

  // Listen for new messages
  newSocket.on('new_message', (message) => {
    // Only add if it's for this conversation
    if (message.from === username || message.to === username) {
      setMessages(prev => [...prev, {
        id: message.id,
        text: message.text,
        timestamp: message.timestamp,
        is_mine: message.from !== username
      }]);
      scrollToBottom();
    }
  });

  // Listen for message sent confirmation
  newSocket.on('message_sent', (message) => {
    // Message we sent was confirmed - already in state from optimistic update
    console.log('Message sent confirmed:', message);
  });

  // Error handling
  newSocket.on('error', (error) => {
    setError(error.message);
  });

  setSocket(newSocket);

  // Cleanup on unmount
  return () => {
    newSocket.close();
  };
}, [username]);

  // Auto-scroll when messages update
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  return (
    <>
      <AppBar position="static">
        <Toolbar>
          <IconButton
            edge="start"
            color="inherit"
            onClick={() => navigate('/inbox')}
            sx={{ mr: 2 }}
          >
            <ArrowBackIcon />
          </IconButton>
          <Typography variant="h6">
            Chat with {username}
          </Typography>
        </Toolbar>
      </AppBar>

      <Container maxWidth="md" sx={{ mt: 2, mb: 2 }}>
        {/* Messages Container */}
        <Paper
          elevation={3}
          sx={{
            height: '70vh',
            overflow: 'auto',
            p: 2,
            mb: 2,
            display: 'flex',
            flexDirection: 'column'
          }}
        >
          {messages.length === 0 ? (
            <Typography color="text.secondary" textAlign="center">
              No messages yet. Start the conversation!
            </Typography>
          ) : (
            messages.map((msg) => (
              <Box
                key={msg.id}
                sx={{
                  display: 'flex',
                  justifyContent: msg.is_mine ? 'flex-end' : 'flex-start',
                  mb: 2
                }}
              >
                <Paper
                  elevation={1}
                  sx={{
                    p: 1.5,
                    maxWidth: '70%',
                    bgcolor: msg.is_mine ? 'primary.main' : 'grey.200',
                    color: msg.is_mine ? 'white' : 'text.primary'
                  }}
                >
                  <Typography variant="body1">{msg.text}</Typography>
                  <Typography
                    variant="caption"
                    sx={{
                      display: 'block',
                      mt: 0.5,
                      opacity: 0.7,
                      fontSize: '0.7rem'
                    }}
                  >
                    {new Date(msg.timestamp).toLocaleTimeString()}
                  </Typography>
                </Paper>
              </Box>
            ))
          )}
          <div ref={messagesEndRef} />
        </Paper>

        {/* Send Message Form */}
        <Paper elevation={3} sx={{ p: 2 }}>
          {error && (
            <Typography color="error" variant="body2" sx={{ mb: 1 }}>
              {error}
            </Typography>
          )}
          <Box component="form" onSubmit={handleSendMessage} sx={{ display: 'flex', gap: 1 }}>
            <TextField
              fullWidth
              placeholder="Type a message..."
              value={newMessage}
              onChange={(e) => setNewMessage(e.target.value)}
              autoFocus
            />
            <Button
              type="submit"
              variant="contained"
              disabled={!newMessage.trim()}
            >
              Send
            </Button>
          </Box>
        </Paper>
      </Container>
    </>
  );
}

export default ChatPage;