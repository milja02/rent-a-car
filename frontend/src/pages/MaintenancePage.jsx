import { useEffect, useState } from "react";
import { get } from "../api/client";
import Badge from "../components/Badge";
import { money, text } from "../format";

export default function MaintenancePage({ onError }) {
  const [rows, setRows] = useState(null);

  useEffect(() => {
    get("/maintenance-orders?page_size=100").then((data) => setRows(data.results)).catch(onError);
  }, []);

  if (!rows) return <p className="subtitle">Nalaganje...</p>;
  if (!rows.length) return <p className="subtitle">Ni podatkov.</p>;

  return (
    <table className="table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Vozilo</th>
          <th>Opis</th>
          <th>Delavnica</th>
          <th>Status</th>
          <th>Odprto</th>
          <th>Rok</th>
          <th>Strošek</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.id}>
            <td>{row.id}</td>
            <td>{row.vehicle_id}</td>
            <td>{text(row.description)}</td>
            <td>{text(row.workshop)}</td>
            <td><Badge status={row.status} /></td>
            <td>{text(row.opened_on)}</td>
            <td>{text(row.due_on)}</td>
            <td>{money(row.cost)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
