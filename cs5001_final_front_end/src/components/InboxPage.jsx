import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { 
  Container, 
  Typography, 
  Box, 
  List, 
  ListItem, 
  ListItemText, 
  Button,
  Paper,
  Grid,
  Divider,
  AppBar,
  Toolbar
} from '@mui/material';
import api from '../config/axios.js';

function InboxPage() {
  const [users, setUsers] = useState([]);
  const [messages, setMessages] = useState([]);
  const navigate = useNavigate();

  // Fetch users list
  const fetchUsers = async () => {
    try {
      const response = await api.get('/api/users', { withCredentials: true });
      setUsers(response.data.users);
    } catch (error) {
      console.error('Error fetching users:', error);
      if (error.response?.status === 401) {
        navigate('/');
      }
    }
  };

  // Fetch inbox messages
  const fetchInbox = async () => {
    try {
      const response = await api.get('/api/messages', { withCredentials: true });
      setMessages(response.data.messages);
    } catch (error) {
      console.error('Error fetching messages:', error);
    }
  };

  // Logout function
  const handleLogout = async () => {
    try {
      await api.post('/api/logout', {}, { withCredentials: true });
      navigate('/');
    } catch (error) {
      console.error('Error logging out:', error);
    }
  };

  // Group messages by sender - only keep most recent from each user
  const getGroupedMessages = () => {
    const grouped = {};
    
    // Messages are already sorted by timestamp desc from backend
    messages.forEach(msg => {
      if (!grouped[msg.from]) {
        grouped[msg.from] = msg;
      }
    });
    
    return Object.values(grouped);
  };

  // Initial fetch
  useEffect(() => {
    fetchUsers();
    fetchInbox();
  }, []);

  // Polling - refresh inbox every 10 seconds
  useEffect(() => {
    const interval = setInterval(() => {
      fetchInbox();
    }, 10000);

    return () => clearInterval(interval);
  }, []);

  const groupedMessages = getGroupedMessages();

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
      {/* Header */}
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" sx={{ flexGrow: 1 }}>
            Messaging App
          </Typography>
          <Button color="inherit" onClick={handleLogout}>Logout</Button>
        </Toolbar>
      </AppBar>

      {/* Main Content Area */}
      <Box sx={{ display: 'flex', flexGrow: 1, overflow: 'hidden' }}>
        {/* Left Panel - Users List */}
        <Paper 
          elevation={3} 
          sx={{ 
            width: 250,
            display: 'flex',
            flexDirection: 'column',
            borderRadius: 0,
            borderRight: '1px solid',
            borderColor: 'divider'
          }}
        >
          <Box sx={{ p: 2, borderBottom: '1px solid', borderColor: 'divider' }}>
            <Typography variant="h6">Users</Typography>
          </Box>
          <List sx={{ flexGrow: 1, overflow: 'auto', p: 0 }}>
            {users.map((user) => (
              <ListItem 
                key={user.id} 
                component={Link} 
                to={`/chat/${user.username}`}
                sx={{ 
                  textDecoration: 'none', 
                  color: 'inherit',
                  borderBottom: '1px solid',
                  borderColor: 'divider',
                  '&:hover': { bgcolor: 'action.hover' }
                }}
              >
                <ListItemText primary={user.username} />
              </ListItem>
            ))}
          </List>
        </Paper>

        {/* Right Panel - Messages Inbox */}
        <Box sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
          <Box sx={{ p: 2, borderBottom: '1px solid', borderColor: 'divider', bgcolor: 'background.paper' }}>
            <Typography variant="h6">
              Inbox ({groupedMessages.length} conversation{groupedMessages.length !== 1 ? 's' : ''})
            </Typography>
          </Box>
          
          <Box sx={{ flexGrow: 1, overflow: 'auto', bgcolor: 'grey.50' }}>
            {groupedMessages.length === 0 ? (
              <Box sx={{ p: 4, textAlign: 'center' }}>
                <Typography color="text.secondary">No messages yet</Typography>
              </Box>
            ) : (
              <List sx={{ p: 0 }}>
                {groupedMessages.map((msg) => (
                  <ListItem 
                    key={msg.from}
                    component={Link}
                    to={`/chat/${msg.from}`}
                    sx={{ 
                      textDecoration: 'none', 
                      color: 'inherit',
                      borderBottom: '1px solid',
                      borderColor: 'divider',
                      bgcolor: 'background.paper',
                      '&:hover': { bgcolor: 'action.hover' },
                      py: 2,
                      px: 3
                    }}
                  >
                    <ListItemText 
                      primary={
                        <Typography variant="subtitle1" fontWeight="medium">
                          {msg.from}
                        </Typography>
                      }
                      secondary={
                        <Box>
                          <Typography 
                            component="span" 
                            variant="body2" 
                            color="text.primary"
                            sx={{
                              display: 'block',
                              overflow: 'hidden',
                              textOverflow: 'ellipsis',
                              whiteSpace: 'nowrap',
                              maxWidth: '100%'
                            }}
                          >
                            {msg.text}
                          </Typography>
                          <Typography component="span" variant="caption" color="text.secondary">
                            {new Date(msg.timestamp).toLocaleString()}
                          </Typography>
                        </Box>
                      }
                    />
                  </ListItem>
                ))}
              </List>
            )}
          </Box>
        </Box>
      </Box>
    </Box>
  );
}

export default InboxPage;