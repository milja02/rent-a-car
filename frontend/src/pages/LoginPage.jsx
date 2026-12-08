import { useState } from "react";
import { post } from "../api/client";
import { saveToken } from "../api/session";
import TextField from "../components/TextField";

export default function LoginPage({ onSuccess, onRegister, onError }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  async function onSubmit(event) {
    event.preventDefault();
    try {
      const data = await post("/login", { email, password });
      saveToken(data.token);
      onSuccess(data.token);
    } catch (error) {
      onError(error);
    }
  }

  return (
    <form onSubmit={onSubmit}>
      <p>Prijava</p>
      <TextField label="Email" value={email} onChange={setEmail} />
      <TextField label="Lozinka" type="password" value={password} onChange={setPassword} />
      <button type="submit">Prijavi se</button>
      <button className="link" type="button" onClick={onRegister}>
        Nemam nalog
      </button>
    </form>
  );
}
