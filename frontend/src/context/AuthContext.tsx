import React, { createContext, useContext, useState, useEffect, ReactNode } from "react";
import * as authApi from "../api/auth";

interface AuthContextType {
  user: any | null;
  loading: boolean;
  loginUser: (credentials: any) => Promise<any>;
  registerUser: (payload: any) => Promise<any>;
  logoutUser: () => void;
  syncProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<any | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  const syncProfile = async () => {
    const token = localStorage.getItem("token");
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    
    try {
      const res = await authApi.getMe();
      if (res.success) {
        setUser(res.data);
        localStorage.setItem("user", JSON.stringify(res.data));
      } else {
        logoutUser();
      }
    } catch (err) {
      // If unauthorized/expired, logout
      logoutUser();
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    syncProfile();
  }, []);

  const loginUser = async (credentials: any) => {
    setLoading(true);
    try {
      const res = await authApi.login(credentials);
      if (res.success) {
        const { access_token, refresh_token, user: userData } = res.data;
        localStorage.setItem("token", access_token);
        localStorage.setItem("refreshToken", refresh_token);
        localStorage.setItem("user", JSON.stringify(userData));
        setUser(userData);
        return userData;
      }
    } finally {
      setLoading(false);
    }
  };

  const registerUser = async (payload: any) => {
    const res = await authApi.register(payload);
    return res;
  };

  const logoutUser = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("refreshToken");
    localStorage.removeItem("user");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, loginUser, registerUser, logoutUser, syncProfile }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
};
