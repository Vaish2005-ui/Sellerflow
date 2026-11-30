import './globals.css';

export const metadata = {
  title: 'SellerFlow AI — Multimodal Marketing & Visual Generation Engine',
  description: 'AI-powered product photo enhancement, classification, social media copy, and festival campaign engine for sellers.',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
