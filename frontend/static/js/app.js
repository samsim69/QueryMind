
/* =========================================
   1. DOM ELEMENTS
========================================= */

const themeToggle = document.getElementById("themeToggle");
const themeIcon = document.getElementById("themeIcon");
const themeLabel = document.getElementById("themeLabel");

const providerSelect = document.getElementById("providerSelect");

const menuBtn = document.getElementById("menuBtn");
const closeSidebarBtn = document.getElementById("closeSidebarBtn");
const sidebar = document.getElementById("sidebar");

const newChatBtn = document.getElementById("newChatBtn");
const chatHistory = document.getElementById("chatHistory");

const questionInput = document.getElementById("questionInput");
const chatForm = document.getElementById("chatForm");
const sendButton = document.getElementById("sendButton");

const characterCount = document.getElementById("characterCount");

const welcomeScreen = document.getElementById("welcomeScreen");
const conversationContainer = document.getElementById("conversationContainer");
const messages = document.getElementById("messages");

const suggestionCards = document.querySelectorAll(".suggestion-card");


/* =========================================
   2. CONVERSATION STORAGE
========================================= */

const STORAGE_KEY = "querymind-conversations";

let conversations = [];
let activeConversationId = null;


function generateConversationId() {

    if (window.crypto && typeof window.crypto.randomUUID === "function") {
        return window.crypto.randomUUID();
    }

    return `chat-${Date.now()}-${Math.random().toString(36).slice(2)}`;

}


function loadConversations() {

    try {

        const saved = localStorage.getItem(STORAGE_KEY);

        if (!saved) {
            conversations = [];
            return;
        }

        const parsed = JSON.parse(saved);

        conversations = Array.isArray(parsed)
            ? parsed.filter(conversation =>
                conversation &&
                typeof conversation.id === "string" &&
                Array.isArray(conversation.messages)
            )
            : [];

    } catch (error) {

        console.error("Could not load saved conversations:", error);

        conversations = [];

    }

}


function saveConversations() {

    try {

        localStorage.setItem(
            STORAGE_KEY,
            JSON.stringify(conversations)
        );

        return true;

    } catch (error) {

        console.error("Could not save conversations:", error);

        alert(
            "QueryMind could not save this conversation. " +
            "Your browser storage may be full."
        );

        return false;

    }

}


function getActiveConversation() {

    return conversations.find(
        conversation => conversation.id === activeConversationId
    ) || null;

}


function createConversation() {

    const conversation = {

        id: generateConversationId(),

        title: "New conversation",

        provider: providerSelect.value,

        messages: [],

        createdAt: new Date().toISOString(),

        updatedAt: new Date().toISOString()

    };

    conversations.unshift(conversation);

    activeConversationId = conversation.id;

    saveConversations();

    renderChatHistory();

    return conversation;

}


function updateConversationTimestamp(conversation) {

    conversation.updatedAt = new Date().toISOString();

}


function saveConversationMessage(messageData) {

    const conversation = getActiveConversation();

    if (!conversation) {
        return;
    }

    conversation.messages.push({

        role: messageData.role,

        content: messageData.content,

        provider: messageData.provider || null,

        response: messageData.response || null,

        timestamp: new Date().toISOString()

    });

    // Use the first user question as the conversation title.
    if (
        messageData.role === "user" &&
        conversation.title === "New conversation"
    ) {

        conversation.title = messageData.content
            .replace(/\s+/g, " ")
            .trim();

        if (conversation.title.length > 45) {
            conversation.title = conversation.title.slice(0, 45) + "...";
        }

    }

    updateConversationTimestamp(conversation);

    saveConversations();

    renderChatHistory();

}


/* =========================================
   3. RECENT CHATS SIDEBAR
========================================= */

function renderChatHistory() {

    chatHistory.innerHTML = "";

    if (conversations.length === 0) {

        const emptyState = document.createElement("div");

        emptyState.classList.add("empty-history");

        const icon = document.createElement("i");
        icon.setAttribute("data-lucide", "messages-square");

        const paragraph = document.createElement("p");
        paragraph.textContent = "Your conversations will appear here.";

        emptyState.appendChild(icon);
        emptyState.appendChild(paragraph);

        chatHistory.appendChild(emptyState);

        if (window.lucide) {
            lucide.createIcons();
        }

        return;

    }

    // Most recently updated conversations appear first.
    const sortedConversations = [...conversations].sort(
        (a, b) => new Date(b.updatedAt) - new Date(a.updatedAt)
    );

    sortedConversations.forEach(conversation => {

        const historyItem = document.createElement("div");

        historyItem.classList.add("history-item");

        if (conversation.id === activeConversationId) {
            historyItem.classList.add("active");
        }

        historyItem.dataset.conversationId = conversation.id;


        const icon = document.createElement("i");

        icon.setAttribute("data-lucide", "message-square");


        const title = document.createElement("span");

        title.classList.add("history-title");

        title.textContent = conversation.title || "Untitled conversation";

        title.title = conversation.title || "Untitled conversation";


        const deleteButton = document.createElement("button");

        deleteButton.type = "button";

        deleteButton.classList.add("history-delete");

        deleteButton.setAttribute("aria-label", "Delete conversation");

        deleteButton.title = "Delete conversation";


        const deleteIcon = document.createElement("i");

        deleteIcon.setAttribute("data-lucide", "trash-2");

        deleteButton.appendChild(deleteIcon);


        historyItem.appendChild(icon);
        historyItem.appendChild(title);
        historyItem.appendChild(deleteButton);

        chatHistory.appendChild(historyItem);

    });

    if (window.lucide) {
        lucide.createIcons();
    }

}


chatHistory.addEventListener("click", (event) => {

    const historyItem = event.target.closest(".history-item");

    if (!historyItem) {
        return;
    }

    const conversationId = historyItem.dataset.conversationId;

    const deleteButton = event.target.closest(".history-delete");

    if (deleteButton) {

        event.stopPropagation();

        deleteConversation(conversationId);

        return;

    }

    openConversation(conversationId);

});


function deleteConversation(conversationId) {

    const conversation = conversations.find(
        item => item.id === conversationId
    );

    if (!conversation) {
        return;
    }

    const confirmed = window.confirm(
        `Delete "${conversation.title}"? This cannot be undone.`
    );

    if (!confirmed) {
        return;
    }

    conversations = conversations.filter(
        item => item.id !== conversationId
    );

    if (activeConversationId === conversationId) {

        activeConversationId = null;

        messages.innerHTML = "";

        conversationContainer.hidden = true;

        welcomeScreen.hidden = false;

    }

    saveConversations();

    renderChatHistory();

}


/* =========================================
   4. OPEN AND RESTORE CONVERSATIONS
========================================= */

function openConversation(conversationId) {

    if (sendButton.disabled) {
        return;
    }

    const conversation = conversations.find(
        item => item.id === conversationId
    );

    if (!conversation) {
        return;
    }

    activeConversationId = conversation.id;

    messages.innerHTML = "";

    welcomeScreen.hidden = true;

    conversationContainer.hidden = false;


    // Restore the provider used in this conversation.
    if (["gemini", "ollama"].includes(conversation.provider)) {

        providerSelect.value = conversation.provider;

        localStorage.setItem(
            "querymind-provider",
            conversation.provider
        );

    }


    // Restore all messages in their original order.
    conversation.messages.forEach(savedMessage => {

        if (savedMessage.role === "user") {

            addMessage(savedMessage.content, "user");

        } else if (savedMessage.role === "assistant") {

            const messageElement = addMessage(
                savedMessage.content,
                "assistant"
            );

            if (savedMessage.response) {

                displayQueryResponse(
                    savedMessage.response,
                    messageElement
                );

            } else if (savedMessage.isError) {

                const bubble = messageElement.querySelector(
                    ".message-bubble"
                );

                bubble.classList.add("query-error");

            }

        }

    });

    renderChatHistory();

    closeSidebar();

    scrollToBottom(messages);

}


/* =========================================
   5. THEME MANAGEMENT
========================================= */

function applyTheme(theme) {

    document.documentElement.setAttribute("data-theme", theme);

    if (theme === "dark") {

        themeIcon.setAttribute("data-lucide", "sun");

        themeLabel.textContent = "Light Mode";

    } else {

        themeIcon.setAttribute("data-lucide", "moon");

        themeLabel.textContent = "Dark Mode";

    }

    if (window.lucide) {
        lucide.createIcons();
    }

    localStorage.setItem("querymind-theme", theme);

}


function initializeTheme() {

    const savedTheme = localStorage.getItem("querymind-theme");

    const preferredTheme = window.matchMedia(
        "(prefers-color-scheme: dark)"
    ).matches ? "dark" : "light";

    applyTheme(savedTheme || preferredTheme);

}


themeToggle.addEventListener("click", () => {

    const currentTheme =
        document.documentElement.getAttribute("data-theme");

    applyTheme(currentTheme === "dark" ? "light" : "dark");

});


/* =========================================
   6. AI PROVIDER SELECTION
========================================= */

function initializeProvider() {

    const savedProvider = localStorage.getItem("querymind-provider");

    if (savedProvider === "gemini" || savedProvider === "ollama") {
        providerSelect.value = savedProvider;
    }

}


providerSelect.addEventListener("change", () => {

    localStorage.setItem(
        "querymind-provider",
        providerSelect.value
    );

});


/* =========================================
   7. SIDEBAR MANAGEMENT
========================================= */

function openSidebar() {

    sidebar.classList.add("open");

}


function closeSidebar() {

    sidebar.classList.remove("open");

}


menuBtn.addEventListener("click", openSidebar);

closeSidebarBtn.addEventListener("click", closeSidebar);


/* =========================================
   8. TEXTAREA MANAGEMENT
========================================= */

function updateCharacterCount() {

    characterCount.textContent =
        `${questionInput.value.length} / 1000`;

}


function resizeTextarea() {

    questionInput.style.height = "auto";

    questionInput.style.height =
        Math.min(questionInput.scrollHeight, 180) + "px";

}


questionInput.addEventListener("input", () => {

    updateCharacterCount();

    resizeTextarea();

});


/* =========================================
   9. SUGGESTED QUESTIONS
========================================= */

suggestionCards.forEach(card => {

    card.addEventListener("click", () => {

        questionInput.value = card.dataset.question;

        updateCharacterCount();

        resizeTextarea();

        questionInput.focus();

    });

});


/* =========================================
   10. CHAT INTERFACE
========================================= */

function showConversation() {

    welcomeScreen.hidden = true;

    conversationContainer.hidden = false;

}


function scrollToBottom(element) {

    element.scrollIntoView({

        behavior: "smooth",

        block: "end"

    });

}


function addMessage(content, sender) {

    const messageElement = document.createElement("div");

    messageElement.classList.add("message", sender);

    const bubble = document.createElement("div");

    bubble.classList.add("message-bubble");

    bubble.textContent = content;

    messageElement.appendChild(bubble);

    messages.appendChild(messageElement);

    scrollToBottom(messageElement);

    return messageElement;

}


/* =========================================
   11. SQL AND RESULT DISPLAY
========================================= */

function displayQueryResponse(response, messageElement) {

    const bubble = messageElement.querySelector(".message-bubble");

    bubble.innerHTML = "";


    // Response message
    const messageText = document.createElement("p");

    messageText.textContent =
        response.message || "Query processing completed.";

    bubble.appendChild(messageText);


    // Provider information
    const providerInfo = document.createElement("p");

    providerInfo.classList.add("result-meta");

    providerInfo.textContent =
        `AI Provider: ${(response.provider || "Unknown").toUpperCase()}`;

    bubble.appendChild(providerInfo);


    // Generated SQL
    const sql = typeof response.sql === "string"
        ? response.sql.trim()
        : "";

    const sqlSection = document.createElement("details");

    sqlSection.classList.add("sql-section");

    const summary = document.createElement("summary");

    summary.textContent = "View generated SQL";

    sqlSection.appendChild(summary);

    if (sql) {

        const sqlCode = document.createElement("pre");

        sqlCode.classList.add("sql-code");

        const code = document.createElement("code");

        code.textContent = sql;

        sqlCode.appendChild(code);

        sqlSection.appendChild(sqlCode);

    } else {

        const noSqlMessage = document.createElement("p");

        noSqlMessage.textContent =
            "No SQL was returned by the AI provider.";

        sqlSection.appendChild(noSqlMessage);

    }

    bubble.appendChild(sqlSection);


    // Stop if query failed.
    if (!response.success) {

        const errorMessage = document.createElement("p");

        errorMessage.classList.add("query-error");

        errorMessage.textContent =
            response.message || "The query could not be executed.";

        bubble.appendChild(errorMessage);

        scrollToBottom(messageElement);

        return;

    }


    // Result information
    const resultInfo = document.createElement("p");

    resultInfo.classList.add("result-meta");

    resultInfo.textContent =
        `Rows returned: ${response.row_count ?? 0}` +
        (response.truncated ? " (results truncated)" : "");

    bubble.appendChild(resultInfo);


    // Results table
    if (
        Array.isArray(response.rows) &&
        response.rows.length > 0 &&
        Array.isArray(response.columns)
    ) {

        const tableWrapper = document.createElement("div");

        tableWrapper.classList.add("result-table-wrapper");

        const table = document.createElement("table");

        table.classList.add("result-table");

        const thead = document.createElement("thead");

        const headerRow = document.createElement("tr");

        response.columns.forEach(column => {

            const th = document.createElement("th");

            th.textContent = column;

            headerRow.appendChild(th);

        });

        thead.appendChild(headerRow);

        table.appendChild(thead);


        const tbody = document.createElement("tbody");

        response.rows.forEach(row => {

            const tr = document.createElement("tr");

            response.columns.forEach(column => {

                const td = document.createElement("td");

                const value = row[column];

                td.textContent =
                    value === null || value === undefined
                        ? "NULL"
                        : String(value);

                tr.appendChild(td);

            });

            tbody.appendChild(tr);

        });

        table.appendChild(tbody);

        tableWrapper.appendChild(table);

        bubble.appendChild(tableWrapper);

    } else {

        const emptyMessage = document.createElement("p");

        emptyMessage.textContent = "The query returned no rows.";

        bubble.appendChild(emptyMessage);

    }

    scrollToBottom(messageElement);

}


/* =========================================
   12. BACKEND API INTEGRATION
========================================= */

async function sendQuery(question, provider) {

    const response = await fetch("/api/query", {

        method: "POST",

        headers: {

            "Content-Type": "application/json"

        },

        body: JSON.stringify({

            question: question,

            provider: provider

        })

    });


    const data = await response.json();

    if (!response.ok) {

        throw new Error(
            data.detail || "Something went wrong while processing your query."
        );

    }

    return data;

}


/* =========================================
   13. CHAT RESET
========================================= */

function resetChat() {

    if (sendButton.disabled) {
        return;
    }

    activeConversationId = null;

    messages.innerHTML = "";

    conversationContainer.hidden = true;

    welcomeScreen.hidden = false;

    questionInput.value = "";

    updateCharacterCount();

    resizeTextarea();

    renderChatHistory();

    closeSidebar();

    questionInput.focus();

}


newChatBtn.addEventListener("click", resetChat);


/* =========================================
   14. CHAT FORM
========================================= */

chatForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const question = questionInput.value.trim();

    const selectedProvider = providerSelect.value;

    if (!question) {
        return;
    }

    if (question.length > 1000) {

        addMessage(
            "Your question cannot exceed 1000 characters.",
            "assistant"
        );

        return;

    }

    if (!["gemini", "ollama"].includes(selectedProvider)) {

        addMessage(
            "Please select a valid AI provider.",
            "assistant"
        );

        return;

    }


    // Create a conversation if this is a new chat.
    if (!getActiveConversation()) {

        createConversation();

    }

    const conversation = getActiveConversation();

    conversation.provider = selectedProvider;


    // Display conversation.
    showConversation();

    addMessage(question, "user");

    saveConversationMessage({

        role: "user",

        content: question

    });


    // Create temporary assistant message.
    const assistantMessage = addMessage(

        `Generating SQL using ${selectedProvider.toUpperCase()}...`,

        "assistant"

    );


    // Clear input.
    questionInput.value = "";

    updateCharacterCount();

    resizeTextarea();


    // Disable send button while processing.
    sendButton.disabled = true;

    sendButton.setAttribute("aria-busy", "true");


    try {

        const result = await sendQuery(

            question,

            selectedProvider

        );

        displayQueryResponse(result, assistantMessage);


        // Save the complete API response, including SQL and results.
        saveConversationMessage({

            role: "assistant",

            content: result.message || "Query processing completed.",

            provider: selectedProvider,

            response: result

        });

    } catch (error) {

        const errorText = `Error: ${error.message}`;

        const bubble =
            assistantMessage.querySelector(".message-bubble");

        bubble.textContent = errorText;

        bubble.classList.add("query-error");

        scrollToBottom(assistantMessage);


        // Save failed requests too.
        const activeConversation = getActiveConversation();

        if (activeConversation) {

            activeConversation.messages.push({

                role: "assistant",

                content: errorText,

                provider: selectedProvider,

                response: null,

                isError: true,

                timestamp: new Date().toISOString()

            });

            updateConversationTimestamp(activeConversation);

            saveConversations();

            renderChatHistory();

        }

    } finally {

        sendButton.disabled = false;

        sendButton.removeAttribute("aria-busy");

        questionInput.focus();

    }

});


/* =========================================
   15. KEYBOARD SHORTCUTS
========================================= */

document.addEventListener("keydown", (event) => {

    // Ctrl + K: New chat.
    if (event.ctrlKey && event.key.toLowerCase() === "k") {

        event.preventDefault();

        resetChat();

    }

    // Enter: Send message.
    // Shift + Enter: New line.
    if (
        event.key === "Enter" &&
        !event.shiftKey &&
        document.activeElement === questionInput
    ) {

        event.preventDefault();

        chatForm.requestSubmit();

    }

});


/* =========================================
   16. INITIALIZATION
========================================= */

function initializeApp() {

    initializeTheme();

    initializeProvider();

    loadConversations();

    renderChatHistory();

    updateCharacterCount();

    resizeTextarea();

    console.log(
        "QueryMind frontend initialized successfully."
    );

}


initializeApp();
