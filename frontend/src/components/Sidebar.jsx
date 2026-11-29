import { useEffect, useState } from 'react'
import './Sidebar.css'

export function Sidebar({ onNewChat, onResumeChat, onChatDeleted, activeChatPath, refreshTrigger }) {
    const [chats, setChats] = useState([]);
    const [loading, setLoading] = useState(false);
    const [chatToDelete, setChatToDelete] = useState(null);
    const [isDeleting, setIsDeleting] = useState(false);

    // Fetch the saved chat list from backend whenever refreshTrigger changes
    useEffect(() => {
        fetchChats();
    }, [refreshTrigger]);

    async function fetchChats() {
        setLoading(true);
        try {
            const res = await fetch('http://localhost:8000/api/chats');
            const data = await res.json();
            setChats(data);
        } catch (err) {
            console.error('Failed to load chats:', err);
        } finally {
            setLoading(false);
        }
    }

    async function handleNewChat() {
        try {
            await fetch('http://localhost:8000/api/new-chat', { method: 'POST' });
            onNewChat();         // tell App.jsx to clear the chat window
            fetchChats();        // refresh the sidebar list
        } catch (err) {
            console.error('Failed to start new chat:', err);
        }
    }

    async function handleResumeChat(chat) {
        try {
            const res = await fetch('http://localhost:8000/api/resume-chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ path: chat.path })
            });
            const data = await res.json();
            if (data.status === 'ok') {
                // Convert backend messages to the format React uses
                const restored = data.messages.map(m => ({
                    message: m.content,
                    sender: m.role === 'user' ? 'user' : 'robot',
                    id: crypto.randomUUID()
                }));
                onResumeChat(restored, chat.path);
            }
        } catch (err) {
            console.error('Failed to resume chat:', err);
        }
    }

    async function confirmDelete() {
        if (!chatToDelete) return;
        setIsDeleting(true);
        try {
            const res = await fetch('http://localhost:8000/api/delete-chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ path: chatToDelete.path })
            });
            const data = await res.json();
            if (data.status === 'ok') {
                if (onChatDeleted) {
                    onChatDeleted(chatToDelete.path);
                }
                await fetchChats();
            }
        } catch (err) {
            console.error('Failed to delete chat:', err);
        } finally {
            setIsDeleting(false);
            setChatToDelete(null);
        }
    }

    // Format "2026-11-29 11:05:12" → "Nov 29, 11:05"
    function formatDate(dateStr) {
        if (!dateStr) return '';
        const d = new Date(dateStr.replace(' ', 'T'));
        return d.toLocaleString('en-IN', {
            month: 'short', day: 'numeric',
            hour: '2-digit', minute: '2-digit', hour12: false
        });
    }

    return (
        <div className="sidebar">
            {/* Header */}
            <div className="sidebar-header">
                <span className="sidebar-title">Chats</span>
            </div>

            {/* New Chat button */}
            <button className="new-chat-btn" onClick={handleNewChat}>
                + New Chat
            </button>

            {/* Chat list */}
            <div className="sidebar-list">
                {loading && <p className="sidebar-hint">Loading...</p>}

                {!loading && chats.length === 0 && (
                    <p className="sidebar-hint">No saved chats yet.</p>
                )}

                {chats.map(chat => (
                    <div
                        key={chat.filename}
                        className={`sidebar-chat-row ${activeChatPath === chat.path ? 'active' : ''}`}
                    >
                        <div
                            className="sidebar-chat-content"
                            onClick={() => handleResumeChat(chat)}
                            title={chat.title}
                        >
                            <span className="sidebar-chat-title">{chat.title}</span>
                            <span className="sidebar-chat-date">{formatDate(chat.updated)}</span>
                        </div>

                        {/* 3 horizontal dots menu button */}
                        <button
                            className="sidebar-chat-menu-btn"
                            onClick={(e) => {
                                e.stopPropagation();
                                setChatToDelete(chat);
                            }}
                            title="Delete chat"
                            aria-label="Delete chat"
                        >
                            •••
                        </button>
                    </div>
                ))}
            </div>

            {/* Confirmation Popup Modal */}
            {chatToDelete && (
                <div
                    className="modal-backdrop"
                    onClick={() => !isDeleting && setChatToDelete(null)}
                >
                    <div
                        className="modal-card"
                        onClick={(e) => e.stopPropagation()}
                    >
                        <h3 className="modal-title">Delete chat?</h3>
                        <p className="modal-body">
                            Are you sure you want to delete <strong>"{chatToDelete.title}"</strong>?
                        </p>
                        <div className="modal-actions">
                            <button
                                className="modal-btn modal-cancel-btn"
                                disabled={isDeleting}
                                onClick={() => setChatToDelete(null)}
                            >
                                No
                            </button>
                            <button
                                className="modal-btn modal-delete-btn"
                                disabled={isDeleting}
                                onClick={confirmDelete}
                            >
                                {isDeleting ? "Deleting..." : "Yes"}
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

