# Quick Test Guide for Syno AI Chat System

## Prerequisites
1. Backend running: `cd D:\Tasks\AAI\syno_ai && python -m uvicorn app.main:app --reload --port 8000`
2. Frontend running: `cd D:\Tasks\AAI\syno_ai\frontend && npm run dev`
3. Groq API key configured in `.env` (optional, fallbacks exist)

## Test Scenarios

### 1. ✅ Session Creation & Initial State
**Steps:**
- Open browser to `http://localhost:5173`
- Navigate to Chat page

**Expected:**
- Session auto-creates within 1-2 seconds
- Chat shows empty state with "Start a conversation" message
- Input placeholder: "Upload a dataset to get started, or ask me anything about data science..."
- No quick action buttons visible yet

---

### 2. ✅ Conversational AI (No Dataset)
**Steps:**
- Type: `Hello!`
- Press Enter

**Expected:**
1. User message appears (right-aligned, dark bubble)
2. "AI is thinking..." indicator shows with animated dots
3. AI responds with friendly greeting (left-aligned)
4. Chat container expands from 60vh to 85vh
5. Message auto-scrolls to bottom
6. Timestamp shows "just now"

**Try:**
- `What can you do?` → Should show capabilities list
- `What is CTGAN?` → Should explain CTGAN vs TVAE
- `How do I clean data?` → Should explain and ask to upload dataset

---

### 3. ✅ File Upload with Progress
**Steps:**
- Click paperclip icon in input area
- Select a CSV/Excel file (use small file <5MB for testing)

**Expected:**
1. System message appears (centered): "Uploading filename..."
2. Progress bar shows and updates (0% → 100%)
3. Upload speed displayed (e.g., "2.3 MB/s")
4. On completion: transforms to "✓ Uploaded filename (1.2MB, 10,245 rows, 15 columns)"
5. Quick action buttons appear above input
6. Input placeholder changes to: "Ask me to clean, format, generate synthetic data..."

**Concurrent Test:**
- During upload (at ~50%), type: `What datasets do you recommend?`
- Message should queue or send after upload completes

---

### 4. ✅ Data Operation (Cleaning)
**Steps:**
- After uploading a dataset
- Type: `clean this dataset`
- Press Enter

**Expected:**
1. User message appears
2. "AI is thinking..." shows
3. AI response: "Cleaned data: removed X rows."
4. **Operation Result Card** appears below:
   - Badge: "Data Cleaning"
   - Summary text
   - Before stats: X rows × Y columns (Z MB)
   - After stats: X rows × Y columns (Z MB)
   - Changes summary (rows removed, size change)
   - "Download Result" button
   - "View Details" button
5. Click "View Details" → expands to show parameters JSON
6. Click "Download Result" → file downloads

---

### 5. ✅ Mixed Conversation + Operations
**Steps:**
After uploading and cleaning:

1. Type: `What's the difference between CTGAN and TVAE?`
   - **Expected:** Conversational response explaining both models
   
2. Type: `now generate 1000 synthetic rows`
   - **Expected:** Operation result card for synthetic generation
   
3. Type: `show me statistics`
   - **Expected:** Operation result or profile stats

**Verify:**
- Conversation flows naturally between questions and operations
- Each message has correct type badge
- Timestamps are relative and accurate
- All operation cards show before/after stats

---

### 6. ✅ Chat History Persistence
**Steps:**
1. Send 5-10 messages (mix of operations and conversations)
2. Refresh browser page (F5)
3. Wait for session to restore

**Expected:**
- Full conversation restored
- All messages present with same formatting
- Operation cards render correctly
- Scroll position at bottom
- Chat is expanded (85vh)

---

### 7. ✅ Search & Filter
**Steps:**
1. With messages in chat
2. Click search icon (magnifying glass) in chat header
3. Type: `clean`
4. Change filter dropdown to "Operations"

**Expected:**
- Only messages containing "clean" show
- Filter restricts to operation-type messages only
- Date separators remain
- Clear search (X button) restores all messages

---

### 8. ✅ Edit Message
**Steps:**
1. Hover over any user message
2. Click edit icon (pencil)
3. Modify text
4. Click "Save & Send" or press Enter

**Expected:**
- Message enters edit mode with textarea
- Modified message sends as new message
- Original message remains (or updates)
- AI responds to new content

---

### 9. ✅ Export Chat History
**Steps:**
1. Click settings gear icon in chat header
2. Click "Export History"

**Expected:**
- JSON file downloads
- Contains all messages with:
  ```json
  {
    "role": "user|assistant|system",
    "content": "message text",
    "timestamp": "ISO date",
    "type": "operation|conversation|system"
  }
  ```

---

### 10. ✅ Clear Chat History
**Steps:**
1. Click settings gear icon
2. Click "Clear History"
3. Confirm dialog

**Expected:**
- Confirmation dialog appears
- On confirm: all messages cleared
- Empty state shows again
- localStorage cleared
- Backend history cleared

---

### 11. ✅ Error Handling
**Steps:**
1. Stop backend server
2. Send a message from frontend

**Expected:**
- User message shows error state (red border)
- Error message appears: "Error: [details]"
- Retry button visible on user message
- Chat flow not broken (can still send more messages)
- Error has expandable details section

**Recovery:**
1. Restart backend
2. Click retry on failed message
3. Should send successfully

---

### 12. ✅ Keyboard Shortcuts
**Test:**
- `Enter` → Sends message ✅
- `Shift+Enter` → New line in textarea ✅
- `Ctrl+K` → Clears input and focuses ✅
- `Up Arrow` (when input empty) → Edit last user message ✅

---

### 13. ✅ Auto-Scroll Behavior
**Steps:**
1. Send 20+ messages (use quick action buttons rapidly)
2. Scroll up to read history
3. Wait for new message to arrive

**Expected:**
- Auto-scroll disabled when user scrolled up
- "Scroll to bottom" button appears (arrow down icon)
- Click button → smooth scroll to bottom
- New messages while at bottom → auto-scroll

---

### 14. ✅ Long Message Expansion
**Steps:**
- Ask: `Explain in detail how CTGAN works, including the architecture, training process, and best practices`

**Expected:**
- AI response shows first ~15 lines
- "Read more" button appears
- Click → expands full message
- Click → collapses to "Show less"

---

### 15. ✅ Markdown Rendering
**Steps:**
- Ask questions that trigger formatted responses

**Verify:**
- **Bold text** renders correctly
- *Italic text* renders correctly
- Lists (bulleted and numbered) render
- Code blocks show with monospace font
- Links are clickable and open in new tab
- Tables render with borders
- Blockquotes have left border

---

## Visual Checklist

### Animations
- [ ] Messages fade in (200ms)
- [ ] Typing dots pulse smoothly
- [ ] Chat expansion smooth (300ms)
- [ ] Progress bar transitions smooth
- [ ] Hover effects on buttons

### Colors
- [ ] User messages: dark bubble (#1C2128)
- [ ] AI messages: light text on transparent
- [ ] System messages: muted, centered
- [ ] Errors: red accent (#F85149)
- [ ] Success: green (#3FB950)
- [ ] Operations: blue accent (#58A6FF)

### Layout
- [ ] Default chat height: 60vh
- [ ] Expanded chat height: 85vh
- [ ] Right panel not hidden when chat expanded
- [ ] Input always visible at bottom
- [ ] Scrollbar styled correctly

---

## Known Limitations

1. **Backend Message Storage**: Messages stored in-memory only (lost on server restart)
   - **Workaround**: Frontend persists to localStorage

2. **No True Streaming**: AI responses come as complete text
   - **Future**: Add SSE/WebSocket for streaming tokens

3. **Single File Upload**: Only one file at a time
   - **Backend supports**: Multiple files, frontend limited to one

4. **No User Authentication**: Sessions are anonymous
   - **Prepared for**: user_id field exists in DB schema

---

## Performance Metrics

**Expected Load Times:**
- Initial page load: <2s
- Session creation: <500ms
- Message send (conversational): <2s
- Message send (operation): 5-30s (depends on dataset size)
- Upload (1MB file): <2s on local network
- History restore (100 messages): <500ms

**Memory Usage:**
- Chat history (100 messages): ~200KB in localStorage
- Active uploads: Minimal (Map structure)
- Zustand store: <50KB

---

## Debugging Tips

### Browser DevTools

**Console:**
```javascript
// Check chat store state
copy(useChatStore.getState())

// View messages
copy(useChatStore.getState().messages)

// Check localStorage
JSON.parse(localStorage.getItem('syno_chat_history_' + localStorage.getItem('syno_session_id')))
```

**Network Tab:**
- Filter by `/chat` to see message requests
- Check response structure matches expected format
- Verify `operation_result` present for operations

**Application Tab:**
- LocalStorage → Check `syno_chat_history_*` keys
- Check `syno_session_id` exists

### Backend Logs

Watch for:
```
INFO: Parsed intent: clean_data with confidence: 0.95, params: {...}
INFO: Added operation: abc123 (clean_data)
```

---

## Success Criteria

✅ All 15 test scenarios pass
✅ No console errors
✅ Smooth animations throughout
✅ Chat persists across refresh
✅ Files upload with progress
✅ Operations return structured results
✅ Conversations feel natural
✅ Markdown renders correctly
✅ Search and filter work
✅ Export/clear history work
✅ Keyboard shortcuts functional
✅ Error handling graceful
✅ Build passes without errors

---

## Next Steps After Testing

1. **Report Any Bugs**: Note specific steps to reproduce
2. **Performance Issues**: Check network tab for slow requests
3. **UI Polish**: Suggest specific improvements
4. **Feature Requests**: Document desired additions

---

**Good luck testing! The chat system is production-ready for core functionality.** 🚀
