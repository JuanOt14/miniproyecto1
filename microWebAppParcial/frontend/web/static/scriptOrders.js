document.addEventListener("DOMContentLoaded", function () {
    loadUsers();
    loadProducts();
    loadOrders();

    document.getElementById("orderForm").addEventListener("submit", createOrder);
});


// ============================
// 🔹 CARGAR USUARIOS
// ============================
function loadUsers() {
    fetch('http://192.168.80.3:5002/api/users', {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include'
    })
    .then(res => res.json())
    .then(users => {
        const userSelect = document.getElementById("userSelect");
        userSelect.innerHTML = "";

        users.forEach(user => {
            const option = document.createElement("option");
            option.value = user.id;
            option.textContent = user.name + " (" + user.username + ")";
            userSelect.appendChild(option);
        });
    })
    .catch(err => console.error("Error loading users:", err));
}


// ============================
// 🔹 CARGAR PRODUCTOS
// ============================
function loadProducts() {
    fetch('http://192.168.80.3:5003/api/products', {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include'
    })
    .then(res => res.json())
    .then(products => {
        const productSelect = document.getElementById("productSelect");
        productSelect.innerHTML = "";

        products.forEach(product => {
            const option = document.createElement("option");
            option.value = product.id;
            option.textContent = `${product.name} (Stock: ${product.quantity})`;
            productSelect.appendChild(option);
        });
    })
    .catch(err => console.error("Error loading products:", err));
}


// ============================
// 🔹 CREAR ORDEN
// ============================
function createOrder(e) {
    e.preventDefault();

    const userId = document.getElementById("userSelect").value;
    const productId = document.getElementById("productSelect").value;
    const quantity = parseInt(document.getElementById("quantity").value);

    if (quantity <= 0) {
        alert("La cantidad debe ser mayor a 0");
        return;
    }

    const orderData = {
        user_id: parseInt(userId),
        products: [
            {
                id: parseInt(productId),
                quantity: quantity
            }
        ]
    };

    fetch('http://192.168.80.3:5004/api/orders', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(orderData)
    })
    .then(res => res.json().then(data => ({ status: res.status, body: data })))
    .then(response => {

        if (response.status === 201) {
            alert("✅ Orden creada exitosamente");

            // 🔥 Actualizar lista de órdenes
            loadOrders();

            // 🔥 Actualizar productos para reflejar nuevo stock
            loadProducts();

            document.getElementById("orderForm").reset();

        } else {
            alert("❌ " + response.body.message);
        }
    })
    .catch(err => {
        console.error("Error:", err);
        alert("Error al crear la orden");
    });
}


// ============================
// 🔹 CARGAR ÓRDENES
// ============================
function loadOrders() {
    fetch('http://192.168.80.3:5004/api/orders', {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include'
    })
    .then(res => res.json())
    .then(orders => {

        const tableBody = document.getElementById("ordersTableBody");
        tableBody.innerHTML = "";

        orders.forEach(order => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${order.id}</td>
                <td>${order.user_name}</td>
                <td>${order.total}</td>
                <td>${order.created_at}</td>
            `;

            tableBody.appendChild(row);
        });

    })
    .catch(err => console.error("Error loading orders:", err));
}