import type { NextConfig } from "next";

/**
 * Static export for GitHub Pages.
 * - basePath must match the repository name segment of the Pages URL:
 *   https://adilshamim8.github.io/System-Design-For-AI/
 * - images.unoptimized: static export cannot ship the image optimizer.
 * - trailingSlash: Pages-friendly URLs (foo/ -> foo/index.html).
 * - Content JSON is generated BEFORE build by scripts/generate-content.mjs
 *   (see package.json build script and .github/workflows/deploy-pages.yml).
 */
const nextConfig: NextConfig = {
  output: "export",
  basePath: "/System-Design-For-AI",
  trailingSlash: true,
  images: { unoptimized: true },
  typescript: {
    ignoreBuildErrors: false,
  },
  reactStrictMode: true,
};

export default nextConfig;
