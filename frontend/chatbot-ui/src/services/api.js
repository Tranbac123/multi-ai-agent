const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8001';

export async function listConversations(userId = 'demo-user', limit = 20, offset = 0) {
  const response = await fetch(`${API_URL}/conversations?user_id=${userId}&limit=${limit}&offset=${offset}`);
  if (!response.ok) {
    throw new Error('Failed to fetch conversations');
  }
  return response.json();
}

export async function createConversation(userId = 'demo-user', title = 'New chat') {
  const response = await fetch(`${API_URL}/conversations`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ user_id: userId, title }),
  });
  if (!response.ok) {
    throw new Error('Failed to create conversation');
  }
  return response.json();
}

export async function getConversation(conversationId) {
  const response = await fetch(`${API_URL}/conversations/${conversationId}`);
  if (!response.ok) {
    throw new Error('Failed to fetch conversation');
  }
  return response.json();
}

export async function listMessages(conversationId, limit = 50, before = null) {
  let url = `${API_URL}/conversations/${conversationId}/messages?limit=${limit}`;
  if (before) {
    url += `&before=${before}`;
  }
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error('Failed to fetch messages');
  }
  return response.json();
}

export async function sendMessage(conversationId, role, content) {
  const response = await fetch(`${API_URL}/conversations/${conversationId}/messages`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ role, content }),
  });
  if (!response.ok) {
    throw new Error('Failed to send message');
  }
  return response.json();
}

export async function ask(message, sessionId = null) {
  const response = await fetch(`${API_URL}/ask`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ message, session_id: sessionId }),
  });
  if (!response.ok) {
    throw new Error('Failed to get response');
  }
  return response.json();
}

export async function deleteConversation(conversationId) {
  const response = await fetch(`${API_URL}/conversations/${conversationId}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    throw new Error('Failed to delete conversation');
  }
  return response.json();
}

export async function renameConversation(conversationId, title) {
  const response = await fetch(`${API_URL}/conversations/${conversationId}/title`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ title }),
  });
  if (!response.ok) {
    throw new Error('Failed to rename conversation');
  }
  return response.json();
}