import type { Metadata, Viewport } from "next";
import { CONTENT_STATS } from "@/lib/content-stats";
import { Inter } from "next/font/google";
import "./globals.css";
import { SiteFooter, SiteHeader } from "@/components/SiteChrome";
import { SearchOverlay } from "@/components/SearchOverlay";
import { SITE_URL } from "@/lib/content";

const inter = Inter({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: "System Design for AI — free, from zero to production",
    template: "%s · System Design for AI",
  },
  description:
    "A free, open-source course: design AI systems by building them — recommenders, RAG, agents — with labs on real data, then defend your design in interviews.",
  keywords: [
    "system design", "AI", "machine learning", "LLM", "RAG", "AI agents",
    "MLOps", "interview preparation", "free course", "open source",
  ],
  authors: [{ name: "Adil Shamim" }],
  openGraph: {
    title: "System Design for AI",
    description: "System design for AI, taught like a story — free, from zero to production.",
    type: "website",
    url: SITE_URL,
    siteName: "System Design for AI",
    images: [{ url: "/og-image.png", width: 1200, height: 630, alt: `System Design for AI — a free, open-source course: ${CONTENT_STATS["chapters"]} chapters, ${CONTENT_STATS["labs"]} labs, 10 case studies, ${CONTENT_STATS["mocks"]} mock interviews` }],
  },
  twitter: { card: "summary_large_image" },
  alternates: { canonical: "/" },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
};

const themeBootstrap = `
(function () {
  try {
    var t = localStorage.getItem("sd4ai:theme");
    if (t === "dark" || (!t && window.matchMedia("(prefers-color-scheme: dark)").matches)) {
      document.documentElement.classList.add("dark");
    }
  } catch (e) {}
})();
`;

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeBootstrap }} />
      </head>
      <body className={`${inter.variable} flex min-h-screen flex-col bg-white font-sans text-slate-900 antialiased dark:bg-slate-950 dark:text-slate-100`}>
        <a
          href="#main-content"
          className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-[100] focus:rounded-md focus:bg-sky-600 focus:px-4 focus:py-2 focus:text-white"
        >
          Skip to content
        </a>
        <SiteHeader />
        <SearchOverlay />
        <main id="main-content" className="flex-1">
          {children}
        </main>
        <SiteFooter />
      </body>
    </html>
  );
}
