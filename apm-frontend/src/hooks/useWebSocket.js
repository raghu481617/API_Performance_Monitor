import { useEffect, useRef, useState, useCallback } from 'react';
import { useAuthStore } from '../store/authStore';
import toast from 'react-hot-toast';

export const useWebSocket = (projectId) => {
  const [isConnected, setIsConnected] = useState(false);
  const [lastMessage, setLastMessage] = useState(null);
  const socketRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const { accessToken: token } = useAuthStore();

  const connect = useCallback(() => {
    if (!projectId || !token || socketRef.current) return;

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    // Use the same host as the API, assuming it's on the same domain or configured properly
    // For local dev, typically localhost:8000
    const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';
    const wsHost = baseUrl.replace(/^http/, 'ws');
    
    const wsUrl = `${wsHost}/ws/projects/${projectId}?token=${token}`;

    const socket = new WebSocket(wsUrl);

    socket.onopen = () => {
      setIsConnected(true);
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
        reconnectTimeoutRef.current = null;
      }
    };

    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        setLastMessage(data);
        
        // Global alert handling
        if (data.type === 'alert_triggered') {
          toast.error(`Alert: ${data.data.title}`, {
            duration: 5000,
            position: 'top-right',
          });
        }
      } catch (err) {
        console.error('[WS] Failed to parse message', err);
      }
    };

    socket.onclose = (event) => {
      setIsConnected(false);
      socketRef.current = null;
      
      // Auto-reconnect logic (except for auth errors)
      if (event.code !== 4001 && event.code !== 4003) {
        reconnectTimeoutRef.current = setTimeout(() => {
          connect();
        }, 3000);
      }
    };

    socket.onerror = (error) => {
      console.error('[WS] Error', error);
      socket.close();
    };

    socketRef.current = socket;
  }, [projectId, token]);

  useEffect(() => {
    connect();
    return () => {
      if (socketRef.current) {
        socketRef.current.close();
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
    };
  }, [connect]);

  const sendMessage = (msg) => {
    if (socketRef.current?.readyState === WebSocket.OPEN) {
      socketRef.current.send(JSON.stringify(msg));
    }
  };

  return { isConnected, lastMessage, sendMessage };
};
