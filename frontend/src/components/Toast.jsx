export default function Toast({ message, type }) {
  if (!message) return null;
  return <div className={type === "success" ? "toast toast-success" : "toast"}>{message}</div>;
}
