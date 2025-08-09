// Bilingual locales for Saudi Student Counselor
const locales = {
    en: {
        // UI Elements
        title: "Saudi Student Counselor",
        subtitle: "مستشار الطلاب السعودي",
        send: "Send",
        typing: "Typing...",
        loading: "Loading...",
        error: "Error",
        success: "Success",
        
        // Placeholders
        messagePlaceholder: "Type your message here...",
        
        // Messages
        welcome: "Welcome! I'm here to help with your mental health concerns. I can provide guidance based on evidence-based practices and Islamic values. How can I assist you today?",
        welcomeArabic: "مرحباً! أنا هنا لمساعدتك في مخاوفك الصحية النفسية. يمكنني تقديم إرشاد بناءً على الممارسات المعتمدة علمياً والقيم الإسلامية. كيف يمكنني مساعدتك اليوم؟",
        
        // Errors
        networkError: "Network error. Please try again.",
        serverError: "Server error. Please try again later.",
        emptyMessage: "Please enter a message.",
        messageTooLong: "Message is too long. Please shorten it.",
        
        // Feedback
        helpful: "Helpful",
        notHelpful: "Not Helpful",
        rateResponse: "Rate this response:",
        submitFeedback: "Submit Feedback",
        
        // Sources
        sources: "Sources:",
        source: "Source",
        category: "Category",
        
        // Crisis
        crisisDetected: "Crisis detected. Please seek immediate professional help.",
        emergencyContact: "Emergency: 937",
        
        // Disclaimer
        disclaimer: "This system is designed for assistance and guidance only. It does not constitute medical diagnosis. Please consult a licensed psychiatrist for proper diagnosis and treatment.",
        disclaimerArabic: "هذا النظام مصمم للمساعدة والإرشاد فقط. لا يعتبر تشخيصاً طبياً. يرجى استشارة طبيب نفسي مرخص للحصول على تشخيص وعلاج مناسب.",
        
        // Language
        language: "English",
        switchToArabic: "العربية",
        
        // Theme
        lightMode: "Light Mode",
        darkMode: "Dark Mode",
        
        // Character count
        characters: "characters",
        
        // Toast messages
        messageSent: "Message sent successfully",
        messageFailed: "Failed to send message",
        feedbackSubmitted: "Feedback submitted successfully",
        feedbackFailed: "Failed to submit feedback"
    },
    
    ar: {
        // UI Elements
        title: "مستشار الطلاب السعودي",
        subtitle: "Saudi Student Counselor",
        send: "إرسال",
        typing: "يكتب...",
        loading: "جاري التحميل...",
        error: "خطأ",
        success: "نجح",
        
        // Placeholders
        messagePlaceholder: "اكتب رسالتك هنا...",
        
        // Messages
        welcome: "مرحباً! أنا هنا لمساعدتك في مخاوفك الصحية النفسية. يمكنني تقديم إرشاد بناءً على الممارسات المعتمدة علمياً والقيم الإسلامية. كيف يمكنني مساعدتك اليوم؟",
        welcomeEnglish: "Welcome! I'm here to help with your mental health concerns. I can provide guidance based on evidence-based practices and Islamic values. How can I assist you today?",
        
        // Errors
        networkError: "خطأ في الشبكة. يرجى المحاولة مرة أخرى.",
        serverError: "خطأ في الخادم. يرجى المحاولة لاحقاً.",
        emptyMessage: "يرجى إدخال رسالة.",
        messageTooLong: "الرسالة طويلة جداً. يرجى تقصيرها.",
        
        // Feedback
        helpful: "مفيد",
        notHelpful: "غير مفيد",
        rateResponse: "قيّم هذا الرد:",
        submitFeedback: "إرسال التقييم",
        
        // Sources
        sources: "المصادر:",
        source: "المصدر",
        category: "الفئة",
        
        // Crisis
        crisisDetected: "تم اكتشاف أزمة. يرجى طلب مساعدة مهنية فورية.",
        emergencyContact: "الطوارئ: 937",
        
        // Disclaimer
        disclaimer: "هذا النظام مصمم للمساعدة والإرشاد فقط. لا يعتبر تشخيصاً طبياً. يرجى استشارة طبيب نفسي مرخص للحصول على تشخيص وعلاج مناسب.",
        disclaimerEnglish: "This system is designed for assistance and guidance only. It does not constitute medical diagnosis. Please consult a licensed psychiatrist for proper diagnosis and treatment.",
        
        // Language
        language: "العربية",
        switchToEnglish: "English",
        
        // Theme
        lightMode: "الوضع الفاتح",
        darkMode: "الوضع الداكن",
        
        // Character count
        characters: "حرف",
        
        // Toast messages
        messageSent: "تم إرسال الرسالة بنجاح",
        messageFailed: "فشل في إرسال الرسالة",
        feedbackSubmitted: "تم إرسال التقييم بنجاح",
        feedbackFailed: "فشل في إرسال التقييم"
    }
};

// Language detection function
function detectLanguage(text) {
    const arabicPattern = /[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]/;
    const arabicChars = (text.match(arabicPattern) || []).length;
    const totalChars = text.length;
    
    return (arabicChars / Math.max(totalChars, 1)) > 0.4 ? 'ar' : 'en';
}

// Get localized text
function getText(key, language = 'en') {
    return locales[language]?.[key] || locales['en'][key] || key;
}

// Update UI language
function updateUILanguage(language) {
    const elements = document.querySelectorAll('[data-locale]');
    elements.forEach(element => {
        const key = element.getAttribute('data-locale');
        element.textContent = getText(key, language);
    });
    
    // Update placeholders
    const placeholders = document.querySelectorAll('[data-placeholder]');
    placeholders.forEach(element => {
        const key = element.getAttribute('data-placeholder');
        element.placeholder = getText(key, language);
    });
    
    // Update document direction
    document.documentElement.dir = language === 'ar' ? 'rtl' : 'ltr';
    document.documentElement.lang = language;
}

// Export for use in other files
window.locales = locales;
window.detectLanguage = detectLanguage;
window.getText = getText;
window.updateUILanguage = updateUILanguage; 