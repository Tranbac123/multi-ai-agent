import { useState, useEffect, useCallback } from 'react';
import * as api from '../services/api';

export function useChat() {
  const [conversations, setConversations] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [sending, setSending] = useState(false);
  const [hasMore, setHasMore] = useState(false);

  // Load conversations on mount
  useEffect(() => {
    loadConversations();
  }, []);

  // Load active conversation from localStorage
  useEffect(() => {
    const savedActiveId = localStorage.getItem('activeConversationId');
    if (savedActiveId && conversations.length > 0) {
      const found = conversations.find(c => c.id === savedActiveId);
      if (found) {
        setActiveId(savedActiveId);
        loadMessages(savedActiveId);
      } else if (conversations.length > 0) {
        selectConversation(conversations[0].id);
      }
    } else if (conversations.length > 0) {
      selectConversation(conversations[0].id);
    }
  }, [conversations]);

  const loadConversations = useCallback(async () => {
    try {
      setLoading(true);
      const data = await api.listConversations();
      setConversations(data.conversations || []);
      
      // If no conversations exist, create one
      if (!data.conversations || data.conversations.length === 0) {
        const newConv = await api.createConversation();
        setConversations([newConv]);
        setActiveId(newConv.id);
        localStorage.setItem('activeConversationId', newConv.id);
        setMessages([]);
      }
    } catch (error) {
      console.error('Failed to load conversations:', error);
    } finally {
      setLoading(false);
    }
  }, []);

  const loadMessages = useCallback(async (conversationId, before = null) => {
    try {
      const data = await api.listMessages(conversationId, 50, before);
      const newMessages = data.messages || [];
      
      if (before) {
        // Prepend older messages for infinite scroll
        setMessages(prev => [...newMessages, ...prev]);
      } else {
        // Replace all messages
        setMessages(newMessages);
      }
      
      setHasMore(newMessages.length === 50);
    } catch (error) {
      console.error('Failed to load messages:', error);
      setMessages([]);
    }
  }, []);

  const selectConversation = useCallback((conversationId) => {
    setActiveId(conversationId);
    localStorage.setItem('activeConversationId', conversationId);
    loadMessages(conversationId);
  }, [loadMessages]);

  const loadMore = useCallback(() => {
    if (activeId && messages.length > 0 && hasMore) {
      const oldestMessage = messages[0];
      loadMessages(activeId, oldestMessage.created_at);
    }
  }, [activeId, messages, hasMore, loadMessages]);

  const send = useCallback(async (content) => {
    if (!content.trim() || sending) return;

    // Create user message outside try block so it's accessible in catch
    const userMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: content.trim(),
      created_at: new Date().toISOString(),
      conversation_id: activeId
    };

    try {
      setSending(true);
      
      // Optimistically add user message
      setMessages(prev => [...prev, userMessage]);

      // Call the /ask endpoint
      const response = await api.ask(content.trim(), activeId);
      
      // Update activeId if a new conversation was created
      if (response.conversation_id && response.conversation_id !== activeId) {
        setActiveId(response.conversation_id);
        localStorage.setItem('activeConversationId', response.conversation_id);
        // Reload conversations to get the new one
        await loadConversations();
        // Load messages for the new conversation
        await loadMessages(response.conversation_id);
        return;
      }

      // Add assistant message
      const assistantMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.reply,
        created_at: new Date().toISOString(),
        conversation_id: activeId
      };
      setMessages(prev => [...prev, assistantMessage]);

      // Auto-title if this is the first message and title is "New chat"
      const currentConv = conversations.find(c => c.id === activeId);
      if (currentConv && currentConv.title === 'New chat') {
        const words = content.trim().split(' ').slice(0, 8).join(' ');
        const newTitle = words.length > 50 ? words.substring(0, 47) + '...' : words;
        try {
          await api.renameConversation(activeId, newTitle);
          // Update local state
          setConversations(prev => prev.map(c => 
            c.id === activeId ? { ...c, title: newTitle } : c
          ));
        } catch (error) {
          console.error('Failed to auto-title conversation:', error);
        }
      }

      // Refresh conversations to update last message
      await loadConversations();

    } catch (error) {
      console.error('Failed to send message:', error);
      // Remove the optimistic user message on error
      setMessages(prev => prev.filter(m => m.id !== userMessage.id));
    } finally {
      setSending(false);
    }
  }, [activeId, sending, conversations, loadConversations, loadMessages]);

  const newConversation = useCallback(async () => {
    try {
      const newConv = await api.createConversation();
      setConversations(prev => [newConv, ...prev]);
      selectConversation(newConv.id);
    } catch (error) {
      console.error('Failed to create conversation:', error);
    }
  }, [selectConversation]);

  const renameConversation = useCallback(async (conversationId, title) => {
    try {
      await api.renameConversation(conversationId, title);
      setConversations(prev => prev.map(c => 
        c.id === conversationId ? { ...c, title } : c
      ));
    } catch (error) {
      console.error('Failed to rename conversation:', error);
      throw error;
    }
  }, []);

  const deleteConversation = useCallback(async (conversationId) => {
    try {
      await api.deleteConversation(conversationId);
      setConversations(prev => prev.filter(c => c.id !== conversationId));
      
      // If we deleted the active conversation, select another one
      if (conversationId === activeId) {
        const remaining = conversations.filter(c => c.id !== conversationId);
        if (remaining.length > 0) {
          selectConversation(remaining[0].id);
        } else {
          // Create a new conversation if none left
          await newConversation();
        }
      }
    } catch (error) {
      console.error('Failed to delete conversation:', error);
      throw error;
    }
  }, [activeId, conversations, selectConversation, newConversation]);

  return {
    conversations,
    activeId,
    messages,
    loading,
    sending,
    hasMore,
    selectConversation,
    loadMore,
    send,
    newConversation,
    renameConversation,
    deleteConversation
  };
}