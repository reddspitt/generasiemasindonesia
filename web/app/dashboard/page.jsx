"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api, getToken, setToken } from "@/lib/api";

const NAV = [
  { id: "home", label: "Beranda" },
  { id: "family", label: "Profil Keluarga" },
  { id: "learn", label: "Psikologi Anak" },
  { id: "dev", label: "Perkembangan" },
  { id: "ai", label: "Konsultasi AI" },
  { id: "stories", label: "Dongeng Sebelum Tidur" },
  { id: "games", label: "Game" },
  { id: "finance", label: "Pengelolaan Finansial Keluarga" },
  { id: "settings", label: "Pengaturan" },
];

export default function DashboardPage() {
  const router = useRouter();
  const [tab, setTab] = useState("home");
  const [families, setFamilies] = useState([]);
  const [children, setChildren] = useState([]);
  const [selectedChild, setSelectedChild] = useState("");
  const [ready, setReady] = useState(false);

  const load = useCallback(async () => {
    // Verify the session via the HttpOnly cookie (works through preview
    // proxies), then load data. No reliance on the Authorization header.
    try {
      await api.me();
    } catch (err) {
      if (err.status === 401) {
        router.replace("/login");
        return;
      }
    }
    try {
      const fs = await api.families();
      setFamilies(fs);
      const kids = await api.children();
      setChildren(kids);
      if (kids.length) setSelectedChild(kids[0].id);
      setReady(true);
    } catch (err) {
      if (err.status === 401) {
        setToken(null);
        router.replace("/login");
      }
    }
  }, [router]);

  useEffect(() => {
    load();
  }, [load]);

  async function logout() {
    try {
      await api.logout(); // clear the HttpOnly cookie server-side
    } catch (_) {
      /* ignore */
    }
    setToken(null);
    router.replace("/login");
  }

  if (!ready) return <div className="app-shell"><p className="muted">Memuat…</p></div>;

  const activeChild = children.find((c) => c.id === selectedChild);

  return (
    <div className="app-shell">
      <div className="row" style={{ justifyContent: "space-between", marginBottom: 12 }}>
        <strong style={{ fontSize: "1.15rem", background: "linear-gradient(135deg, var(--brand), var(--brand-bright))", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent", backgroundClip: "text" }}>Generasi Emas Indonesia</strong>
        <button className="btn-secondary" onClick={logout}>Keluar</button>
      </div>

      <nav className="topnav">
        {NAV.map((n) => (
          <button key={n.id} className={tab === n.id ? "active" : ""} onClick={() => setTab(n.id)}>
            {n.label}
          </button>
        ))}
      </nav>

      {tab === "home" && <HomeTab child={activeChild} children={children} onPick={setSelectedChild} onNavigate={setTab} />}
      {tab === "family" && (
        <FamilyTab
          families={families}
          setFamilies={setFamilies}
          children={children}
          setChildren={setChildren}
          selectedChild={selectedChild}
          onPick={setSelectedChild}
          onReload={load}
        />
      )}
      {tab === "learn" && <LearnTab child={activeChild} children={children} onPick={setSelectedChild} />}
      {tab === "dev" && (
        <DevTab child={activeChild} children={children} onPick={setSelectedChild} />
      )}
      {tab === "ai" && <AITab child={activeChild} children={children} onPick={setSelectedChild} />}
      {tab === "stories" && <StoriesTab child={activeChild} children={children} onPick={setSelectedChild} />}
      {tab === "games" && <GamesTab child={activeChild} children={children} onPick={setSelectedChild} />}
      {tab === "finance" && <FinanceTab families={families} />}
      {tab === "settings" && <SettingsTab families={families} />}
    </div>
  );
}

/* ---------------- Beranda ---------------- */
function HomeTab({ child, children, onPick, onNavigate }) {
  // Countdown timer — counts down to the next "Dongeng Sebelum Tidur" story
  // session at 20:00 local time each evening. Pure visual hero element.
  const [cd, setCd] = useState({ h: "00", m: "00", s: "00", label: "Dongeng Sebelum Tidur" });
  useEffect(() => {
    function tick() {
      const now = new Date();
      const target = new Date(now);
      target.setHours(20, 0, 0, 0);
      if (target <= now) target.setDate(target.getDate() + 1); // next evening
      let diff = Math.max(0, Math.floor((target - now) / 1000));
      const h = Math.floor(diff / 3600); diff -= h * 3600;
      const m = Math.floor(diff / 60); diff -= m * 60;
      const s = diff;
      const pad = (n) => String(n).padStart(2, "0");
      setCd({ h: pad(h), m: pad(m), s: pad(s), label: "Dongeng Sebelum Tidur" });
    }
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, []);

  return (
    <>
      <div className="hero">
        <h1>Halo, selamat datang di GEI</h1>
        <p>Dampingi pertumbuhan anak melalui materi pengasuhan, perkembangan, dan konsultasi AI yang bertanggung jawab.</p>
        <span className="countdown-label">⏰ {cd.label} akan mulai</span>
        <div className="countdown">
          <div className="countdown-box">
            <div className="countdown-num">{cd.h}</div>
            <div className="countdown-cap">Jam</div>
          </div>
          <div className="countdown-sep">:</div>
          <div className="countdown-box">
            <div className="countdown-num">{cd.m}</div>
            <div className="countdown-cap">Menit</div>
          </div>
          <div className="countdown-sep">:</div>
          <div className="countdown-box">
            <div className="countdown-num">{cd.s}</div>
            <div className="countdown-cap">Detik</div>
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h2>Profil anak</h2>
          {children.length === 0 ? (
            <p className="muted">Belum ada profil anak. Buat profil anak di menu <strong>Profil Keluarga</strong>.</p>
          ) : (
            <div className="row">
              <div className="col">
                <label htmlFor="childPick">Pilih anak</label>
                <select id="childPick" value={child?.id || ""} onChange={(e) => onPick(e.target.value)}>
                  <option value="">— pilih —</option>
                  {children.map((c) => (
                    <option key={c.id} value={c.id}>{c.name} (usia {c.age})</option>
                  ))}
                </select>
              </div>
              {child && (
                <div style={{ alignSelf: "flex-end" }}>
                  <span className="pill ok">Kelompok usia {child.age_group}</span>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="card">
          <h2>Akses cepat</h2>
          <div className="grid" style={{ gridTemplateColumns: "1fr 1fr" }}>
            <button className="btn" onClick={() => onNavigate("ai")}>Konsultasi AI</button>
            <button className="btn btn-secondary" onClick={() => onNavigate("dev")}>Jurnal Perkembangan</button>
            <button className="btn btn-secondary" onClick={() => onNavigate("learn")}>Psikologi Anak</button>
            <button className="btn btn-secondary" onClick={() => onNavigate("family")}>Profil Keluarga</button>
          </div>
        </div>
      </div>

      <div className="card">
        <p className="muted" style={{ margin: 0 }}>
          AI GEI adalah asisten edukasi keluarga — bukan pengganti dokter, psikolog, atau tenaga profesional.
        </p>
      </div>
    </>
  );
}

/* ---------------- Keluarga ---------------- */
function FamilyTab({ families, setFamilies, children, setChildren, selectedChild, onPick, onReload }) {
  const [name, setName] = useState("");
  const [err, setErr] = useState("");

  async function addFamily(e) {
    e.preventDefault();
    setErr("");
    try {
      await api.createFamily(name);
      setName("");
      onReload();
    } catch (ex) { setErr(ex.message); }
  }

  return (
    <>
      <div className="card">
        <h2>Keluarga</h2>
        {families.map((f) => (
          <div key={f.id} className="row" style={{ justifyContent: "space-between", borderBottom: "1px solid var(--border)", padding: "10px 0" }}>
            <span>{f.name}</span>
            <span className="pill">{f.owner_id ? "Owner" : ""}</span>
          </div>
        ))}
        {families.length === 0 && <p className="muted">Belum ada keluarga. Buat satu di bawah.</p>}

        <form onSubmit={addFamily} style={{ marginTop: 12 }}>
          <div className="row">
            <div className="col">
              <label htmlFor="famName">Nama keluarga</label>
              <input id="famName" value={name} onChange={(e) => setName(e.target.value)} required />
            </div>
            <div style={{ alignSelf: "flex-end" }}><button type="submit">Buat keluarga</button></div>
          </div>
        </form>
        {err && <p className="error">{err}</p>}
      </div>

      <div className="card">
        <h2>Profil Anak</h2>
        <ChildForm onReload={onReload} children={children} selectedChild={selectedChild} onPick={onPick} setChildren={setChildren} />
        {children.map((c) => (
          <div key={c.id} className="row" style={{ justifyContent: "space-between", borderBottom: "1px solid var(--border)", padding: "10px 0" }}>
            <div>
              <strong>{c.name}</strong>
              <div className="muted">Usia {c.age} tahun · kelompok {c.age_group}</div>
            </div>
            <span className="pill ok">{c.age_group}</span>
          </div>
        ))}
        {children.length === 0 && <p className="muted">Belum ada profil anak.</p>}
      </div>
    </>
  );
}

function ChildForm({ onReload }) {
  const [familyId, setFamilyId] = useState("");
  const [name, setName] = useState("");
  const [birth, setBirth] = useState("");
  const [err, setErr] = useState("");

  // load families for the select
  useEffect(() => {
    api.families().then((fs) => { if (fs.length) setFamilyId(fs[0].id); }).catch(() => {});
  }, []);

  async function add(e) {
    e.preventDefault();
    setErr("");
    try {
      await api.createChild({ family_id: familyId, name, birth_date: birth });
      setName(""); setBirth("");
      onReload();
    } catch (ex) { setErr(ex.message); }
  }

  return (
    <form onSubmit={add} style={{ background: "#f8faff", borderRadius: 10, padding: 12, marginBottom: 12 }}>
      <h3>Tambah profil anak</h3>
      <div className="row">
        <div className="col">
          <label htmlFor="cName">Nama anak</label>
          <input id="cName" value={name} onChange={(e) => setName(e.target.value)} required />
        </div>
        <div className="col">
          <label htmlFor="cBirth">Tanggal lahir</label>
          <input id="cBirth" type="date" value={birth} onChange={(e) => setBirth(e.target.value)} required />
        </div>
      </div>
      <input type="hidden" value={familyId} readOnly />
      <div style={{ marginTop: 10 }}><button type="submit">Simpan profil anak</button></div>
      {err && <p className="error">{err}</p>}
    </form>
  );
}

/* ---------------- Belajar ---------------- */
function LearnTab({ child, children, onPick }) {
  const [items, setItems] = useState([]);
  const [ageGroup, setAgeGroup] = useState("");
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(null); // full article currently open
  const [opening, setOpening] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    api
      .contents(ageGroup)
      .then((data) => { if (!cancelled) setItems(data); })
      .catch(() => { if (!cancelled) setItems([]); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [ageGroup]);

  // Close the modal on Escape.
  useEffect(() => {
    if (!open) return;
    const onKey = (e) => { if (e.key === "Escape") setOpen(null); };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  async function openArticle(id) {
    setOpening(true);
    try {
      const full = await api.getContent(id);
      setOpen(full);
    } catch (_) {
      /* fall back to the list preview if fetch fails */
      const fromList = items.find((c) => c.id === id);
      setOpen(fromList || null);
    } finally {
      setOpening(false);
    }
  }

  return (
    <>
      <div className="card">
        <h2>Parenting Academy</h2>
        <div className="row">
          <div className="col">
            <label htmlFor="ageFilter">Filter kelompok usia</label>
            <select id="ageFilter" value={ageGroup} onChange={(e) => setAgeGroup(e.target.value)}>
              <option value="">Semua</option>
              <option value="0-2">0–2 tahun</option>
              <option value="3-5">3–5 tahun</option>
              <option value="6-9">6–9 tahun</option>
              <option value="10-12">10–12 tahun</option>
              <option value="13-15">13–15 tahun</option>
              <option value="16-18">16–18 tahun</option>
            </select>
          </div>
          {child && <div style={{ alignSelf: "flex-end" }}><span className="pill ok">Anak: {child.name} · {child.age_group}</span></div>}
        </div>
      </div>

      <div className="grid">
        {loading && <p className="muted">Memuat…</p>}
        {items.length === 0 && !loading && <p className="muted">Belum ada materi untuk filter ini.</p>}
        {items.map((c) => (
          <button
            key={c.id}
            className="card btn-secondary"
            style={{ marginBottom: 0, textAlign: "left", cursor: "pointer", display: "block" }}
            onClick={() => openArticle(c.id)}
          >
            <h3 style={{ marginTop: 0, marginBottom: 6 }}>{c.title}</h3>
            <div className="row" style={{ marginBottom: 8 }}>
              {c.age_groups.map((g) => <span className="pill" key={g}>{g}</span>)}
            </div>
            <p className="muted" style={{ maxHeight: 60, overflow: "hidden" }}>{c.body}</p>
            {c.author && <p className="muted" style={{ marginBottom: 0 }}>Penulis: {c.author} · Klik untuk baca lengkap →</p>}
          </button>
        ))}
      </div>

      {open && (
        <div className="modal-overlay" onClick={(e) => { if (e.target === e.currentTarget) setOpen(null); }}>
          <div className="modal">
            <button className="modal-close" onClick={() => setOpen(null)} aria-label="Tutup">×</button>
            <h2 style={{ marginTop: 0 }}>{open.title}</h2>
            <div className="row" style={{ marginBottom: 4 }}>
              {(open.age_groups || []).map((g) => <span className="pill" key={g}>{g}</span>)}
            </div>
            {open.author && <p className="muted" style={{ marginBottom: 0 }}>Penulis: {open.author}</p>}
            {open.reviewer_name && <p className="muted" style={{ marginBottom: 0 }}>Peninjau: {open.reviewer_name}</p>}
            <p className="article-body">{open.body}</p>
            <p className="muted" style={{ marginTop: 18, marginBottom: 0 }}>
              Materi ini telah melalui peninjauan dan tercantum sumber rujukan. GEI adalah asisten edukasi
              keluarga — untuk keputusan penting selalu libatkan tenaga profesional.
            </p>
            <div style={{ marginTop: 16 }}><button onClick={() => setOpen(null)}>Tutup</button></div>
          </div>
        </div>
      )}
      {opening && !open && (
        <div className="modal-overlay">
          <div className="modal" style={{ textAlign: "center" }}><p className="muted">Memuat artikel…</p></div>
        </div>
      )}
    </>
  );
}

/* ---------------- Perkembangan ---------------- */
function DevTab({ child, children, onPick }) {
  const [obs, setObs] = useState([]);
  const [category, setCategory] = useState("Motorik");
  const [note, setNote] = useState("");
  const [date, setDate] = useState(new Date().toISOString().slice(0, 10));
  const [err, setErr] = useState("");

  const load = useCallback(() => {
    if (!child) { setObs([]); return; }
    api.observations(child.id).then(setObs).catch(() => setObs([]));
  }, [child]);

  useEffect(() => { load(); }, [load]);

  async function add(e) {
    e.preventDefault();
    setErr("");
    try {
      await api.addObservation(child.id, { observed_at: `${date}T09:00:00`, category, note });
      setNote("");
      load();
    } catch (ex) { setErr(ex.message); }
  }

  if (children.length === 0) {
    return <div className="card"><p className="muted">Buat profil anak terlebih dahulu di menu Keluarga.</p></div>;
  }

  return (
    <>
      <div className="card">
        <h2>Jurnal Observasi Perkembangan</h2>
        <div className="row">
          <div className="col">
            <label htmlFor="devChild">Anak</label>
            <select id="devChild" value={child?.id || ""} onChange={(e) => onPick(e.target.value)}>
              <option value="">— pilih —</option>
              {children.map((c) => <option key={c.id} value={c.id}>{c.name} ({c.age_group})</option>)}
            </select>
          </div>
        </div>
        {child && <p className="muted">Usia {child.age} tahun · kelompok {child.age_group}</p>}
      </div>

      <div className="card">
        <h2>Catat observasi</h2>
        <form onSubmit={add}>
          <div className="row">
            <div className="col">
              <label htmlFor="obsCat">Kategori</label>
              <input id="obsCat" value={category} onChange={(e) => setCategory(e.target.value)} required />
            </div>
            <div className="col">
              <label htmlFor="obsDate">Tanggal</label>
              <input id="obsDate" type="date" value={date} onChange={(e) => setDate(e.target.value)} required />
            </div>
          </div>
          <label htmlFor="obsNote">Catatan</label>
          <textarea id="obsNote" value={note} onChange={(e) => setNote(e.target.value)} rows={3} required />
          <div style={{ marginTop: 10 }}><button type="submit">Simpan observasi</button></div>
          {err && <p className="error">{err}</p>}
        </form>
      </div>

      <div className="card">
        <h2>Riwayat observasi</h2>
        {obs.length === 0 ? (
          <p className="muted">Belum ada observasi untuk anak ini.</p>
        ) : (
          obs.map((o) => (
            <div key={o.id} style={{ borderBottom: "1px solid var(--border)", padding: "10px 0" }}>
              <div className="row" style={{ justifyContent: "space-between" }}>
                <strong>{o.category}</strong>
                <span className="muted">{new Date(o.observed_at).toLocaleDateString("id")}</span>
              </div>
              <p className="muted" style={{ margin: "4px 0 0" }}>{o.note}</p>
            </div>
          ))
        )}
      </div>
    </>
  );
}

/* ---------------- Konsultasi AI ---------------- */
function AITab({ child, children, onPick }) {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  async function ask(e) {
    e.preventDefault();
    setErr("");
    setResult(null);
    setBusy(true);
    try {
      const res = await api.consult({
        question,
        child_id: child?.id || null,
      });
      setResult(res);
    } catch (ex) { setErr(ex.message); }
    finally { setBusy(false); }
  }

  return (
    <>
      <div className="card">
        <h2>Konsultasi AI — Parenting</h2>
        <p className="muted">
          AI GEI adalah asisten edukasi keluarga berdasarkan sumber terkurasi. Ia tidak mendiagnosis,
          tidak menentukan terapi, dan tidak menggantikan tenaga profesional.
        </p>
        {children.length > 0 && (
          <div className="row">
            <div className="col">
              <label htmlFor="aiChild">Anak (untuk konteks usia)</label>
              <select id="aiChild" value={child?.id || ""} onChange={(e) => onPick(e.target.value)}>
                <option value="">— tidak terkait —</option>
                {children.map((c) => <option key={c.id} value={c.id}>{c.name} ({c.age_group})</option>)}
              </select>
            </div>
          </div>
        )}
        <form onSubmit={ask}>
        <label htmlFor="aiQ">Pertanyaan Anda</label>
        <textarea id="aiQ" value={question} onChange={(e) => setQuestion(e.target.value)} rows={3} required placeholder="Contoh: Bagaimana cara membantu anak yang sedang marah?" />
        <div style={{ marginTop: 10 }}><button type="submit" disabled={busy || !question.trim()}>{busy ? "Memproses…" : "Tanya AI"}</button></div>
        {err && <p className="error" style={{ marginTop: 10 }}>{err}</p>}
        </form>
      </div>

      {result && (
        <div className="card">
          <div className="row" style={{ justifyContent: "space-between", marginBottom: 10 }}>
            <h2 style={{ margin: 0 }}>Jawaban</h2>
            {result.escalated ? <span className="pill danger">Eskalasi keselamatan</span> : <span className="pill ok">Berbasis sumber</span>}
          </div>
          <div className="answer">{result.answer}</div>
          {result.sources && result.sources.length > 0 && (
            <div className="sources">
              <strong>Sumber:</strong>
              <ul style={{ margin: "6px 0 0", paddingLeft: 20 }}>
                {result.sources.map((s, i) => <li key={i}>{s.title} — {s.source}</li>)}
              </ul>
            </div>
          )}
        </div>
      )}
    </>
  );
}

/* ---------------- Keuangan Keluarga (Family Financial Wellness) ---------------- */
function fmtRp(n) {
  if (n == null || isNaN(n)) return "—";
  return "Rp " + Math.round(n).toLocaleString("id-ID");
}

function FinanceTab({ families }) {
  const [familyId, setFamilyId] = useState("");
  const [month, setMonth] = useState(new Date().toISOString().slice(0, 7));
  const [categories, setCategories] = useState([]);
  const [summary, setSummary] = useState(null);
  const [txns, setTxns] = useState([]);
  const [budgets, setBudgets] = useState([]);
  const [goals, setGoals] = useState([]);
  const [recurring, setRecurring] = useState([]);
  const [calc, setCalc] = useState(null);
  const [consult, setConsult] = useState(null);
  const [finQuestion, setFinQuestion] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  // transaction form
  const [txType, setTxType] = useState("expense");
  const [txAmount, setTxAmount] = useState("");
  const [txCat, setTxCat] = useState("");
  const [txNote, setTxNote] = useState("");
  const [txDate, setTxDate] = useState(new Date().toISOString().slice(0, 10));

  useEffect(() => {
    if (families.length && !familyId) setFamilyId(families[0].id);
  }, [families, familyId]);

  const loadAll = useCallback(async () => {
    if (!familyId) return;
    try {
      const [cats, sum, list, bud, gol, rec] = await Promise.all([
        api.financeCategories(),
        api.financeSummary(familyId, month),
        api.financeTransactions(familyId, month),
        api.financeBudgets(familyId, month),
        api.savingsGoals(familyId),
        api.recurringPayments(familyId),
      ]);
      setCategories(cats);
      setSummary(sum);
      setTxns(list);
      setBudgets(bud);
      setGoals(gol);
      setRecurring(rec);
    } catch (e) {
      setErr(e.message);
    }
  }, [familyId, month]);

  useEffect(() => { loadAll(); }, [loadAll]);

  async function addTx(e) {
    e.preventDefault();
    setErr("");
    try {
      await api.addTransaction({
        family_id: familyId, type: txType, amount: parseFloat(txAmount),
        category_id: txCat || null, note: txNote || null, date: `${txDate}T00:00:00`,
      });
      setTxAmount(""); setTxNote(""); setTxCat("");
      setMsg("Transaksi tercatat.");
      loadAll();
    } catch (ex) { setErr(ex.message); }
  }

  async function addBudget(e) {
    e.preventDefault();
    setErr("");
    try {
      await api.addBudget({ family_id: familyId, month, amount: parseFloat(e.target.amount.value), category_id: e.target.category_id?.value || null });
      e.target.reset();
      loadAll();
    } catch (ex) { setErr(ex.message); }
  }

  async function addGoal(e) {
    e.preventDefault();
    setErr("");
    try {
      await api.addSavingsGoal({
        family_id: familyId, name: e.target.name.value,
        target_amount: parseFloat(e.target.target.value),
        target_date: e.target.date.value ? `${e.target.date.value}T00:00:00` : null,
      });
      e.target.reset();
      loadAll();
    } catch (ex) { setErr(ex.message); }
  }

  async function addTopUp(id, value) {
    try {
      const g = goals.find((x) => x.id === id);
      await api.updateSavingsGoal(id, { current_amount: (g.current_amount || 0) + parseFloat(value) });
      loadAll();
    } catch (ex) { setErr(ex.message); }
  }

  async function runCalc(kind, form) {
    setErr("");
    try {
      const payload = { family_id: familyId, kind, ...Object.fromEntries(form) };
      const res = await api.financeCalculator(payload);
      setCalc({ kind, ...res });
    } catch (ex) { setErr(ex.message); }
  }

  async function askFinance(e) {
    e.preventDefault();
    setErr(""); setConsult(null);
    const q = finQuestion.trim();
    if (!q) return;
    try {
      setConsult(await api.financeConsult({ family_id: familyId, question: q }));
    } catch (ex) { setErr(ex.message); }
  }

  if (families.length === 0) {
    return <div className="card"><p className="muted">Buat keluarga terlebih dahulu di menu Keluarga untuk menggunakan fitur keuangan.</p></div>;
  }

  return (
    <>
      <div className="card">
        <h2>Keuangan Keluarga</h2>
        <div className="row">
          <div className="col">
            <label htmlFor="finFam">Keluarga</label>
            <select id="finFam" value={familyId} onChange={(e) => setFamilyId(e.target.value)}>
              {families.map((f) => <option key={f.id} value={f.id}>{f.name}</option>)}
            </select>
          </div>
          <div className="col">
            <label htmlFor="finMonth">Bulan</label>
            <input id="finMonth" type="month" value={month} onChange={(e) => setMonth(e.target.value)} />
          </div>
        </div>
        <p className="muted" style={{ marginTop: 8 }}>
          Data keuangan terpisah dari data perkembangan anak. GEI tidak mengintegrasikan rekening bank
          dan tidak menyimpan PIN atau kredensial pembayaran.
        </p>
      </div>

      {err && <div className="card"><p className="error">{err}</p></div>}
      {msg && <div className="card"><p className="success">{msg}</p></div>}

      {summary && (
        <div className="card">
          <h2>Ringkasan {month}</h2>
          <div className="grid" style={{ gridTemplateColumns: "repeat(3, 1fr)" }}>
            <div><div className="muted">Pemasukan</div><strong style={{ fontSize: "1.3rem", color: "var(--ok)" }}>{fmtRp(summary.income)}</strong></div>
            <div><div className="muted">Pengeluaran</div><strong style={{ fontSize: "1.3rem", color: "var(--danger)" }}>{fmtRp(summary.expense)}</strong></div>
            <div><div className="muted">Sisa / Balans</div><strong style={{ fontSize: "1.3rem" }}>{fmtRp(summary.balance)}</strong></div>
          </div>
          {summary.by_category.length > 0 && (
            <div style={{ marginTop: 14 }}>
              <h3>Rincian per kategori</h3>
              {summary.by_category.map((c, i) => (
                <div key={i} className="row" style={{ justifyContent: "space-between", borderBottom: "1px solid var(--border)", padding: "6px 0" }}>
                  <span>{c.name} <span className="pill">{c.type}</span></span>
                  <strong>{fmtRp(c.amount)}</strong>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      <div className="card">
        <h2>Catat transaksi</h2>
        <form onSubmit={addTx}>
          <div className="row">
            <div className="col">
              <label>Jenis</label>
              <select value={txType} onChange={(e) => { setTxType(e.target.value); setTxCat(""); }}>
                <option value="expense">Pengeluaran</option>
                <option value="income">Pemasukan</option>
              </select>
            </div>
            <div className="col">
              <label>Jumlah (Rp)</label>
              <input type="number" min="1" step="any" value={txAmount} onChange={(e) => setTxAmount(e.target.value)} required />
            </div>
            <div className="col">
              <label>Kategori</label>
              <select value={txCat} onChange={(e) => setTxCat(e.target.value)}>
                <option value="">— pilih —</option>
                {categories.filter((c) => c.kind === txType).map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
          </div>
          <div className="row">
            <div className="col">
              <label>Tanggal</label>
              <input type="date" value={txDate} onChange={(e) => setTxDate(e.target.value)} required />
            </div>
            <div className="col">
              <label>Catatan</label>
              <input value={txNote} onChange={(e) => setTxNote(e.target.value)} />
            </div>
          </div>
          <div style={{ marginTop: 10 }}><button type="submit">Simpan transaksi</button></div>
        </form>
      </div>

      <div className="card">
        <h2>Transaksi {month}</h2>
        {txns.length === 0 ? <p className="muted">Belum ada transaksi untuk bulan ini.</p> : txns.map((t) => {
          const cat = categories.find((c) => c.id === t.category_id);
          return (
            <div key={t.id} className="row" style={{ justifyContent: "space-between", borderBottom: "1px solid var(--border)", padding: "8px 0" }}>
              <div>
                <strong>{cat?.name || "Tanpa kategori"}</strong>
                <div className="muted">{new Date(t.date).toLocaleDateString("id")}{t.note ? " · " + t.note : ""}</div>
              </div>
              <strong style={{ color: t.type === "income" ? "var(--ok)" : "var(--danger)" }}>
                {t.type === "income" ? "+" : "−"} {fmtRp(t.amount)}
              </strong>
            </div>
          );
        })}
      </div>

      <div className="card">
        <h2>Anggaran bulanan</h2>
        <form onSubmit={addBudget} className="row" style={{ alignItems: "flex-end", marginBottom: 12 }}>
          <div className="col">
            <label>Kategori</label>
            <select name="category_id" defaultValue="">
              <option value="">— total —</option>
              {categories.filter((c) => c.kind === "expense").map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </div>
          <div className="col">
            <label>Jumlah (Rp)</label>
            <input name="amount" type="number" min="1" step="any" required />
          </div>
          <div><button type="submit">Tambah anggaran</button></div>
        </form>
        {budgets.length === 0 ? <p className="muted">Belum ada anggaran untuk bulan ini.</p> : budgets.map((b) => {
          const cat = categories.find((c) => c.id === b.category_id);
          return (
            <div key={b.id} className="row" style={{ justifyContent: "space-between", borderBottom: "1px solid var(--border)", padding: "8px 0" }}>
              <span>{cat?.name || "Total anggaran"}</span>
              <strong>{fmtRp(b.amount)}</strong>
            </div>
          );
        })}
      </div>

      <div className="card">
        <h2>Target tabungan</h2>
        <form onSubmit={addGoal} className="row" style={{ alignItems: "flex-end", marginBottom: 12 }}>
          <div className="col">
            <label>Nama target</label>
            <input name="name" required />
          </div>
          <div className="col">
            <label>Target (Rp)</label>
            <input name="target" type="number" min="1" step="any" required />
          </div>
          <div className="col">
            <label>Target tanggal</label>
            <input name="date" type="date" />
          </div>
          <div><button type="submit">Tambah target</button></div>
        </form>
        {goals.length === 0 ? <p className="muted">Belum ada target tabungan.</p> : goals.map((g) => {
          const pct = g.target_amount > 0 ? Math.min(100, (g.current_amount / g.target_amount) * 100) : 0;
          return (
            <div key={g.id} style={{ borderBottom: "1px solid var(--border)", padding: "10px 0" }}>
              <div className="row" style={{ justifyContent: "space-between" }}>
                <strong>{g.name}</strong>
                <span className="muted">{fmtRp(g.current_amount)} / {fmtRp(g.target_amount)}</span>
              </div>
              <div style={{ height: 8, background: "#eef1f8", borderRadius: 6, margin: "6px 0" }}>
                <div style={{ width: `${pct}%`, height: "100%", background: "var(--brand)", borderRadius: 6 }} />
              </div>
              <div className="row">
                <input type="number" min="1" step="any" placeholder="tambah setoran" style={{ maxWidth: 180 }}
                  onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); addTopUp(g.id, e.target.value); e.target.value = ""; } }} />
                <button className="btn-secondary" onClick={() => { const v = prompt("Setoran (Rp):"); if (v) addTopUp(g.id, v); }}>Setor</button>
              </div>
            </div>
          );
        })}
      </div>

      <div className="card">
        <h2>Pengingat pembayaran rutin</h2>
        <form onSubmit={async (e) => {
          e.preventDefault();
          try {
            await api.addRecurring({
              family_id: familyId, name: e.target.name.value,
              amount: parseFloat(e.target.amount.value),
              next_date: `${e.target.date.value}T00:00:00`,
            });
            e.target.reset(); loadAll();
          } catch (ex) { setErr(ex.message); }
        }} className="row" style={{ alignItems: "flex-end", marginBottom: 12 }}>
          <div className="col"><label>Nama</label><input name="name" required /></div>
          <div className="col"><label>Jumlah (Rp)</label><input name="amount" type="number" min="1" step="any" required /></div>
          <div className="col"><label>Tanggal berikutnya</label><input name="date" type="date" required /></div>
          <div><button type="submit">Tambah</button></div>
        </form>
        {recurring.length === 0 ? <p className="muted">Belum ada pembayaran rutin.</p> : recurring.map((r) => (
          <div key={r.id} className="row" style={{ justifyContent: "space-between", borderBottom: "1px solid var(--border)", padding: "8px 0" }}>
            <span>{r.name} <span className="pill">{r.frequency}</span></span>
            <strong>{fmtRp(r.amount)} · {new Date(r.next_date).toLocaleDateString("id")}</strong>
          </div>
        ))}
      </div>

      <div className="card">
        <h2>Kalkulator keuangan</h2>
        <div className="row" style={{ alignItems: "flex-end" }}>
          <div className="col">
            <label>Dana darurat — pengeluaran bulanan (Rp)</label>
            <input id="calExp" type="number" min="1" step="any" />
          </div>
          <div className="col">
            <label>Bulan cakupan</label>
            <input id="calMonths" type="number" min="1" step="any" defaultValue="3" />
          </div>
          <div><button onClick={() => runCalc("emergency_fund", {
            monthly_expense: document.getElementById("calExp").value,
            months_of_coverage: document.getElementById("calMonths").value,
          })}>Hitung dana darurat</button></div>
        </div>
        <div className="row" style={{ alignItems: "flex-end", marginTop: 10 }}>
          <div className="col">
            <label>Biaya pendidikan — setoran bulanan (Rp)</label>
            <input id="calSave" type="number" min="1" step="any" />
          </div>
          <div className="col">
            <label>Jangka waktu (tahun)</label>
            <input id="calYears" type="number" min="1" step="any" />
          </div>
          <div className="col">
            <label>Imbal hasil asumsi (%/thn)</label>
            <input id="calRate" type="number" step="any" defaultValue="6" />
          </div>
          <div><button className="btn-secondary" onClick={() => runCalc("education_cost", {
            monthly_saving: document.getElementById("calSave").value,
            years: document.getElementById("calYears").value,
            expected_return_rate: document.getElementById("calRate").value,
          })}>Hitung estimasi</button></div>
        </div>
        {calc && (
          <div className="answer" style={{ marginTop: 12 }}>
            {calc.summary}
            {calc.details.note && <div className="muted" style={{ marginTop: 8 }}>{calc.details.note}</div>}
          </div>
        )}
      </div>

      <div className="card">
        <h2>AI Family Financial Assistant</h2>
        <p className="muted">
          AI ini adalah asisten edukasi keuangan. Ia menampilkan asumsi dan perhitungan, dan
          tidak menjanjikan hasil investasi atau mengambil keputusan keuangan atas nama Anda.
        </p>
        <form onSubmit={askFinance}>
          <label htmlFor="finQ">Pertanyaan Anda</label>
          <textarea id="finQ" value={finQuestion} onChange={(e) => setFinQuestion(e.target.value)} rows={2} placeholder="Contoh: Bagaimana cara mengatur anggaran bulanan?" />
          <div style={{ marginTop: 10 }}><button type="submit">Tanya AI keuangan</button></div>
        </form>
        {consult && (
          <div className="answer" style={{ marginTop: 12 }}>
            {consult.answer}
            {consult.sources && consult.sources.length > 0 && (
              <div className="sources">
                <strong>Sumber:</strong>
                <ul style={{ margin: "6px 0 0", paddingLeft: 20 }}>
                  {consult.sources.map((s, i) => <li key={i}>{s.title}</li>)}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </>
  );
}

/* ---------------- Cerita (Dreamland Stories) ---------------- */
function StoriesTab({ child, children, onPick }) {
  const [categories, setCategories] = useState([]);
  const [stories, setStories] = useState([]);
  const [ageFilter, setAgeFilter] = useState("");
  const [catFilter, setCatFilter] = useState("");
  const [selected, setSelected] = useState(null);
  const [err, setErr] = useState("");

  // AI generator state
  const [gen, setGen] = useState({
    age_group: "",
    theme: "",
    value: "",
    characters: "",
    length: "medium",
    setting: "",
    language_level: "sederhana",
  });
  const [genBusy, setGenBusy] = useState(false);
  const [genMsg, setGenMsg] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const [cats, ss] = await Promise.all([api.storyCategories(), api.stories()]);
        setCategories(cats);
        setStories(ss);
      } catch (ex) {
        setErr(ex.message);
      }
    })();
  }, []);

  async function reload() {
    try {
      const ss = await api.stories(ageFilter || undefined, catFilter || undefined);
      setStories(ss);
    } catch (ex) {
      setErr(ex.message);
    }
  }

  useEffect(() => {
    reload();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ageFilter, catFilter]);

  async function openStory(id) {
    setErr("");
    try {
      setSelected(await api.getStory(id));
    } catch (ex) {
      setErr(ex.message);
    }
  }

  async function generate(e) {
    e.preventDefault();
    setErr(""); setGenMsg(""); setGenBusy(true);
    try {
      const created = await api.generateStory({
        ...gen,
        age_group: gen.age_group || child?.age_group || "3-5",
      });
      setGenMsg(`Cerita AI "${created.title}" dibuat dan masuk tahap review. Cerita akan muncul di perpustakaan setelah lolos pemeriksaan (bahasa, keamanan, kesesuaian usia, pesan moral, hak cipta).`);
      setGen({ theme: "", value: "", characters: "", setting: "" });
    } catch (ex) {
      setErr(ex.message);
    } finally {
      setGenBusy(false);
    }
  }

  return (
    <>
      <div className="card">
        <h2>Dreamland Stories</h2>
        <p className="muted">
          Perpustakaan cerita untuk membangun kedekatan orang tua–anak, bahasa, imajinasi,
          dan nilai kehidupan. Pilih cerita untuk membaca bersama.
        </p>
        <div className="row" style={{ marginTop: 10 }}>
          <div className="col">
            <label htmlFor="storyAge">Kelompok usia</label>
            <select id="storyAge" value={ageFilter} onChange={(e) => setAgeFilter(e.target.value)}>
              <option value="">Semua usia</option>
              {["0-2", "3-5", "6-9", "10-12", "13-15", "16-18"].map((g) => (
                <option key={g} value={g}>{g}</option>
              ))}
            </select>
          </div>
          <div className="col">
            <label htmlFor="storyCat">Kategori</label>
            <select id="storyCat" value={catFilter} onChange={(e) => setCatFilter(e.target.value)}>
              <option value="">Semua kategori</option>
              {categories.map((c) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
          </div>
        </div>
        {err && <p className="error" style={{ marginTop: 10 }}>{err}</p>}
      </div>

      {stories.length === 0 ? (
        <div className="card"><p className="muted">Belum ada cerita yang sesuai filter.</p></div>
      ) : (
        <div className="story-grid">
          {stories.map((s) => (
            <button key={s.id} className="story-card" onClick={() => openStory(s.id)}>
              <div className="story-card-cat">{categories.find((c) => c.id === s.category_id)?.name || "Cerita"}</div>
              <h3>{s.title}</h3>
              <p className="muted">{s.summary}</p>
              <div className="story-card-ages">
                {s.age_groups.map((g) => <span key={g} className="pill ok">{g}</span>)}
              </div>
              {s.is_ai_generated && <span className="pill warn">AI-generated</span>}
            </button>
          ))}
        </div>
      )}

      <div className="card" style={{ marginTop: 16 }}>
        <h2>Buat Cerita dengan AI</h2>
        <p className="muted">
          Buat cerita orisinal dengan bantuan AI. Cerita yang dihasilkan masuk tahap
          review dan belum muncul di perpustakaan publik sampai lolos pemeriksaan.
        </p>
        <form onSubmit={generate} style={{ marginTop: 10 }}>
          <div className="row">
            <div className="col">
              <label htmlFor="genAge">Kelompok usia</label>
              <select id="genAge" value={gen.age_group} onChange={(e) => setGen({ ...gen, age_group: e.target.value })}>
                <option value="">Gunakan usia anak</option>
                {["0-2", "3-5", "6-9", "10-12", "13-15", "16-18"].map((g) => (
                  <option key={g} value={g}>{g}</option>
                ))}
              </select>
            </div>
            <div className="col">
              <label htmlFor="genTheme">Tema</label>
              <input id="genTheme" value={gen.theme} onChange={(e) => setGen({ ...gen, theme: e.target.value })} placeholder="Contoh: menyelamatkan teman" required />
            </div>
          </div>
          <div className="row" style={{ marginTop: 10 }}>
            <div className="col">
              <label htmlFor="genValue">Nilai moral</label>
              <input id="genValue" value={gen.value} onChange={(e) => setGen({ ...gen, value: e.target.value })} placeholder="Contoh: keberanian" />
            </div>
            <div className="col">
              <label htmlFor="genChars">Tokoh (koma)</label>
              <input id="genChars" value={gen.characters} onChange={(e) => setGen({ ...gen, characters: e.target.value })} placeholder="Contoh: Alia, Bento" />
            </div>
          </div>
          <div className="row" style={{ marginTop: 10 }}>
            <div className="col">
              <label htmlFor="genLen">Panjang cerita</label>
              <select id="genLen" value={gen.length} onChange={(e) => setGen({ ...gen, length: e.target.value })}>
                <option value="short">Singkat</option>
                <option value="medium">Sedang</option>
                <option value="long">Panjang</option>
              </select>
            </div>
            <div className="col">
              <label htmlFor="genSet">Latar tempat</label>
              <input id="genSet" value={gen.setting} onChange={(e) => setGen({ ...gen, setting: e.target.value })} placeholder="Contoh: di tepi hutan" />
            </div>
          </div>
          <div style={{ marginTop: 10 }}><button type="submit" disabled={genBusy}>{genBusy ? "Membuat…" : "Buat Cerita AI"}</button></div>
          {genMsg && <p className="pill ok" style={{ marginTop: 10, display: "inline-block" }}>{genMsg}</p>}
        </form>
      </div>

      {selected && (
        <div className="modal-overlay" onClick={() => setSelected(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setSelected(null)}>×</button>
            <div className="row" style={{ justifyContent: "space-between" }}>
              <h2 style={{ margin: 0 }}>{selected.title}</h2>
              {selected.is_ai_generated && <span className="pill warn">AI-generated</span>}
            </div>
            {selected.origin_region && (
              <p className="muted">Cerita rakyat dari <strong>{selected.origin_region}</strong>{selected.source_attribution ? ` — ${selected.source_attribution}` : ""}</p>
            )}
            <div className="story-body">{selected.body}</div>

            {selected.illustrations && (
              <div className="story-section">
                <h3>Sketsa Cerita</h3>
                <div className="illus-grid">
                  {selected.illustrations.split("\n").filter(Boolean).map((ill, i) => (
                    <div key={i} className="illus-card">{ill}</div>
                  ))}
                </div>
              </div>
            )}

            {selected.moral_lesson && (
              <div className="story-section">
                <h3>Nilai yang Dipelajari</h3>
                <p className="answer">{selected.moral_lesson}</p>
              </div>
            )}

            {selected.discussion_questions && (
              <div className="story-section">
                <h3>Pertanyaan Diskusi</h3>
                <div className="answer">
                  {selected.discussion_questions.split("\n").map((q, i) => (
                    <p key={i} style={{ margin: "4px 0" }}>{q}</p>
                  ))}
                </div>
              </div>
            )}

            <div style={{ marginTop: 16 }}>
              <button className="btn-secondary" onClick={() => setSelected(null)}>Tutup</button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

/* ---------------- Game (Little Genius Learning World) ---------------- */
/* Emoji pool — universally understood by young children. */
const EMOJI = {
  fruits: ["🍎", "🍌", "🍇", "🍓", "🍊", "🍉", "🍑", "🥝"],
  animals: ["🐶", "🐱", "🐰", "🐻", "🦁", "🐼", "🐨", "🐯", "🐸", "🐧"],
  things: ["🚗", "🚌", "🚲", "✈️", "🏠", "🌳", "⭐", "🎈", "🎵", "📖", "⚽"],
};
const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];

function Instruction({ title, hint, example }) {
  return (
    <div className="game-instruction">
      <div className="game-instr-title">{title}</div>
      <div className="muted">{hint}</div>
      {example && <div className="game-example">{example}</div>}
    </div>
  );
}

function ChoiceButton({ emoji, label, onClick, disabled, variant }) {
  return (
    <button
      className={`game-choice ${variant === "correct" ? "correct" : ""} ${variant === "wrong" ? "wrong" : ""}`}
      onClick={onClick}
      disabled={disabled}
    >
      <span className="game-choice-emoji">{emoji}</span>
      {label != null && <span className="game-choice-label">{label}</span>}
    </button>
  );
}

function Feedback({ ok, stars }) {
  return (
    <div className={`game-feedback ${ok ? "ok" : "try"}`}>
      <div className="game-feedback-emoji">{ok ? "🎉" : "😊"}</div>
      <div>{ok ? "Betul! Hebat sekali!" : "Coba lagi, kamu pasti bisa!"}</div>
      {stars != null && <div className="game-stars">{"⭐".repeat(stars)}</div>}
    </div>
  );
}

function GamesTab({ child, children, onPick }) {
  const [pathways, setPathways] = useState([]);
  const [games, setGames] = useState([]);
  const [pathwayFilter, setPathwayFilter] = useState("");
  const [ageFilter, setAgeFilter] = useState("");
  const [active, setActive] = useState(null); // game being played
  const [err, setErr] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const [pw, gs] = await Promise.all([api.gamePathways(), api.games()]);
        setPathways(pw);
        setGames(gs);
      } catch (ex) {
        setErr(ex.message);
      }
    })();
  }, []);

  useEffect(() => {
    (async () => {
      try {
        const gs = await api.games(ageFilter || undefined, pathwayFilter || undefined);
        setGames(gs);
      } catch (ex) {
        setErr(ex.message);
      }
    })();
  }, [ageFilter, pathwayFilter]);

  return (
    <>
      <div className="card">
        <h2>Little Genius Learning World</h2>
        <p className="muted">
          Permainan edukasi terinspirasi dua pendekatan yang berbeda — Montessori
          dan Waldorf — yang disajikan terpisah, tanpa pencampuran metode. Tidak ada
          iklan, pembelian dalam aplikasi, atau hukuman atas kegagalan. Durasi sesi
          dikendalikan orang tua.
        </p>
        <div className="row" style={{ marginTop: 10 }}>
          <div className="col">
            <label htmlFor="gamePathway">Jalur</label>
            <select id="gamePathway" value={pathwayFilter} onChange={(e) => setPathwayFilter(e.target.value)}>
              <option value="">Semua jalur</option>
              {pathways.map((p) => (
                <option key={p.name} value={p.name}>{p.name}</option>
              ))}
            </select>
          </div>
          <div className="col">
            <label htmlFor="gameAge">Kelompok usia</label>
            <select id="gameAge" value={ageFilter} onChange={(e) => setAgeFilter(e.target.value)}>
              <option value="">Sesuai usia anak</option>
              <option value="3-5">3-5</option>
              <option value="6-9">6-9</option>
              <option value="10-12">10-12</option>
            </select>
          </div>
        </div>
        {err && <p className="error" style={{ marginTop: 10 }}>{err}</p>}
      </div>

      {games.length === 0 ? (
        <div className="card"><p className="muted">Belum ada permainan yang sesuai filter.</p></div>
      ) : (
        <div className="story-grid">
          {games.map((g) => (
            <button key={g.id} className="story-card" onClick={() => setActive(g)}>
              <div className="story-card-cat">{g.pathway}</div>
              <h3>{g.title}</h3>
              <p className="muted">{g.description}</p>
              <div className="story-card-ages">
                {g.age_groups.map((a) => <span key={a} className="pill ok">{a}</span>)}
              </div>
              <div className="muted" style={{ marginTop: 4 }}>{g.skill}</div>
            </button>
          ))}
        </div>
      )}

      {active && (
        <GamePlayModal
          game={active}
          child={child}
          children={children}
          onPick={onPick}
          onClose={() => setActive(null)}
          onError={setErr}
        />
      )}
    </>
  );
}

function GamePlayModal({ game, child, children, onPick, onClose, onError }) {
  const [phase, setPhase] = useState("intro"); // intro | playing | done
  const [score, setScore] = useState(0);
  const [correct, setCorrect] = useState(0);
  const [wrong, setWrong] = useState(0);
  const [startTime, setStartTime] = useState(null);
  const activity = game.activity || null;

  const reset = () => {
    setPhase("intro");
    setScore(0);
    setCorrect(0);
    setWrong(0);
    setStartTime(null);
  };

  const startPlay = () => {
    setScore(0);
    setCorrect(0);
    setWrong(0);
    setStartTime(Date.now());
    setPhase("playing");
  };

  const finish = (result, completed) => {
    const { correct, wrong, nilai } = result;
    setScore(nilai);
    setCorrect(correct);
    setWrong(wrong);
    setPhase("done");
    const duration = startTime ? Math.round((Date.now() - startTime) / 1000) : 0;
    const childId = child?.id;
    if (childId) {
      api.playGame(game.id, {
        child_id: childId,
        score: nilai,
        correct,
        wrong,
        duration_seconds: duration,
        completed,
      })
        .catch((ex) => onError(ex.message));
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <button className="modal-close" onClick={onClose}>×</button>
        <div className="row" style={{ justifyContent: "space-between" }}>
          <h2 style={{ margin: 0 }}>{game.title}</h2>
          <span className="pill ok">{game.pathway}</span>
        </div>
        <p className="muted">{game.skill}</p>

        {phase === "intro" && (
          <div>
            <p className="answer">{game.description}</p>
            <div className="card" style={{ background: "#f8faff", marginTop: 10 }}>
              <strong>Cara bermain:</strong>
              <p className="muted" style={{ marginTop: 4 }}>
                Baca petunjuk di atas layar, lalu biarkan anak menekan gambar yang diminta.
                Setiap jawaban langsung diberi tahu benar atau salah — tanpa hukuman, hanya
                semangat. Orang tua mendampingi dan mengontrol waktu bermain.
              </p>
            </div>
            <div style={{ marginTop: 16 }}>
              <button onClick={startPlay}>Mulai Bermain</button>
            </div>
          </div>
        )}

        {phase === "playing" && (
          <GameRunner game={game} onScore={setScore} onFinish={finish} />
        )}

        {phase === "done" && (
          <div>
            <div className="game-done-emoji">🌟</div>
            <h3>Selesai!</h3>
            <div className="game-score-card">
              <div className="game-score-nilai">
                <div className="game-score-label">Nilai</div>
                <div className="game-score-value">{score}</div>
                <div className="muted">/ 100</div>
              </div>
              <div className="game-score-breakdown">
                <div className="game-score-row ok"><span>✅</span> Jawaban benar: <strong>{correct}</strong></div>
                <div className="game-score-row wrong"><span>❌</span> Jawaban salah: <strong>{wrong}</strong></div>
                <div className="game-score-row"><span>📊</span> Total soal: <strong>{correct + wrong}</strong></div>
              </div>
            </div>
            <p className="muted" style={{ marginTop: 10 }}>
              Nilai dihitung dari perbandingan jawaban benar dan salah. Setiap langkah
              adalah proses belajar — tidak ada hukuman, hanya semangat.
            </p>
            {activity && (
              <div className="story-section">
                <h3>Aktivitas Nyata Setelah Bermain</h3>
                <div className="card" style={{ background: "#f1f4fb" }}>
                  <strong>{activity.title}</strong>
                  <p className="muted" style={{ marginTop: 6 }}>{activity.description}</p>
                </div>
              </div>
            )}
            <div style={{ marginTop: 16 }}>
              <button onClick={reset}>Main Lagi</button>{" "}
              <button className="btn-secondary" onClick={onClose}>Tutup</button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

/* ---------- Interactive mini-games — simple, visual, one obvious action ---------- */
/* ---------- Interactive mini-games — track correct/wrong, compute nilai ---------- */
function GameRunner({ game, onScore, onFinish }) {
  if (game.game_type === "match") return <MatchGame onScore={onScore} onFinish={onFinish} />;
  if (game.game_type === "count") return <CountGame onScore={onScore} onFinish={onFinish} />;
  if (game.game_type === "sequence") return <PatternGame onScore={onScore} onFinish={onFinish} />;
  if (game.game_type === "sort") return <GroupGame onScore={onScore} onFinish={onFinish} />;
  // Waldorf-style open activities (story/art/roleplay/experiment): concrete,
  // guided, imaginative — nilai reflects participation, ends with the activity.
  return <OpenGame game={game} onScore={onScore} onFinish={onFinish} />;
}

/* Compute nilai (0-100) from correct/wrong answer counts. */
function calcNilai(correct, wrong) {
  const total = correct + wrong;
  if (total === 0) return 0;
  return Math.round((correct / total) * 100);
}

/* Match: "Temukan yang Sama" — tap the emoji that matches the big target. */
function MatchGame({ onScore, onFinish }) {
  const [target, setTarget] = useState("");
  const [choices, setChoices] = useState([]);
  const [feedback, setFeedback] = useState(null);
  const [correct, setCorrect] = useState(0);
  const [wrong, setWrong] = useState(0);

  const round = () => {
    const pool = [...EMOJI.fruits, ...EMOJI.animals];
    const t = pick(pool);
    const wrongOpts = pool.filter((x) => x !== t).sort(() => Math.random() - 0.5).slice(0, 2);
    const ch = [t, ...wrongOpts].sort(() => Math.random() - 0.5);
    setTarget(t);
    setChoices(ch);
    setFeedback(null);
  };
  useEffect(() => { round(); }, []);

  function choose(c) {
    if (feedback !== null) return;
    if (c === target) {
      setFeedback(true);
      setCorrect((n) => n + 1);
      onScore((s) => s + 1);
      setTimeout(round, 900);
    } else {
      setFeedback(false);
      setWrong((n) => n + 1);
      setTimeout(() => setFeedback(null), 800);
    }
  }

  function done() {
    onFinish({ correct, wrong, nilai: calcNilai(correct, wrong) }, true);
  }

  return (
    <div>
      <Instruction title="Temukan yang Sama" hint="Ketuk gambar yang sama dengan gambar di atas." example={`Contoh: lihat 🍎, lalu ketuk 🍎 di bawah`} />
      <div className="game-target">{target}</div>
      <div className="game-choices-row">
        {choices.map((c) => (
          <ChoiceButton key={c} emoji={c} onClick={() => choose(c)} disabled={feedback !== null}
            variant={feedback !== null ? (c === target ? "correct" : "wrong") : null} />
        ))}
      </div>
      {feedback !== null && <Feedback ok={feedback} stars={correct} />}
      <button className="btn-secondary" onClick={done}>Selesai</button>
    </div>
  );
}

/* Count: "Hitunglah" — count the emoji shown, tap the matching number. */
function CountGame({ onScore, onFinish }) {
  const [items, setItems] = useState([]);
  const [answer, setAnswer] = useState(0);
  const [choices, setChoices] = useState([]);
  const [feedback, setFeedback] = useState(null);
  const [correct, setCorrect] = useState(0);
  const [wrong, setWrong] = useState(0);

  const round = () => {
    const emoji = pick(EMOJI.fruits);
    const n = Math.floor(Math.random() * 4) + 2; // 2-5
    setItems(Array.from({ length: n }, () => emoji));
    setAnswer(n);
    const opts = new Set([n]);
    while (opts.size < 3) opts.add(Math.floor(Math.random() * 6) + 1);
    setChoices([...opts].sort((a, b) => a - b));
    setFeedback(null);
  };
  useEffect(() => { round(); }, []);

  function choose(v) {
    if (feedback !== null) return;
    if (v === answer) {
      setFeedback(true);
      setCorrect((n) => n + 1);
      onScore((s) => s + 1);
      setTimeout(round, 900);
    } else {
      setFeedback(false);
      setWrong((n) => n + 1);
      setTimeout(() => setFeedback(null), 800);
    }
  }

  function done() {
    onFinish({ correct, wrong, nilai: calcNilai(correct, wrong) }, true);
  }

  return (
    <div>
      <Instruction title="Hitunglah" hint="Hitung gambar di bawah, lalu ketuk angkanya." example={`Contoh: lihat 🍌🍌🍌, lalu ketuk angka 3`} />
      <div className="game-objects">{items.map((e, i) => <span key={i} className="game-object">{e}</span>)}</div>
      <div className="game-choices-row">
        {choices.map((v) => (
          <ChoiceButton key={v} emoji={String(v)} label="" onClick={() => choose(v)} disabled={feedback !== null}
            variant={feedback !== null ? (v === answer ? "correct" : "wrong") : null} />
        ))}
      </div>
      {feedback !== null && <Feedback ok={feedback} stars={correct} />}
      <button className="btn-secondary" onClick={done}>Selesai</button>
    </div>
  );
}

/* Pattern: "Lanjutkan Pola" — continue the repeating emoji sequence. */
function PatternGame({ onScore, onFinish }) {
  const [pattern, setPattern] = useState([]);
  const [answer, setAnswer] = useState("");
  const [feedback, setFeedback] = useState(null);
  const [correct, setCorrect] = useState(0);
  const [wrong, setWrong] = useState(0);

  const round = () => {
    const a = pick(EMOJI.fruits);
    const b = pick(EMOJI.animals);
    // repeating pattern a-b-a-b-? => answer b
    setPattern([a, b, a, b, "?"]);
    setAnswer(b);
    setFeedback(null);
  };
  useEffect(() => { round(); }, []);

  function choose(c) {
    if (feedback !== null) return;
    if (c === answer) {
      setFeedback(true);
      setCorrect((n) => n + 1);
      onScore((s) => s + 1);
      setTimeout(round, 900);
    } else {
      setFeedback(false);
      setWrong((n) => n + 1);
      setTimeout(() => setFeedback(null), 800);
    }
  }

  function done() {
    onFinish({ correct, wrong, nilai: calcNilai(correct, wrong) }, true);
  }

  return (
    <div>
      <Instruction title="Lanjutkan Pola" hint="Perhatikan pola berulang, lalu ketuk gambar yang berikutnya." example={`Contoh: 🍌🐶🍌🐶 ➡️ berikutnya 🐶`} />
      <div className="game-pattern-row">
        {pattern.map((c, i) => (
          <span key={i} className={`game-pattern-cell ${c === "?" ? "ask" : ""}`}>{c}</span>
        ))}
      </div>
      <div className="game-choices-row">
        {[answer, pick(EMOJI.fruits), pick(EMOJI.things)].map((c, i) => (
          <ChoiceButton key={i} emoji={c} onClick={() => choose(c)} disabled={feedback !== null}
            variant={feedback !== null ? (c === answer ? "correct" : "wrong") : null} />
        ))}
      </div>
      {feedback !== null && <Feedback ok={feedback} stars={correct} />}
      <button className="btn-secondary" onClick={done}>Selesai</button>
    </div>
  );
}

/* Group: "Kelompokkan" — tap all emoji that belong to the named category. */
function GroupGame({ onScore, onFinish }) {
  const [cat, setCat] = useState("");
  const [catLabel, setCatLabel] = useState("");
  const [items, setItems] = useState([]);
  const [picked, setPicked] = useState([]);
  const [feedback, setFeedback] = useState(null);
  const [correct, setCorrect] = useState(0);
  const [wrong, setWrong] = useState(0);

  const round = () => {
    const categories = [
      { key: "fruits", label: "buah", pool: EMOJI.fruits },
      { key: "animals", label: "hewan", pool: EMOJI.animals },
    ];
    const c = pick(categories);
    setCat(c.key);
    setCatLabel(c.label);
    const correctItems = [c.pool[0], c.pool[1]];
    const wrongPool = c.key === "fruits" ? EMOJI.animals : EMOJI.fruits;
    const wrong = [pick(wrongPool), pick(wrongPool)];
    const all = [...correctItems, ...wrong].sort(() => Math.random() - 0.5);
    setItems(all);
    setPicked([]);
    setFeedback(null);
  };
  useEffect(() => { round(); }, []);

  function toggle(e) {
    if (feedback !== null) return;
    const nextPicked = picked.includes(e) ? picked.filter((x) => x !== e) : [...picked, e];
    setPicked(nextPicked);
    const correctPool = cat === "fruits" ? EMOJI.fruits : EMOJI.animals;
    const correctInItems = correctPool.filter((x) => items.includes(x));
    const wrongPicked = nextPicked.filter((x) => !correctPool.includes(x));
    const allCorrect = correctInItems.every((x) => nextPicked.includes(x));
    if (allCorrect && wrongPicked.length === 0) {
      setFeedback(true);
      setCorrect((n) => n + 1);
      onScore((s) => s + 1);
      setTimeout(round, 900);
    } else if (wrongPicked.length > 0 && allCorrect) {
      setFeedback(false);
      setWrong((n) => n + 1);
      setTimeout(() => { setFeedback(null); setPicked([]); }, 800);
    }
  }

  function done() {
    onFinish({ correct, wrong, nilai: calcNilai(correct, wrong) }, true);
  }

  return (
    <div>
      <Instruction title="Kelompokkan" hint={`Ketuk semua gambar yang termasuk ${catLabel}.`} example={`Contoh: "buah" ➡️ ketuk 🍎🍌🍓`} />
      <div className="game-objects">
        {items.map((e, i) => (
          <button key={i} className={`game-object-btn ${picked.includes(e) ? "picked" : ""} ${feedback !== null ? (cat === "fruits" ? EMOJI.fruits : EMOJI.animals).includes(e) ? "correct" : "wrong" : ""}`} onClick={() => toggle(e)}>
            {e}
          </button>
        ))}
      </div>
      {feedback !== null && <Feedback ok={feedback} stars={correct} />}
      <button className="btn-secondary" onClick={done}>Selesai</button>
    </div>
  );
}

/* Open activity (Waldorf): guided imaginative steps. Nilai reflects participation. */
function OpenGame({ game, onScore, onFinish }) {
  const [step, setStep] = useState(0);
  const steps = [
    { icon: "🎨", text: `Mari bermain "${game.title}" bersama anak. Duduk berdampingan dan tatap layar bersama.` },
    { icon: "💬", text: "Tanyakan pada anak: apa yang kamu lihat atau bayangkan di sini? Beri waktu anak bercerita." },
    { icon: "🤲", text: "Ajak anak mencoba hal nyata terkait kegiatan ini — praktik langsung lebih bermakna daripada hanya melihat layar." },
    { icon: "🌟", text: "Apresiasi usaha anak. Apa pun hasilnya, rayakan keterlibatan dan imajinasinya." },
  ];
  function advance() {
    if (step < steps.length - 1) {
      setStep((s) => s + 1);
    } else {
      // Waldorf activities: participation-based nilai (all steps completed = 100).
      onScore(4);
      onFinish({ correct: steps.length, wrong: 0, nilai: 100 }, true);
    }
  }
  return (
    <div>
      <Instruction title="Aktivitas Bersama" hint="Ikuti langkah-langkah ini bersama anak. Proses dan imajinasi yang penting." />
      <div className="card" style={{ background: "#f8faff", marginTop: 12, textAlign: "center" }}>
        <div className="game-step-icon">{steps[step].icon}</div>
        <p className="answer">{steps[step].text}</p>
      </div>
      <div style={{ marginTop: 14, textAlign: "center" }}>
        <button onClick={advance}>{step < steps.length - 1 ? "Lanjut" : "Selesai & Lihat Aktivitas"}</button>
      </div>
    </div>
  );
}



/* ---------------- Pengaturan ---------------- */
function SettingsTab({ families }) {
  const [consents, setConsents] = useState([]);
  const [purpose, setPurpose] = useState("Pemrosesan data keluarga");
  const [msg, setMsg] = useState("");
  const [privacyMsg, setPrivacyMsg] = useState("");

  const load = useCallback(() => {
    api.consents().then(setConsents).catch(() => {});
  }, []);
  useEffect(() => { load(); }, [load]);

  async function addConsent(e) {
    e.preventDefault();
    try {
      await api.createConsent({ purpose });
      setPurpose("Pemrosesan data keluarga");
      load();
      setMsg("Persetujuan terekam.");
    } catch (ex) { setMsg(ex.message); }
  }

  async function doPrivacy(action) {
    try {
      const res = await api.privacyAction(action);
      setPrivacyMsg(JSON.stringify(res));
    } catch (ex) { setPrivacyMsg(ex.message); }
  }

  return (
    <>
      <div className="card">
        <h2>Persetujuan & Data</h2>
        <p className="muted">Anda dapat melihat dan mencatat persetujuan penggunaan data. Setiap akses terhadap data sensitif memiliki tujuan dan izin yang jelas.</p>
        <form onSubmit={addConsent}>
          <label htmlFor="purpose">Tujuan persetujuan</label>
          <input id="purpose" value={purpose} onChange={(e) => setPurpose(e.target.value)} required />
          <div style={{ marginTop: 10 }}><button type="submit">Catat persetujuan</button></div>
          {msg && <p className="success" style={{ marginTop: 8 }}>{msg}</p>}
        </form>

        <h3>Riwayat persetujuan</h3>
        {consents.length === 0 ? (
          <p className="muted">Belum ada persetujuan yang dicatat.</p>
        ) : (
          consents.map((c) => (
            <div key={c.id} className="row" style={{ justifyContent: "space-between", borderBottom: "1px solid var(--border)", padding: "8px 0" }}>
              <span>{c.purpose}</span>
              <span className={c.granted ? "pill ok" : "pill danger"}>{c.granted ? "Diberikan" : "Dicabut"}</span>
            </div>
          ))
        )}
      </div>

      <div className="card">
        <h2>Hak & Pengolahan Data</h2>
        <div className="row">
          <button className="btn-secondary" onClick={() => doPrivacy("download_summary")}>Lihat data yang disimpan</button>
          <button className="btn-danger" onClick={() => doPrivacy("request_deletion")}>Minta penghapusan data</button>
        </div>
        {privacyMsg && <p className="muted" style={{ marginTop: 12, whiteSpace: "pre-wrap" }}>{privacyMsg}</p>}
        <p className="muted" style={{ marginTop: 10 }}>
          Data anak hanya digunakan untuk fungsi yang benar-benar diperlukan. GEI menerapkan数据 minimum,
          enkripsi, pemisahan data keuangan dan perkembangan, serta audit log.
        </p>
      </div>
    </>
  );
}
