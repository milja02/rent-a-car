const GREEN = ["available", "paid", "active"];
const YELLOW = ["rented", "created", "open"];

export default function Badge({ status }) {
  const color = GREEN.includes(status) ? "badge-green" : YELLOW.includes(status) ? "badge-yellow" : "";
  return <span className={`badge ${color}`}>{status}</span>;
}
