"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

export default function Home() {
  const router = useRouter();
  useEffect(() => {
    // The dashboard verifies the session (HttpOnly cookie) and redirects to
    // /login if unauthenticated — so we always start there.
    router.replace("/dashboard");
  }, [router]);
  return (
    <div className="app-shell">
      <p className="muted">Memuat…</p>
    </div>
  );
}
