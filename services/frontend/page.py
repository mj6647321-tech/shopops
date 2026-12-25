PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>ShopOps</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{font:16px system-ui,sans-serif;margin:0;background:#f4f6f5;color:#17231e}
header{background:#14532d;color:#fff;padding:18px 24px}h1{margin:0;font-size:24px}
main{max-width:960px;margin:24px auto;padding:0 16px;display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(280px,1fr))}
section{background:#fff;border:1px solid #d7dfda;border-radius:8px;padding:18px}
.wide{grid-column:1/-1}h2{margin:0 0 12px;font-size:18px}
label{display:block;margin:10px 0 4px}input,select{width:100%;box-sizing:border-box;padding:9px;font:inherit;border:1px solid #9aaba1;border-radius:5px}
button{margin-top:14px;padding:10px 16px;font:inherit;background:#14532d;color:#fff;border:0;border-radius:5px;cursor:pointer}
table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:8px;border-bottom:1px solid #e3e9e5}
#message{min-height:24px;font-weight:600}#message.error{color:#a11}footer{text-align:center;padding:16px;color:#53635a}
</style></head><body>
<header><h1>ShopOps Store - New Version</h1></header>
<main>
<div id="message" class="wide" role="status"></div>
<section><h2>Register customer</h2><form id="user-form">
<label for="name">Name</label><input id="name" required maxlength="80">
<label for="email">Email</label><input id="email" type="email" required maxlength="120">
<button id="add-user">Register</button></form></section>
<section><h2>Place order</h2><form id="order-form">
<label for="user">Customer</label><select id="user" required></select>
<label for="product">Product</label><select id="product" required></select>
<label for="quantity">Quantity</label><input id="quantity" type="number" min="1" value="1" required>
<button id="place-order">Place order</button></form></section>
<section class="wide"><h2>Products</h2><table><thead><tr><th>Name</th><th>Price (Rs)</th><th>Stock</th></tr></thead><tbody id="products"></tbody></table></section>
<section class="wide"><h2>Recent orders</h2><table><thead><tr><th>#</th><th>Customer</th><th>Product</th><th>Qty</th><th>Total (Rs)</th></tr></thead><tbody id="orders"></tbody></table></section>
</main><footer>Version <span id="version">{{VERSION}}</span></footer>
<script>
const $=id=>document.getElementById(id);
function say(text,bad){$('message').textContent=text;$('message').className='wide'+(bad?' error':'')}
async function call(path,body){
  const r=await fetch('/api/'+path,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{});
  const d=await r.json();if(!r.ok)throw new Error(d.error||'Request failed');return d}
function rows(id,items,keys){$(id).replaceChildren(...items.map(i=>{const tr=document.createElement('tr');
  keys.forEach(k=>{const td=document.createElement('td');td.textContent=i[k];tr.append(td)});return tr}))}
function options(id,items){const old=$(id).value;$(id).replaceChildren(...items.map(i=>new Option(i.name,i.id)));
  if(items.some(i=>String(i.id)===old))$(id).value=old}
async function refresh(){const [u,p,o]=await Promise.all(['users','products','orders'].map(x=>call(x)));
  options('user',u);options('product',p);rows('products',p,['name','price','stock']);
  rows('orders',o,['id','user_name','product_name','quantity','total'])}
$('user-form').onsubmit=async e=>{e.preventDefault();try{const u=await call('users',{name:$('name').value,email:$('email').value});
  e.target.reset();await refresh();$('user').value=u.id;say('Registered '+u.name)}catch(x){say(x.message,true)}};
$('order-form').onsubmit=async e=>{e.preventDefault();try{const o=await call('orders',{user_id:+$('user').value,product_id:+$('product').value,quantity:+$('quantity').value});
  await refresh();say('Order #'+o.id+' placed: Rs '+o.total)}catch(x){say(x.message,true)}};
refresh().then(()=>document.body.dataset.ready='yes').catch(x=>say(x.message,true));
</script></body></html>"""
