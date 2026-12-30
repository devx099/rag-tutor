
const uploadForm = document.getElementById("upload-form");
const questionForm = document.getElementById("question-form");

const pdfFile = document.getElementById("pdf-file");
const questionInput = document.getElementById("question-input");

const uploadButton = document.getElementById("upload-button");
const askButton = document.getElementById("ask-button");

const uploadStatus = document.getElementById("upload-status");
const chatMessages = document.getElementById("chat-messages");

let activeTopicId = null;


// Render Markdown and mathematical expressions safely.
function renderAssistantContent(element, content) {
    // Convert fenced math blocks into display-math delimiters.
    const formattedContent = content.replace(
        /```math\s*\n([\s\S]*?)\n```/g,
        (_, equation) => `$$\n${equation.trim()}\n$$`
    );

    const markdown = marked.parse(formattedContent);
    const sanitizedHTML = DOMPurify.sanitize(markdown);

    element.innerHTML = sanitizedHTML;

    renderMathInElement(element, {
        delimiters: [
            { left: "$$", right: "$$", display: true },
            { left: "\\[", right: "\\]", display: true },
            { left: "\\(", right: "\\)", display: false },
            { left: "$", right: "$", display: false },
        ],
        throwOnError: false,
    });
}



function addMessage(label, content, className) {
    const message = document.createElement("div");
    message.className = `message ${className}`;

    const heading = document.createElement("span");
    heading.className = "message-label";
    heading.textContent = label;

    const text = document.createElement("div");
    text.className = "answer-text";

    if (className === "assistant-message") {
        renderAssistantContent(text, content);
    } else {
        text.textContent = content;
    }

    message.append(heading, text);

    chatMessages.appendChild(message);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return message;
}


// Upload and process a chapter.
uploadForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const file = pdfFile.files[0];

    if (!file) {
        return;
    }

    activeTopicId = null;
    questionInput.disabled = true;
    askButton.disabled = true;

    uploadButton.disabled = true;
    uploadStatus.textContent = "Uploading and processing chapter...";

    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await fetch("/api/chapters/upload", {
            method: "POST",
            body: formData,
        });

        const responseText = await response.text();

        let data;

        try {
            data = JSON.parse(responseText);
        } catch {
            console.error("Non-JSON server response:", responseText);

            throw new Error(
                `Server returned an invalid response (HTTP ${response.status}). ` +
                "Check the backend terminal for details."
            );
        }

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed.");
        }

        activeTopicId = data.topic_id;

        uploadStatus.textContent =
            `Chapter processed successfully! ` +
            `${data.total_chunks} chunks created.`;

        questionInput.disabled = false;
        askButton.disabled = false;

        chatMessages.replaceChildren();

        addMessage(
            "RAG Tutor",
            "Your chapter is ready! Ask me anything about it.",
            "assistant-message"
        );

    } catch (error) {
        uploadStatus.textContent = `Error: ${error.message}`;

    } finally {
        uploadButton.disabled = false;
    }
});


// Ask a question.
questionForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const question = questionInput.value.trim();

    if (!question || !activeTopicId) {
        return;
    }

    addMessage("You", question, "user-message");

    questionInput.value = "";
    questionInput.disabled = true;
    askButton.disabled = true;

    const loadingMessage = addMessage(
        "RAG Tutor",
        "Thinking...",
        "assistant-message"
    );

    try {
        const response = await fetch("/api/questions", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                question: question,
                topic_id: activeTopicId,
            }),
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Question failed.");
        }

        loadingMessage.remove();

        const answerMessage = addMessage(
            "RAG Tutor",
            data.answer,
            "assistant-message"
        );

        if (data.sources.length > 0) {
            const sources = document.createElement("p");
            sources.className = "sources";
            sources.textContent =
                `Source pages: ${data.sources.join(", ")}`;

            answerMessage.appendChild(sources);
        }

        if (data.diagram) {
            const filename = document.createElement("p");
            filename.className = "sources";
            filename.textContent =
                `Relevant diagram: ${data.diagram.filename}`;

            const image = document.createElement("img");
            image.className = "diagram";
            image.src = data.diagram.url;
            image.alt = data.diagram.filename;

            answerMessage.append(filename, image);
        }

    } catch (error) {
        loadingMessage.remove();

        addMessage(
            "Error",
            error.message,
            "assistant-message"
        );

    } finally {
        questionInput.disabled = false;
        askButton.disabled = false;
        questionInput.focus();
    }
});

// Google Drive interface.
const driveSyncButton = document.getElementById("drive-sync-button");
const driveSyncStatus = document.getElementById("drive-sync-status");
const driveQuestionForm = document.getElementById("drive-question-form");
const driveQuestionInput = document.getElementById("drive-question-input");
const driveAskButton = document.getElementById("drive-ask-button");
const driveChatMessages = document.getElementById("drive-chat-messages");


function addDriveMessage(label, content, className) {
    const message = document.createElement("div");
    message.className = `message ${className}`;

    const heading = document.createElement("span");
    heading.className = "message-label";
    heading.textContent = label;

    const text = document.createElement("div");
    text.className = "answer-text";

    if (className === "assistant-message") {
        renderAssistantContent(text, content);
    } else {
        text.textContent = content;
    }

    message.append(heading, text);
    driveChatMessages.appendChild(message);
    driveChatMessages.scrollTop = driveChatMessages.scrollHeight;

    return message;
}


async function readDriveResponse(response) {
    const responseText = await response.text();

    let data;

    try {
        data = JSON.parse(responseText);
    } catch {
        throw new Error(
            `Invalid server response (HTTP ${response.status}).`
        );
    }

    if (!response.ok) {
        throw new Error(data.detail || "Request failed.");
    }

    return data;
}


function displayDriveSources(sources, message) {
    if (!sources || sources.length === 0) {
        return;
    }

    const heading = document.createElement("p");
    heading.className = "sources";
    heading.textContent = "Sources:";

    const list = document.createElement("ul");
    list.className = "sources";

    for (const source of sources) {
        const item = document.createElement("li");

        const pages = source.pages && source.pages.length
            ? ` (Pages: ${source.pages.join(", ")})`
            : "";

        item.textContent = `${source.file_name}${pages}`;
        list.appendChild(item);
    }

    message.append(heading, list);
}


// Synchronize Google Drive documents.
driveSyncButton.addEventListener("click", async () => {
    driveSyncButton.disabled = true;
    driveSyncStatus.textContent = "Synchronizing Google Drive...";

    try {
        const response = await fetch("/sync-drive", {
            method: "POST",
        });

        const data = await readDriveResponse(response);

        const indexed = data.indexed || [];
        const unchanged = data.unchanged || [];
        const skipped = data.skipped || [];
        const removed = data.removed || [];
        const updated = data.metadata_updated || [];

        driveSyncStatus.textContent =
            `Sync completed. ${data.total_drive_files} Drive files checked. ` +
            `${indexed.length} indexed, ` +
            `${unchanged.length} unchanged, ` +
            `${updated.length} metadata updates, ` +
            `${removed.length} removed, ` +
            `${skipped.length} skipped. ` +
            `${data.total_new_chunks} new chunks created.`;

        if (skipped.length > 0) {
            const details = skipped
                .map(file => `${file.file_name}: ${file.reason}`)
                .join(" | ");

            driveSyncStatus.textContent += ` Skipped: ${details}`;
        }

    } catch (error) {
        driveSyncStatus.textContent = `Sync failed: ${error.message}`;

    } finally {
        driveSyncButton.disabled = false;
    }
});


// Ask questions about indexed Google Drive documents.
driveQuestionForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const question = driveQuestionInput.value.trim();

    if (!question) {
        return;
    }

    addDriveMessage("You", question, "user-message");

    driveQuestionInput.value = "";
    driveQuestionInput.disabled = true;
    driveAskButton.disabled = true;

    const loadingMessage = addDriveMessage(
        "Drive Tutor",
        "Searching documents and generating an answer...",
        "assistant-message"
    );

    try {
        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ question }),
        });

        const data = await readDriveResponse(response);

        loadingMessage.remove();

        const answerMessage = addDriveMessage(
            "Drive Tutor",
            data.answer,
            "assistant-message"
        );

        displayDriveSources(data.sources, answerMessage);

    } catch (error) {
        loadingMessage.remove();

        addDriveMessage(
            "Error",
            error.message,
            "assistant-message"
        );

    } finally {
        driveQuestionInput.disabled = false;
        driveAskButton.disabled = false;
        driveQuestionInput.focus();
    }
});
