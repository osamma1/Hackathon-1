import React, { useState, useEffect, useRef } from 'react';

const Chatbot = () => {
    const [isOpen, setIsOpen] = useState(false);
    const [messages, setMessages] = useState([
        { role: 'assistant', content: 'Hello! I am your AI assistant for this book. Ask me anything!' }
    ]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [selectedText, setSelectedText] = useState('');
    const messagesEndRef = useRef(null);

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    useEffect(() => {
        const handleMouseUp = () => {
            const selection = window.getSelection().toString().trim();
            if (selection && selection.length > 5) {
                setSelectedText(selection);
            }
        };

        document.addEventListener('mouseup', handleMouseUp);
        return () => document.removeEventListener('mouseup', handleMouseUp);
    }, []);

    const handleSend = async () => {
        if (!input.trim()) return;

        const userMessage = input;
        setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
        setInput('');
        setIsLoading(true);

        const currentSelection = selectedText;
        setSelectedText('');

        try {
            const response = await fetch('http://localhost:8000/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: userMessage,
                    selected_text: currentSelection || null,
                    history: messages.map(m => ({ role: m.role, content: m.content }))
                })
            });

            const data = await response.json();
            setMessages(prev => [...prev, { role: 'assistant', content: data.response }]);
        } catch (error) {
            console.error('Chat error:', error);
            setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, I encountered an error. Make sure the backend is running on localhost:8000' }]);
        } finally {
            setIsLoading(false);
        }
    };

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    // Inline styles
    const styles = {
        widget: {
            position: 'fixed',
            bottom: '20px',
            right: '20px',
            zIndex: 9999,
            fontFamily: 'system-ui, -apple-system, sans-serif'
        },
        button: {
            width: '60px',
            height: '60px',
            borderRadius: '50%',
            background: 'linear-gradient(135deg, #6366f1, #a855f7)',
            boxShadow: '0 4px 14px rgba(0, 0, 0, 0.25)',
            border: 'none',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transition: 'transform 0.2s'
        },
        window: {
            position: 'absolute',
            bottom: '80px',
            right: '0',
            width: '380px',
            height: '600px',
            maxHeight: '80vh',
            background: 'rgba(255, 255, 255, 0.95)',
            backdropFilter: 'blur(12px)',
            borderRadius: '20px',
            boxShadow: '0 10px 40px rgba(0, 0, 0, 0.2)',
            border: '1px solid rgba(0, 0, 0, 0.1)',
            display: 'flex',
            flexDirection: 'column',
            overflow: 'hidden'
        },
        header: {
            padding: '16px',
            background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(168, 85, 247, 0.1))',
            borderBottom: '1px solid rgba(0, 0, 0, 0.05)',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center'
        },
        title: {
            margin: 0,
            fontSize: '1.1rem',
            fontWeight: 700,
            color: '#1f2937'
        },
        closeBtn: {
            background: 'transparent',
            border: 'none',
            fontSize: '1.5rem',
            cursor: 'pointer',
            color: '#6b7280'
        },
        messages: {
            flex: 1,
            overflowY: 'auto',
            padding: '16px',
            display: 'flex',
            flexDirection: 'column',
            gap: '12px'
        },
        message: {
            maxWidth: '85%',
            padding: '10px 14px',
            borderRadius: '12px',
            fontSize: '0.95rem',
            lineHeight: '1.5'
        },
        userMsg: {
            alignSelf: 'flex-end',
            background: '#6366f1',
            color: 'white'
        },
        botMsg: {
            alignSelf: 'flex-start',
            background: '#f3f4f6',
            color: '#1f2937'
        },
        inputArea: {
            padding: '12px',
            borderTop: '1px solid rgba(0, 0, 0, 0.05)',
            display: 'flex',
            gap: '8px',
            background: 'rgba(255, 255, 255, 0.5)'
        },
        input: {
            flex: 1,
            padding: '10px',
            border: '1px solid #e5e7eb',
            borderRadius: '8px',
            outline: 'none',
            fontFamily: 'inherit'
        },
        sendBtn: {
            background: '#6366f1',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            padding: '0 16px',
            cursor: 'pointer'
        },
        selection: {
            fontSize: '0.75rem',
            color: '#6366f1',
            background: 'rgba(99, 102, 241, 0.1)',
            padding: '4px 8px',
            borderRadius: '4px',
            marginBottom: '8px',
            display: 'flex',
            justifyContent: 'space-between'
        }
    };

    return (
        <div style={styles.widget}>
            {isOpen && (
                <div style={styles.window}>
                    <div style={styles.header}>
                        <h3 style={styles.title}>AI Assistant 🤖</h3>
                        <button style={styles.closeBtn} onClick={() => setIsOpen(false)}>×</button>
                    </div>
                    <div style={styles.messages}>
                        {messages.map((msg, idx) => (
                            <div key={idx} style={{ ...styles.message, ...(msg.role === 'user' ? styles.userMsg : styles.botMsg) }}>
                                {msg.content}
                            </div>
                        ))}
                        {isLoading && <div style={{ ...styles.message, ...styles.botMsg }}>Thinking...</div>}
                        <div ref={messagesEndRef} />
                    </div>
                    <div>
                        {selectedText && (
                            <div style={styles.selection}>
                                <span>📝 Selection ready</span>
                                <span style={{ cursor: 'pointer', fontWeight: 'bold' }} onClick={() => setSelectedText('')}>×</span>
                            </div>
                        )}
                        <div style={styles.inputArea}>
                            <input
                                type="text"
                                style={styles.input}
                                placeholder={selectedText ? "Ask about selected text..." : "Ask a question..."}
                                value={input}
                                onChange={(e) => setInput(e.target.value)}
                                onKeyDown={handleKeyDown}
                                disabled={isLoading}
                            />
                            <button style={styles.sendBtn} onClick={handleSend} disabled={isLoading}>
                                ➤
                            </button>
                        </div>
                    </div>
                </div>
            )}
            <button style={styles.button} onClick={() => {
                console.log('Button clicked! isOpen before:', isOpen);
                setIsOpen(!isOpen);
                console.log('Button clicked! isOpen after:', !isOpen);
            }}>
                {isOpen ? (
                    <span style={{ fontSize: '24px', color: 'white' }}>×</span>
                ) : (
                    <svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="white" strokeWidth="2">
                        <path strokeLinecap="round" strokeLinejoin="round" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                    </svg>
                )}
            </button>
        </div>
    );
};

export default Chatbot;
