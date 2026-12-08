import { useState } from "react";
import { post } from "../api/client";
import { saveToken } from "../api/session";
import TextField from "../components/TextField";

export default function LoginPage({ onSuccess, onRegister, onError }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(event) {
    event.preventDefault();
    setBusy(true);
    try {
      const data = await post("/login", { email, password });
      saveToken(data.token);
      onSuccess(data.token);
    } catch (error) {
      onError(error);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="form" onSubmit={onSubmit}>
      <p className="subtitle">Prijava</p>
      <TextField label="Email" type="email" value={email} onChange={setEmail} />
      <TextField label="Lozinka" type="password" value={password} onChange={setPassword} />
      <button className="btn btn-primary" type="submit" disabled={busy}>
        Prijavi se
      </button>
      <button className="btn-link" type="button" onClick={onRegister}>
        Nemam nalog
      </button>
    </form>
  );
}
