// File: OrderItem.jsx
// Description: Render an order summary and its purchased items.
// Author: Jose Espitia

// Jose

export default function OrderItem({ order }) {
  return (
    <article className="order-card">
      <header className="order-header">
        <div>
          <h2>Order #{order.order_id}</h2>
          <p>
            Placed on{" "}
            <time dateTime={order.date_placed}>
              {new Date(order.date_placed).toLocaleDateString()}
            </time>
          </p>
        </div>

        <span className="order-status">{order.order_status}</span>
      </header>

      <ul className="order-products">
        {order.order_items.map((item) => (
          <li key={item.order_item_id}>
            <span>{item.product_name}</span>
            <span>
              {item.quantity} × ${Number(item.purchase_price).toFixed(2)}
            </span>
          </li>
        ))}
      </ul>

      <p className="order-total">
        Total: ${Number(order.subtotal).toFixed(2)}
      </p>
    </article>
  );
}