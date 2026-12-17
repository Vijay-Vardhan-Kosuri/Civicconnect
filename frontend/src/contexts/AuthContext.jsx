import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import apiClient from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchMe = useCallback(async () => {
    const token = localStorage.getItem("cc_access_token");
    if (!token) {
      setUser(null);
      setLoading(false);
      return null;
    }
    try {
      const res = await apiClient.get("/auth/me/");
      setUser(res.data);
      return res.data;
    } catch {
      localStorage.removeItem("cc_access_token");
      localStorage.removeItem("cc_refresh_token");
      setUser(null);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchMe();
  }, [fetchMe]);

  const login = async (email, password) => {
    const res = await apiClient.post("/auth/login/", { email, password });
    const { user: userData, tokens } = res.data;
    localStorage.setItem("cc_access_token", tokens.access);
    localStorage.setItem("cc_refresh_token", tokens.refresh);
    setUser(userData);
    return userData;
  };

  const register = async (payload) => {
    const res = await apiClient.post("/auth/register/", payload);
    const { user: userData, tokens } = res.data;
    localStorage.setItem("cc_access_token", tokens.access);
    localStorage.setItem("cc_refresh_token", tokens.refresh);
    setUser(userData);
    return userData;
  };

  const logout = async () => {
    const refresh = localStorage.getItem("cc_refresh_token");
    try {
      await apiClient.post("/auth/logout/", { refresh });
    } catch {
      // Ignore network errors on logout
    } finally {
      localStorage.removeItem("cc_access_token");
      localStorage.removeItem("cc_refresh_token");
      setUser(null);
    }
  };

  const hasRole = (...roles) => {
    if (!user) return false;
    return roles.includes(user.role_code);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        login,
        register,
        logout,
        refreshUser: fetchMe,
        hasRole,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
}
