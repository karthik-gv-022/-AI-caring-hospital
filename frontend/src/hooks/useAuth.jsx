import { useState, useEffect, createContext, useContext } from 'react';
import { authService } from '@/api/authService.js';

const AuthContext = createContext(undefined);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is already logged in
    const storedUser = authService.getUser();
    const token = authService.getToken();

    if (storedUser && token) {
      setUser(storedUser);
    }
    setLoading(false);
  }, []);

  const signUp = async (email, password, fullName) => {
    const { error, data } = await authService.signUp(email, password, fullName);
    if (!error) {
      // Ensure context mirrors the persisted user
      setUser(data?.user || authService.getUser());
    }
    return { error };
  };

  const signIn = async (email, password) => {
    const { error, data } = await authService.signIn(email, password);
    if (!error) {
      // Keep context in sync with stored session
      setUser(data?.user || authService.getUser());
    }
    return { error };
  };

  const signOut = async () => {
    await authService.signOut();
    setUser(null);
  };

  const resetPassword = async (email) => {
    return await authService.resetPassword(email);
  };

  const updatePassword = async (newPassword) => {
    const token = authService.getToken();
    if (!token) {
      return { error: new Error('Not authenticated') };
    }
    return await authService.updatePassword(newPassword, token);
  };

  const value = {
    user,
    loading,
    signUp,
    signIn,
    signOut,
    resetPassword,
    updatePassword,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
} 