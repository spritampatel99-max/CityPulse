/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  output: "standalone",
  poweredByHeader: false,
  // Next 16 blocks dev assets from any origin other than the one the dev
  // server started with. E2E runs (and local browsers) hit 127.0.0.1 while
  // the server binds localhost, which silently prevented hydration: pages
  // rendered but never attached React, so client-side validation never ran.
  allowedDevOrigins: ["127.0.0.1"],
};

export default nextConfig;
