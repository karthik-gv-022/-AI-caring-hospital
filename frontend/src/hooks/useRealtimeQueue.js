import { useState, useEffect } from "react";
import { API_ENDPOINTS } from "@/api/config";
import { authService } from "@/api/authService";

export function useRealtimeQueue() {
  const [queue, setQueue] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchQueue();
    
    // Poll for updates every 30 seconds instead of realtime subscriptions
    const interval = setInterval(fetchQueue, 30000);
    
    return () => clearInterval(interval);
  }, []);

  const fetchQueue = async () => {
    try {
      const token = authService.getToken();
      // Backend should provide a general queue list endpoint
      const response = await fetch(`${API_ENDPOINTS.queue.list || API_ENDPOINTS.doctors.list}`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        // Filter only active queue items if response is a full list
        const activeQueue = Array.isArray(data) 
          ? data.filter((item) => item.status !== "completed")
          : [];
        setQueue(activeQueue);
      }
    } catch (error) {
      console.error("Error fetching queue:", error);
    } finally {
      setLoading(false);
    }
  };

  return { queue, loading, refetch: fetchQueue };
}
