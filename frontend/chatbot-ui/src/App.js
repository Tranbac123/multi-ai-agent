import React, { useState, useRef, useEffect } from 'react';
import { Bars3Icon, XMarkIcon } from '@heroicons/react/24/outline';
import { ConversationSidebar } from './components/ConversationSidebar';
import { MessageBubble } from './components/MessageBubble';
import { ChatInput } from './components/ChatInput';
import { useChat } from './hooks/useChat';
import './App.css';

function formatDateSeparator(date) {
  const today = new Date();
  const messageDate = new Date(date);
  
  if (messageDate.toDateString() === today.toDateString()) {
    return 'Today';
  }
  
  const yesterday = new Date(today);
  yesterday.setDate(yesterday.getDate() - 1);
  if (messageDate.toDateString() === yesterday.toDateString()) {
    return 'Yesterday';
  }
  
  return messageDate.toLocaleDateString();
}

function groupMessagesByDate(messages) {
  const groups = [];
  let currentDate = null;
  let currentGroup = [];
  
  messages.forEach(message => {
    const messageDate = new Date(message.created_at).toDateString();
    
    if (messageDate !== currentDate) {
      if (currentGroup.length > 0) {
        groups.push({ date: currentDate, messages: currentGroup });
      }
      currentDate = messageDate;
      currentGroup = [message];
    } else {
      currentGroup.push(message);
    }
  });
  
  if (currentGroup.length > 0) {
    groups.push({ date: currentDate, messages: currentGroup });
  }
  
  return groups;
}

function App() {
  const [sidebarVisible, setSidebarVisible] = useState(true);
  const messagesEndRef = useRef(null);
  const messagesContainerRef = useRef(null);
  
  const {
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
  } = useChat();

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Handle infinite scroll for loading older messages
  useEffect(() => {
    const container = messagesContainerRef.current;
    if (!container) return;

    const handleScroll = () => {
      if (container.scrollTop === 0 && hasMore && !loading) {
        const oldScrollHeight = container.scrollHeight;
        loadMore().then(() => {
          // Maintain scroll position after loading older messages
          const newScrollHeight = container.scrollHeight;
          container.scrollTop = newScrollHeight - oldScrollHeight;
        });
      }
    };

    container.addEventListener('scroll', handleScroll);
    return () => container.removeEventListener('scroll', handleScroll);
  }, [hasMore, loading, loadMore]);

  const toggleSidebar = () => {
    setSidebarVisible(!sidebarVisible);
  };

  const messageGroups = groupMessagesByDate(messages);
  const activeConversation = conversations.find(c => c.id === activeId);

  return (
    <div className="flex h-screen bg-white">
      {/* Sidebar */}
      <ConversationSidebar
        conversations={conversations}
        activeId={activeId}
        onSelectConversation={selectConversation}
        onNewConversation={newConversation}
        onRenameConversation={renameConversation}
        onDeleteConversation={deleteConversation}
        isVisible={sidebarVisible}
        onToggle={toggleSidebar}
      />

      {/* Main Chat Area */}
      <div className={`flex-1 flex flex-col transition-all duration-300 ${sidebarVisible ? 'lg:ml-0' : ''}`}>
        {/* Header */}
        <header className="bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              onClick={toggleSidebar}
              className="p-2 hover:bg-gray-100 rounded-lg lg:hidden"
            >
              {sidebarVisible ? (
                <XMarkIcon className="w-5 h-5" />
              ) : (
                <Bars3Icon className="w-5 h-5" />
              )}
            </button>
            
            <div>
              <h1 className="font-semibold text-lg">
                {activeConversation?.title || 'AI Chat Assistant'}
              </h1>
              <p className="text-sm text-gray-500">
                {loading ? 'Loading...' : `${messages.length} messages`}
              </p>
            </div>
          </div>

          {/* Mobile sidebar toggle */}
          <button
            onClick={toggleSidebar}
            className="p-2 hover:bg-gray-100 rounded-lg lg:hidden"
          >
            <Bars3Icon className="w-5 h-5" />
          </button>
        </header>

        {/* Messages Area */}
        <div 
          ref={messagesContainerRef}
          className="flex-1 overflow-y-auto"
        >
          {loading && messages.length === 0 ? (
            <div className="flex items-center justify-center h-full">
              <div className="text-center">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
                <p className="text-gray-500">Loading conversation...</p>
              </div>
            </div>
          ) : messages.length === 0 ? (
            <div className="flex items-center justify-center h-full">
              <div className="text-center max-w-md mx-auto p-8">
                <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <svg className="w-8 h-8 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                  </svg>
                </div>
                <h2 className="text-xl font-semibold text-gray-900 mb-2">
                  Start a conversation
                </h2>
                <p className="text-gray-600">
                  Ask me anything! I'm here to help you with questions, tasks, and more.
                </p>
              </div>
            </div>
          ) : (
            <div className="max-w-4xl mx-auto">
              {hasMore && (
                <div className="text-center py-4">
                  <button
                    onClick={loadMore}
                    disabled={loading}
                    className="text-blue-600 hover:text-blue-800 text-sm font-medium"
                  >
                    {loading ? 'Loading...' : 'Load older messages'}
                  </button>
                </div>
              )}
              
              {messageGroups.map((group, groupIndex) => (
                <div key={groupIndex}>
                  {/* Date separator */}
                  <div className="flex items-center justify-center py-4">
                    <div className="bg-gray-100 px-3 py-1 rounded-full text-xs text-gray-600 font-medium">
                      {formatDateSeparator(group.date)}
                    </div>
                  </div>
                  
                  {/* Messages in this date group */}
                  {group.messages.map((message) => (
                    <MessageBubble key={message.id} message={message} />
                  ))}
                </div>
              ))}
              
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        {/* Chat Input */}
        <ChatInput
          onSend={send}
          disabled={sending}
          placeholder={sending ? "Sending..." : "Type your message..."}
        />
      </div>
    </div>
  );
}

export default App;