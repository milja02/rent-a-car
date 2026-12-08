import { useState } from "react";
import { clearToken, readName, readToken } from "./api/session";
import Toast from "./components/Toast";
import CustomersPage from "./pages/CustomersPage";
import DashboardPage from "./pages/DashboardPage";
import InvoicesPage from "./pages/InvoicesPage";
import LoginPage from "./pages/LoginPage";
import MaintenancePage from "./pages/MaintenancePage";
import RegisterPage from "./pages/RegisterPage";
import RentalsPage from "./pages/RentalsPage";
import ReservationsPage from "./pages/ReservationsPage";
import TariffsPage from "./pages/TariffsPage";
import VehiclesPage from "./pages/VehiclesPage";

const TABS = [
  ["dashboard", "Pregled"],
  ["vehicles", "Vozila"],
  ["reservations", "Rezervacije"],
  ["rentals", "Najemi"],
  ["invoices", "Računi"],
  ["maintenance", "Servis"],
  ["tariffs", "Tarife"],
  ["customers", "Stranke"],
];

export default function App() {
  const [page, setPage] = useState("login");
  const [tab, setTab] = useState("dashboard");
  const [token, setToken] = useState(readToken);
  const [toast, setToast] = useState("");
  const [toastType, setToastType] = useState("error");

  function notify(message, type) {
    setToast(message);
    setToastType(type);
    setTimeout(() => setToast(""), 4000);
  }

  function showSuccess(message) {
    notify(message, "success");
  }

  function showError(error) {
    clearToken();
    setToken("");
    setTab("dashboard");
    notify(error.message, "error");
  }

  function showRegisterError(error) {
    notify(error.message, "error");
  }

  function showAccountError(error) {
    if (error.status === 401) {
      showError(error);
    } else {
      showRegisterError(error);
    }
  }

  function logout() {
    clearToken();
    setToken("");
    setTab("dashboard");
  }

  function reserved() {
    showSuccess("Rezervacija je ustvarjena.");
    setTab("reservations");
  }

  return (
    <main className={token ? "top" : ""}>
      <div className={token ? "card wide" : "card"}>
        {token ? (
          <>
            <div className="header">
              <h1>Rent a car</h1>
              <div className="header-right">
                <span>{readName(token)}</span>
                <button className="btn" onClick={logout}>
                  Odjava
                </button>
              </div>
            </div>
            <div className="tabs">
              {TABS.map(([key, label]) => (
                <button
                  key={key}
                  className={tab === key ? "btn btn-primary" : "btn"}
                  onClick={() => setTab(key)}
                >
                  {label}
                </button>
              ))}
            </div>
            {tab === "dashboard" && <DashboardPage onError={showAccountError} />}
            {tab === "vehicles" && (
              <VehiclesPage token={token} onError={showAccountError} onReserved={reserved} />
            )}
            {tab === "reservations" && <ReservationsPage token={token} onError={showAccountError} />}
            {tab === "rentals" && <RentalsPage onError={showAccountError} />}
            {tab === "invoices" && <InvoicesPage onError={showAccountError} onSuccess={showSuccess} />}
            {tab === "maintenance" && <MaintenancePage onError={showAccountError} />}
            {tab === "tariffs" && <TariffsPage onError={showAccountError} />}
            {tab === "customers" && <CustomersPage onError={showAccountError} />}
          </>
        ) : (
          <>
            <h1>Rent a car</h1>
            {page === "login" ? (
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
          </>
        )}
      </div>
      <Toast message={toast} type={toastType} />
    </main>
  );
}
