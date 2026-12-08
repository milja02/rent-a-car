import { useEffect, useState } from "react";
import { get } from "../api/client";
import { clearToken, readName } from "../api/session";

export default function AccountPage({ token, onLogout, onError }) {
  const [dashboard, setDashboard] = useState(null);

  useEffect(() => {
    get("/api/dashboard").then(setDashboard).catch(onError);
  }, [token]);

  function logout() {
    clearToken();
    onLogout();
  }

  return (
    <>
      <p>Prijavljen: {readName(token)}</p>
      {dashboard && (
        <ul>
          <li>Slobodna vozila: {dashboard.vehicles.available}</li>
          <li>Iznajmljena vozila: {dashboard.vehicles.rented}</li>
          <li>Vozila na servisu: {dashboard.vehicles.in_service}</li>
          <li>Aktivni najmovi: {dashboard.active_rentals}</li>
          <li>Otvoreni servisni nalozi: {dashboard.open_maintenance_orders}</li>
        </ul>
      )}
      <button className="btn" onClick={logout}>
        Odjavi se
      </button>
    </>
  );
}
