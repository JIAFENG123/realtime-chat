<script setup>
import { ref, onMounted, onUnmounted, nextTick, computed } from "vue";

const props = defineProps({ username: String });

const WS_URL = import.meta.env.VITE_WS_URL || "ws://localhost:8000";

const messages = ref([]);
const inputText = ref("");
const onlineUsers = ref([]);
const connected = ref(false);
const messagesContainer = ref(null);
const showSidebar = ref(false);

let ws = null;
let clientId = crypto.randomUUID?.() || Math.random().toString(36).slice(2);
let reconnectTimer = null;

function connect() {
  const url = `${WS_URL}/ws/${clientId}?username=${encodeURIComponent(props.username)}`;
  ws = new WebSocket(url);

  ws.onopen = () => {
    connected.value = true;
  };

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);

    if (data.type === "history") {
      messages.value = data.messages || [];
      scrollToBottom();
      return;
    }

    if (data.type === "online") {
      onlineUsers.value = data.users || [];
      return;
    }

    messages.value.push(data);
    scrollToBottom();
  };

  ws.onclose = () => {
    connected.value = false;
    reconnectTimer = setTimeout(connect, 3000);
  };

  ws.onerror = () => {
    ws.close();
  };
}

function sendMessage() {
  const content = inputText.value.trim();
  if (!content || !ws || ws.readyState !== WebSocket.OPEN) return;
  ws.send(JSON.stringify({ content }));
  inputText.value = "";
}

async function scrollToBottom() {
  await nextTick();
  const el = messagesContainer.value;
  if (el) {
    el.scrollTop = el.scrollHeight;
  }
}

function formatTime(iso) {
  const d = new Date(iso);
  return d.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" });
}

function isOwnMessage(msg) {
  return msg.username === props.username && msg.type === "message";
}

function getAvatar(name) {
  const colors = ["#6366f1", "#ec4899", "#f59e0b", "#22c55e", "#06b6d4", "#8b5cf6"];
  const index = name.split("").reduce((a, c) => a + c.charCodeAt(0), 0) % colors.length;
  return { char: name[0].toUpperCase(), color: colors[index] };
}

onMounted(connect);

onUnmounted(() => {
  clearTimeout(reconnectTimer);
  if (ws) ws.close();
});
</script>

<template>
  <div class="chat-layout">
    <!-- Sidebar -->
    <aside class="sidebar" :class="{ open: showSidebar }">
      <div class="sidebar-header">
        <h2>在线用户</h2>
        <span class="online-badge">{{ onlineUsers.length }}</span>
      </div>
      <ul class="user-list">
        <li v-for="user in onlineUsers" :key="user" class="user-item">
          <span
            class="avatar-small"
            :style="{ background: getAvatar(user).color }"
          >{{ getAvatar(user).char }}</span>
          <span class="user-name">{{ user }}</span>
          <span v-if="user === props.username" class="you-tag">你</span>
        </li>
      </ul>
    </aside>

    <!-- Overlay for mobile sidebar -->
    <div v-if="showSidebar" class="overlay" @click="showSidebar = false" />

    <!-- Main Chat Area -->
    <main class="chat-main">
      <header class="chat-header">
        <button class="menu-btn" @click="showSidebar = !showSidebar">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M3 12h18M3 6h18M3 18h18" />
          </svg>
        </button>
        <div class="header-info">
          <h1>聊天室</h1>
          <span class="status" :class="{ online: connected }">
            {{ connected ? '已连接' : '连接中...' }}
          </span>
        </div>
        <div class="header-right">
          <span class="online-count">{{ onlineUsers.length }} 人在线</span>
        </div>
      </header>

      <div ref="messagesContainer" class="messages">
        <div v-if="messages.length === 0" class="empty-state">
          <div class="empty-icon">💬</div>
          <p>还没有消息，开始聊天吧！</p>
        </div>

        <template v-for="msg in messages" :key="msg.id">
          <div v-if="msg.type === 'system'" class="system-message">
            {{ msg.content }}
          </div>

          <div
            v-else
            class="message-row"
            :class="{ own: isOwnMessage(msg) }"
          >
            <span
              v-if="!isOwnMessage(msg)"
              class="avatar"
              :style="{ background: getAvatar(msg.username).color }"
            >{{ getAvatar(msg.username).char }}</span>

            <div class="message-bubble">
              <div v-if="!isOwnMessage(msg)" class="msg-username">{{ msg.username }}</div>
              <div class="msg-content">{{ msg.content }}</div>
              <div class="msg-time">{{ formatTime(msg.timestamp) }}</div>
            </div>
          </div>
        </template>
      </div>

      <form class="input-area" @submit.prevent="sendMessage">
        <input
          v-model="inputText"
          type="text"
          placeholder="输入消息..."
          :disabled="!connected"
          maxlength="500"
          autofocus
        />
        <button type="submit" :disabled="!connected || !inputText.trim()">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z" />
          </svg>
        </button>
      </form>
    </main>
  </div>
</template>

<style scoped>
.chat-layout {
  width: 100vw;
  height: 100vh;
  display: flex;
  overflow: hidden;
}

/* Sidebar */
.sidebar {
  width: 260px;
  background: var(--bg-secondary);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.sidebar-header {
  padding: 20px 24px;
  display: flex;
  align-items: center;
  gap: 10px;
  border-bottom: 1px solid var(--border);
}

.sidebar-header h2 {
  font-size: 16px;
  font-weight: 600;
}

.online-badge {
  background: var(--accent);
  color: white;
  font-size: 12px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 10px;
}

.user-list {
  list-style: none;
  padding: 12px;
  overflow-y: auto;
  flex: 1;
}

.user-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 8px;
  transition: background 0.15s;
}

.user-item:hover {
  background: var(--bg-tertiary);
}

.avatar-small {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 700;
  color: white;
  flex-shrink: 0;
}

.user-name {
  font-size: 14px;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.you-tag {
  font-size: 11px;
  color: var(--accent);
  background: var(--accent-soft);
  padding: 2px 8px;
  border-radius: 6px;
  font-weight: 600;
}

/* Main */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.chat-header {
  padding: 16px 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  border-bottom: 1px solid var(--border);
  background: var(--bg-secondary);
}

.menu-btn {
  display: none;
  background: none;
  border: none;
  color: var(--text-secondary);
  cursor: pointer;
  padding: 6px;
  border-radius: 6px;
}

.menu-btn:hover {
  background: var(--bg-tertiary);
}

.header-info h1 {
  font-size: 18px;
  font-weight: 700;
}

.status {
  font-size: 12px;
  color: var(--text-secondary);
}

.status.online {
  color: var(--success);
}

.header-right {
  margin-left: auto;
}

.online-count {
  font-size: 13px;
  color: var(--text-secondary);
}

/* Messages */
.messages {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  color: var(--text-secondary);
}

.empty-icon {
  font-size: 48px;
}

.system-message {
  text-align: center;
  color: var(--text-secondary);
  font-size: 13px;
  padding: 8px 0;
}

.message-row {
  display: flex;
  gap: 10px;
  align-items: flex-end;
  max-width: 75%;
}

.message-row.own {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  font-weight: 700;
  color: white;
  flex-shrink: 0;
}

.message-bubble {
  background: var(--bg-secondary);
  border: 1px solid var(--border);
  border-radius: 16px 16px 16px 4px;
  padding: 10px 16px;
  min-width: 60px;
}

.own .message-bubble {
  background: var(--accent);
  border-color: var(--accent);
  border-radius: 16px 16px 4px 16px;
}

.msg-username {
  font-size: 12px;
  font-weight: 600;
  color: var(--accent-hover);
  margin-bottom: 4px;
}

.own .msg-username {
  display: none;
}

.msg-content {
  font-size: 14px;
  line-height: 1.5;
  word-break: break-word;
}

.msg-time {
  font-size: 11px;
  color: var(--text-secondary);
  margin-top: 4px;
  text-align: right;
}

.own .msg-time {
  color: rgba(255, 255, 255, 0.7);
}

/* Input */
.input-area {
  padding: 16px 24px;
  display: flex;
  gap: 12px;
  border-top: 1px solid var(--border);
  background: var(--bg-secondary);
}

.input-area input {
  flex: 1;
  padding: 14px 18px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.input-area input:focus {
  border-color: var(--accent);
}

.input-area input::placeholder {
  color: var(--text-secondary);
}

.input-area button {
  width: 48px;
  height: 48px;
  border: none;
  border-radius: var(--radius);
  background: var(--accent);
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s, opacity 0.2s;
  flex-shrink: 0;
}

.input-area button:hover:not(:disabled) {
  background: var(--accent-hover);
}

.input-area button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* Overlay */
.overlay {
  display: none;
}

/* Responsive */
@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    left: -280px;
    top: 0;
    bottom: 0;
    z-index: 100;
    transition: left 0.3s ease;
    box-shadow: var(--shadow);
  }

  .sidebar.open {
    left: 0;
  }

  .overlay {
    display: block;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 99;
  }

  .menu-btn {
    display: flex;
  }

  .online-count {
    display: none;
  }

  .message-row {
    max-width: 85%;
  }

  .messages {
    padding: 16px;
  }

  .input-area {
    padding: 12px 16px;
  }
}
</style>
