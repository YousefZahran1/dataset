// Main application JavaScript for Saudi Student Counselor
class SaudiCounselorApp {
    constructor() {
        this.currentLanguage = 'en';
        this.isDarkMode = false;
        this.sessionId = this.generateSessionId();
        this.isTyping = false;
        
        this.initializeElements();
        this.initializeEventListeners();
        this.loadPreferences();
        this.initializeTheme();
    }
    
    initializeElements() {
        this.chatMessages = document.getElementById('chatMessages');
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.chatForm = document.getElementById('chatForm');
        this.languageToggle = document.getElementById('languageToggle');
        this.themeToggle = document.getElementById('themeToggle');
        this.charCount = document.getElementById('charCount');
        this.toastContainer = document.getElementById('toastContainer');
        this.sunIcon = document.getElementById('sunIcon');
        this.moonIcon = document.getElementById('moonIcon');
    }
    
    initializeEventListeners() {
        // Chat form submission
        this.chatForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.sendMessage();
        });
        
        // Character count
        this.messageInput.addEventListener('input', () => {
            this.updateCharCount();
        });
        
        // Language toggle
        this.languageToggle.addEventListener('click', () => {
            this.toggleLanguage();
        });
        
        // Theme toggle
        this.themeToggle.addEventListener('click', () => {
            this.toggleTheme();
        });
        
        // Enter key handling
        this.messageInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
    }
    
    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }
    
    loadPreferences() {
        this.currentLanguage = localStorage.getItem('language') || 'en';
        this.isDarkMode = localStorage.getItem('darkMode') === 'true';
        this.updateLanguageUI();
    }
    
    updateLanguageUI() {
        this.languageToggle.textContent = this.currentLanguage === 'en' ? 'العربية' : 'English';
        updateUILanguage(this.currentLanguage);
    }
    
    toggleLanguage() {
        this.currentLanguage = this.currentLanguage === 'en' ? 'ar' : 'en';
        localStorage.setItem('language', this.currentLanguage);
        this.updateLanguageUI();
        this.showToast(getText('language', this.currentLanguage) + ' ' + getText('language', this.currentLanguage === 'en' ? 'ar' : 'en'));
    }
    
    initializeTheme() {
        if (this.isDarkMode) {
            document.documentElement.classList.add('dark');
            this.sunIcon.classList.remove('hidden');
            this.moonIcon.classList.add('hidden');
        }
    }
    
    toggleTheme() {
        this.isDarkMode = !this.isDarkMode;
        localStorage.setItem('darkMode', this.isDarkMode);
        
        if (this.isDarkMode) {
            document.documentElement.classList.add('dark');
            this.sunIcon.classList.remove('hidden');
            this.moonIcon.classList.add('hidden');
        } else {
            document.documentElement.classList.remove('dark');
            this.sunIcon.classList.add('hidden');
            this.moonIcon.classList.remove('hidden');
        }
    }
    
    updateCharCount() {
        const count = this.messageInput.value.length;
        this.charCount.textContent = count;
        
        if (count > 1800) {
            this.charCount.classList.add('text-red-500');
        } else {
            this.charCount.classList.remove('text-red-500');
        }
    }
    
    async sendMessage() {
        const message = this.messageInput.value.trim();
        
        if (!message) {
            this.showToast(getText('emptyMessage', this.currentLanguage), 'error');
            return;
        }
        
        if (message.length > 2000) {
            this.showToast(getText('messageTooLong', this.currentLanguage), 'error');
            return;
        }
        
        // Add user message to chat
        this.addMessage(message, 'user');
        
        // Clear input
        this.messageInput.value = '';
        this.updateCharCount();
        
        // Disable send button and show typing indicator
        this.sendButton.disabled = true;
        this.showTypingIndicator();
        
        try {
            const response = await this.callAPI(message);
            this.hideTypingIndicator();
            
            // Add bot response
            this.addMessage(response.response, 'bot', response);
            
            // Handle crisis detection
            if (response.is_crisis) {
                this.showCrisisAlert();
            }
            
        } catch (error) {
            this.hideTypingIndicator();
            this.showToast(getText('messageFailed', this.currentLanguage), 'error');
            console.error('API Error:', error);
        } finally {
            this.sendButton.disabled = false;
        }
    }
    
    async callAPI(message) {
        const apiUrl = process.env.VITE_API_URL || 'http://localhost:10000';
        
        const response = await fetch(`${apiUrl}/ask`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                session_id: this.sessionId,
                model: 'mistralai/mistral-7b-instruct'
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    }
    
    addMessage(content, sender, apiResponse = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `flex ${sender === 'user' ? 'justify-end' : 'justify-start'}`;
        
        const messageBubble = document.createElement('div');
        messageBubble.className = `max-w-xs lg:max-w-md rounded-lg p-3 ${
            sender === 'user' 
                ? 'bg-blue-600 text-white' 
                : 'bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-white'
        }`;
        
        // Message content
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content text-sm';
        contentDiv.textContent = content;
        messageBubble.appendChild(contentDiv);
        
        // Add sources if available
        if (apiResponse && apiResponse.sources && apiResponse.sources.length > 0) {
            const sourcesDiv = document.createElement('div');
            sourcesDiv.className = 'mt-2 pt-2 border-t border-gray-200 dark:border-gray-600';
            
            const sourcesTitle = document.createElement('div');
            sourcesTitle.className = 'text-xs text-gray-500 dark:text-gray-400 mb-1';
            sourcesTitle.textContent = getText('sources', this.currentLanguage);
            sourcesDiv.appendChild(sourcesTitle);
            
            apiResponse.sources.forEach(source => {
                const sourceBadge = document.createElement('span');
                sourceBadge.className = 'source-badge mr-1 mb-1 inline-block';
                sourceBadge.textContent = `${source.source} (${source.category})`;
                sourcesDiv.appendChild(sourceBadge);
            });
            
            messageBubble.appendChild(sourcesDiv);
        }
        
        // Add feedback buttons for bot messages
        if (sender === 'bot') {
            const feedbackDiv = document.createElement('div');
            feedbackDiv.className = 'mt-2 pt-2 border-t border-gray-200 dark:border-gray-600';
            
            const feedbackTitle = document.createElement('div');
            feedbackTitle.className = 'text-xs text-gray-500 dark:text-gray-400 mb-1';
            feedbackTitle.textContent = getText('rateResponse', this.currentLanguage);
            feedbackDiv.appendChild(feedbackTitle);
            
            const buttonContainer = document.createElement('div');
            buttonContainer.className = 'flex space-x-2 rtl:space-x-reverse';
            
            const helpfulBtn = document.createElement('button');
            helpfulBtn.className = 'text-xs px-2 py-1 bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200 rounded hover:bg-green-200 dark:hover:bg-green-800';
            helpfulBtn.textContent = getText('helpful', this.currentLanguage);
            helpfulBtn.onclick = () => this.submitFeedback(true);
            
            const notHelpfulBtn = document.createElement('button');
            notHelpfulBtn.className = 'text-xs px-2 py-1 bg-red-100 dark:bg-red-900 text-red-800 dark:text-red-200 rounded hover:bg-red-200 dark:hover:bg-red-800';
            notHelpfulBtn.textContent = getText('notHelpful', this.currentLanguage);
            notHelpfulBtn.onclick = () => this.submitFeedback(false);
            
            buttonContainer.appendChild(helpfulBtn);
            buttonContainer.appendChild(notHelpfulBtn);
            feedbackDiv.appendChild(buttonContainer);
            
            messageBubble.appendChild(feedbackDiv);
        }
        
        messageDiv.appendChild(messageBubble);
        this.chatMessages.appendChild(messageDiv);
        
        // Scroll to bottom
        this.scrollToBottom();
    }
    
    showTypingIndicator() {
        if (this.isTyping) return;
        
        this.isTyping = true;
        const typingDiv = document.createElement('div');
        typingDiv.className = 'flex justify-start';
        typingDiv.id = 'typingIndicator';
        
        const typingBubble = document.createElement('div');
        typingBubble.className = 'bg-gray-100 dark:bg-gray-700 rounded-lg p-3';
        
        const typingText = document.createElement('div');
        typingText.className = 'text-sm text-gray-600 dark:text-gray-400';
        typingText.innerHTML = `
            <span class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
            </span>
            ${getText('typing', this.currentLanguage)}
        `;
        
        typingBubble.appendChild(typingText);
        typingDiv.appendChild(typingBubble);
        this.chatMessages.appendChild(typingDiv);
        
        this.scrollToBottom();
    }
    
    hideTypingIndicator() {
        this.isTyping = false;
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }
    
    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
    
    showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `px-4 py-2 rounded-lg shadow-lg text-white text-sm font-medium transform transition-all duration-300 translate-x-full`;
        
        switch (type) {
            case 'error':
                toast.classList.add('bg-red-500');
                break;
            case 'success':
                toast.classList.add('bg-green-500');
                break;
            default:
                toast.classList.add('bg-blue-500');
        }
        
        toast.textContent = message;
        this.toastContainer.appendChild(toast);
        
        // Animate in
        setTimeout(() => {
            toast.classList.remove('translate-x-full');
        }, 100);
        
        // Remove after 3 seconds
        setTimeout(() => {
            toast.classList.add('translate-x-full');
            setTimeout(() => {
                if (toast.parentNode) {
                    toast.parentNode.removeChild(toast);
                }
            }, 300);
        }, 3000);
    }
    
    showCrisisAlert() {
        const alertDiv = document.createElement('div');
        alertDiv.className = 'fixed inset-0 bg-red-600 bg-opacity-75 flex items-center justify-center z-50';
        alertDiv.innerHTML = `
            <div class="bg-white dark:bg-gray-800 rounded-lg p-6 max-w-md mx-4 text-center">
                <div class="text-red-600 text-4xl mb-4">🚨</div>
                <h3 class="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                    ${getText('crisisDetected', this.currentLanguage)}
                </h3>
                <p class="text-sm text-gray-600 dark:text-gray-400 mb-4">
                    ${getText('emergencyContact', this.currentLanguage)}
                </p>
                <button onclick="this.parentElement.parentElement.remove()" 
                        class="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition-colors">
                    ${this.currentLanguage === 'ar' ? 'فهمت' : 'I Understand'}
                </button>
            </div>
        `;
        document.body.appendChild(alertDiv);
    }
    
    async submitFeedback(helpful) {
        try {
            const apiUrl = process.env.VITE_API_URL || 'http://localhost:10000';
            
            await fetch(`${apiUrl}/feedback`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    session_id: this.sessionId,
                    rating: helpful ? 5 : 1,
                    helpful: helpful,
                    feedback: helpful ? 'Helpful response' : 'Not helpful response'
                })
            });
            
            this.showToast(getText('feedbackSubmitted', this.currentLanguage), 'success');
        } catch (error) {
            this.showToast(getText('feedbackFailed', this.currentLanguage), 'error');
            console.error('Feedback Error:', error);
        }
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new SaudiCounselorApp();
}); 