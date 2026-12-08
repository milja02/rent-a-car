import { useEffect, useState } from "react";
import { get } from "../api/client";
import Badge from "../components/Badge";
import { text } from "../format";

export default function RentalsPage({ onError }) {
  const [rows, setRows] = useState(null);

  useEffect(() => {
    get("/rentals?page_size=100").then((data) => setRows(data.results)).catch(onError);
  }, []);

  if (!rows) return <p className="subtitle">Nalaganje...</p>;
  if (!rows.length) return <p className="subtitle">Ni podatkov.</p>;

  return (
    <table className="table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Rezervacija</th>
          <th>Vozilo</th>
          <th>Kategorija</th>
          <th>Dnevi</th>
          <th>Status</th>
          <th>Km ob prevzemu</th>
          <th>Km ob vrnitvi</th>
          <th>Račun</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.id}>
            <td>{row.id}</td>
            <td>{row.reservation_id}</td>
            <td>{row.vehicle_id}</td>
            <td>{row.category}</td>
            <td>{text(row.days)}</td>
            <td><Badge status={row.status} /></td>
            <td>{text(row.odometer_out)}</td>
            <td>{text(row.odometer_in)}</td>
            <td>{text(row.invoice_id)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
