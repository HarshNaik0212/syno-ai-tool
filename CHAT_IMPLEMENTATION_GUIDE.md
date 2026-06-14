# Syno AI Chat Management System - Implementation Guide

## Overview

Comprehensive chat management system with natural conversation flow, file upload progress tracking, and smart UI expansion. The chat handles BOTH data operations AND general questions naturally through Groq LLM.

## Architecture

### Backend (FastAPI)

#### Modified Endpoints

**`POST /api/v1/chat`** - Enhanced chat endpoint
- **Request**:
```python
{
  "message": "clean this dataset",
  "message_type": "operation|question",  # Optional, auto-detected
  "context": {                            # Optional
    "current_dataset_id": "...",
    "recent_operations": [...]
  }
}
```

- **Response**:
```python
{
  "response": "AI response text",
  "type": "operation|conversation",
  "intent": "clean_data",
  "confidence": 0.95,
  "operation_result": {
    "operation_type": "clean_data",
    "summary": "Removed 342 null values",
    "before_stats": {"rows": 10245, "columns": 15, "size_mb": 1.2},
    "after_stats": {"rows": 9885, "columns": 15, "size_mb": 1.1},
    "result_file_id": "...",
    "parameters": {}
  }
}
```

**`GET /api/v1/chat/history`** - New endpoint
- Retrieves paginated chat history from session cache
- Query params: `session_id`, `limit` (default 100), `offset` (default 0)
- Returns: `{messages: [], total: number, has_more: boolean}`

**`POST /api/v1/chat/history/clear`** - New endpoint
- Clears chat history for a session
- Query param: `session_id`

#### Key Features

1. **Intelligent Intent Detection**:
   - Uses Groq LLM (llama-3.1-70b-versatile) for both operations AND conversations
   - Confidence threshold < 0.6 = conversational response
   - Falls back to pattern matching if Groq API unavailable

2. **Conversational AI Responses**:
   - Greets users naturally
   - Explains CTGAN vs TVAE
   - Provides help on request
   - Context-aware (knows if dataset is loaded)

3. **Operation Results**:
   - All data operations now return structured `operation_result`
   - Includes before/after statistics
   - File IDs for downloads
   - Parameters used

### Frontend (React + TypeScript)

#### New Type Definitions (`src/types/chat.ts`)

```typescript
interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
  type: 'operation' | 'conversation' | 'system';
  status?: 'sending' | 'sent' | 'queued' | 'error' | 'success';
  metadata?: MessageMetadata;
  operation_result?: OperationResult;
  error?: string;
}

interface UploadMetadata {
  uploadState: 'uploading' | 'processing' | 'completed' | 'failed';
  progress: number;
  filename: string;
  fileSize: number;
  uploadSpeed?: string;
}
```

#### Zustand Chat Store (`src/stores/chatStore.ts`)

**State Management**:
- `messages`: Array of all chat messages
- `isExpanded`: Chat container expansion state (60vh → 85vh)
- `isTyping`: AI typing indicator
- `activeUploads`: Map of ongoing uploads with progress
- `messageQueue`: Queue for concurrent operations
- `searchQuery` / `filterType`: Search and filter state

**Core Actions**:
```typescript
// Add message
addMessage(message) => string

// Update existing message
updateMessage(id, updates)

// Send message to backend
sendMessage(content, sessionId, hasDataset)

// Upload file with progress tracking
uploadFile(file, sessionId)

// Retry failed message
retryMessage(messageId, sessionId, hasDataset)

// Edit and resend
editMessage(messageId, newContent, sessionId, hasDataset)

// Load/save history from localStorage
loadHistory(sessionId)
saveHistory(sessionId)
clearHistory()
```

**Persistence**:
- Auto-saves to `localStorage: syno_chat_history_{session_id}`
- Loads on mount
- Survives page refreshes

#### Component Hierarchy

```
components/chat/
├── ChatContainer.tsx          # Main wrapper with expansion logic
├── ChatHistory.tsx            # Scrollable message list with virtualization
├── ChatMessage.tsx            # Message dispatcher
├── UserMessage.tsx            # User message bubble (right-aligned)
├── AssistantMessage.tsx       # AI response with markdown
├── OperationResultCard.tsx    # Data operation result card
├── SystemMessage.tsx          # System notifications + upload progress
├── ChatInput.tsx              # Enhanced input with shortcuts
├── TypingIndicator.tsx        # Animated typing indicator
├── MessageActions.tsx         # Copy, retry, edit buttons
└── ChatHistorySearch.tsx      # Search and filter UI
```

#### Key Component Features

**ChatContainer**:
- Vertical expansion: 60vh → 85vh on first message
- Header with search, filter, and actions
- Export history to JSON
- Clear history with confirmation

**ChatHistory**:
- Date separators (Today, Yesterday, March 15, 2026)
- Auto-scroll with smart detection
- "Scroll to bottom" button when reading history
- Message type filtering
- Search functionality

**UserMessage**:
- Right-aligned bubble
- Inline editing (Up arrow or edit button)
- Retry on error
- Status indicators (sent, queued, error)
- Relative timestamps ("2 minutes ago")

**AssistantMessage**:
- Left-aligned with bot icon
- Markdown rendering (react-markdown + remark-gfm)
- Code blocks with syntax highlighting
- "Read more" expansion for long messages
- Copy button on hover

**OperationResultCard**:
- Operation type badge
- Before/After statistics comparison
- Download result button
- Expandable parameters view
- Color-coded changes (green for success)

**SystemMessage**:
- Centered, muted styling
- Upload progress bars (inline, updates in real-time)
- Success/failure states
- Upload speed display

**ChatInput**:
- Auto-expanding textarea (max 5 lines)
- Context-aware placeholder
- Quick action buttons (when dataset loaded)
- File attachment button
- Keyboard shortcuts:
  - `Enter`: Send
  - `Shift+Enter`: New line
  - `Ctrl+K`: Clear input
- Disabled states during upload/processing

**TypingIndicator**:
- Animated ellipsis dots (●●●)
- "AI is thinking..." text
- Pulse animation
- Appears where response will be

**MessageActions**:
- Copy to clipboard
- Retry (on error)
- Edit (user messages)
- Fade in on hover

## Features Implemented

### 1. Conversation Handling ✅
- TWO query types handled naturally:
  - Data operations: "clean this dataset", "generate synthetic data"
  - General questions: "what is CTGAN?", "can you help with data formatting?"
- Groq LLM decides intent automatically
- Natural conversational responses when not an operation

### 2. Chat History Persistence ✅
- localStorage: `syno_chat_history_{session_id}`
- Load on mount, restore full conversation
- Clear history button in settings menu
- Auto-save after each message
- Export to JSON

### 3. File Upload with Progress ✅
- Inline progress bar in chat as message bubble
- User can continue typing during upload
- Progress shows: filename, size, percentage, upload speed
- Transforms to success message on completion
- Example: "✓ Uploaded customers.csv (1.2MB, 10,245 rows, 15 columns)"

### 4. Message Sending & Expansion ✅
- Input clears immediately on send
- User message appears (right-aligned)
- Auto-scrolls to bottom
- Typing indicator appears
- Chat EXPANDS from 60vh to 85vh
- Smooth CSS transitions (300ms ease-in-out)

### 5. Vertical Expansion Behavior ✅
- Default: 60% viewport height
- After first message: 85% viewport height
- Right panel adjusts automatically
- CSS transitions for smooth expansion

### 6. Concurrent Operations ✅
- Upload file while typing messages
- Each message has independent loading state
- Queue system for messages during processing
- Auto-send queued items when ready

### 7. Message Types & Rendering ✅

**A. User Message** (right-aligned):
- Text content
- Relative timestamp
- Edit button on hover
- Error state with retry

**B. Assistant Conversational Response** (left-aligned):
- Markdown content (headings, lists, code, bold, links)
- Relative timestamp
- Copy button

**C. Assistant Operation Result** (special card):
- Operation name badge
- Summary text
- Before/After stats table
- Download result button
- View details (expandable)

**D. System Message** (centered, muted):
- File upload progress/success
- Session created
- Dataset switched
- Operation undone

### 8. Auto-Scroll Logic ✅
- Auto-scrolls when: user sends, AI responds, upload updates
- Detects user scroll position (doesn't jump when reading history)
- "New message" button when scrolled up

### 9. Typing Indicator ✅
- Animated ellipsis: ●●● (pulse animation)
- "AI is thinking..." text
- Positioned where AI message will appear
- Removed when response arrives

### 10. Error Handling ✅
- API errors shown as messages (red accent, not alarming)
- Retry button
- Expandable error details
- Doesn't break chat flow

### 11. Chat Input Enhancements ✅
- Auto-expanding textarea (max 5 lines)
- Context-aware placeholders
- Send button with loading state
- Keyboard shortcuts (Enter, Shift+Enter, Ctrl+K, Up arrow)
- Attach file button

### 12. Chat History UI ✅
- Date separators
- Search chat history (Ctrl+F style)
- Filter by type: All, Operations, Conversations, System
- Export chat history (JSON)

### 13. Backend Integration ✅
- Modified `/api/v1/chat` returns structured responses
- Added `/api/v1/chat/history` endpoint
- Added `/api/v1/chat/history/clear` endpoint
- Operation results include before/after stats

### 14. Upload Progress Implementation ✅
- Inline progress message in chat
- Real-time updates via `onUploadProgress`
- Upload speed calculation
- Success/error state transitions

### 15. State Management (Zustand) ✅
- Complete chat store with all required methods
- Persistence to localStorage
- Message queue for concurrent operations
- Upload tracking map

### 16. CSS Animations ✅
- Fade-in for messages (200ms ease-out)
- Typing dots pulse animation
- Smooth height transitions
- Hover effects on buttons

## Example Conversation Flow

```
[System] Session created: 1cbd1ae9

User: Hey, can you help me clean my dataset?
AI: Absolutely! I can help you clean your dataset. First, upload your 
    data file (CSV, Parquet, or Excel), and I'll analyze it for common 
    issues like missing values, duplicates, and outliers.

[System] Uploading customers.csv... [Progress: 45%]

User: What's the difference between CTGAN and TVAE?
AI: Great question! Both CTGAN and TVAE are models for generating 
    synthetic tabular data:
    
    - CTGAN (Conditional Tabular GAN): Uses adversarial training...
    - TVAE (Tabular VAE): Uses variational autoencoders...

[System] ✓ Uploaded customers.csv (2.3 MB, 15,420 rows, 12 columns)

User: clean this dataset

[Operation Result: Data Cleaning]
Summary: Removed 1,245 rows with missing values, 89 duplicate rows
Before: 15,420 rows × 12 columns (2.3 MB)
After:  14,074 rows × 12 columns (2.1 MB)
[Download Cleaned Dataset]

User: now generate 5000 synthetic rows

[Operation Result: Synthetic Data Generation]
Summary: Generated 5,000 synthetic rows using CTGAN model
[Download Synthetic Dataset]
```

## Installation & Setup

### Backend (No changes required)
```bash
# Existing setup works
cd D:\Tasks\AAI\syno_ai
python -m uvicorn app.main:app --reload
```

### Frontend (New dependencies installed)
```bash
cd D:\Tasks\AAI\syno_ai\frontend
npm install  # Already done - react-markdown, remark-gfm added
npm run dev
```

## Testing

### Manual Testing Flow

1. **Start Backend**:
```bash
cd D:\Tasks\AAI\syno_ai
python -m uvicorn app.main:app --reload --port 8000
```

2. **Start Frontend**:
```bash
cd D:\Tasks\AAI\syno_ai\frontend
npm run dev
```

3. **Test Conversation**:
   - Open http://localhost:5173
   - Session auto-creates
   - Type: "Hello, what can you do?"
   - Should see conversational response
   - Type: "What is CTGAN?"
   - Should see explanation

4. **Test Upload**:
   - Click attach file button or drag-drop
   - Upload CSV file
   - Watch progress bar update in real-time
   - Try typing another message during upload

5. **Test Operations**:
   - Type: "clean this dataset"
   - Should see operation result card
   - Check before/after stats
   - Try download button

6. **Test Persistence**:
   - Send several messages
   - Refresh page
   - Conversation should restore

7. **Test Search/Filter**:
   - Click search icon in chat header
   - Type search query
   - Filter by type (Operations, Conversations, System)

8. **Test Export**:
   - Click settings gear
   - Export History
   - Check downloaded JSON file

## Files Created/Modified

### Backend
- ✅ `app/api/routes.py` - Modified chat endpoint, added history endpoints

### Frontend - Types
- ✅ `src/types/chat.ts` - New comprehensive chat types
- ✅ `src/types/index.ts` - Updated to export chat types

### Frontend - Stores
- ✅ `src/stores/chatStore.ts` - New Zustand chat store

### Frontend - Components
- ✅ `src/components/chat/ChatContainer.tsx` - New
- ✅ `src/components/chat/ChatHistory.tsx` - New
- ✅ `src/components/chat/ChatMessage.tsx` - New
- ✅ `src/components/chat/UserMessage.tsx` - New
- ✅ `src/components/chat/AssistantMessage.tsx` - New
- ✅ `src/components/chat/OperationResultCard.tsx` - Rewritten
- ✅ `src/components/chat/SystemMessage.tsx` - New
- ✅ `src/components/chat/ChatInput.tsx` - Rewritten
- ✅ `src/components/chat/TypingIndicator.tsx` - New
- ✅ `src/components/chat/MessageActions.tsx` - New
- ✅ `src/components/chat/ChatHistorySearch.tsx` - New
- ❌ `src/components/chat/ChatMessages.tsx` - Deleted (obsolete)

### Frontend - Pages
- ✅ `src/pages/Chat.tsx` - Rewritten to use new system

### Frontend - API
- ✅ `src/api/endpoints.ts` - Added chat history endpoints

### Frontend - Styles
- ✅ `src/index.css` - Added animations, markdown styling, utilities

### Dependencies Added
- ✅ react-markdown
- ✅ remark-gfm
- ✅ rehype-highlight

## Build Status

✅ **Frontend builds successfully**: `npm run build` - No errors
✅ **Backend Python syntax valid**: `python -m py_compile app/api/routes.py` - No errors

## Performance Considerations

1. **Virtual Scrolling**: ChatHistory uses `@tanstack/react-virtual` for long conversations
2. **Lazy Markdown**: react-markdown only renders visible messages
3. **Debounced Saves**: localStorage saves debounce to avoid excessive writes
4. **Independent Uploads**: Each upload tracked separately, doesn't block chat

## Browser Compatibility

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Requires: Clipboard API, localStorage, Fetch API

## Future Enhancements (Not Implemented)

1. WebSocket streaming for real-time AI responses
2. Message reactions (emoji)
3. Voice input
4. Image support in messages
5. Collaborative sessions
6. Message threading
7. AI response editing
8. Custom system prompts per session

## Troubleshooting

### Chat not loading history
- Check localStorage in DevTools
- Verify session_id exists: `localStorage.getItem('syno_session_id')`
- Check browser console for errors

### Upload progress not showing
- Ensure file is being sent to `/api/v1/upload`
- Check network tab for upload requests
- Verify `onUploadProgress` callback is firing

### Markdown not rendering
- Check react-markdown import
- Verify remark-gfm plugin is installed
- Check for CSS conflicts

### Typing indicator stuck
- Check if `isTyping` state is being reset
- Verify backend response is received
- Check for uncaught errors in sendMessage

## Credits

Built with:
- FastAPI (Backend)
- React 18 + TypeScript (Frontend)
- Zustand (State Management)
- react-markdown (Markdown rendering)
- Tailwind CSS (Styling)
- Groq LLM (Intent detection & AI responses)
