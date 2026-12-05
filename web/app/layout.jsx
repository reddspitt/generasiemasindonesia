import "./globals.css";

export const metadata = {
  title: "Generasi Emas Indonesia (GEI)",
  description: "Ekosistem pendidikan keluarga — pengasuhan, perkembangan anak, dan konsultasi AI.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="id">
      <body>{children}</body>
    </html>
  );
}
