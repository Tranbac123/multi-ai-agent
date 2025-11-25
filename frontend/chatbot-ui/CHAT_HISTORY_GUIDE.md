# Chat History Storage Guide

This guide explains how chat history storage works in the chatbot-ui and how to use it.

## Features

### ✅ **Automatic Persistence**

- Chat messages are automatically saved to localStorage
- Messages persist across browser sessions
- No setup required - works out of the box

### ✅ **Multiple Conversations**

- Support for unlimited conversations
- Each conversation has a unique session ID
- Easy switching between conversations

### ✅ **Smart Management**

- Automatic conversation titles from first message
- Configurable limits (max conversations, max messages per conversation)
- Old conversations automatically cleaned up

### ✅ **Full CRUD Operations**

- Create new conversations
- Edit conversation titles
- Delete individual conversations
- Clear all conversations

### ✅ **Data Import/Export**

- Export all conversations as JSON
- Import conversations from backup files
- Full data portability

## How It Works

### Storage Architecture

The chat history uses a multi-layered storage approach:

```javascript
// localStorage keys
{
  "chatbot_conversations": {}, // All conversation data
  "chatbot_current_session": "session_id", // Current active session
  "chatbot_settings": {} // User preferences
}
```

### Conversation Data Structure

```javascript
{
  "session_12345": {
    "id": "session_12345",
    "title": "How to implement chat storage?",
    "messages": [...],
    "createdAt": "2024-01-01T00:00:00.000Z",
    "updatedAt": "2024-01-01T01:30:00.000Z"
  }
}
```

### Message Structure

```javascript
{
  "id": "unique_message_id",
  "role": "user" | "assistant",
  "content": "Message content",
  "timestamp": "2024-01-01T00:00:00.000Z"
}
```

## User Interface

### Sidebar Features

1. **Toggle Sidebar**: Click the menu icon to show/hide conversations
2. **New Conversation**: Blue "New Conversation" button creates a fresh chat
3. **Conversation List**: Shows all conversations sorted by recent activity
4. **Edit Titles**: Click the edit icon to rename conversations
5. **Delete Conversations**: Click the trash icon to remove conversations

### Export/Import

1. **Export**: Click "Export" to download all conversations as JSON
2. **Import**: Click "Import" to upload and restore conversations
3. **Clear All**: Click "Clear All" to delete everything (with confirmation)

## Configuration

You can customize the storage behavior in `env.example`:

```bash
# Maximum message history per conversation
REACT_APP_MAX_MESSAGE_HISTORY=50

# Maximum number of conversations to keep
REACT_APP_MAX_CONVERSATIONS=50
```

## Implementation Details

### Key Components

1. **`useChatStorage.js`** - Core storage logic and localStorage management
2. **`useChat.js`** - Enhanced chat hook with storage integration
3. **`ConversationSidebar.js`** - UI for managing conversations
4. **`App.js`** - Main app with sidebar integration

### Storage Hooks

```javascript
// Basic usage
const {
  currentSessionId,
  saveCurrentConversation,
  getCurrentMessages,
  createNewConversation,
  switchToConversation,
  getConversationList,
} = useChatStorage();
```

### Integration Example

```javascript
// In your chat component
const {
  messages,
  sendMessage,
  startNewConversation,
  loadConversation,
  exportConversations,
} = useChat();

// Messages are automatically saved when they change
// Conversations are automatically loaded on mount
```

## Browser Compatibility

- **Chrome**: ✅ Full support
- **Firefox**: ✅ Full support
- **Safari**: ✅ Full support
- **Edge**: ✅ Full support

## Storage Limits

- **localStorage**: ~5-10MB per domain (browser dependent)
- **Conversations**: Default limit of 50 conversations
- **Messages**: Default limit of 100 messages per conversation
- **Auto-cleanup**: Automatically removes old conversations when limits are exceeded

## Error Handling

The storage system includes robust error handling:

- **localStorage unavailable**: Gracefully falls back to memory-only storage
- **Quota exceeded**: Automatically cleans up old conversations
- **Corrupt data**: Resets to clean state with error logging
- **Import errors**: Validates data before importing

## Privacy & Security

- **Local Storage Only**: All data stays in your browser
- **No Server Storage**: Messages never leave your device
- **Clear Data**: Easy to clear all data if needed
- **Export Control**: You control your data exports

## Troubleshooting

### Common Issues

1. **Messages not saving**

   - Check if localStorage is enabled in your browser
   - Clear browser cache and try again

2. **Sidebar not showing**

   - Make sure you're clicking the menu icon in the header
   - Check browser console for JavaScript errors

3. **Import not working**

   - Ensure the JSON file was exported from this app
   - Check file format matches expected structure

4. **Performance issues**
   - Export and clear old conversations
   - Check if you're near storage limits

### Storage Cleanup

```javascript
// Manual cleanup (in browser console)
localStorage.removeItem("chatbot_conversations");
localStorage.removeItem("chatbot_current_session");
localStorage.removeItem("chatbot_settings");
```

## Future Enhancements

Potential improvements for the storage system:

- **Cloud Sync**: Optional cloud backup integration
- **Search**: Full-text search across conversations
- **Tags**: Conversation categorization and tagging
- **Folders**: Organize conversations into folders
- **Sharing**: Share individual conversations
- **Encryption**: Optional client-side encryption

## API Integration

The storage system works seamlessly with the backend API:

```javascript
// Session ID is automatically sent with each request
{
  "message": "User input",
  "session_id": "current_session_id" // Managed automatically
}
```

This ensures conversation continuity between frontend storage and backend processing.
