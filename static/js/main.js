document.addEventListener('DOMContentLoaded', () => {
    const processBtn = document.getElementById('process-btn');
    const fileUpload = document.getElementById('file-upload');
    const status = document.getElementById('status');
    const sendBtn = document.getElementById('send-btn');
    const questionInput = document.getElementById('question-input');
    const chatMessages = document.getElementById('chat-messages');
    const translateDocs = document.getElementById('translate-docs');
    const translateResponses = document.getElementById('translate-responses');

    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // Function to convert Markdown-like syntax to HTML
    function formatResponse(text) {
        // Replace **bold** with <strong>
        text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        // Replace * item with <li>item</li>
        text = text.replace(/\* (.*?)(?=\n|$)/g, '<li>$1</li>');
        // Wrap consecutive <li> in <ul>
        text = text.replace(/(<li>.*?<\/li>)+/g, '<ul>$&</ul>');
        // Replace newlines with <br>
        text = text.replace(/\n/g, '<br>');
        return text;
    }

    processBtn.addEventListener('click', async () => {
        const files = fileUpload.files;
        if (!files.length) {
            status.textContent = 'Please upload at least one PDF file';
            status.className = 'status';
            return;
        }

        const formData = new FormData();
        for (let file of files) {
            formData.append('files', file);
        }
        formData.append('translate', translateDocs.checked);

        status.textContent = 'Reading and Understanding the Doucuments...';
        status.className = 'status';

        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });
            const result = await response.json();
            if (response.ok) {
                status.textContent = result.message;
                status.className = 'status';
            } else {
                status.textContent = result.error;
                status.className = 'status error';
            }
        } catch (error) {
            status.textContent = `Error: ${error.message}`;
            status.className = 'status error';
        }
    });

    sendBtn.addEventListener('click', async () => {
        const question = questionInput.value.trim();
        if (!question) return;

        chatMessages.innerHTML += `
            <div class="message user-message">
                <span class="message-icon">🧑</span>
                <div class="message-content">${question}</div>
            </div>`;
        scrollToBottom();
        questionInput.value = '';

        try {
            const response = await fetch('/ask', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    question,
                    translate_response: translateResponses.checked
                })
            });
            const result = await response.json();
            if (response.ok) {
                const formattedAnswer = formatResponse(result.answer);
                chatMessages.innerHTML += `
                    <div class="message bot-message typing-animation">
                        <span class="message-icon">🤖</span>
                        <div class="message-content">${formattedAnswer}</div>
                    </div>`;
            } else {
                chatMessages.innerHTML += `
                    <div class="message bot-message">
                        <span class="message-icon">🤖</span>
                        <div class="message-content">Error: ${result.error}</div>
                    </div>`;
            }
            scrollToBottom();
        } catch (error) {
            chatMessages.innerHTML += `
                <div class="message bot-message">
                    <span class="message-icon">🤖</span>
                    <div class="message-content">Error: ${error.message}</div>
                </div>`;
            scrollToBottom();
        }
    });

    questionInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendBtn.click();
        }
    });
});