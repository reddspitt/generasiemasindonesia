"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { api, setToken } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "login") {
        const { access_token } = await api.login({ email, password });
        setToken(access_token);
      } else {
        await api.register({ email, full_name: fullName, password });
        const { access_token } = await api.login({ email, password });
        setToken(access_token);
      }
      router.push("/dashboard");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="app-shell" style={{ maxWidth: 520, paddingTop: 40 }}>
      <div className="hero">
        <h1>Generasi Emas Indonesia</h1>
        <p>Ekosistem pendidikan keluarga: pengasuhan, perkembangan anak, dan konsultasi AI yang bertanggung jawab.</p>
      </div>

      <div className="card">
        <div className="row" style={{ marginBottom: 8 }}>
          <button
            className={mode === "login" ? "" : "btn-secondary"}
            onClick={() => setMode("login")}
            style={{ flex: 1 }}
          >
            Masuk
          </button>
          <button
            className={mode === "register" ? "" : "btn-secondary"}
            onClick={() => setMode("register")}
            style={{ flex: 1 }}
          >
            Daftar Akun
          </button>
        </div>

        <form onSubmit={submit}>
          {mode === "register" && (
            <>
              <label htmlFor="fullName">Nama lengkap</label>
              <input id="fullName" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
            </>
          )}
          <label htmlFor="email">Email</label>
          <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />

          <label htmlFor="password">Kata sandi</label>
          <input id="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />

          {error && <p className="error" style={{ marginTop: 12 }}>{error}</p>}

          <div style={{ marginTop: 16 }}>
            <button type="submit" disabled={busy} style={{ width: "100%" }}>
              {busy ? "Memproses…" : mode === "login" ? "Masuk" : "Daftar"}
            </button>
          </div>
        </form>

        <p className="muted" style={{ marginTop: 14 }}>
          Versi MVP: akun orang tua/wali. Profil anak dikelola oleh orang tua.
        </p>
      </div>
    </div>
  );
}
