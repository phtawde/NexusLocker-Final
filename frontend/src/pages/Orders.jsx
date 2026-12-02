// File: Orders.jsx
// Description: Load and display the signed-in customer’s order history.
// Author: Jose Espitia

// Jose

import ErrorPopup from "../components/ErrorPopup";
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { apiRequest } from "../services/api.js";
import Navbar from "../components/Navbar";
import OrderItem from "../components/OrderItem";

export default function Orders() {
  const navigate = useNavigate();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    apiRequest("/orders")
      .then((data) => {
        if (active) setOrders(data);
      })
      .catch((err) => {
        if (!active) return;
        if (err.status === 401) {
          navigate("/login", { replace: true, state: { returnTo: "/orders" } });
          return;
        }
        setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [navigate]);

  return (
    <section className="orders-page">
      <Navbar />

      <main className="main-content">
        <h1>My Orders</h1>

        {loading ? (
          <p>Loading orders...</p>
        ) : error ? (
          <ErrorPopup message={error} />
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