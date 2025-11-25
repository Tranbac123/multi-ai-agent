import { useState, useEffect, useCallback } from 'react';

const STORAGE_KEYS = {
  CONVERSATIONS: 'chatbot_conversations',
  CURRENT_SESSION: 'chatbot_current_session',
  SETTINGS: 'chatbot_settings'
};

const DEFAULT_SETTINGS = {
  maxConversations: 50,
  maxMessagesPerConversation: 100,
  autoSave: true
};

const useChatStorage = () => {
  const [conversations, setConversations] = useState({});
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [settings, setSettings] = useState(DEFAULT_SETTINGS);

  // Generate unique session ID
  const generateSessionId = useCallback(() => {
    return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }, []);

  // Load data from localStorage on mount
  useEffect(() => {
    try {
      // Load conversations
      const storedConversations = localStorage.getItem(STORAGE_KEYS.CONVERSATIONS);
      if (storedConversations) {
        setConversations(JSON.parse(storedConversations));
      }

      // Load current session
      const storedSession = localStorage.getItem(STORAGE_KEYS.CURRENT_SESSION);
      if (storedSession) {
        setCurrentSessionId(storedSession);
      } else {
        // Create new session if none exists
        const newSessionId = generateSessionId();
        setCurrentSessionId(newSessionId);
        localStorage.setItem(STORAGE_KEYS.CURRENT_SESSION, newSessionId);
      }

      // Load settings
      const storedSettings = localStorage.getItem(STORAGE_KEYS.SETTINGS);
      if (storedSettings) {
        setSettings({ ...DEFAULT_SETTINGS, ...JSON.parse(storedSettings) });
      }
    } catch (error) {
      console.error('Error loading chat storage:', error);
    }
  }, [generateSessionId]);

  // Save conversations to localStorage
  const saveConversations = useCallback((updatedConversations) => {
    try {
      localStorage.setItem(STORAGE_KEYS.CONVERSATIONS, JSON.stringify(updatedConversations));
      setConversations(updatedConversations);
    } catch (error) {
      console.error('Error saving conversations:', error);
    }
  }, []);

  // Save current conversation
  const saveCurrentConversation = useCallback((messages) => {
    if (!currentSessionId || !settings.autoSave) return;

    try {
      const updatedConversations = {
        ...conversations,
        [currentSessionId]: {
          id: currentSessionId,
          title: generateConversationTitle(messages),
          messages: messages.slice(-settings.maxMessagesPerConversation),
          createdAt: conversations[currentSessionId]?.createdAt || new Date().toISOString(),
          updatedAt: new Date().toISOString()
        }
      };

      // Remove old conversations if exceeding limit
      const conversationIds = Object.keys(updatedConversations);
      if (conversationIds.length > settings.maxConversations) {
        const sortedIds = conversationIds.sort((a, b) => 
          new Date(updatedConversations[b].updatedAt) - new Date(updatedConversations[a].updatedAt)
        );
        const idsToKeep = sortedIds.slice(0, settings.maxConversations);
        const filteredConversations = {};
        idsToKeep.forEach(id => {
          filteredConversations[id] = updatedConversations[id];
        });
        saveConversations(filteredConversations);
      } else {
        saveConversations(updatedConversations);
      }
    } catch (error) {
      console.error('Error saving current conversation:', error);
    }
  }, [currentSessionId, conversations, settings, saveConversations]);

  // Generate conversation title from first message
  const generateConversationTitle = useCallback((messages) => {
    if (messages.length === 0) return 'New Conversation';
    
    const firstUserMessage = messages.find(msg => msg.role === 'user');
    if (!firstUserMessage) return 'New Conversation';
    
    const title = firstUserMessage.content.slice(0, 50);
    return title.length < firstUserMessage.content.length ? `${title}...` : title;
  }, []);

  // Create new conversation
  const createNewConversation = useCallback(() => {
    const newSessionId = generateSessionId();
    setCurrentSessionId(newSessionId);
    localStorage.setItem(STORAGE_KEYS.CURRENT_SESSION, newSessionId);
    return newSessionId;
  }, [generateSessionId]);

  // Switch to existing conversation
  const switchToConversation = useCallback((sessionId) => {
    if (conversations[sessionId]) {
      setCurrentSessionId(sessionId);
      localStorage.setItem(STORAGE_KEYS.CURRENT_SESSION, sessionId);
      return conversations[sessionId].messages;
    }
    return [];
  }, [conversations]);

  // Delete conversation
  const deleteConversation = useCallback((sessionId) => {
    const updatedConversations = { ...conversations };
    delete updatedConversations[sessionId];
    saveConversations(updatedConversations);

    // If deleting current conversation, create new one
    if (sessionId === currentSessionId) {
      createNewConversation();
    }
  }, [conversations, currentSessionId, saveConversations, createNewConversation]);

  // Get current conversation messages
  const getCurrentMessages = useCallback(() => {
    return conversations[currentSessionId]?.messages || [];
  }, [conversations, currentSessionId]);

  // Get conversation list for sidebar
  const getConversationList = useCallback(() => {
    return Object.values(conversations)
      .sort((a, b) => new Date(b.updatedAt) - new Date(a.updatedAt));
  }, [conversations]);

  // Update conversation title
  const updateConversationTitle = useCallback((sessionId, newTitle) => {
    if (conversations[sessionId]) {
      const updatedConversations = {
        ...conversations,
        [sessionId]: {
          ...conversations[sessionId],
          title: newTitle,
          updatedAt: new Date().toISOString()
        }
      };
      saveConversations(updatedConversations);
    }
  }, [conversations, saveConversations]);

  // Export all conversations
  const exportConversations = useCallback(() => {
    const exportData = {
      conversations,
      settings,
      exportedAt: new Date().toISOString(),
      version: '1.0'
    };
    return JSON.stringify(exportData, null, 2);
  }, [conversations, settings]);

  // Import conversations
  const importConversations = useCallback((importData) => {
    try {
      const data = JSON.parse(importData);
      if (data.conversations) {
        saveConversations(data.conversations);
      }
      if (data.settings) {
        const newSettings = { ...DEFAULT_SETTINGS, ...data.settings };
        setSettings(newSettings);
        localStorage.setItem(STORAGE_KEYS.SETTINGS, JSON.stringify(newSettings));
      }
      return true;
    } catch (error) {
      console.error('Error importing conversations:', error);
      return false;
    }
  }, [saveConversations]);

  // Clear all conversations
  const clearAllConversations = useCallback(() => {
    localStorage.removeItem(STORAGE_KEYS.CONVERSATIONS);
    localStorage.removeItem(STORAGE_KEYS.CURRENT_SESSION);
    setConversations({});
    const newSessionId = generateSessionId();
    setCurrentSessionId(newSessionId);
    localStorage.setItem(STORAGE_KEYS.CURRENT_SESSION, newSessionId);
  }, [generateSessionId]);

  return {
    // State
    currentSessionId,
    conversations,
    settings,
    
    // Actions
    saveCurrentConversation,
    createNewConversation,
    switchToConversation,
    deleteConversation,
    getCurrentMessages,
    getConversationList,
    updateConversationTitle,
    
    // Import/Export
    exportConversations,
    importConversations,
    clearAllConversations
  };
};

export default useChatStorage;
