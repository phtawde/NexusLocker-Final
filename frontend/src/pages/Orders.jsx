// Jose

import { useEffect, useState } from "react";
import { apiRequest } from "../services/api.js";
import Navbar from "../components/Navbar";
import OrderItem from "../components/OrderItem";

export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    apiRequest("/orders")
      .then(setOrders)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <section className="orders-page">
      <Navbar />

      <main className="main-content">
        <h1>My Orders</h1>

        {loading ? (
          <p>Loading orders...</p>
        ) : error ? (
          <p>Error: {error}</p>
        ) : orders.length === 0 ? (
          <p>You haven’t placed any orders yet.</p>
        ) : (
          <div className="orders-list">
            {orders.map((order) => (
              <OrderItem key={order.order_id} order={order} />
            ))}
          </div>
        )}
      </main>
    </section>
  );
}