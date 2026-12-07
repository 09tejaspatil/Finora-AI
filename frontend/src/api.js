
const API_URL = "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Request failed."
    );
  }

  return data;
}

export function sendMessage(question, conversationId = null) {
  return request("/api/chat", {
    method: "POST",
    body: JSON.stringify({
      question: question,
      conversation_id: conversationId,
    }),
  });
}

export function getConversations() {
  return request("/api/conversations");
}

export function getChatHistory(conversationId) {
  return request(`/api/conversations/${conversationId}`);
}

export function createConversation() {
  return request("/api/conversations", {
    method: "POST",
  });
}

export function deleteConversation(conversationId) {
  return request(`/api/conversations/${conversationId}`, {
    method: "DELETE",
  });
}

export function checkHealth() {
  return request("/api/health");
}
