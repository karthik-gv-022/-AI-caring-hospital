import { API_ENDPOINTS } from "@/api/config";
import { getToken } from "@/api/authService";

export async function sendOrderNotification(orderId, newStatus) {
  try {
    // Note: Notification functionality would need to be implemented in the backend
    console.log("Order notification would be sent:", orderId, newStatus);
    return { success: true };
  } catch (err) {
    console.error("Error sending order notification:", err);
    return { success: false, error: err };
  }
}

export async function updateOrderStatus(orderId, newStatus) {
  const token = getToken();
  const response = await fetch(`${API_ENDPOINTS.pharmacy.orders}/${orderId}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({
      status: newStatus,
      ...(newStatus === "delivered" ? { delivered_at: new Date().toISOString() } : {}),
    }),
  });

  if (!response.ok) {
    throw new Error("Failed to update order status");
  }

  const data = await response.json();

  // Send notification in background
  sendOrderNotification(orderId, newStatus);

  return data;
} 