import { useState, useEffect, useCallback } from 'react';

interface SSEMessage {
  status?: string;
  message?: string;
  error?: string;
}

export const useSSE = (url: string | null) => {
  const [data, setData] = useState<SSEMessage | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    if (!url) return;

    let eventSource: EventSource | null = null;
    let reconnectTimeout: NodeJS.Timeout;

    const connect = () => {
      eventSource = new EventSource(url);

      eventSource.onopen = () => {
        setIsConnected(true);
        setError(null);
      };

      eventSource.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          setData(message);

          // Close connection if complete or failed
          if (message.status === 'complete' || message.status === 'failed' || message.error) {
            eventSource?.close();
            setIsConnected(false);
          }
        } catch (err) {
          console.error('Failed to parse SSE message:', err);
        }
      };

      eventSource.onerror = () => {
        setIsConnected(false);
        eventSource?.close();

        // Attempt reconnection after 3 seconds
        reconnectTimeout = setTimeout(() => {
          connect();
        }, 3000);
      };
    };

    connect();

    return () => {
      eventSource?.close();
      clearTimeout(reconnectTimeout);
    };
  }, [url]);

  const disconnect = useCallback(() => {
    setIsConnected(false);
  }, []);

  return { data, error, isConnected, disconnect };
};
