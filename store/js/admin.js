async function loadJSON(url){
  const res = await fetch(url);
  return res.json();
}

async function renderProducts(){
  const data = await loadJSON('/api/products');
  const tbody = document.getElementById('productTable');
  tbody.innerHTML = data.map(p => `
    <tr>
      <td>${p.id}</td>
      <td>${esc(p.title)}</td>
      <td>$${Number(p.price).toFixed(2)}</td>
      <td>${esc(p.category)}</td>
      <td>
        <button class="small" data-action="edit" data-id="${p.id}">Edit</button>
        <button class="small danger" data-action="delete" data-id="${p.id}">Delete</button>
      </td>
    </tr>
  `).join('');
  document.getElementById('statProducts').textContent = data.length;

  tbody.querySelectorAll('button[data-action="delete"]').forEach(btn=>{
    btn.addEventListener('click', async ()=>{
      if(!confirm('Delete product?')) return;
      const res = await fetch(`/api/products?id=${btn.dataset.id}`, {method:'DELETE'});
      const out = await res.json();
      if(out.ok) renderProducts();
    });
  });
}

async function renderOrders(){
  const data = await loadJSON('/api/orders');
  const tbody = document.getElementById('orderTable');
  tbody.innerHTML = data.map(o => `
    <tr>
      <td>${o.id}</td>
      <td>${o.items.length}</td>
      <td>$${Number(o.total).toFixed(2)}</td>
      <td>${o.date}</td>
      <td>${o.status}</td>
    </tr>
  `).join('');
  document.getElementById('statOrders').textContent = data.length;
}

const modal = document.getElementById('productModal');
const form = document.getElementById('productForm');

document.getElementById('addProductBtn')?.addEventListener('click', ()=>{
  form.reset();
  form.elements['id'].value = '';
  modal.showModal();
});

form.addEventListener('close', async ()=>{
  if(form.returnValue !== 'save') return;
  const body = {
    title: form.elements['title'].value,
    price: form.elements['price'].value,
    category: form.elements['category'].value,
    image: form.elements['image'].value,
    description: form.elements['description'].value,
    source_price: 0
  };
  const id = form.elements['id'].value;
  const url = id ? `/api/products?id=${id}` : '/api/products';
  const method = id ? 'PUT' : 'POST';
  const res = await fetch(url, {method, headers:{'content-type':'application/json'}, body: JSON.stringify({id,...body})});
  const out = await res.json();
  if(out.ok){ modal.close(); renderProducts(); }
});

renderProducts();
renderOrders();

function esc(s){
  return String(s).replace(/[&<>"]+/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}
