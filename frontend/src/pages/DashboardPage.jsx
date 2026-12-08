import { useEffect, useState } from "react";
import { get } from "../api/client";

export default function DashboardPage({ onError }) {
  const [dashboard, setDashboard] = useState(null);

  useEffect(() => {
    get("/api/dashboard").then(setDashboard).catch(onError);
  }, []);

  if (!dashboard) return <p className="subtitle">Nalaganje...</p>;

  const items = [
    [dashboard.vehicles.available, "Prosta vozila"],
    [dashboard.vehicles.rented, "Oddana vozila"],
    [dashboard.vehicles.in_service, "Vozila na servisu"],
    [dashboard.active_rentals, "Aktivni najemi"],
    [dashboard.open_maintenance_orders, "Odprti servisni nalogi"],
  ];

  return (
    <div className="stats">
      {items.map(([value, label]) => (
        <div className="stat" key={label}>
          <div className="stat-value">{value}</div>
          <div className="stat-label">{label}</div>
        </div>
      ))}
    </div>
  );
}
