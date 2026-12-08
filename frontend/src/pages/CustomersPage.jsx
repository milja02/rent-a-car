import { useEffect, useState } from "react";
import { get } from "../api/client";
import Badge from "../components/Badge";
import { text } from "../format";

export default function CustomersPage({ onError }) {
  const [rows, setRows] = useState(null);

  useEffect(() => {
    get("/customers?page_size=100").then((data) => setRows(data.results)).catch(onError);
  }, []);

  if (!rows) return <p className="subtitle">Nalaganje...</p>;
  if (!rows.length) return <p className="subtitle">Ni podatkov.</p>;

  return (
    <table className="table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Ime</th>
          <th>Email</th>
          <th>Telefon</th>
          <th>Vloga</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.id}>
            <td>{row.id}</td>
            <td>{row.name}</td>
            <td>{row.email}</td>
            <td>{text(row.phone)}</td>
            <td>{row.role}</td>
            <td><Badge status={row.status} /></td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
