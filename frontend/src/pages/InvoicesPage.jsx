import { useEffect, useState } from "react";
import { get, put } from "../api/client";
import Badge from "../components/Badge";
import { money } from "../format";

export default function InvoicesPage({ onError, onSuccess }) {
  const [rows, setRows] = useState(null);

  function load() {
    get("/invoices?page_size=100").then((data) => setRows(data.results)).catch(onError);
  }

  useEffect(load, []);

  async function pay(id) {
    try {
      await put(`/invoices/${id}/pay`);
      onSuccess("Račun je plačan.");
      load();
    } catch (error) {
      onError(error);
    }
  }

  if (!rows) return <p className="subtitle">Nalaganje...</p>;
  if (!rows.length) return <p className="subtitle">Ni podatkov.</p>;

  return (
    <table className="table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Najem</th>
          <th>Kategorija</th>
          <th>Dnevi</th>
          <th>Znesek</th>
          <th>Status</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.id}>
            <td>{row.id}</td>
            <td>{row.rental_id}</td>
            <td>{row.category}</td>
            <td>{row.days}</td>
            <td>{money(row.total)}</td>
            <td><Badge status={row.status} /></td>
            <td>
              {row.status === "issued" && (
                <button className="btn btn-primary" onClick={() => pay(row.id)}>
                  Plačaj
                </button>
              )}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
