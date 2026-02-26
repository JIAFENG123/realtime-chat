<script setup>
import { ref } from "vue";

const emit = defineEmits(["login"]);
const name = ref("");

function submit() {
  const trimmed = name.value.trim();
  if (trimmed) {
    emit("login", trimmed);
  }
}
</script>

<template>
  <div class="login-container">
    <div class="login-card">
      <div class="logo">💬</div>
      <h1>实时聊天</h1>
      <p class="subtitle">输入昵称开始聊天</p>
      <form @submit.prevent="submit">
        <input
          v-model="name"
          type="text"
          placeholder="你的昵称..."
          maxlength="20"
          autofocus
        />
        <button type="submit" :disabled="!name.trim()">进入聊天室</button>
      </form>
    </div>
  </div>
</template>

<style scoped>
.login-container {
  width: 100%;
  max-width: 420px;
  padding: 20px;
}

.login-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 48px 36px;
  text-align: center;
  box-shadow: var(--shadow);
}

.logo {
  font-size: 64px;
  margin-bottom: 16px;
  line-height: 1;
}

h1 {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 8px;
  background: linear-gradient(135deg, var(--accent), var(--accent-hover));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.subtitle {
  color: var(--text-secondary);
  margin-bottom: 32px;
  font-size: 14px;
}

form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

input {
  width: 100%;
  padding: 14px 18px;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 15px;
  outline: none;
  transition: border-color 0.2s;
}

input:focus {
  border-color: var(--accent);
}

input::placeholder {
  color: var(--text-secondary);
}

button {
  padding: 14px;
  border: none;
  border-radius: var(--radius);
  background: var(--accent);
  color: white;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s, opacity 0.2s;
}

button:hover:not(:disabled) {
  background: var(--accent-hover);
}

button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
