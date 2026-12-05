/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // Proxy /api/* to the FastAPI backend so the browser only talks to the
  // Next.js origin. The backend URL is configurable via GEI_API_URL so the
  // same build works locally (localhost:8000) and in production (Render).
  async rewrites() {
    const apiUrl =
      process.env.GEI_API_URL || "http://localhost:8000";
    return [
      { source: "/api/:path*", destination: `${apiUrl}/:path*` },
    ];
  },
};

export default nextConfig;
