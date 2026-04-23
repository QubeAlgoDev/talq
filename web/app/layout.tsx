import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Talq — AI Practice Studio",
  description: "Rehearse high-stakes Q&A speaking with AI coaching",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}