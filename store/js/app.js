(function(global){
  'use strict';

  var grid = document.getElementById('productGrid');
  var searchEl = document.getElementById('search');
  var categoryEl = document.getElementById('categoryFilter');
  var sortEl = document.getElementById('sort');
  var cartCountEl = document.getElementById('cartCount');

  if (!grid) return;

  var categoryLabels = [];
  if (categoryEl && categoryEl.tagName === 'SELECT') {
    for (var k = 0; k < categoryEl.options.length; k += 1) {
      categoryLabels.push(categoryEl.options[k].label);
    }
  }
  var showLabel = function(text, value) {
    if (categoryLabels.indexOf(text) === -1 && categoryEl) {
      var opt = document.createElement('option');
      opt.value = value;
      opt.textContent = text;
      categoryEl.appendChild(opt);
      categoryLabels.push(text);
    }
  }
  showLabel('Electronics', 'electronics');
  showLabel('Red Team', 'redteam');

  function esc(s) {
    if (s == null) return '';
    return String(s).replace(/[&<>"']+/g, function(ch) {
      return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;','\'':'&#39;'})[ch];
    });
  }

  function readForm() {
    return {
      search: (searchEl && searchEl.value != null ? searchEl.value : '').trim(),
      category: (categoryEl && categoryEl.value != null ? categoryEl.value : 'all'),
      sort: (sortEl && sortEl.value != null ? sortEl.value : 'newest')
    };
  }

  function buildURL() {
    var p = readForm();
    return '/api/products?search=' + encodeURIComponent(p.search) + '&category=' + encodeURIComponent(p.category) + '&sort=' + encodeURIComponent(p.sort);
  }

  function fetchJSON() {
    return new Promise(function(resolve, reject) {
      try {
        var xhr = new XMLHttpRequest();
        xhr.open('GET', buildURL(), true);
        xhr.onreadystatechange = function() {
          if (xhr.readyState !== 4) return;
          if (xhr.status >= 200 && xhr.status < 300) {
            try { resolve(JSON.parse(xhr.responseText)); }
            catch (e) { reject(e); }
          } else {
            reject(new Error('HTTP ' + xhr.status));
          }
        };
        xhr.send();
      } catch (err) {
        reject(err);
      }
    });
  }

  function cartCount() {
    try { return JSON.parse(localStorage.getItem('sithshit_cart') || '[]').reduce(function(a, b) { return a + (b.qty || 1); }, 0); }
    catch (e) { return 0; }
  }

  function cartTotal() {
    try { return JSON.parse(localStorage.getItem('sithshit_cart') || '[]').reduce(function(s, i) { return s + ((i.price || 0) * (i.qty || 1)); }, 0).toFixed(2); }
    catch (e) { return '0.00'; }
  }

  function updateCartUI() {
    if (cartCountEl) cartCountEl.textContent = 'Cart (' + cartCount() + ')';
    var box = document.getElementById('cartItems');
    if (!box) return;
    var items = [];
    try { items = JSON.parse(localStorage.getItem('sithshit_cart') || '[]'); } catch (e) {}
    box.innerHTML = items.map(function(i) {
      return '<div class="cartItem"><div><div>' + esc(i.title) + '</div><div class="muted">$' + Number(i.price || 0).toFixed(2) + ' x' + (i.qty || 1) + '</div></div><button class="close" data-id="' + esc(i.id) + '">✕</button></div>';
    }).join('') || '<p class="muted">Cart is empty.</p>';
    var totalEl = document.getElementById('cartTotal');
    if (totalEl) totalEl.textContent = '$' + cartTotal();
    box.querySelectorAll('button.close').forEach(function(btn) {
      btn.addEventListener('click', function() {
        try {
          var cart = JSON.parse(localStorage.getItem('sithshit_cart') || '[]').filter(function(x) { return x.id !== btn.getAttribute('data-id'); });
          localStorage.setItem('sithshit_cart', JSON.stringify(cart));
        } catch (e) {}
        updateCartUI();
      });
    });
  }

  function addToCart(item) {
    var cart = [];
    try { cart = JSON.parse(localStorage.getItem('sithshit_cart') || '[]'); } catch (e) {}
    var existing = cart.find(function(x) { return x.id === item.id; });
    if (existing) { existing.qty = (existing.qty || 1) + 1; } else { cart.push(Object.assign({}, item, { qty: 1 })); }
    localStorage.setItem('sithshit_cart', JSON.stringify(cart));
    updateCartUI();
  }

  function render() {
    fetchJSON()
      .then(function(data) {
        var items = data || [];
        grid.innerHTML = '';
        updateCartUI();
        items.forEach(function(product) {
          var imgTag = '';
          if (product.image) {
            var src = product.image;
            if (src.charAt(0) === '/') src = location.origin + src;
            imgTag = '<img src="' + src + '" alt="' + esc(product.title) + '" />';
          } else {
            imgTag = '<div class="thumb-empty">NO IMAGE</div>';
          }

          var card = document.createElement('article');
          card.className = 'card';
          var thumb = '<div class="thumb">' + imgTag + '</div>'
            + '<div class="title">' + esc(product.title) + '</div>'
            + '<div class="meta"><div class="price">$' + Number(product.price || 0).toFixed(2) + '</div><div class="muted">' + esc(product.category || '') + '</div></div>'
            + '<button data-id="' + esc(product.id) + '" class="add">Add to cart</button>';
          card.innerHTML = thumb;
          (function bound(product_id, title, price, image, category, desc) {
            card.querySelector('.add').addEventListener('click', function() {
              addToCart({ id: product_id, title: title, price: price, image: image, category: category });
            });
            var detail = {
              id: product_id,
              title: title,
              price: price,
              category: category,
              image: image,
              description: desc
            };
            card.querySelector('.thumb').addEventListener('click', function() {
              openDetail(detail);
            });
          })(product.id, product.title, product.price, product.image, product.category, product.description);
          grid.appendChild(card);
        });
      })
      .catch(function(err) {
        console && console.error && console.error('product load error', err);
        grid.innerHTML = grid.innerHTML || '';
      });
  }
  function openDetail(product) {
    var overlay = document.getElementById('detailOverlay');
    var titleEl = document.getElementById('detailTitle');
    var metaEl = document.getElementById('detailMeta');
    var descEl = document.getElementById('detailDescription');
    var imgEl = document.getElementById('detailImage');
    if (!overlay || !titleEl || !metaEl || !descEl || !imgEl) return;

    titleEl.textContent = product.title || '';
    metaEl.innerHTML = '<div class="price">$' + Number(product.price || 0).toFixed(2) + '</div><div class="muted">' + esc(product.category || '') + '</div>';
    descEl.textContent = product.description || '';
    if (product.image) {
      imgEl.style.display = '';
      imgEl.src = product.image;
      imgEl.alt = product.title || '';
    } else {
      imgEl.style.display = 'none';
      imgEl.removeAttribute('src');
    }
    overlay.classList.remove('hidden');
  }

  function closeDetail() {
    var overlay = document.getElementById('detailOverlay');
    if (overlay) overlay.classList.add('hidden');
  }

  (function setupOverlay() {
    var closeBtn = document.getElementById('closeDetail');
    var backdrop = document.getElementById('detailOverlay');
    if (closeBtn) closeBtn.addEventListener('click', closeDetail);
    if (backdrop) {
      backdrop.addEventListener('click', function(e) {
        if (e.target === backdrop) closeDetail();
      });
    }
    function onKey(e) {
      if (e.key === 'Escape') {
        closeDetail();
        document.removeEventListener('keydown', onKey);
      }
    }
    document.addEventListener('keydown', onKey);
  })();

  if (searchEl) searchEl.addEventListener('input', render);
  if (categoryEl) categoryEl.addEventListener('change', render);
  if (sortEl) sortEl.addEventListener('change', render);
  render();

})(window);
console.log('store runtime initialized');
