
<script setup>
import { ref, onMounted } from "vue";

const API = "http://127.0.0.1:8000";
const products = ref([]);
const form = ref({ name: "", price: "", category: "" });
const editingId = ref(null);
const order = ref({ product_id: "", quantity: 1, status: "pending" });
const message = ref("");

async function loadProducts() {
  const res = await fetch(`${API}/products`);
  products.value = await res.json();
}

async function saveProduct() {
  const payload = {
    name: form.value.name,
    price: Number(form.value.price),
    category: form.value.category,
  };
  const url = editingId.value ? `${API}/products/${editingId.value}` : `${API}/products`;
  const method = editingId.value ? "PUT" : "POST";

  const res = await fetch(url, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    form.value = { name: "", price: "", category: "" };
    editingId.value = null;
    message.value = "تم حفظ المنتج";
    await loadProducts();
  }
}

function startEdit(p) {
  editingId.value = p.id;
  form.value = { name: p.name, price: p.price, category: p.category };
}

async function deleteProduct(id) {
  const res = await fetch(`${API}/products/${id}`, { method: "DELETE" });
  if (res.ok) {
    message.value = "تم حذف المنتج";
    await loadProducts();
  }
}

async function placeOrder() {
  const res = await fetch(`${API}/orders`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      product_id: Number(order.value.product_id),
      quantity: Number(order.value.quantity),
      status: order.value.status,
    }),
  });
  message.value = res.ok ? "تم إنشاء الطلب بنجاح" : "تعذر إنشاء الطلب";
}

onMounted(loadProducts);
</script>

<template>
  <main style="max-width: 760px; margin: 2rem auto; font-family: sans-serif;">
    <h1>Coffee Store</h1>
    <p v-if="message">{{ message }}</p>

    <h2>{{ editingId ? "تعديل منتج" : "إضافة منتج" }}</h2>
    <form @submit.prevent="saveProduct">
      <input v-model="form.name" placeholder="الاسم" required />
      <input v-model="form.price" type="number" step="0.01" placeholder="السعر" required />
      <input v-model="form.category" placeholder="الفئة" required />
      <button type="submit">{{ editingId ? "حفظ التعديل" : "إضافة" }}</button>
    </form>

    <h2>القائمة</h2>
    <ul>
      <li v-for="p in products" :key="p.id">
        #{{ p.id }} - {{ p.name }} ({{ p.category }}) - {{ p.price }}
        <button @click="startEdit(p)">تعديل</button>
        <button @click="deleteProduct(p.id)">حذف</button>
      </li>
    </ul>

    <h2>إنشاء طلب</h2>
    <form @submit.prevent="placeOrder">
      <select v-model="order.product_id" required>
        <option disabled value="">اختر منتجًا</option>
        <option v-for="p in products" :key="p.id" :value="p.id">{{ p.name }}</option>
      </select>
      <input v-model="order.quantity" type="number" min="1" required />
      <button type="submit">إرسال الطلب</button>
    </form>
  </main>
</template>