// AuthProvider is a component that manages authentication information globally in your React application.
// Without AuthProvider, we might need to pass user information through multiple components using props.
import {
  createContext,
  useContext,
  useEffect,
  useState,
} from "react";

// createContext	Creates a context to share data globally
// useContext	Accesses shared context data
// useEffect	Runs logic when the component mounts
// useState	Stores and updates component state

import api from "../services/api";

const AuthContext = createContext(null);
// Creates a context named AuthContext.
// It acts as a common storage/access point for authentication data.
// Initially, its default value is null.

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
// AuthProvider is a React component.
// children represents all components placed inside it.
// It makes authentication information available to those components.
// User state:
    // - Stores the currently logged-in user's information.
    // - Initially null means no authenticated user has been established yet.
    // - setUser() updates the user information.

  // Loading state:
  // - Initially true because the application first checks whether the user already has a valid login session.
  // - After checking, it becomes false.



  // Check whether the user is already logged in
  useEffect(() => {
    const checkUser = async () => {
      try {
        const response = await api.get("/auth/me");
        setUser(response.data);
      } catch {
        setUser(null);
      } finally {
        setLoading(false);
      }
    };

    checkUser();
  }, []);



  // Login

  const login = async (username, password) => {
    const response = await api.post("/auth/login", {
      username,
      password,
    });

    setUser(response.data.user);
    // User state:
    // - Stores the currently logged-in user's information.

    // - setUser() updates the user information.

    return response.data;
  };

  // Register
  const register = async (userData) => {
    const response = await api.post("/auth/register", userData);

    return response.data;
  };

  // Logout
  const logout = async () => {
    try {
      await api.post("/auth/logout");
    } finally {
      setUser(null);
    }
  };



  return (
    <AuthContext.Provider
      value={{
        user,     // user	Current logged-in user
        loading,  // loading	Authentication checking status
        login,    // login	Login function
        register, // register	Registration function
        logout, // logout	Logout function
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

// Custom hook
export function useAuth() {
  return useContext(AuthContext);
}
