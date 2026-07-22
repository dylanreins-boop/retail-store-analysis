import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "GroceryCompare — Compare store prices & deals by ZIP",
  description:
    "Find grocery stores in your ZIP code, compare in-store vs online prices and deals, and build shopping lists split by store.",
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
