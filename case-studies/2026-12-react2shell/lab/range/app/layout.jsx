export const metadata = {
  title: "RSC Range",
  description: "Deliberately vulnerable Next.js app for the React2Shell lab",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
