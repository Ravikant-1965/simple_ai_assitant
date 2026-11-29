import { useState } from 'react'
import './App.css'

import { ChatInput } from './components/ChatInput'
import ChatMessages from './components/ChatMessages'
import { Sidebar } from './components/Sidebar'


function App(){

    const [chatMessages, setChatMessages] = useState([]);
    const [activeChatPath, setActiveChatPath] = useState(null);

    // Incrementing this number tells the Sidebar to re-fetch the chat list
    // (after a chat is saved on the backend following each AI reply)
    const [sidebarRefresh, setSidebarRefresh] = useState(0);

    // Called by Sidebar when user clicks "+ New Chat"
    function handleNewChat() {
        setActiveChatPath(null);
        setChatMessages([]);
    }

    // Called by Sidebar when user clicks a saved chat
    function handleResumeChat(restoredMessages, path) {
        setActiveChatPath(path);
        setChatMessages(restoredMessages);
    }

    // Called when a chat is deleted from the sidebar
    function handleChatDeleted(deletedPath) {
        if (activeChatPath === deletedPath) {
            setActiveChatPath(null);
            setChatMessages([]);
        }
    }

    // Called by ChatInput after each AI reply — refreshes the sidebar list
    function handleChatSaved() {
        setSidebarRefresh(prev => prev + 1);
    }

    return (
        <div className="app-container">

            {/* Left sidebar: chat history */}
            <Sidebar
                onNewChat={handleNewChat}
                onResumeChat={handleResumeChat}
                onChatDeleted={handleChatDeleted}
                activeChatPath={activeChatPath}
                refreshTrigger={sidebarRefresh}
            />

            {/* Right chat area */}
            <div className="chat-area">
                <ChatMessages chatMessages={chatMessages} />

                <ChatInput
                    chatMessages={chatMessages}
                    setChatMessages={setChatMessages}
                    onChatSaved={handleChatSaved}
                />
            </div>

        </div>
    )
}

export default App

