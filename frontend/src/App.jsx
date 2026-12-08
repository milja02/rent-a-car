import { useState } from "react";
import { clearToken, readToken } from "./api/session";
import Toast from "./components/Toast";
import AccountPage from "./pages/AccountPage";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";

export default function App() {
  const [page, setPage] = useState("login");
  const [token, setToken] = useState(readToken);
  const [toast, setToast] = useState("");

  function showError(error) {
    clearToken();
    setToken("");
    setToast(error.message);
    setTimeout(() => setToast(""), 4000);
  }

  function showRegisterError(error) {
    setToast(error.message);
    setTimeout(() => setToast(""), 4000);
  }

  function showAccountError(error) {
    if (error.status === 401) {
      showError(error);
    } else {
      showRegisterError(error);
    }
  }

  return (
    <main>
      <div className="card">
        <h1>Rent a car</h1>
        {token ? (
          <AccountPage token={token} onLogout={() => setToken("")} onError={showAccountError} />
        ) : page === "login" ? (
          <LoginPage
            onSuccess={setToken}
            onRegister={() => setPage("register")}
            onError={showError}
          />
        ) : (
          <RegisterPage
            onSuccess={() => setPage("login")}
            onLogin={() => setPage("login")}
            onError={showRegisterError}
          />
        )}
      </div>
      <Toast message={toast} />
    </main>
  );
}
