<script setup>
import { onMounted, ref } from "vue";

const API_URL = "http://127.0.0.1:8000";
const items = ref([]);
const name = ref("");
const error = ref("");

async function fetchItems() {
  error.value = "";
  const res = await fetch(`${API_URL}/items`);
  if (!res.ok) {
    error.value = "تعذر جلب العناصر";
    return;
  }
  items.value = await res.json();
}

async function addItem() {
  if (!name.value.trim()) return;
  error.value = "";
  const res = await fetch(`${API_URL}/items`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name: name.value.trim() }),
  });
  if (!res.ok) {
    error.value = "تعذر إضافة العنصر";
    return;
  }
  name.value = "";
  await fetchItems();
}

onMounted(fetchItems);
</script>

<template>
  <main style="max-width: 480px; margin: 40px auto; font-family: sans-serif;">
    <h1>اختبار Vue + FastAPI + PostgreSQL</h1>

    <form @submit.prevent="addItem" style="display: flex; gap: 8px; margin-bottom: 16px;">
      <input v-model="name" placeholder="اكتب اسم عنصر..." required />
      <button type="submit">إضافة</button>
    </form>

    <p v-if="error" style="color: red;">{{ error }}</p>

    <ul>
      <li v-for="item in items" :key="item.id">
        #{{ item.id }} — {{ item.name }}
      </li>
    </ul>
  </main>
</template>